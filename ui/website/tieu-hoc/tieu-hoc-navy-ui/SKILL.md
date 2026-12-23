---
name: tieu-hoc-navy-ui
allowed-tools: Read
description: >-
  Canonical UI/UX Design System for Vietnamese Primary & Secondary School
  Institutional Websites and Public Portals (Trường Tiểu học, THCS, cổng thông
  tin điện tử trường học, thông báo phụ huynh, văn bản công khai, thực đơn bán
  trú, hoạt động Đội TNTP, thư viện ảnh/video). Activate whenever the user
  mentions "tieu-hoc-navy-ui", asks for a dignified yet approachable Vietnamese
  primary or middle school website, or wants institutional navy (#14306b) +
  crimson (#c62828) + ceremonial gold (#f2b632), dashed student notebook graph
  paper (#f8fafe), Be Vietnam Pro typography, and hand-drawn notebook SVG
  accents. Not for kindergarten playful sites, dark developer tools, or dense
  ERP dashboards.
---

# Tiểu học Navy UI (`tieu-hoc-navy-ui`) Design System Skill

Apply the canonical **Tiểu học Navy UI** visual language consistently across Vietnamese primary and lower-secondary (`Tiểu học` / `THCS`) institutional portals on any web stack (WordPress custom theme, plain HTML/CSS, React + Tailwind CSS v4, Vue, or Next.js).

## Progressive Disclosure Map (Read Only What Your Task Needs)

| File | When to Read |
|---|---|
| **[`DESIGN.md`](./DESIGN.md)** | **Always read first.** Compact core specification (~230 lines): YAML token header, visual philosophy (*"Trang trọng nhưng gần gũi"*), WCAG AA/AAA contrast audit, `Be Vietnam Pro` typography ladder, notebook grid-paper & SVG accents, why legacy `html { zoom: .8 }` is replaced by fluid `rem`/`clamp()`, shell/section geometry, mobile-first breakpoints, and guardrails. |
| **[`tokens.css`](./tokens.css)** | Copy or import directly into WordPress, plain CSS, React, or Tailwind CSS v4 (`--thn-*` canonical tokens, inline SVG notebook grid data-URIs, `[data-theme="teal"]` institutional variant, `@layer tieuhoc.base`, `:focus-visible`, `prefers-reduced-motion`, and mobile-first component primitives). |
| **[`references/layout-and-navigation.md`](./references/layout-and-navigation.md)** | Building the 2-tier Contact Topbar + Sticky Navy Navbar, overhanging circular school crest badge, hover/focus-within dropdowns with auto `"Xem thêm"` collapse, mobile accordion drawer, inner page-hero banners, sidebar rails, external links + live visit counter band, and ceremonial deep-navy footer. |
| **[`references/components-and-sections.md`](./references/components-and-sections.md)** | Building the Hero Carousel, 4-card Quick Facts overlap strip, Notice Board (`Thông báo`), Public Disclosures Document Table (`Văn bản công khai` + `PDF`/`DOCX`/`PPTX`/`XLSX` folded badges), Asymmetric News Grid (`1.25fr 1fr 1fr`), Boarding Meal Menu (`Thực đơn bán trú`), WAI-ARIA Tabbed Activities, About Collage + 6 Core Values, Media Mosaic + `<dialog>` Lightbox, Org Chart Tree, Milestones Timeline, Facilities Grid, and Contact Panel. |
| **[`references/responsive-and-mobile-first.md`](./references/responsive-and-mobile-first.md)** | **Required for all multi-device portals:** 7-tier mobile-first `min-width` ladder (`320px` → `1920px+`), legacy `html { zoom: .8 }` → native `rem`/`clamp()` conversion map, `44px` touch targets, `16px` iOS anti-zoom inputs, mobile horizontal-swipe tab/chip bars, compact `120px 1fr` phone news rows, and `0px` horizontal overflow guards. |
| **[`references/framework-adapters.md`](./references/framework-adapters.md)** | Wiring `tieu-hoc-navy-ui` into a WordPress custom school theme, plain HTML + CSS + Vanilla JS, or React + Tailwind CSS v4 (`@theme` bridge). |
| **[`preview.html`](./preview.html)** | Interactive visual catalog for a fictional demo school (*Trường Tiểu học Minh Khai — Đà Nẵng*): open in any browser to inspect live Navy/Teal theme switching, mobile drawer, hero carousel, notice/document boards, tabbed activities, gallery lightbox, and WCAG token specimens. |
| **[`scripts/audit_tieu_hoc_navy_ui.py`](./scripts/audit_tieu_hoc_navy_ui.py)** | Pure Python stdlib compliance linter: run `python3 scripts/audit_tieu_hoc_navy_ui.py <file_or_dir>` on generated CSS/HTML/JSX to verify token discipline, `:focus-visible`, zero `html { zoom }` regressions, contrast-safe gold pairings, and zero raw emojis. |

## Activation Workflow

1. **Replicate Closest Sibling First:** Inside an existing school portal repo, inspect one existing template of the same archetype (front page, archive list, public disclosure table, or article detail) so naming and layout hooks align cleanly.
2. **Select the Institutional Theme:**
   - **Default (`navy`):** `#14306b` (`:root`) — Canonical Primary/THCS Institutional Navy with Crimson (`#c62828`) & Gold (`#f2b632`) ceremonial accents.
   - **Built-in Secondary Variant (`teal`):** `#0f4c5c` (`data-theme="teal"`) — Institutional Deep Teal for sister schools or district education portals, keeping Crimson & Gold ceremonial accents invariant.
   - **Custom School Brand:** Override `--thn-brand`, `--thn-brand-rgb`, `--thn-brand-deep`, `--thn-brand-mid`, `--thn-brand-soft`, `--thn-brand-ultra`, and `--thn-bg-grid-paper` on `:root`; verify `>= 4.5:1` WCAG AA contrast for all light and dark surfaces.
3. **Load Core Tokens + On-Demand References:** Read [`DESIGN.md`](./DESIGN.md), import [`tokens.css`](./tokens.css), then open only the `references/*.md` files required by your pages.
4. **Run the 5-Point Verification Checklist** before finishing.

## Non-Negotiable Invariants

- **Typography (`Be Vietnam Pro` Only):** Load weights `400`, `600`, `700` (with Vietnamese subset support; never use `800`/`900`). Apply `text-wrap: balance` to headings and `font-variant-numeric: tabular-nums` to visit counters, stats, and dates.
- **Zero `html { zoom }` Legacy Hacks:** Never use `html { zoom: .8 }` (breaks Firefox layout/subpixel hairlines and causes an abrupt jump at `1060px`). Always author clean native `1rem = 16px` + fluid `clamp()` tokens from `tokens.css`.
- **Notebook Graph-Paper Atmosphere:** Preserve the light `#f8fafe` paper canvas layered with the subtle `84px × 69px` dashed grid SVG (`14%` opacity brand stroke), white `#ffffff` elevated cards, dotted crimson arc underlines (`--thn-bg-deco-arc`) under centered headings, and the 2-tone crimson/gold `6px` vertical bar beside row section headings.
- **Ceremonial Color & Gold Contrast Law:** White text (`#ffffff`) on Gold (`#f2b632`) fails WCAG (`1.82:1`). **Always** pair `--thn-gold` backgrounds (kicker pills, `.thn-btn--light`, `Mới nhất` badges, total visit row, back-to-top button, award ribbons) with `--thn-brand-deep` (`#0d2150`, `8.52:1` AAA).
- **Signature 4-Step Radius Scale:** `999px` (`--thn-r-pill`) for buttons, chips, tabs, pagination & badges · `10px` (`--thn-r-input`) for form fields, nav links & compact thumbnails · `16px` (`--thn-r-card`) for cards, doc tables & dropdown bottom corners · `24px` (`--thn-r-panel`) for notice boards, feature banners, contact panels & link containers.
- **Header & Crest Silhouette:** Two-tier header (`46px` white Contact Topbar + sticky `64px` Brand Navbar with `inset 0 -3px 0 var(--thn-gold)`) anchored by an overhanging circular school emblem (`84px` mobile / `112px` desktop) breaking cleanly over the lower edge.
- **Icons, Accessibility & Fallback Images:** Use **Phosphor Bold** (or crisp `currentColor` inline SVGs) exclusively — never raw Unicode emojis in production UI chrome. Keep `3px solid var(--thn-gold); outline-offset: 3px` `:focus-visible` outlines, a `.thn-skip-link`, full `@media (prefers-reduced-motion: reduce)` handling, and a graceful `.thn-is-logo` fallback whenever a post thumbnail is missing.
- **Mobile-First All-Screen Fluidity:** Author CSS mobile-first (`320px+` base → `@media (min-width: ...)` upward to `1920px+`) with `overflow-x: clip`, `min-width: 0` grid children, `>= 44px` touch targets on phones, and `16px` mobile inputs to block iOS auto-zoom.

## 5-Point Pre-Flight & Post-Build Verification Checklist

1. **Theme & Contrast Integrity:** Toggle default Navy and Secondary Teal (`data-theme="teal"`): Topbar links, Sticky Navbar, Hero scrim, Buttons, Grid paper stroke, and Footer update harmoniously; confirm ZERO white text sits on `#f2b632` gold surfaces and every text pairing clears WCAG AA (`>= 4.5:1`).
2. **No Legacy Zoom & Crisp Geometry:** Confirm `html { zoom }` is absent across all CSS files, all radii adhere strictly to `999px / 10px / 16px / 24px`, and centered vs row section headings use the dotted crimson arc vs crimson/gold bar respectively.
3. **Interactive & Semantic Completeness:** Verify mobile menu drawer toggles cleanly (`aria-expanded` + `Escape` close), activity tabs support `ArrowLeft`/`ArrowRight`/`Home`/`End`, document tables show color-coded `PDF`/`DOCX`/`PPTX`/`XLSX` folded badges, and missing photos gracefully render the school crest fallback.
4. **All-Screen Responsive Audit (`320px` → `1920px+`):** Check `375px` (phone), `640px` (phablet), `768px` (tablet portrait), `1060px` (nav breakpoint), `1280px` (desktop), and `1920px` (ultrawide): confirm `0px` horizontal overflow (`scrollWidth <= innerWidth`), horizontal swipeable mobile tabs/chips, stacked 1-col document rows on phones, and centered `1240px` wrapper cap on ultrawide.
5. **Keyboard, Motion & Static Lint:** Tab across topbar, dropdowns, tabs, and forms to verify `3px` gold `:focus-visible` outlines; test `prefers-reduced-motion: reduce`; run `python3 scripts/audit_tieu_hoc_navy_ui.py <path>` and confirm `0` errors.
