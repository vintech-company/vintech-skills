#!/usr/bin/env python3
"""Sync external upstream AI Agent Skills declared in upstream-skills.json.

Usage:
  ./scripts/sync-upstream.sh                  # Sync all upstream skills with changes
  ./scripts/sync-upstream.sh --check          # Dry-run: exit 2 if any skill is outdated
  ./scripts/sync-upstream.sh --only <name>    # Sync only one skill by name
  ./scripts/sync-upstream.sh --force          # Force re-sync even when commit SHA matches
  ./scripts/sync-upstream.sh --install-local  # Also install into ~/.agents/skills + symlink ~/.claude/skills
"""

import argparse
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = REPO_ROOT / "upstream-skills.json"


def run_git(args: list[str], cwd: Path | None = None) -> str:
    res = subprocess.run(
        ["git", *args],
        cwd=str(cwd) if cwd else None,
        check=True,
        capture_output=True,
        text=True,
    )
    return res.stdout.strip()


def get_remote_sha(repo: str, branch: str) -> str:
    out = run_git(["ls-remote", repo, f"refs/heads/{branch}"])
    if not out:
        raise RuntimeError(f"Branch '{branch}' not found in {repo}")
    return out.splitlines()[0].split()[0]


def read_local_meta(target_dir: Path) -> dict | None:
    meta_file = target_dir / "UPSTREAM.json"
    if not meta_file.is_file():
        return None
    try:
        return json.loads(meta_file.read_text(encoding="utf-8"))
    except Exception:
        return None


def mirror_directory(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(
        src,
        dst,
        ignore=shutil.ignore_patterns(".git", "__pycache__", ".DS_Store"),
        copy_function=shutil.copy2,
    )


def install_skill_locally(name: str, target_dir: Path) -> None:
    home = Path.home()
    agents_dir = home / ".agents" / "skills"
    claude_dir = home / ".claude" / "skills"
    agents_dir.mkdir(parents=True, exist_ok=True)
    claude_dir.mkdir(parents=True, exist_ok=True)

    dest = agents_dir / name
    mirror_directory(target_dir, dest)

    link = claude_dir / name
    rel_target = Path("../../.agents/skills") / name
    if link.is_symlink() or link.is_file():
        link.unlink()
    elif link.is_dir():
        shutil.rmtree(link)
    link.symlink_to(rel_target)
    print(f"  [install] {dest} (+ symlink {link} -> {rel_target})")


def verify_with_skillspector(name: str, target_dir: Path) -> None:
    """Mandatory non-bypassable NVIDIA SkillSpector verification gate before landing any upstream skill."""
    verify_script = REPO_ROOT / "scripts" / "verify-skills.py"
    baseline_path = REPO_ROOT / "security" / "baselines" / f"{name}.yaml"
    cmd = [sys.executable, str(verify_script), str(target_dir)]
    if baseline_path.is_file():
        cmd.extend(["--baseline", str(baseline_path)])
    else:
        cmd.append("--strict-external")
    print(f"  [verify]   Running mandatory NVIDIA SkillSpector gate on '{name}'...")
    proc = subprocess.run(cmd)
    if proc.returncode != 0:
        raise RuntimeError(
            f"SECURITY GATE BLOCKED upstream skill '{name}' (exit {proc.returncode}). "
            "Review SkillSpector findings manually before allowing this skill into the repository."
        )


def sync_one(entry: dict, check_only: bool, force: bool, install_local: bool) -> str:
    name = entry["name"]
    repo = entry["repo"]
    branch = entry.get("branch", "main")
    source_path = entry["sourcePath"]
    target_dir = REPO_ROOT / entry["targetPath"]
    include_files = entry.get("includeFiles", [])

    remote_sha = get_remote_sha(repo, branch)
    local_meta = read_local_meta(target_dir)
    local_sha = local_meta.get("commit") if local_meta else None
    has_skill = (target_dir / "SKILL.md").is_file()

    if not force and has_skill and local_sha == remote_sha:
        print(f"[up-to-date] {name} ({remote_sha[:8]})")
        if install_local and not check_only:
            install_skill_locally(name, target_dir)
        return "up-to-date"

    if check_only:
        old_short = local_sha[:8] if local_sha else "missing"
        print(f"[outdated]   {name}: {old_short} -> {remote_sha[:8]} ({repo}@{branch})")
        return "outdated"

    old_short = local_sha[:8] if local_sha else "new"
    print(f"[syncing]    {name}: {old_short} -> {remote_sha[:8]} ...")

    with tempfile.TemporaryDirectory(prefix=f"sync-{name}-") as tmp:
        clone_dir = Path(tmp) / "repo"
        run_git(["clone", "--depth", "1", "--branch", branch, repo, str(clone_dir)])
        actual_sha = run_git(["rev-parse", "HEAD"], cwd=clone_dir)
        commit_date = run_git(["log", "-1", "--format=%cI"], cwd=clone_dir)
        commit_msg = run_git(["log", "-1", "--format=%s"], cwd=clone_dir)

        src_dir = clone_dir / source_path
        if not (src_dir / "SKILL.md").is_file():
            raise RuntimeError(f"Expected SKILL.md not found at {source_path} in {repo}")

        # Stage in temp directory and enforce mandatory NVIDIA SkillSpector gate BEFORE touching repo!
        staged_dir = Path(tmp) / "staged" / name
        mirror_directory(src_dir, staged_dir)
        for rel_file in include_files:
            extra_src = clone_dir / rel_file
            if extra_src.is_file():
                shutil.copy2(extra_src, staged_dir / Path(rel_file).name)

        verify_with_skillspector(name, staged_dir)
        mirror_directory(staged_dir, target_dir)

        meta = {
            "name": name,
            "repo": repo,
            "branch": branch,
            "sourcePath": source_path,
            "commit": actual_sha,
            "commitDate": commit_date,
            "commitMessage": commit_msg,
            "syncedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        (target_dir / "UPSTREAM.json").write_text(
            json.dumps(meta, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print(f"  [updated]  {entry['targetPath']} @ {actual_sha[:8]} — {commit_msg}")

    if install_local:
        install_skill_locally(name, target_dir)

    return "updated"


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync upstream skills into vschool-skills.")
    parser.add_argument("--check", action="store_true", help="Check for updates without modifying files (exit 2 if outdated).")
    parser.add_argument("--only", metavar="NAME", help="Sync only the named skill.")
    parser.add_argument("--force", action="store_true", help="Force sync even if commit SHA matches.")
    parser.add_argument("--install-local", action="store_true", help="Also copy to ~/.agents/skills and symlink ~/.claude/skills.")
    args = parser.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    skills = manifest.get("skills", [])
    if args.only:
        skills = [s for s in skills if s["name"] == args.only]
        if not skills:
            print(f"Skill '{args.only}' not found in {MANIFEST_PATH.name}", file=sys.stderr)
            return 1

    statuses = []
    for entry in skills:
        statuses.append(sync_one(entry, args.check, args.force, args.install_local))

    if args.check and "outdated" in statuses:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
