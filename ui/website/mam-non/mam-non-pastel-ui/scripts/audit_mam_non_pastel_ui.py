#!/usr/bin/env python3
"""Static compliance linter for UI code claiming to implement mam-non-pastel-ui.

Verifies WCAG AA pastel text rules (#c2306b / #1f7a45 vs decorative #ec4d8b /
#f8b54d), canonical --mnp-* design tokens, :focus-visible keyboard outlines,
prefers-reduced-motion guards, mobile-first viewport/responsive hygiene, and
zero raw UI emojis.

Usage:
  python3 scripts/audit_mam_non_pastel_ui.py <file_or_dir> [<file_or_dir> ...]
"""
import os
import re
import sys

EXTENSIONS = (".html", ".css", ".scss", ".tsx", ".ts", ".jsx", ".vue", ".php")

REGEX_RULES = [
    (
        "NO_DECORATIVE_ROSE_TEXT",
        "ERROR",
        r"(?<![-a-zA-Z0-9])color\s*:\s*#ec4d8b\b",
        "Decorative Rose #ec4d8b (3.50:1) fails WCAG AA for body text; use var(--mnp-primary) (#c2306b, 5.34:1).",
    ),
    (
        "NO_DECORATIVE_SUN_TEXT",
        "ERROR",
        r"(?<![-a-zA-Z0-9])color\s*:\s*(?:#f8b54d|#f7d85c)\b",
        "Decorative Sun/Butter yellow fails WCAG AA for text on light backgrounds; use var(--mnp-sun-text) or var(--mnp-ink).",
    ),
    (
        "NO_HEAVY_WEIGHT_900",
        "WARN",
        r"font-weight\s*[:=]\s*['\"]?(?:800|900)\b",
        "mam-non-pastel-ui loads Be Vietnam Pro weights 400-700; use max weight 700 to keep storybook warmth.",
    ),
    (
        "NO_PURE_BLACK_INK",
        "WARN",
        r"(?<![-a-zA-Z0-9])color\s*:\s*(?:#000000|#000(?![0-9a-fA-F]))\b",
        "Avoid harsh pure black #000000 ink; prefer warm plum var(--mnp-ink) (#3a2e48) or forest (#34443a).",
    ),
    (
        "NO_RAW_UI_EMOJI",
        "WARN",
        r"[\U0001F338\U0001F33A\U0001F33B\U0001F4DE\U0001F4CD\U0001F476\U0001F3A8\U0001F3EB\u2B50\u26A0]",
        "Raw Unicode emoji detected in UI chrome; use rounded stroke-width 1.8 inline SVGs instead.",
    ),
]


def is_comment_or_token_line(line: str) -> bool:
    stripped = line.strip()
    return (
        stripped.startswith(("*", "//", "/*", "<!--"))
        or "--mnp-" in stripped
    )


def audit_file(path: str):
    findings = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        txt = fh.read()
    lines = txt.splitlines()
    ext = os.path.splitext(path)[1].lower()
    basename = os.path.basename(path).lower()

    # 1. Regex compliance rules
    for code, sev, pattern, msg in REGEX_RULES:
        for m in re.finditer(pattern, txt, re.I):
            line_no = txt.count("\n", 0, m.start()) + 1
            line_str = lines[line_no - 1] if line_no <= len(lines) else ""
            if is_comment_or_token_line(line_str):
                continue
            findings.append((sev, code, path, line_no, msg))

    # 2. Check solid white-text button directly painted with decorative #ec4d8b
    for m in re.finditer(
        r"\.[\w-]*btn[\w-]*\s*\{[^}]*background(?:-color)?\s*:\s*#ec4d8b\b",
        txt,
        re.I | re.S,
    ):
        line_no = txt.count("\n", 0, m.start()) + 1
        findings.append((
            "ERROR",
            "NO_DECORATIVE_ROSE_BTN_BG",
            path,
            line_no,
            "Button fill uses decorative #ec4d8b (3.50:1 with white text); use var(--mnp-primary) (#c2306b).",
        ))

    # 3. Check outline: none without :focus-visible
    if re.search(r"outline\s*:\s*(?:none|0)\b", txt, re.I) and ":focus-visible" not in txt:
        findings.append((
            "ERROR",
            "MISSING_FOCUS_VISIBLE",
            path,
            1,
            "File disables outline without defining ':focus-visible' keyboard styles.",
        ))

    # 4. Check animations/keyframes paired with prefers-reduced-motion
    if "@keyframes" in txt and "prefers-reduced-motion" not in txt:
        findings.append((
            "ERROR",
            "MISSING_REDUCED_MOTION",
            path,
            1,
            "File defines @keyframes animations without a '@media (prefers-reduced-motion: reduce)' guard.",
        ))

    # 5. Token stylesheet completeness check (tokens.css)
    if basename == "tokens.css":
        required_tokens = [
            "--mnp-primary:",
            "--mnp-accent:",
            "--mnp-ink:",
            "--mnp-muted:",
            "--mnp-bg:",
            '--mnp-font:',
            '[data-theme="botanical"]',
            ":focus-visible",
            "prefers-reduced-motion",
        ]
        for tok in required_tokens:
            if tok not in txt:
                findings.append((
                    "ERROR",
                    "MISSING_CANONICAL_TOKEN",
                    path,
                    1,
                    f"Canonical token or rule '{tok}' missing from tokens.css.",
                ))

    # 6. HTML page checks (viewport, tokens/brand linkage, responsive safety)
    if ext == ".html":
        if not re.search(r'<meta\s+name=["\']viewport["\']', txt, re.I):
            findings.append((
                "ERROR",
                "MISSING_VIEWPORT_META",
                path,
                1,
                "HTML document missing '<meta name=\"viewport\" ...>' for mobile-first rendering.",
            ))
        if "tokens.css" not in txt and "--mnp-primary" not in txt:
            findings.append((
                "ERROR",
                "MISSING_MNP_TOKENS",
                path,
                1,
                "HTML document does not link tokens.css or define --mnp-* design tokens.",
            ))
        if "mnp-skip-link" not in txt and "skip-link" not in txt:
            findings.append((
                "WARN",
                "MISSING_SKIP_LINK",
                path,
                1,
                "HTML page missing an accessible skip-to-content link.",
            ))

    # 7. Check for fixed horizontal-overflow widths (> 640px without min()/max-width)
    if ext in (".css", ".scss", ".html"):
        for m in re.finditer(r"(?<![-\w])width\s*:\s*(\d{3,4})px\s*;", txt, re.I):
            px_val = int(m.group(1))
            if px_val > 640:
                line_no = txt.count("\n", 0, m.start()) + 1
                findings.append((
                    "ERROR",
                    "FIXED_WIDE_WIDTH",
                    path,
                    line_no,
                    f"Fixed 'width: {px_val}px;' causes mobile horizontal overflow; use 'width: min({px_val}px, 92%)' or 'max-width'.",
                ))

    return findings


def collect_files(targets):
    files = []
    for target in targets:
        if os.path.isfile(target):
            files.append(target)
        elif os.path.isdir(target):
            for dp, _, fns in os.walk(target):
                for fn in sorted(fns):
                    if fn.endswith(EXTENSIONS):
                        files.append(os.path.join(dp, fn))
    return sorted(set(files))


def main():
    if len(sys.argv) < 2:
        print("Usage: audit_mam_non_pastel_ui.py <file_or_dir> [...]", file=sys.stderr)
        sys.exit(2)

    files = collect_files(sys.argv[1:])
    if not files:
        print("No matching UI files found.", file=sys.stderr)
        sys.exit(2)

    all_findings = []
    for f in files:
        all_findings.extend(audit_file(f))

    errors = [x for x in all_findings if x[0] == "ERROR"]
    warns = [x for x in all_findings if x[0] == "WARN"]

    for sev, code, f, line, msg in all_findings:
        print(f"[{sev}] {code} {f}:{line} — {msg}")

    print(f"\nChecked {len(files)} file(s): {len(errors)} error(s), {len(warns)} warning(s).")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
