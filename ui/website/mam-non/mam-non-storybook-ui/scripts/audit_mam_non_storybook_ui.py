#!/usr/bin/env python3
"""Static compliance linter for UI code claiming to implement mam-non-storybook-ui.

Usage:
  python3 scripts/audit_mam_non_storybook_ui.py <file_or_dir>
"""
import os
import re
import sys

EXTENSIONS = (".html", ".css", ".scss", ".tsx", ".ts", ".jsx", ".vue")
REQUIRED_TOKENS = (
    "--mns-brand",
    "--mns-brand-deep",
    "--mns-primary",
    "--mns-sky",
    "--mns-sun",
    "--mns-mint",
    "--mns-paper",
    "--mns-r-card",
    "--mns-r-panel",
    "--mns-shadow",
)
HARDCODED_BRAND_HEX = re.compile(r"#(?:326f97|24597d|bfe3ff|bde9ff|ffd449|e1f0d9)\b", re.I)
RAW_UI_EMOJI = re.compile(r"[📍☎📞📧📅⚠🔔✨🏫👶🎓🌟☀]")


def strip_svg_and_comments(text: str) -> str:
    """Mask inline <svg>...</svg> and comments while preserving line counts."""
    def blank(match):
        return "\n" * match.group(0).count("\n")

    cleaned = re.sub(r"<svg\b[\s\S]*?</svg>", blank, text, flags=re.I)
    cleaned = re.sub(r"<!--[\s\S]*?-->", blank, cleaned)
    cleaned = re.sub(r"/\*[\s\S]*?\*/", blank, cleaned)
    return cleaned


def extract_style_blocks(path: str, text: str) -> str:
    """Return CSS portion of an HTML file (preserving line numbers), or full text for CSS/JS."""
    if not path.endswith(".html"):
        return text
    lines = text.splitlines()
    out = [""] * len(lines)
    in_style = False
    for idx, line in enumerate(lines):
        if re.search(r"<style\b", line, re.I):
            in_style = True
        if in_style:
            out[idx] = line
        if re.search(r"</style>", line, re.I):
            in_style = False
    return "\n".join(out)


def audit_file(path: str):
    findings = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        raw = fh.read()

    base_name = os.path.basename(path)
    no_svg = strip_svg_and_comments(raw)
    css_only = strip_svg_and_comments(extract_style_blocks(path, raw))

    # 1. Token inventory verification when inspecting tokens.css directly
    if base_name == "tokens.css":
        for tok in REQUIRED_TOKENS:
            if tok not in raw:
                findings.append((
                    "ERROR",
                    "MISSING_CANONICAL_TOKEN",
                    path,
                    1,
                    f"Required canonical token '{tok}' missing from tokens.css.",
                ))
        if '[data-layout="compact"]' not in raw:
            findings.append((
                "ERROR",
                "MISSING_COMPACT_LAYOUT",
                path,
                1,
                "Missing '[data-layout=\"compact\"]' (1200px) modifier in tokens.css.",
            ))
        if not re.search(r"--mns-r-card\s*:\s*24px", raw):
            findings.append((
                "ERROR",
                "INVALID_CARD_RADIUS",
                path,
                1,
                "--mns-r-card must be 24px per mam-non-storybook-ui plush geometry.",
            ))
        if not re.search(r"--mns-r-panel\s*:\s*40px", raw):
            findings.append((
                "ERROR",
                "INVALID_PANEL_RADIUS",
                path,
                1,
                "--mns-r-panel must be 40px per mam-non-storybook-ui plush geometry.",
            ))

    # 2. Ban legacy CSS zoom hacks
    for m in re.finditer(r"(?<![-\w])zoom\s*:\s*[0-9.]+", css_only, re.I):
        line_no = css_only.count("\n", 0, m.start()) + 1
        findings.append((
            "ERROR",
            "NO_CSS_ZOOM_HACK",
            path,
            line_no,
            "Legacy CSS 'zoom:' hack detected; use fluid clamp() and min-width breakpoints instead.",
        ))

    # 3. Font weight discipline: never 900 anywhere; never Quicksand / body font at 800
    for m in re.finditer(r"font-weight\s*[:=]\s*['\"]?900\b", css_only, re.I):
        line_no = css_only.count("\n", 0, m.start()) + 1
        findings.append((
            "ERROR",
            "NO_WEIGHT_900",
            path,
            line_no,
            "Neither Baloo 2 (max 800) nor Quicksand (max 700) ships weight 900.",
        ))

    for m in re.finditer(
        r"font\s*:\s*[^;]*\b(?:800|900)\b[^;]*(?:Quicksand|--mns-font-body|--font-body)",
        css_only,
        re.I,
    ):
        line_no = css_only.count("\n", 0, m.start()) + 1
        findings.append((
            "ERROR",
            "NO_QUICKSAND_800",
            path,
            line_no,
            "Quicksand max font-weight is 700; use Baloo 2 for weight 800.",
        ))

    # Inspect rule blocks combining Quicksand / --mns-font-body with font-weight: 800|900
    for m in re.finditer(r"\{([^{}]*)\}", css_only):
        block = m.group(1)
        if (
            re.search(r"font-family\s*:\s*[^;]*(?:Quicksand|--mns-font-body)", block, re.I)
            and re.search(r"font-weight\s*:\s*(?:800|900)\b", block, re.I)
        ):
            line_no = css_only.count("\n", 0, m.start()) + 1
            findings.append((
                "ERROR",
                "NO_QUICKSAND_800",
                path,
                line_no,
                "CSS block pairs Quicksand (--mns-font-body) with weight 800/900 (max is 700).",
            ))

        # Low-contrast Sun yellow text directly on white/paper surface
        if (
            re.search(r"(?<![-\w])color\s*:\s*(?:var\(--mns-sun\)|#ffd449)\b", block, re.I)
            and re.search(
                r"background(?:-color)?\s*:\s*(?:var\(--mns-(?:white|paper)\)|#fff(?:fff)?|#f8fcff)\b",
                block,
                re.I,
            )
        ):
            line_no = css_only.count("\n", 0, m.start()) + 1
            findings.append((
                "ERROR",
                "LOW_CONTRAST_SUN_ON_LIGHT",
                path,
                line_no,
                "Sun yellow (#ffd449) text on white/paper fails WCAG AA (1.42:1); use --mns-brand-deep.",
            ))

    # 4. Plush radii discipline on .mns-card / .mns-panel (never sharp 0px)
    for m in re.finditer(
        r"\.mns-(?:card|panel)\b[^{]*\{[^}]*border-radius\s*:\s*0(?:px)?\s*;",
        css_only,
        re.I,
    ):
        line_no = css_only.count("\n", 0, m.start()) + 1
        findings.append((
            "ERROR",
            "BROKEN_PLUSH_RADII",
            path,
            line_no,
            "Plush .mns-card (24px) and .mns-panel (40px) must not use sharp 0px corners.",
        ))

    # 5. Keyboard focus visibility guard
    if re.search(r"outline\s*:\s*(?:none|0)\b", css_only, re.I) and ":focus-visible" not in raw:
        findings.append((
            "ERROR",
            "MISSING_FOCUS_VISIBLE",
            path,
            1,
            "File clears 'outline' without providing ':focus-visible' keyboard focus rings.",
        ))

    # 6. Reduced motion guard when animations are declared
    if "@keyframes" in css_only and "prefers-reduced-motion" not in raw:
        findings.append((
            "WARN",
            "MISSING_REDUCED_MOTION",
            path,
            1,
            "CSS declares @keyframes without '@media (prefers-reduced-motion: reduce)'.",
        ))

    # 7. Mobile-first & overflow hygiene for stylesheets
    if path.endswith(".css") and len(raw.splitlines()) > 40:
        if "min-width" not in css_only:
            findings.append((
                "WARN",
                "MISSING_MOBILE_FIRST_QUERIES",
                path,
                1,
                "Stylesheet lacks mobile-first '@media (min-width: ...)' breakpoints.",
            ))
        if "overflow-x: clip" not in css_only and "overflow-x: hidden" not in css_only:
            findings.append((
                "WARN",
                "MISSING_OVERFLOW_GUARD",
                path,
                1,
                "Add 'overflow-x: clip' on body to prevent horizontal scroll from decorative layers.",
            ))

    # 8. Hardcoded palette hexes outside token definitions/meta/comments
    if base_name != "tokens.css":
        for m in HARDCODED_BRAND_HEX.finditer(css_only):
            line_no = css_only.count("\n", 0, m.start()) + 1
            line_str = raw.splitlines()[line_no - 1].strip()
            if "--mns-" in line_str or "--color-mns-" in line_str or "data:image/svg+xml" in line_str:
                continue
            findings.append((
                "WARN",
                "HARDCODED_PALETTE_HEX",
                path,
                line_no,
                f"Hardcoded palette color '{m.group(0)}' in CSS; prefer var(--mns-*) token.",
            ))

    # 9. Raw Unicode UI emojis
    for m in RAW_UI_EMOJI.finditer(no_svg):
        line_no = no_svg.count("\n", 0, m.start()) + 1
        findings.append((
            "WARN",
            "NO_RAW_UI_EMOJI",
            path,
            line_no,
            f"Raw Unicode UI emoji '{m.group(0)}' detected; use crisp SVG/Phosphor vector icons.",
        ))

    return findings


def main():
    if len(sys.argv) < 2:
        print("Usage: audit_mam_non_storybook_ui.py <file_or_dir>", file=sys.stderr)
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
