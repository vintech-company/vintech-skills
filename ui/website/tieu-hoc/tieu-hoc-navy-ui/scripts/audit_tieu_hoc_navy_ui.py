#!/usr/bin/env python3
"""Static compliance linter for UI code implementing tieu-hoc-navy-ui.

Usage:
  python3 scripts/audit_tieu_hoc_navy_ui.py <file_or_dir>
"""
import os
import re
import sys

EXTENSIONS = (".html", ".css", ".scss", ".tsx", ".ts", ".jsx", ".vue", ".php")

RAW_EMOJI_PATTERN = re.compile(
    r"[\U0001F300-\U0001FAFF\u2600-\u26FF\u2700-\u27BF]"
)

CSS_BLOCK_RE = re.compile(r"([^{}]+)\{([^{}]+)\}", re.S)


def line_number(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def strip_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    text = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    return text


def audit_file(path: str):
    findings = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        raw = fh.read()

    cleaned = strip_comments(raw)
    lines = raw.splitlines()
    ext = os.path.splitext(path)[1].lower()
    is_css = ext in (".css", ".scss")
    is_html = ext in (".html", ".htm")

    # 1. Legacy html { zoom: ... } regression check
    for m in re.finditer(r"(?<![a-zA-Z0-9_-])zoom\s*:\s*(?:0?\.\d+|\d+(?:\.\d+)?%?)", cleaned, re.I):
        ln = line_number(cleaned, m.start())
        findings.append((
            "ERROR",
            "NO_HTML_ZOOM",
            path,
            ln,
            "Legacy CSS 'zoom' detected; use native rem + clamp() tokens instead for Firefox parity and crisp 1px borders.",
        ))

    # 2. Raw Unicode emojis in production UI chrome
    for m in RAW_EMOJI_PATTERN.finditer(cleaned):
        ln = line_number(cleaned, m.start())
        findings.append((
            "ERROR",
            "NO_RAW_UI_EMOJI",
            path,
            ln,
            f"Raw Unicode emoji '{m.group(0)}' detected; render crisp Phosphor Bold / currentColor SVG icons instead.",
        ))

    # 3. Be Vietnam Pro weight guardrail (canonical subset is 400 / 600 / 700)
    for m in re.finditer(r"font-weight\s*[:=]\s*['\"]?(?:800|900)\b", cleaned, re.I):
        ln = line_number(cleaned, m.start())
        findings.append((
            "WARN",
            "NO_BE_VIETNAM_800_900",
            path,
            ln,
            "tieu-hoc-navy-ui loads Be Vietnam Pro weights 400/600/700; use 700 instead of 800/900.",
        ))

    # 4. outline: none / 0 without :focus-visible
    if re.search(r"outline\s*:\s*(?:none|0)\b", cleaned, re.I) and ":focus-visible" not in cleaned:
        findings.append((
            "ERROR",
            "MISSING_FOCUS_VISIBLE",
            path,
            1,
            "File disables outline ('outline: none/0') without defining visible ':focus-visible' keyboard styles.",
        ))

    # 5. Gold contrast law: never pair white text on #f2b632 / var(--thn-gold)
    style_chunks = []
    if is_css:
        style_chunks.append((cleaned, 0))
    else:
        for sm in re.finditer(r"<style[^>]*>(.*?)</style>", cleaned, re.I | re.S):
            style_chunks.append((sm.group(1), sm.start(1)))

    for chunk, base_offset in style_chunks:
        for bm in CSS_BLOCK_RE.finditer(chunk):
            body = bm.group(2)
            has_gold_bg = re.search(
                r"background(?:-color)?\s*:[^;]*(?:#f2b632|var\(--thn-gold\))",
                body,
                re.I,
            )
            has_white_fg = re.search(
                r"(?<![a-z-])color\s*:\s*(?:#fff(?:fff)?\b|white\b|var\(--thn-on-dark\))",
                body,
                re.I,
            )
            if has_gold_bg and has_white_fg:
                ln = line_number(cleaned, base_offset + bm.start())
                findings.append((
                    "ERROR",
                    "NO_WHITE_TEXT_ON_GOLD",
                    path,
                    ln,
                    "White text on Gold (#f2b632) fails WCAG contrast (1.82:1); use var(--thn-on-gold) / #0d2150 (8.52:1 AAA).",
                ))

    # 6. Prefer --thn-* tokens over hardcoded navy hex inside CSS declarations
    for chunk, base_offset in style_chunks:
        for m in re.finditer(r"#(?:14306b|0d2150)\b", chunk, re.I):
            ln = line_number(cleaned, base_offset + m.start())
            line_str = lines[ln - 1].strip() if ln - 1 < len(lines) else ""
            if "--thn-" in line_str or "data:image/svg+xml" in line_str:
                continue
            findings.append((
                "WARN",
                "PREFER_THN_TOKENS",
                path,
                ln,
                f"Hardcoded institutional hex '{m.group(0)}' in CSS outside token definitions; prefer var(--thn-brand) or var(--thn-brand-deep).",
            ))

    # 7. Stylesheets with animations/transitions should include prefers-reduced-motion
    if is_css and (
        "@keyframes" in cleaned or re.search(r"\btransition\s*:", cleaned)
    ):
        if "prefers-reduced-motion" not in cleaned:
            findings.append((
                "WARN",
                "MISSING_REDUCED_MOTION",
                path,
                1,
                "Stylesheet defines animations/transitions without '@media (prefers-reduced-motion: reduce)'.",
            ))

    # 8. Full HTML page viewport & overflow guardrails
    if is_html and re.search(r"<!doctype\s+html", cleaned, re.I):
        if not re.search(r'<meta[^>]+name=["\']viewport["\']', cleaned, re.I):
            findings.append((
                "ERROR",
                "MISSING_VIEWPORT_META",
                path,
                1,
                "HTML document missing '<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">'.",
            ))
        if (
            "tokens.css" not in cleaned
            and "overflow-x: clip" not in cleaned
            and "overflow-x: hidden" not in cleaned
        ):
            findings.append((
                "WARN",
                "MISSING_OVERFLOW_GUARD",
                path,
                1,
                "Full HTML document neither imports tokens.css nor defines an 'overflow-x: clip' responsive guard.",
            ))

    return findings


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: audit_tieu_hoc_navy_ui.py <file_or_dir>", file=sys.stderr)
        sys.exit(2)

    files = []
    for target in sys.argv[1:]:
        if os.path.isfile(target):
            files.append(target)
        elif os.path.isdir(target):
            for dp, _, fns in os.walk(target):
                for fn in fns:
                    if fn.endswith(EXTENSIONS):
                        files.append(os.path.join(dp, fn))
        else:
            print(f"Path not found: {target}", file=sys.stderr)
            sys.exit(2)

    all_findings = []
    for f in sorted(set(files)):
        all_findings.extend(audit_file(f))

    errors = [x for x in all_findings if x[0] == "ERROR"]
    warns = [x for x in all_findings if x[0] == "WARN"]

    for sev, code, f, line, msg in all_findings:
        print(f"[{sev}] {code} {f}:{line} — {msg}")

    print(f"\nChecked {len(files)} file(s): {len(errors)} error(s), {len(warns)} warning(s).")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
