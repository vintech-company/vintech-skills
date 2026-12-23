---
name: mam-non-storybook-ui
allowed-tools: Read
description: >-
  Canonical UI/UX Design System for playful Vietnamese Kindergarten & Preschool
  Storybook websites (Mầm non cổ tích xanh trời #326f97 / #bde9ff + vàng nắng
  #ffd449 + xanh bạc hà #e1f0d9 + nền giấy ô kẻ #f8fcff; website trường mầm non,
  nhà trẻ, mẫu giáo, tuyển sinh mầm non, cổng thông tin giáo dục mầm non).
  Features ultra-plush 24px cards, 40px panels, soft oceanic shadows, Baloo 2 +
  Quicksand + Birthstone typography, decorative SVG waves/arcs/rings/pins, and
  two unified layout modes: storybook-cutout (1333px wrap with die-cut stickers,
  wave seams, 4-step journey & 5-tile bento) and classic-compact (1200px wrap
  with organic blob collage, numbered program slider, leadership showcase &
  circular teacher carousel). Activate when building Vietnamese kindergarten,
  preschool, or early-childhood education public websites. Not for ERP/accounting
  tables (use vschool-ui), dark-mode developer tools, or austere corporate portals.
---

# Mầm Non Storybook UI (`mam-non-storybook-ui`) Design System Skill

Apply the canonical **Storybook Sky & Mint Kindergarten** visual language consistently across WordPress themes, plain HTML/CSS/JS, or React + Tailwind CSS v4.

## Progressive Disclosure Map (Read Only What Your Task Needs)

| File | When to Read |
|---|---|
| **[`DESIGN.md`](./DESIGN.md)** | **Always read first.** Core spec (~230 lines): YAML token header, storybook atmosphere, WCAG AA contrast audit, 3-font typography scale, `24px`/`40px` plush geometry, decorative SVG language, side-by-side `storybook-cutout` vs `classic-compact` blueprint, mobile-first breakpoints, and guardrails. |
| **[`tokens.css`](./tokens.css)** | Copy/import directly into plain CSS, WordPress, or React + Tailwind v4 (`@layer mns.base`-safe `--mns-*` tokens, `[data-layout="compact"]` `1200px` modifier, embedded SVG grid/waves/arcs/pins, drop-in primitives, `:focus-visible`, and `prefers-reduced-motion`). |
| **[`references/layout-and-navigation.md`](./references/layout-and-navigation.md)** | Building the `46px` utility topbar, sticky `#bfe3ff` navbar, overhanging circular `#ffd449` brand badge, desktop dropdown submenus, mobile nav drawer, quick-topic pill bar, inner `page-hero`, scalloped wave footer, and teardrop back-to-top pin. |
| **[`references/components-and-sections.md`](./references/components-and-sections.md)** | Building Storybook Hero + orbital circular photo dots, `200px`-corner Stats strip, 3-col Promises, 4-Step Cutout Learning Journey, Organic 4-Blob Intro Collage, Numbered Program Slider, 12-col Asymmetric Values (`7/5` · `5/7`), 5-tile Scalloped Activity Bento, Circular Teacher Carousel, Leadership & 5-Group Showcase, News/Notices/Public Docs, Voices Stage, Enrollment Banner, Mint Contact Panel, and Sun Marquee. |
| **[`references/responsive-and-mobile-first.md`](./references/responsive-and-mobile-first.md)** | **Required for all multi-device screens:** 7-tier `min-width` ladder (`320px` → `1920px+`), fluid `clamp()` scaling replacing legacy CSS `zoom` hacks, `44px` touch ergonomics, `16px` mobile inputs, wide-screen sticker gating (`>= 1280px`), and safe-area insets. |
| **[`references/framework-adapters.md`](./references/framework-adapters.md)** | Wiring `mam-non-storybook-ui` into WordPress custom PHP themes, plain HTML + vanilla JS, or React + Tailwind CSS v4 (`@theme` token mapping). |
| **[`preview.html`](./preview.html)** | Interactive visual catalog for a 100% fictional Vietnamese kindergarten (*Trường Mầm non Nắng Mai — Đà Nẵng*) with live `Storybook Cutout (1333px)` ↔ `Classic Compact (1200px)` toggle. |
| **[`scripts/audit_mam_non_storybook_ui.py`](./scripts/audit_mam_non_storybook_ui.py)** | Automated pure-stdlib static linter: run `python3 scripts/audit_mam_non_storybook_ui.py <file_or_dir>` to verify token hygiene, `Quicksand` weight caps, radii, `:focus-visible`, and zero `zoom` hacks. |

## Activation Workflow

1. **Choose the Layout Mode:**
   - **Default (`storybook-cutout` — `1333px` wrap):** Set `<html lang="vi">` (or `data-layout="storybook"`). Best for rich illustrated public portals featuring die-cut white-bordered `.mns-cutout` stickers, translucent wave-seamed sections (`.mns-section-seam`), quick-topic discovery pills, 4-step circular learning journey, 5-tile scalloped bento mosaic, and public-document highlight panels.
   - **Streamlined Variant (`classic-compact` — `1200px` wrap):** Set `<html lang="vi" data-layout="compact">`. Best for cohesive, brisk photo-grid portals featuring organic 4-blob collages, numbered `01–04` program sliders, circular teacher carousels, `16:9` leadership showcase + 5-group org cards, merge-history timelines, split Sun-date notices, Mint contact panels, and Sun marquee ribbons.
2. **Preserve or Carefully Adapt Palette:** Keep the canonical Sky (`#bfe3ff` / `#bde9ff` / `#eaf7ff`), Ocean (`#326f97` / `#24597d`), Sun (`#ffd449` / `#fff0b8`), Mint (`#e1f0d9`), and Notebook Paper (`#f8fcff`) system. If adapting to a custom school crest, override `--mns-brand`, `--mns-brand-deep`, and `--mns-brand-rgb` while maintaining `>= 4.5:1` WCAG AA contrast on every surface.
3. **Load Core Spec + Needed References:** Read [`DESIGN.md`](./DESIGN.md), import [`tokens.css`](./tokens.css), and read only the `references/*.md` files required for the page sections being built.
4. **Run the 5-Point Verification Checklist** and static linter before finishing.

## Non-Negotiable Invariants

- **3-Font Storybook Typography:**
  - `Baloo 2` (`600`, `700`, `800`) for display headings, section titles, buttons, stats, nav items, and pills — never `900`.
  - `Quicksand` (`400`, `500`, `600`, `700`) for body copy, captions, labels, and lists — **hard max weight `700`** (never `800` or `900`!).
  - `Birthstone` (`400`) strictly for short emotional ribbon taglines (`.mns-script-line`).
- **WCAG AA Contrast Discipline:** Use `--mns-ink` (`#1f3b4d`, `11.37:1` on paper) for body text and `--mns-muted` (`#4a6274`, `6.19:1` on paper) for descriptions. On `--mns-primary` (`#bfe3ff`) or `--mns-sun` (`#ffd449`), always render brand text in `--mns-brand-deep` (`#24597d`, `5.59:1` / `5.27:1` AA) — never `#326f97` for small links on `#bfe3ff` (`4.06:1`). **NEVER** place `--mns-sun` (`#ffd449`) text on white or `#f8fcff` (`1.42:1` FAIL); reserve Sun text exclusively for dark hero washes or `#24597d` surfaces (`5.27:1`).
- **Ultra-Plush Geometry & Oceanic Depth:** Pills `999px` · Cards `24px` (`--mns-r-card`) · Major Stage Panels `40px` (`--mns-r-panel`) · Stats Sweep Corner `200px` desktop (`40px` mobile / `110px` tablet) · Portraits & Badges `50%`. Elevate cards exclusively with soft oceanic shadow `0 22px 40px -26px rgba(36, 89, 125, .55)` — never muddy neutral black drop shadows.
- **Notebook Paper Canvas & SVG Decor:** Root body sits on `--mns-paper` (`#f8fcff`) tiled with the `84×69px` dashed sky grid (`deco-grid`). Pair with dotted smile arcs above centered section headers, animated/static multi-layer hero waves, scalloped footer waves, `deco-rings` corner masks, and the `75×90` teardrop back-to-top pin (`top: 59%` arrow alignment).
- **Zero `zoom` Hacks — Mobile-First Fluidity:** Never emit legacy `zoom: 0.972`, `zoom: 0.86`, or `zoom: 1.08`. Author CSS mobile-first (`320px+` base → `@media (min-width)` upward to `1920px+`) using fluid `clamp()` typography, `min-height: 44px` touch targets, `overflow-x: clip`, and wide-margin doodles gated to `>= 1280px`.
- **Accessibility & Motion Safety:** Always provide crisp `:focus-visible` outlines (`3px solid var(--mns-brand); outline-offset: 3px`) — never bare `outline: none`. Provide static fallbacks under `@media (prefers-reduced-motion: reduce)` for hero waves, marquee tracks, orbital rings, bobbing stickers, count-ups, and scroll reveals. Never use raw Unicode emojis in UI chrome; use masked or inline vector icons inheriting `currentColor`.

## 5-Point Pre-Flight & Post-Build Verification Checklist

1. **Dual-Mode Parity:** Toggle `<html data-layout="storybook">` (`1333px`) and `<html data-layout="compact">` (`1200px`): verify container wrap, hero/section rhythm, cards (`24px`), panels (`40px`), and header/footer wave seams stay aligned without visual breakage.
2. **Typography & Contrast Audit:** Confirm `Baloo 2` (`600–800`), `Quicksand` (`400–700`, zero `800/900`), and `Birthstone` (`400`) load cleanly with full Vietnamese diacritics (`ă, â, đ, ê, ô, ơ, ư`), zero Sun-yellow text sits on light paper, and all `#bfe3ff`/`#ffd449` controls use `#24597d` or `#1f3b4d` ink.
3. **Mobile-First All-Screen Check:** Verify across `320px`, `375px`, `640px`, `768px`, `1024px`, `1280px`, `1440px`, and `1920px`: confirm `0px` horizontal overflow (`scrollWidth <= innerWidth`), zero CSS `zoom` rules, `56px` mobile logo badge collapse, `44px` mobile nav/button tap targets, and clean 1-col → 2-col → multi-col grids.
4. **Reduced Motion & Keyboard Audit:** Enable `prefers-reduced-motion: reduce` to verify waves freeze, marquee wraps neatly without scrolling, and reveal blocks remain visible (`opacity: 1`). Tab through skip link, nav, dropdowns, sliders, and form fields to verify `:focus-visible` rings.
5. **Automated Static Lint:** Run `python3 scripts/audit_mam_non_storybook_ui.py <target>` and confirm **`0` errors**.
