#!/usr/bin/env python3
"""Static compliance linter for UI code implementing mam-non-cobalt-ui.

Pure Python standard library — zero external dependencies.

Usage:
  python3 scripts/audit_mam_non_cobalt_ui.py <file_or_dir> [more_paths...]
"""
import os
import re
import sys

EXTENSIONS = (".html", ".css", ".scss", ".tsx", ".ts", ".jsx", ".vue")

RAW_EMOJI_RE = re.compile(r"[🏫📞📧✉📍🎉📅⚠🔔📊📁☀🌈🎨🎵👶👩‍🏫🌟✨]")
CSS_BLOCK_RE = re.compile(r"([^{}@/]+)\{([^{}]+)\}", re.S)


def line_number(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def strip_css_comments(css_text: str) -> str:
    """Replace /* ... */ comments with spaces/newlines while preserving line numbers."""
    return re.sub(
        r"/\*.*?\*/",
        lambda m: "".join("\n" if ch == "\n" else " " for ch in m.group(0)),
        css_text,
        flags=re.S,
    )


def extract_css_segments(path: str, text: str):
    """Return list of (css_text, line_offset) from CSS or inline <style> blocks."""
    if path.endswith((".css", ".scss")):
        return [(strip_css_comments(text), 0)]
    segments = []
    for m in re.finditer(r"<style\b[^>]*>(.*?)</style>", text, re.I | re.S):
        segments.append((strip_css_comments(m.group(1)), line_number(text, m.start(1)) - 1))
    return segments


def audit_file(path: str):
    findings = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        txt = fh.read()

    is_html = path.endswith(".html")
    css_segments = extract_css_segments(path, txt)
    all_css = "\n".join(seg for seg, _ in css_segments)

    # 1. HTML mobile-first viewport meta requirement
    if is_html and not re.search(
        r'<meta\s+[^>]*name\s*=\s*["\']viewport["\'][^>]*width=device-width',
        txt,
        re.I,
    ):
        findings.append((
            "ERROR",
            "MISSING_VIEWPORT_META",
            path,
            1,
            "HTML document must declare <meta name='viewport' content='width=device-width, initial-scale=1.0'>.",
        ))

    # 2. Ban legacy CSS zoom hacks
    for css_text, offset in css_segments:
        for m in re.finditer(r"(?<![a-zA-Z0-9_-])zoom\s*:\s*[^;}\n]+", css_text, re.I):
            ln = offset + line_number(css_text, m.start())
            findings.append((
                "ERROR",
                "NO_LEGACY_ZOOM_HACK",
                path,
                ln,
                "Legacy CSS 'zoom' hack detected; use native zoom-free 1rem=16px responsive tokens.",
            ))

    # 3. Ban font-weight 900 (neither Baloo 2 max 800 nor Quicksand max 700 ships 900)
    for m in re.finditer(r"font-weight\s*[:=]\s*['\"]?900\b", txt, re.I):
        findings.append((
            "ERROR",
            "NO_FONT_WEIGHT_900",
            path,
            line_number(txt, m.start()),
            "Neither Baloo 2 (max 800) nor Quicksand (max 700) ships weight 900.",
        ))

    # 4. Enforce Quicksand max weight 700 in Google Fonts URLs and font shorthands/rules
    for m in re.finditer(r"Quicksand:wght@[^\"'&\s>]+", txt, re.I):
        if re.search(r"\b(?:800|900)\b", m.group(0)):
            findings.append((
                "ERROR",
                "NO_QUICKSAND_OVER_700",
                path,
                line_number(txt, m.start()),
                "Google Fonts Quicksand ships maximum weight 700; remove 800/900.",
            ))

    for css_text, offset in css_segments:
        for m in re.finditer(
            r"font\s*:\s*[^;}\n]*\b(?:800|900)\b[^;}\n]*(?:Quicksand|--mnc-font-body)",
            css_text,
            re.I,
        ):
            findings.append((
                "ERROR",
                "NO_QUICKSAND_OVER_700",
                path,
                offset + line_number(css_text, m.start()),
                "Quicksand body font must not use weight 800/900 (max weight is 700).",
            ))

        # Inspect individual CSS rule blocks for Quicksand + 800, low-contrast Sun text, etc.
        for bm in CSS_BLOCK_RE.finditer(css_text):
            selector = bm.group(1).strip()
            body = bm.group(2)
            block_line = offset + line_number(css_text, bm.start())

            if (
                re.search(r"font-family\s*:[^;]*(?:Quicksand|--mnc-font-body)", body, re.I)
                and re.search(r"font-weight\s*:\s*(?:800|900)\b", body, re.I)
            ):
                findings.append((
                    "ERROR",
                    "NO_QUICKSAND_OVER_700",
                    path,
                    block_line,
                    f"Rule '{selector[:48]}' pairs Quicksand with font-weight 800/900; max is 700.",
                ))

            # Sun (#ffd66b) must never be used as text color on light surfaces
            is_dark_ctx = bool(
                re.search(
                    r"header|footer|hero|nav|dark|theme-btn|is-active|aria-current|sun-on-dark|banner",
                    selector,
                    re.I,
                )
            )
            if not is_dark_ctx and not selector.startswith((":root", "[data-theme")):
                if re.search(
                    r"(?<!background-)(?<!border-)(?<!outline-)\bcolor\s*:\s*(?:var\(--mnc-sun\)|#ffd66b)\b",
                    body,
                    re.I,
                ):
                    findings.append((
                        "ERROR",
                        "LOW_CONTRAST_SUN_TEXT",
                        path,
                        block_line,
                        f"Sun (#ffd66b) text on light surface in '{selector[:48]}' fails WCAG (1.43:1); use var(--mnc-warning) (#946200).",
                    ))

    # 5. Require :focus-visible whenever outline: none or outline: 0 appears
    if re.search(r"outline\s*:\s*(?:none|0)\b", all_css, re.I) and ":focus-visible" not in all_css:
        findings.append((
            "ERROR",
            "MISSING_FOCUS_VISIBLE",
            path,
            1,
            "Stylesheet removes outline without defining ':focus-visible' keyboard styles.",
        ))

    # 6. Require prefers-reduced-motion when @keyframes exist
    if "@keyframes" in all_css and "prefers-reduced-motion" not in all_css:
        findings.append((
            "ERROR",
            "MISSING_REDUCED_MOTION",
            path,
            1,
            "CSS defines @keyframes animations without a '@media (prefers-reduced-motion: reduce)' guard.",
        ))

    # 7. Warn on hardcoded primary Cobalt hex outside token definitions/SVG data URIs
    for css_text, offset in css_segments:
        for m in re.finditer(r"#(?:1747c8|3157a4|29477f)\b", css_text, re.I):
            ln = offset + line_number(css_text, m.start())
            raw_line = css_text.splitlines()[line_number(css_text, m.start()) - 1].strip()
            if (
                "--mnc-" in raw_line
                or "data:image/svg+xml" in raw_line
                or raw_line.startswith(("/*", "*", "//"))
            ):
                continue
            findings.append((
                "WARN",
                "HARDCODED_BRAND_HEX",
                path,
                ln,
                f"Hardcoded Cobalt chrome hex ({m.group(0)}) outside token definitions; prefer var(--mnc-*).",
            ))

    # 8. Warn on raw Unicode UI emojis
    for m in RAW_EMOJI_RE.finditer(txt):
        findings.append((
            "WARN",
            "NO_RAW_UI_EMOJI",
            path,
            line_number(txt, m.start()),
            f"Raw Unicode emoji '{m.group(0)}' detected; prefer crisp vector icons inheriting currentColor.",
        ))

    # 9. Verify tokens usage in CSS/HTML deliverables
    if (is_html or path.endswith(".css")) and "--mnc-" not in txt and "tokens.css" not in txt:
        findings.append((
            "WARN",
            "MISSING_MNC_TOKENS",
            path,
            1,
            "File does not reference '--mnc-*' tokens or link 'tokens.css'.",
        ))

    return findings


def collect_files(paths):
    files = []
    for target in paths:
        if os.path.isfile(target):
            files.append(target)
        elif os.path.isdir(target):
            for dp, _, fns in os.walk(target):
                for fn in fns:
                    if fn.endswith(EXTENSIONS):
                        files.append(os.path.join(dp, fn))
    return sorted(dict.fromkeys(files))


def main():
    if len(sys.argv) < 2:
        print("Usage: audit_mam_non_cobalt_ui.py <file_or_dir> [more_paths...]", file=sys.stderr)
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
