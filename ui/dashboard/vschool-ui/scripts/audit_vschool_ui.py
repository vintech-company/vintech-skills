#!/usr/bin/env python3
"""Static compliance linter for UI code claiming to implement vschool-ui.

Usage:
  python3 ~/.agents/skills/vschool-ui/scripts/audit_vschool_ui.py <file_or_dir>
"""
import os
import re
import sys

EXTENSIONS = (".html", ".css", ".scss", ".tsx", ".ts", ".jsx", ".vue")

RULES = [
    (
        "NO_QUICKSAND_900",
        "ERROR",
        r"font-weight\s*[:=]\s*['\"]?(?:800|900)\b",
        "Google Font Quicksand ships max weight 700; use 700 instead of 800/900.",
    ),
    (
        "NO_LEGACY_ATTR_HACK",
        "ERROR",
        r'div\[style\*="margin-?[Bb]ottom:\s*(?:16|24)',
        "Avoid legacy attribute-selector margin hacks; use --vs-space-* tokens directly.",
    ),
    (
        "NO_INVALID_CONTAINS_CSS",
        "ERROR",
        r":contains\(",
        "Non-standard CSS :contains() selector is invalid in browsers.",
    ),
    (
        "NO_HARDCODED_BRAND_CRIMSON",
        "WARN",
        r"(?<!-brand:\s)(?<!-brand-text:\s)(?<!-chart-debt:\s)#B9392E\b",
        "Hardcoded #B9392E outside token definitions; prefer var(--vs-brand) or var(--vs-chart-debt).",
    ),
    (
        "NO_RAW_UI_EMOJI",
        "WARN",
        r"[⌂▤▦📅⚠✎🔔📊📁]",
        "Raw Unicode symbol/emoji detected; prefer crisp Outlined vector icons.",
    ),
]


def audit_file(path: str):
    findings = []
    txt = open(path, encoding="utf-8", errors="replace").read()

    # Check regex rules (skipping token definition lines)
    for code, sev, pattern, msg in RULES:
        for m in re.finditer(pattern, txt, re.I):
            line_no = txt.count("\n", 0, m.start()) + 1
            line_str = txt.splitlines()[line_no - 1].strip()
            if code == "NO_HARDCODED_BRAND_CRIMSON" and (
                "--vs-" in line_str
                or "colorPrimary" in line_str
                or "value=" in line_str
                or line_str.startswith(("*", "//", "/*", "<!--"))
            ):
                continue
            findings.append((sev, code, path, line_no, msg))

    # Check outline: none without :focus-visible anywhere in the file
    if re.search(r"outline\s*:\s*none", txt, re.I) and ":focus-visible" not in txt:
        findings.append((
            "ERROR",
            "MISSING_FOCUS_VISIBLE",
            path,
            1,
            "File uses 'outline: none' without defining any ':focus-visible' keyboard styles.",
        ))

    # Check right-aligned money/table cells missing tabular-nums
    if (
        ("vs-table-dense" in txt or "ant-table" in txt)
        and "tabular-nums" not in txt
        and "vs-tabular" not in txt
        and "vs-cell-right" not in txt
    ):
        findings.append((
            "WARN",
            "MISSING_TABULAR_NUMS",
            path,
            1,
            "Table markup detected without 'tabular-nums' for vertical numeric alignment.",
        ))

    return findings


def main():
    if len(sys.argv) < 2:
        print("Usage: audit_vschool_ui.py <file_or_dir>", file=sys.stderr)
        sys.exit(2)

    target = sys.argv[1]
    files = []
    if os.path.isfile(target):
        files = [target]
    else:
        for dp, _, fns in os.walk(target):
            for fn in fns:
                if fn.endswith(EXTENSIONS):
                    files.append(os.path.join(dp, fn))

    all_findings = []
    for f in sorted(files):
        all_findings.extend(audit_file(f))

    errors = [x for x in all_findings if x[0] == "ERROR"]
    warns = [x for x in all_findings if x[0] == "WARN"]

    for sev, code, f, line, msg in all_findings:
        print(f"[{sev}] {code} {f}:{line} — {msg}")

    print(f"\nChecked {len(files)} file(s): {len(errors)} error(s), {len(warns)} warning(s).")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
