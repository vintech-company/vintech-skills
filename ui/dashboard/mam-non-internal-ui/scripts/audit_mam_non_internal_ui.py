#!/usr/bin/env python3
"""Static compliance linter for UI code implementing mam-non-internal-ui.

Usage:
  python3 scripts/audit_mam_non_internal_ui.py <file_or_dir>

Checks:
  1. 3-theme token parity (:root Staff, [data-theme="family"], [data-theme="dark"] + color-scheme: dark)
  2. Dark-mode hardcoded #fff/#ffffff/#000/#000000 surface & ink traps outside token blocks
  3. Keyboard focus safety (no outline: none/0 without :focus-visible)
  4. Motion safety (@keyframes / animation paired with prefers-reduced-motion)
  5. Typography discipline (no Be Vietnam Pro weight 800/900)
  6. Touch target safety (no sub-24px button/input min-height outside compact micro-triggers)
  7. Component accessibility (<dialog> aria labels, role="menu" items, crisp SVG icons without UI emojis)
"""
import os
import re
import sys

EXTENSIONS = (".html", ".css", ".scss", ".tsx", ".ts", ".jsx", ".vue")

REQUIRED_THEME_TOKENS = (
    "--mni-bg",
    "--mni-surface",
    "--mni-ink",
    "--mni-muted",
    "--mni-line",
    "--mni-accent",
    "--mni-accent-dark",
    "--mni-on-accent",
    "--mni-danger",
    "--mni-on-danger",
    "--mni-green-ink",
    "--mni-sun-ink",
    "--mni-sky-ink",
)

RAW_EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")


def strip_css_comments(css: str) -> str:
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def extract_css_blocks(content: str, is_html: bool) -> list[tuple[int, str]]:
    """Return list of (start_line, css_text) blocks from CSS or <style> tags."""
    if not is_html:
        return [(1, content)]
    blocks = []
    for m in re.finditer(r"<style\b[^>]*>(.*?)</style>", content, flags=re.I | re.S):
        start_line = content.count("\n", 0, m.start(1)) + 1
        blocks.append((start_line, m.group(1)))
    return blocks


def extract_selector_block(css: str, selector_pattern: str) -> str:
    m = re.search(selector_pattern + r"\s*\{([^}]*)\}", css, flags=re.S)
    return m.group(1) if m else ""


def check_theme_parity(path: str, css: str) -> list[tuple[str, str, str, int, str]]:
    findings = []
    clean = strip_css_comments(css)
    # Only enforce full 3-theme parity on stylesheets that define core --mni-bg tokens
    if "--mni-bg:" not in clean:
        return findings

    root_block = extract_selector_block(clean, r":root")
    family_block = extract_selector_block(clean, r":root\[data-theme=['\"]family['\"]\]")
    dark_block = extract_selector_block(clean, r":root\[data-theme=['\"]dark['\"]\]")

    if not family_block:
        findings.append((
            "ERROR",
            "MISSING_FAMILY_THEME",
            path,
            1,
            'Stylesheet defines --mni-bg on :root but is missing :root[data-theme="family"] token overrides.',
        ))
    if not dark_block:
        findings.append((
            "ERROR",
            "MISSING_DARK_THEME",
            path,
            1,
            'Stylesheet defines --mni-bg on :root but is missing :root[data-theme="dark"] token overrides.',
        ))

    if family_block:
        missing_fam = [tok for tok in REQUIRED_THEME_TOKENS if f"{tok}:" not in family_block]
        if missing_fam:
            findings.append((
                "ERROR",
                "INCOMPLETE_FAMILY_TOKENS",
                path,
                1,
                f'Theme [data-theme="family"] missing core tokens: {", ".join(missing_fam)}',
            ))

    if dark_block:
        missing_dark = [tok for tok in REQUIRED_THEME_TOKENS if f"{tok}:" not in dark_block]
        if missing_dark:
            findings.append((
                "ERROR",
                "INCOMPLETE_DARK_TOKENS",
                path,
                1,
                f'Theme [data-theme="dark"] missing core tokens: {", ".join(missing_dark)}',
            ))
        if "color-scheme: dark" not in re.sub(r"\s+", " ", dark_block):
            findings.append((
                "ERROR",
                "MISSING_DARK_COLOR_SCHEME",
                path,
                1,
                'Theme [data-theme="dark"] must declare "color-scheme: dark;" for native scrollbars and form controls.',
            ))
        on_accent = re.search(r"--mni-on-accent\s*:\s*([^;]+);", dark_block)
        if on_accent and re.match(r"^(#fff(?:fff)?|white)$", on_accent.group(1).strip(), re.I):
            findings.append((
                "ERROR",
                "DARK_ACCENT_CONTRAST_FAIL",
                path,
                1,
                "Dark mode --mni-on-accent must use dark ink (#1c1822 / #262030), not white (#ffffff fails WCAG AA on #ec79a7 at 2.67:1).",
            ))

    if root_block:
        missing_root = [tok for tok in REQUIRED_THEME_TOKENS if f"{tok}:" not in root_block]
        if missing_root:
            findings.append((
                "ERROR",
                "INCOMPLETE_STAFF_TOKENS",
                path,
                1,
                f"Default :root Staff theme missing core tokens: {', '.join(missing_root)}",
            ))

    return findings


def check_css_rules(path: str, css: str, base_line: int, has_linked_tokens: bool) -> list[tuple[str, str, str, int, str]]:
    findings = []
    lines = css.splitlines()
    in_token_block = False
    brace_depth = 0

    for idx, raw_line in enumerate(lines):
        line_no = base_line + idx
        stripped = raw_line.strip()

        if re.match(r"^:root(?:\[data-theme=[^\]]+\])?\s*\{", stripped):
            brace_depth = stripped.count("{") - stripped.count("}")
            in_token_block = brace_depth > 0
            continue

        if in_token_block:
            brace_depth += stripped.count("{") - stripped.count("}")
            if brace_depth <= 0:
                in_token_block = False
            continue

        if not stripped or stripped.startswith(("/*", "*", "//")):
            continue

        # 1. Hardcoded pure white / black backgrounds or black ink outside token definitions
        if not stripped.startswith("--"):
            if re.search(r"\bbackground(?:-color)?\s*:\s*(?:#fff(?:fff)?\b|#000(?:000)?\b|white\b|black\b)", stripped, re.I):
                findings.append((
                    "ERROR",
                    "DARK_MODE_HARDCODED_BG",
                    path,
                    line_no,
                    "Hardcoded white/black background breaks Plum Dark Mode; use var(--mni-surface), var(--mni-bg), or var(--mni-ink).",
                ))
            if re.search(r"(?<![-\w])color\s*:\s*(?:#000(?:000)?\b|black\b)", stripped, re.I):
                findings.append((
                    "ERROR",
                    "DARK_MODE_HARDCODED_BLACK_INK",
                    path,
                    line_no,
                    "Hardcoded black text color breaks Plum Dark Mode; use var(--mni-ink) or var(--mni-on-accent).",
                ))
            if re.search(r"(?<![-\w])color\s*:\s*(?:#fff(?:fff)?\b|white\b)", stripped, re.I):
                if "badge" not in stripped.lower() and "toast" not in stripped.lower() and "hero" not in stripped.lower():
                    findings.append((
                        "WARN",
                        "HARDCODED_WHITE_INK",
                        path,
                        line_no,
                        "Hardcoded white ink; prefer var(--mni-on-accent), var(--mni-on-danger), or var(--mni-hero-ink) for 3-theme AA safety.",
                    ))

        # 2. Disallowed heavy font weights (800/900) on Be Vietnam Pro
        if re.search(r"font-weight\s*:\s*(?:800|900)\b", stripped, re.I):
            findings.append((
                "ERROR",
                "HEAVY_FONT_WEIGHT",
                path,
                line_no,
                "Be Vietnam Pro operational UI caps at weight 700 (600 for body strong); avoid 800/900.",
            ))

        # 3. Sub-24px touch target check on interactive controls
        if re.search(r"(?:button|input|select|\.mni-btn|\.mni-nav-item)[^\{]*\{[^}]*min-height\s*:\s*(?:[1-9]|1\d|2[0-3])px\b", stripped, re.I):
            findings.append((
                "WARN",
                "SMALL_TOUCH_TARGET",
                path,
                line_no,
                "Interactive control min-height below 24px; maintain >=44px mobile and >=36px desktop touch targets.",
            ))

    clean = strip_css_comments(css)
    # 4. outline: none/0 without :focus-visible
    if re.search(r"outline\s*:\s*(?:none|0)\b", clean, re.I) and ":focus-visible" not in clean and not has_linked_tokens:
        findings.append((
            "ERROR",
            "MISSING_FOCUS_VISIBLE",
            path,
            base_line,
            "Stylesheet sets outline: none/0 without defining :focus-visible keyboard outlines.",
        ))

    # 5. Animations without prefers-reduced-motion
    if ("@keyframes" in clean or re.search(r"\banimation\s*:", clean)) and "prefers-reduced-motion" not in clean and not has_linked_tokens:
        findings.append((
            "ERROR",
            "MISSING_REDUCED_MOTION",
            path,
            base_line,
            "Stylesheet defines animations without a @media (prefers-reduced-motion: reduce) fallback.",
        ))

    return findings


def mask_non_markup(txt: str) -> str:
    """Replace HTML comments and <script>/<style> bodies with matching newlines so tag checks keep exact line numbers."""
    def keep_newlines(m: re.Match) -> str:
        return "\n" * m.group(0).count("\n")

    masked = re.sub(r"<!--.*?-->", keep_newlines, txt, flags=re.S)
    masked = re.sub(r"<script\b[^>]*>.*?</script>", keep_newlines, masked, flags=re.I | re.S)
    masked = re.sub(r"<style\b[^>]*>.*?</style>", keep_newlines, masked, flags=re.I | re.S)
    return masked


def check_markup(path: str, txt: str) -> list[tuple[str, str, str, int, str]]:
    findings = []
    markup = mask_non_markup(txt)

    # 1. Raw Unicode emoji in UI chrome (check full file)
    for m in RAW_EMOJI_RE.finditer(txt):
        line_no = txt.count("\n", 0, m.start()) + 1
        findings.append((
            "WARN",
            "NO_RAW_UI_EMOJI",
            path,
            line_no,
            f"Raw Unicode emoji ({m.group(0)}) detected; use crisp Lucide/SVG outlined vector icons instead.",
        ))

    # 2. <dialog> accessibility labeling
    for m in re.finditer(r"<dialog\b([^>]*)>", markup, flags=re.I | re.S):
        attrs = m.group(1)
        if "aria-labelledby" not in attrs and "aria-label" not in attrs:
            line_no = markup.count("\n", 0, m.start()) + 1
            findings.append((
                "ERROR",
                "DIALOG_MISSING_LABEL",
                path,
                line_no,
                "<dialog> element must include aria-labelledby or aria-label.",
            ))

    # 3. role="menu" must contain role="menuitem"
    if 'role="menu"' in markup or "role='menu'" in markup:
        if 'role="menuitem"' not in markup and "role='menuitem'" not in markup:
            findings.append((
                "ERROR",
                "MENU_MISSING_MENUITEM",
                path,
                1,
                'Found role="menu" container without any role="menuitem" descendants.',
            ))

    # 4. Inline <svg> decorative icons should have aria-hidden="true" or role="img"
    for m in re.finditer(r"<svg\b([^>]*)>", markup, flags=re.I | re.S):
        attrs = m.group(1)
        if "aria-hidden" not in attrs and "aria-label" not in attrs and 'role="img"' not in attrs:
            line_no = markup.count("\n", 0, m.start()) + 1
            findings.append((
                "WARN",
                "SVG_MISSING_ARIA",
                path,
                line_no,
                '<svg> icon missing aria-hidden="true" (decorative) or role="img" + aria-label (semantic).',
            ))

    return findings


def audit_file(path: str) -> list[tuple[str, str, str, int, str]]:
    findings = []
    txt = open(path, encoding="utf-8", errors="replace").read()
    is_html = path.endswith((".html", ".htm"))
    is_css = path.endswith((".css", ".scss"))
    has_linked_tokens = bool(is_html and re.search(r'href=["\'][^"\']*tokens\.css["\']', txt))

    if is_css or is_html:
        for start_line, css in extract_css_blocks(txt, is_html):
            findings.extend(check_theme_parity(path, css))
            findings.extend(check_css_rules(path, css, start_line, has_linked_tokens))

    if is_html or path.endswith((".tsx", ".jsx", ".vue")):
        findings.extend(check_markup(path, txt))

    return findings


def collect_files(targets: list[str]) -> list[str]:
    files = []
    for target in targets:
        if os.path.isfile(target):
            files.append(target)
        elif os.path.isdir(target):
            for dp, _, fns in os.walk(target):
                for fn in fns:
                    if fn.endswith(EXTENSIONS):
                        files.append(os.path.join(dp, fn))
    return sorted(set(files))


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: audit_mam_non_internal_ui.py <file_or_dir> [...]", file=sys.stderr)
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
        print(f"[{sev}] {code} {f}:{line} -- {msg}")

    print(f"\nChecked {len(files)} file(s): {len(errors)} error(s), {len(warns)} warning(s).")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
