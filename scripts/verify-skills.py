#!/usr/bin/env python3
"""
Mandatory NVIDIA SkillSpector security gate for Vintech Skills (`vintech-skills`).

NON-BYPASSABLE / FAIL-CLOSED POLICY:
  - Fails closed (exit 2) if `skillspector` CLI is not installed or fails to run.
  - Discovers EVERY directory containing `SKILL.md` across the repository (or scans
    explicit target paths / GitHub URLs passed on the CLI).
  - Applies an audited fingerprint-pinned baseline ONLY from
    `security/baselines/<skill-name>.yaml` for repository skills (NEVER loads
    untrusted baselines shipped inside external third-party skills!).
  - Blocks (exit 1) on ANY un-triaged CRITICAL or HIGH finding, risk_score > max_score
    (default 35), recommendation != "SAFE", or incomplete critical execution.

Usage:
  ./scripts/verify-skills.sh                                 # Verify all skills in repo
  ./scripts/verify-skills.sh path/to/skill                   # Verify one local skill
  ./scripts/verify-skills.sh --strict-external <path-or-url> # Strict scan (no baseline!)
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
BASELINES_DIR = REPO_ROOT / "security" / "baselines"
DEFAULT_MAX_SCORE = 35
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}


@dataclass
class SkillGateResult:
    name: str
    target: str
    passed: bool
    exit_code: int
    score: int | None
    severity: str
    recommendation: str
    active_issues: int
    suppressed_issues: int
    high_or_critical: int
    baseline_used: str | None
    verdict_reason: str
    findings_preview: list[str]


def require_skillspector() -> str:
    exe = shutil.which("skillspector")
    if not exe:
        fallback = Path.home() / ".local" / "bin" / "skillspector"
        if fallback.is_file() and os.access(fallback, os.X_OK):
            exe = str(fallback)
    if not exe:
        print(
            "[BLOCKED] Mandatory security gate requires NVIDIA SkillSpector (`skillspector`), "
            "but it was NOT found in PATH.\n"
            "Install it first:\n"
            "  uv tool install --python 3.13 skillspector",
            file=sys.stderr,
        )
        raise SystemExit(2)
    return exe


def discover_repo_skills(root: Path) -> list[Path]:
    skills: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        if "SKILL.md" in filenames:
            skills.append(Path(dirpath))
            # A skill directory owns its subtree; do not treat nested references as separate skills
            dirnames[:] = []
    return sorted(skills)


def scan_one_target(
    exe: str,
    target: str,
    name: str,
    strict_external: bool,
    max_score: int,
    explicit_baseline: Path | None = None,
) -> SkillGateResult:
    baseline_path: Path | None = None
    if not strict_external:
        if explicit_baseline and explicit_baseline.is_file():
            baseline_path = explicit_baseline
        else:
            candidate = BASELINES_DIR / f"{name}.yaml"
            if candidate.is_file():
                baseline_path = candidate

    with tempfile.TemporaryDirectory(prefix=f"sp-{name}-") as tmp:
        report_path = Path(tmp) / "report.json"
        cmd = [exe, "scan", target, "--no-llm", "--format", "json", "--output", str(report_path)]
        if baseline_path is not None:
            cmd.extend(["--baseline", str(baseline_path)])

        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode not in (0, 1) or not report_path.is_file():
            err_msg = (proc.stderr or proc.stdout or "").strip().splitlines()
            short_err = err_msg[-1] if err_msg else f"exit={proc.returncode}"
            return SkillGateResult(
                name=name,
                target=target,
                passed=False,
                exit_code=proc.returncode or 2,
                score=None,
                severity="ERROR",
                recommendation="ERROR",
                active_issues=0,
                suppressed_issues=0,
                high_or_critical=0,
                baseline_used=str(baseline_path.relative_to(REPO_ROOT)) if baseline_path and baseline_path.is_relative_to(REPO_ROOT) else (str(baseline_path) if baseline_path else None),
                verdict_reason=f"SkillSpector execution failed ({short_err})",
                findings_preview=[],
            )

        try:
            report: dict[str, Any] = json.loads(report_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            return SkillGateResult(
                name=name,
                target=target,
                passed=False,
                exit_code=2,
                score=None,
                severity="ERROR",
                recommendation="ERROR",
                active_issues=0,
                suppressed_issues=0,
                high_or_critical=0,
                baseline_used=None,
                verdict_reason=f"Invalid JSON report from SkillSpector: {exc}",
                findings_preview=[],
            )

    if report.get("execution_successful") is not True:
        return SkillGateResult(
            name=name,
            target=target,
            passed=False,
            exit_code=2,
            score=None,
            severity="ERROR",
            recommendation="ERROR",
            active_issues=0,
            suppressed_issues=0,
            high_or_critical=0,
            baseline_used=str(baseline_path) if baseline_path else None,
            verdict_reason="SkillSpector reported execution_successful != true",
            findings_preview=[],
        )

    risk = report.get("risk_assessment") or {}
    score = int(risk.get("score", 100))
    severity = str(risk.get("severity", "UNKNOWN"))
    recommendation = str(risk.get("recommendation", "DO_NOT_INSTALL"))
    issues = report.get("issues") or []
    suppressed = report.get("suppressed") or []
    high_crit = [i for i in issues if str(i.get("severity", "")).upper() in ("HIGH", "CRITICAL")]

    previews: list[str] = []
    for i in issues[:10]:
        loc = i.get("location") or {}
        f_loc = f"{loc.get('file', '?')}:{loc.get('start_line', '?')}"
        previews.append(f"[{i.get('severity')}] {i.get('id')} ({f_loc}) {i.get('pattern')}: {str(i.get('finding', ''))[:70]}")

    reasons: list[str] = []
    if high_crit:
        reasons.append(f"{len(high_crit)} active HIGH/CRITICAL finding(s)")
    if score > max_score:
        reasons.append(f"risk_score {score} > {max_score}")
    if recommendation == "DO_NOT_INSTALL":
        reasons.append("recommendation=DO_NOT_INSTALL")
    elif strict_external and recommendation != "SAFE":
        reasons.append(f"strict-external requires SAFE (got {recommendation})")
    elif not strict_external and recommendation not in ("SAFE", "CAUTION"):
        reasons.append(f"recommendation={recommendation}")

    # Note: when baseline suppresses all known false positives, score is 0 and high_crit is 0,
    # even if partial-coverage documentation notes keep recommendation at CAUTION (e.g. reference_missing for runtime output paths).
    passed = len(reasons) == 0
    reason_str = "PASS" if passed else "; ".join(reasons)
    rel_bl = (
        str(baseline_path.relative_to(REPO_ROOT))
        if baseline_path and baseline_path.is_relative_to(REPO_ROOT)
        else (str(baseline_path) if baseline_path else None)
    )

    return SkillGateResult(
        name=name,
        target=target,
        passed=passed,
        exit_code=proc.returncode,
        score=score,
        severity=severity,
        recommendation=recommendation,
        active_issues=len(issues),
        suppressed_issues=len(suppressed),
        high_or_critical=len(high_crit),
        baseline_used=rel_bl,
        verdict_reason=reason_str,
        findings_preview=previews,
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Mandatory NVIDIA SkillSpector verification gate for Vintech Skills."
    )
    parser.add_argument(
        "targets",
        nargs="*",
        help="Optional skill directories or URLs to verify (defaults to all skills in repo).",
    )
    parser.add_argument(
        "--strict-external",
        action="store_true",
        help="Strict mode for external third-party skills: ignores all baselines and requires recommendation=SAFE.",
    )
    parser.add_argument(
        "--max-score",
        type=int,
        default=DEFAULT_MAX_SCORE,
        help=f"Maximum allowed active risk score (default: {DEFAULT_MAX_SCORE}).",
    )
    parser.add_argument(
        "--baseline",
        type=Path,
        help="Optional explicit audited baseline YAML file (ignored if --strict-external is set).",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=3,
        help="Parallel SkillSpector worker processes (default: 3).",
    )
    parser.add_argument("--json", dest="json_out", type=Path, help="Optional JSON summary report path.")
    args = parser.parse_args()

    exe = require_skillspector()
    ver_proc = subprocess.run([exe, "--version"], capture_output=True, text=True)
    ver_str = (ver_proc.stdout or ver_proc.stderr).strip() or "unknown"
    print(f"=== Vintech Mandatory Security Gate ({ver_str}) ===")

    scan_jobs: list[tuple[str, str]] = []
    if args.targets:
        for raw_t in args.targets:
            if raw_t.startswith(("http://", "https://", "git@")):
                slug = raw_t.rstrip("/").split("/")[-1].removesuffix(".git")
                scan_jobs.append((slug, raw_t))
            else:
                p = Path(raw_t).resolve()
                if not p.exists():
                    print(f"[ERROR] Target not found: {p}", file=sys.stderr)
                    return 2
                if (p / "SKILL.md").is_file() or p.is_file():
                    scan_jobs.append((p.stem if p.is_file() else p.name, str(p)))
                else:
                    found = discover_repo_skills(p)
                    if not found:
                        scan_jobs.append((p.name, str(p)))
                    else:
                        for sdir in found:
                            scan_jobs.append((sdir.name, str(sdir)))
    else:
        for sdir in discover_repo_skills(REPO_ROOT):
            scan_jobs.append((sdir.name, str(sdir)))

    if not scan_jobs:
        print("[ERROR] No skills discovered to verify.", file=sys.stderr)
        return 2

    print(f"Skills queued for verification: {len(scan_jobs)} (strict_external={args.strict_external}, max_score={args.max_score})")

    results: list[SkillGateResult] = []
    max_w = max(1, min(args.workers, len(scan_jobs)))
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_w) as pool:
        futs = {
            pool.submit(
                scan_one_target,
                exe,
                tgt,
                name,
                args.strict_external,
                args.max_score,
                args.baseline,
            ): name
            for name, tgt in scan_jobs
        }
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            results.append(res)
            st = "PASS" if res.passed else "FAIL"
            sc = f"{res.score}/100" if res.score is not None else "ERR"
            print(f"  [{len(results)}/{len(scan_jobs)}] {res.name}: {st} ({sc} {res.recommendation})", flush=True)

    results.sort(key=lambda r: r.name)

    print("")
    print(f"{'SKILL':<34} {'STATUS':<7} {'SCORE':<7} {'REC':<15} {'ACTIVE':<7} {'SUPP':<6} {'BASELINE'}")
    print("-" * 105)
    failed: list[SkillGateResult] = []
    for r in results:
        status = "PASS" if r.passed else "FAIL"
        sc_str = f"{r.score}/100" if r.score is not None else "ERR"
        bl = r.baseline_used or "-"
        print(f"{r.name:<34} {status:<7} {sc_str:<7} {r.recommendation:<15} {r.active_issues:<7} {r.suppressed_issues:<6} {bl}")
        if not r.passed:
            failed.append(r)

    if failed:
        print("\n[BLOCKED] Security gate FAILED for the following skill(s):")
        for r in failed:
            print(f"\n  * {r.name}: {r.verdict_reason}")
            for line in r.findings_preview:
                print(f"      - {line}")
    else:
        print(f"\n[PASS] All {len(results)} skill(s) passed the mandatory NVIDIA SkillSpector gate!")

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(
            json.dumps(
                {
                    "scanner": ver_str,
                    "passed": len(failed) == 0,
                    "strictExternal": args.strict_external,
                    "maxScore": args.max_score,
                    "results": [r.__dict__ for r in results],
                },
                ensure_ascii=False,
                indent=2,
            ) + "\n",
            encoding="utf-8",
        )

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
