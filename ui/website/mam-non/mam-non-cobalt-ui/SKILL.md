---
name: mam-non-cobalt-ui
description: >-
  Canonical UI/UX Design System for bright, trustworthy modern Vietnamese
  kindergarten and preschool public websites (Mầm non hiện đại xanh Cobalt
  #1747c8, solid royal header #3157a4, navy footer #29477f, pastel accents Sun
  #ffd66b / Coral #f49a9e / Mint #75cfa0 / Sky #91c9f7, Baloo 2 + Quicksand +
  Birthstone script, circular teacher and child portraits, 16px cards, 24px
  panels, 1440px wrap; giao diện website trường mầm non, mẫu giáo, nhà trẻ,
  tuyển sinh mầm non, thực đơn tuần, đội ngũ giáo viên). Activate whenever the
  user mentions "mam-non-cobalt-ui", asks for a modern Vietnamese kindergarten
  or preschool website, or wants a vibrant Cobalt-and-pastel educational landing
  page with playful organic waves and high-trust institutional clarity. Not for
  dense internal ERP accounting tables (use vschool-ui), dark-mode developer
  tools, or austere corporate portals.
allowed-tools: Read
---

# Mầm Non Cobalt UI (`mam-non-cobalt-ui`) Design System Skill

Apply the canonical **Mầm Non Cobalt UI** visual language consistently across WordPress themes, plain HTML and CSS sites, React, Next.js, Vue, or Tailwind CSS v4 kindergarten and preschool websites.

## Progressive Disclosure Map (Read Only What Your Task Needs)

| File | When to Read |
|---|---|
| **[`DESIGN.md`](./DESIGN.md)** | **Always read first.** Core visual specification (~220 lines): YAML token header, bright Cobalt + pastel atmosphere, WCAG-audited palette, 3-font hierarchy (`Baloo 2` / `Quicksand` / `Birthstone`), signature geometry, section blueprints, mobile-first ladder, and guardrails. |
| **[`tokens.css`](./tokens.css)** | Copy or import directly into plain CSS, WordPress, React, Vue, or Tailwind v4 (`@layer mnc.base`-safe `--mnc-*` tokens, drop-in component primitives, `:focus-visible`, `prefers-reduced-motion`, and `[data-theme="emerald"]` variant). |
| **[`references/layout-and-navigation.md`](./references/layout-and-navigation.md)** | Building the top info bar, sticky royal `#3157a4` header with overlapping circular school crest, mobile slide-down nav drawer, hero slideshow with orbiting photo dots and multi-layer waves, asymmetric stats ribbon, wave-seamed pastel bands, inner page heroes, or scalloped navy footer. |
| **[`references/components-and-sections.md`](./references/components-and-sections.md)** | Building pill CTA buttons with circular arrow dots, organic photo blob collages, numbered program pillar cards/sliders, core values bento + quote stage, circular teacher carousels with rotating dashed rings, weekly menu & daily schedule modules, enrollment gradient banners (`#bfe3ff -> #a6d6f7`), news/notice cards, gallery grids, or underline contact forms. |
| **[`references/responsive-and-mobile-first.md`](./references/responsive-and-mobile-first.md)** | **Required for all multi-device builds:** 7-tier `min-width` ladder (`320px` to `1920px+`), zoom-free typography scale (no legacy `zoom` hacks), `44px` touch targets, `16px` mobile inputs, responsive menu tables, safe-area insets, and zero horizontal overflow guarantees. |
| **[`references/framework-adapters.md`](./references/framework-adapters.md)** | Integrating into WordPress custom themes, Plain HTML + CSS static sites, or React + Tailwind CSS v4 (`@theme` token mapping and utility cheatsheets). |
| **[`preview.html`](./preview.html)** | Interactive self-contained visual catalog (open in browser to preview Cobalt default & Emerald variant, mobile drawer, program slider, weekly menu tabs, teacher carousel, and token specimens). |
| **[`scripts/audit_mam_non_cobalt_ui.py`](./scripts/audit_mam_non_cobalt_ui.py)** | Pure Python stdlib static linter: run `python3 scripts/audit_mam_non_cobalt_ui.py <file_or_dir>` on generated HTML/CSS/TSX to verify tokens, font weights, `:focus-visible`, contrast safety, and mobile-first guards. |

## Activation Workflow

1. **Inspect Existing Context First:** If editing an existing school website, read the closest page template or section component before writing markup so semantic landmarks, routes, and Vietnamese microcopy stay consistent.
2. **Select the Brand Theme:**
   - **Default (`cobalt`):** Vibrant Cobalt `#1747c8`, Royal Header `#3157a4`, Navy Footer `#29477f`, Enrollment Sky Gradient `#bfe3ff -> #a6d6f7` (`:root`).
   - **Built-in Variant (`emerald`):** Fresh Preschool Emerald `#16794c`, Forest Header `#1b6b4d`, Deep Pine Footer `#154e39`, Mint Enrollment Gradient `#c4f0db -> #9ee2c3` (`data-theme="emerald"`).
   - **Custom School Palette:** Override `--mnc-brand`, `--mnc-brand-rgb`, `--mnc-brand-deep`, `--mnc-header-bg`, `--mnc-footer-bg`, and `--mnc-enroll-start/end`; keep the four cheerful pastel washes (Sun, Coral, Mint, Sky) and WCAG-audited ink hierarchy intact.
3. **Load Core Spec + Targeted References:** Read [`DESIGN.md`](./DESIGN.md), then load only the `references/*.md` files required for your current page or component.
4. **Run the 5-Point Verification Checklist** before finishing.

## Non-Negotiable Invariants

- **Three-Font Hierarchy:**
  - `Baloo 2` (`600–800`) for display headings, section titles, uppercase nav links, pill buttons, big stats, and date badges.
  - `Quicksand` (`400–700`, **strict maximum weight `700`** — never `800` or `900`) for body copy, lists, forms, menus, and captions.
  - `Birthstone` (`400`) exclusively for calligraphic school mottos and eyebrow script lines (never for body copy or navigation).
- **WCAG-Audited Color & Contrast:** Cobalt `#1747c8` (`7.58:1` on white) and Brand Deep `#12358f` (`10.87:1`); Heading Navy `#192b52` (`13.92:1`), Body Ink `#293952` (`11.66:1`), Muted Slate `#596780` (`5.71:1`). **Never use Sun `#ffd66b` as text color on light surfaces** — reserve `#ffd66b` for dark royal/navy headers, footers, hero overlays, and solid pill/badge fills (with `#192b52` ink); use `--mnc-warning` (`#946200`, `5.24:1`) for warm accent text on light backgrounds.
- **Signature Geometry:** Pill buttons (`999px`) housing a circular directional icon dot (`.mnc-btn-dot`), `16px` cards (`--mnc-r-card`), `24px` section panels (`--mnc-r-panel`), circular `50%` portraits and overlapping brand badge (`--mnc-r-circle`), and `1440px` max wrap (`--mnc-wrap`).
- **Airy Pastel Rhythm:** Light `#fafbff` notebook graph-paper canvas broken up by translucent pastel story washes (Sky, Sun, Coral, Mint, Brand wash) with curved SVG wave seams — never dark mode, heavy drop-shadows, or neon gradients.
- **Icons, Focus & Motion:** Crisp vector icons (Phosphor Bold / Lucide SVG inheriting `currentColor`, `aria-hidden="true"`); never raw Unicode emojis in UI chrome. Always keep visible `:focus-visible` outlines (`3px solid var(--mnc-brand)` on light, `var(--mnc-sun)` on dark header/footer) and full `@media (prefers-reduced-motion: reduce)` fallbacks.
- **Mobile-First Without `zoom` Hacks:** Author CSS mobile-first (`320px+` base -> `@media (min-width: ...)` to `1920px+`). Never use `html { zoom: .9 }` or fractional zoomed font sizes; maintain `0px` horizontal overflow and `44px` minimum touch targets on mobile.

## 5-Point Pre-Flight & Post-Build Verification Checklist

1. **Theme & Contrast Audit:** Verify both default Cobalt (`:root`) and Emerald (`data-theme="emerald"`). Confirm zero light yellow `#ffd66b` text on white/pastel backgrounds and crisp legibility over hero overlays and navy footer surfaces.
2. **Typography & Weight Discipline:** Verify `Baloo 2` (`600–800`) on display/buttons, `Quicksand` (`400–700`, zero `800`/`900`) on body/tables, and `Birthstone` (`400`) on accent mottos with crisp Vietnamese diacritics.
3. **Interactive & Keyboard Accessibility:** Tab through skip-link, royal header nav, mobile drawer (`aria-expanded`, `Escape`), program slider, menu tabs, teacher carousel, and underline contact form; confirm visible `:focus-visible` rings and reduced-motion stability.
4. **All-Screen Responsive Check (`320px -> 1920px+`):** Test `375px` (phone), `640px` (phablet), `768px` (tablet), `1024px` (laptop), `1440px` (desktop), and `1920px` (ultrawide). Confirm `0px` horizontal overflow (`scrollWidth <= innerWidth`), `44px` touch buttons, responsive logo scaling (`54px` mobile -> `112px` desktop), and clean `1440px` container cap.
5. **Static Compliance Lint:** Run `python3 scripts/audit_mam_non_cobalt_ui.py <path>` and fix all reported errors and warnings before handoff.
