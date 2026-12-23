---
name: mam-non-cobalt-ui
version: "2.0"
theme_default: cobalt
theme_variants: [cobalt, emerald]
brand_primary_default: "#1747c8"
brand_deep_default: "#12358f"
header_bg_default: "#3157a4"
footer_bg_default: "#29477f"
brand_primary_emerald: "#16794c"
ink_heading: "#192b52"
ink_body: "#293952"
ink_muted: "#596780"
surface_paper: "#fafbff"
surface_card: "#ffffff"
border_line: "#e6ebf3"
border_hover: "#c9d7f2"
accent_sun: "#ffd66b"
accent_coral: "#f49a9e"
accent_mint: "#75cfa0"
accent_sky: "#91c9f7"
enroll_gradient: "linear-gradient(140deg, #bfe3ff 25%, #a6d6f7)"
font_head: "Baloo 2"
font_body: "Quicksand"
font_script: "Birthstone"
wrap_max: "1440px"
wrap_narrow: "984px"
responsive_strategy: "mobile-first"
breakpoints: { xs: "0px", phablet: "480px", sm: "640px", md: "768px", split: "900px", lg: "1024px", xl: "1280px", ultrawide: "1536px" }
radii: { pill: "999px", card: "16px", panel: "24px", circle: "50%" }
---

# Design System Core Specification: Mầm Non Cobalt UI (`mam-non-cobalt-ui`)

> **Version:** 2.0 (Lean Core — Progressive Disclosure Architecture)  
> **Deep-Dive References:** [`layout-and-navigation.md`](./references/layout-and-navigation.md) · [`components-and-sections.md`](./references/components-and-sections.md) · [`responsive-and-mobile-first.md`](./references/responsive-and-mobile-first.md) · [`framework-adapters.md`](./references/framework-adapters.md)  
> **Assets:** [`tokens.css`](./tokens.css) · [`preview.html`](./preview.html) · [`scripts/audit_mam_non_cobalt_ui.py`](./scripts/audit_mam_non_cobalt_ui.py)

---

## 1. Visual Theme & Atmosphere

**Mầm Non Cobalt UI** is a **bright, trustworthy, storybook-meets-institutional design system** crafted for modern Vietnamese kindergartens and preschools (`trường mầm non`, `nhà trẻ`, `mẫu giáo`).

- **Trustworthy Cobalt Chrome, Playful Pastel Heart:** Solid Royal Blue (`#3157a4`) anchors the sticky navigation bar and Deep Navy (`#29477f`) grounds the scalloped footer—projecting public-school credibility to parents—while four gentle pastel washes (Sun `#ffd66b`, Coral `#f49a9e`, Mint `#75cfa0`, Sky `#91c9f7`) turn every content band into a warm, sunlit classroom story.
- **Airy Notebook Canvas:** Root pages rest on off-white cool paper (`#fafbff`) overlaid with a faint cobalt dashed graph grid (`84×69px`, `14%` opacity), evoking a clean preschool sketchbook without visual clutter.
- **Circular Human Warmth:** People—teachers, children, and the school crest—always live inside circular (`50%`) or organic blob frames edged with crisp white borders and playful dashed orbit rings, distinguishing human photography from `16px` rectangular news/info cards and `24px` narrative panels.
- **Zoom-Free Modern Scale:** Unlike legacy templates that relied on non-standard `html { zoom: .9 }` with fractional pixel fonts (`18.36px`), `mam-non-cobalt-ui` standardizes every size cleanly on a native `1rem = 16px` mobile-first scale from `320px` to `1920px+`.

---

## 2. Color Palette & WCAG AA/AAA Roles

### 2.1 Core Brand & Structural Chrome (Default Cobalt & Built-In Emerald Variant)
All translucent brand washes derive from `--mnc-brand-rgb`. Override the 8 themeable brand/chrome tokens to re-brand any school:

| Token | Cobalt Default (`:root`) | Emerald Variant (`[data-theme="emerald"]`) | WCAG Contrast | Role |
|---|---|---|---|---|
| `--mnc-brand` | `#1747c8` | `#16794c` | `7.58:1` / `5.42:1` on `#fff` | Primary links, solid CTA buttons, active focus outline, brand icons |
| `--mnc-brand-rgb` | `23, 71, 200` | `22, 121, 76` | — | Drives `--mnc-brand-wash` (`0.08`) and ring/border opacity ladders |
| `--mnc-brand-deep` | `#12358f` | `#0f5736` | `10.87:1` / `8.62:1` on `#fff` | Card headings (`h3`), hover links, button label ink on light/soft tints |
| `--mnc-header-bg` | `#3157a4` | `#1b6b4d` | `6.93:1` / `6.45:1` with `#fff` | Sticky header bar, section titles (`h2`), stats ribbon (`86%` mix), filter pills |
| `--mnc-footer-bg` | `#29477f` | `#154e39` | `9.12:1` / `8.67:1` with ink | Deep navy footer canvas, topbar login hover |
| `--mnc-footer-ink` | `#e7efff` | `#e6f7ef` | `7.90:1` / `8.67:1` on footer | Footer body text, links, copyright row |
| `--mnc-primary-soft` | `#eaf1ff` | `#e6f6ee` | — | Light CTA hover fill, active slider pill, social icon circles, value card 1 |
| `--mnc-enroll-start / end` | `#bfe3ff` → `#a6d6f7` | `#c4f0db` → `#9ee2c3` | `10.37:1` with `--mnc-heading` | `140deg` enrollment CTA banner gradient (`25%` start stop) |

### 2.2 Surfaces, Neutrals & Ink Hierarchy
| Category | Token | Cobalt Hex | WCAG Contrast | Role |
|---|---|---|---|---|
| **Canvas & Cards** | `--mnc-paper` / `--mnc-surface` / `--mnc-surface-alt` | `#fafbff` / `#ffffff` / `#f7f9ff` | — | Root notebook paper / Cards & inputs / Subtle table head & disabled input fill |
| **Borders** | `--mnc-line` / `--mnc-line-hover` | `#e6ebf3` / `#c9d7f2` | — | Default `2px` card borders, topbar divider / Hover borders, form underline, enroll frame |
| **Heading Ink** | `--mnc-heading` | `#192b52` | `13.92:1` on `#fff` · `10.0:1` on Sun | Primary headings, Sun-bubble ink, high-emphasis labels |
| **Body Ink** | `--mnc-ink` | `#293952` | `11.66:1` on `#fff` · `10.5+:1` on pastels | Body paragraphs, checklists, menu tables, form input text |
| **Muted Ink** | `--mnc-muted` / `--mnc-text-muted` | `#596780` / `#626f86` | `5.71:1` / `5.08:1` on `#fff` | Descriptions, card excerpts, dates / Placeholders & secondary meta |

### 2.3 Playful Pastel Accents, Section Washes & Invariant Semantics
Keep these four classroom pastels invariant across Cobalt and Emerald so preschool warmth never turns sterile:

| Family | Vivid Accent | Soft Fill (`card/badge`) | Translucent Wash (`section band`) | Decorative Ring | Strict Usage Rule |
|---|---|---|---|---|---|
| **Sun** | `--mnc-sun` `#ffd66b` | `--mnc-sun-soft` `#fff5d6` | `--mnc-sun-wash` `rgba(255,214,107,.24)` | `#d99a00` | Active nav ink on royal header (`4.98:1`), footer icons (`6.55:1`), hero highlight, speech bubble & portrait border. **Never use `#ffd66b` as text on white!** |
| **Coral** | `--mnc-coral` `#f49a9e` | `--mnc-coral-soft` `#fff0f0` | `--mnc-coral-wash` `rgba(244,154,158,.18)` | `#e0525a` | Voices/Values band wash, Value card 4, playful accent dot, coral pillar tag. |
| **Mint** | `--mnc-mint` `#75cfa0` | `--mnc-mint-soft` `#eaf7ee` | `--mnc-mint-wash` `rgba(117,207,160,.18)` | `#2f9e6b` | Teachers band wash, Contact panel surface, Address panel, Value card 3. |
| **Sky** | `--mnc-sky` `#91c9f7` | `--mnc-sky-soft` `#eaf5ff` | `--mnc-sky-wash` `rgba(145,201,247,.25)` | `#1747c8` | Intro & News band washes, Quote stage, Notice panel, image fallback tint. |

- **Semantic Status Tokens (AA-Verified on White):** Success `--mnc-success` `#216b45` (`6.45:1`) · Warning/Script on Light `--mnc-warning` `#946200` (`5.24:1`) · Error `--mnc-error` `#b32f3f` (`6.19:1`) · Info `--mnc-info` `var(--mnc-brand)` (`7.58:1`).

---

## 3. Typography & Iconography

### 3.1 Three-Font Stack (Google Fonts Vietnamese Subset)
- **Display & UI Head (`--mnc-font-head`):** `'Baloo 2', 'Segoe UI', system-ui, sans-serif` — load weights **`600;700;800`**. Rounded geometric warmth built for Vietnamese diacritics.
- **Body & Reading (`--mnc-font-body`):** `'Quicksand', 'Segoe UI', system-ui, sans-serif` — load weights **`400;500;600;700`**. **Strict max weight is `700`** (never request or set `800`/`900` on Quicksand).
- **Accent Script (`--mnc-font-script`):** `'Birthstone', cursive` — load weight **`400`** only. Use sparingly for school mottos, hero/enrollment eyebrow lines, and footer tagline.

### 3.2 Zoom-Free Type Scale (`1rem = 16px`)
| Role | Token | Font | Size | Weight | Line Height | Color |
|---|---|---|---:|---:|---:|---|
| Section Title (`h2`) | `--mnc-text-section` | `Baloo 2` | `clamp(30px, 3.8vw, 50px)` | `800` | `1.12` | `--mnc-header-bg` *(uppercase)* |
| Hero Headline (`h1`) | `--mnc-text-hero` | `Baloo 2` | `clamp(28px, 3.4vw, 48px)` | `800` | `1.05` | `#ffffff` + `span` `--mnc-sun` |
| Stats Big Counter | `--mnc-text-stat` | `Baloo 2` | `clamp(38px, 4.2vw, 54px)` | `800` | `1.0` | `#ffffff` *(tabular-nums)* |
| Script Eyebrow / Motto | `--mnc-text-script` | `Birthstone` | `clamp(28px, 3.2vw, 40px)` | `400` | `1.1` | `--mnc-warning` (light) / `--mnc-sun` (dark) |
| Program Slide `h3` / Bubble | `--mnc-text-2xl` | `Baloo 2` | `clamp(24px, 2.8vw, 36px)` | `800` | `1.18` | `--mnc-brand-deep` / `--mnc-heading` |
| Quote Blockquote | `--mnc-text-quote` | `Baloo 2` | `clamp(21px, 2.4vw, 29px)` | `700` | `1.45` | `--mnc-brand-deep` |
| Card Title (`h3`) | `--mnc-text-xl` | `Baloo 2` | `20px–22px` | `800` | `1.25` | `--mnc-brand-deep` |
| Body Copy (Canonical) | `--mnc-text-base` | `Quicksand` | `16px` mobile / `16.5px` desktop | `500` | `1.7` | `--mnc-ink` |
| Pill Button Label | `--mnc-text-btn` | `Baloo 2` | `15.5px–16px` | `800` | `1.0` | Variant ink |
| Primary Nav Link | `--mnc-text-nav` | `Baloo 2` | `14px` *(mobile drawer `15.5px`)* | `700` | `1.0` | `--mnc-header-ink` *(uppercase, `0.04em`)* |
| Meta / Topbar / Captions | `--mnc-text-sm` | `Quicksand` | `14px` | `600` | `1.45` | `--mnc-muted` |

### 3.3 Iconography Standard
- Use **Phosphor Bold** (or clean `2px`-stroke rounded inline SVGs) inheriting `currentColor` with `aria-hidden="true"` inside accessible labels/buttons.
- Standard sizes: `16–18px` topbar/meta · `20px` pill button dot & notice chevron · `24px` value card badge & address facts · `30px` checklist ring · `44–48px` stats ribbon icons.
- **Hard Rule:** Never use raw Unicode emojis (`🏫`, `📞`, `📍`, `📅`) inside UI chrome, buttons, or navigation bars.

---

## 4. Signature Geometry, Motifs & Section Blueprints

### 4.1 Geometry, Elevation & Decorative Motifs
- **Four Radii Rules:** Buttons, filter chips, pagination, login & year pills = **`999px`** (`--mnc-r-pill`) · News/program/value/info/notice cards & map frames = **`16px`** (`--mnc-r-card`) · Major section panels (Enrollment, Notices, Contact, Address, Voices) = **`24px`** (`--mnc-r-panel`) · School crest & teacher/student portraits = **`50%`** (`--mnc-r-circle`).
- **Soft Single Shadow:** `--mnc-shadow: 0 12px 28px -22px rgba(25, 43, 82, 0.20)` paired with `2px solid var(--mnc-line)` (`--mnc-line-hover` on hover) for clean daylight depth.
- **Decorative Signature Motifs:**
  1. **Notebook Grid:** Subtle dashed cobalt SVG tile (`84×69px`, `14%` opacity) on `body`.
  2. **Dotted Eyebrow Arc:** Centered `70×35px` cobalt dotted smile arc above every `.mnc-section-head`.
  3. **Wave Section Seams:** Adjacent pastel bands interlock cleanly using a curved SVG wave edge (`clamp(24px, 4vw, 56px)`) with a subtle `1.5px` cobalt seam hairline (`22%` opacity).
  4. **Orbiting Rings:** Teacher portraits and Hero circular dots carry a `2px dashed` outer ring (`inset: -9px`) that rotates playfully on hover (disabled under `prefers-reduced-motion`).
  5. **Scalloped Footer Wave & Pin Back-to-Top:** Navy footer opens with a `34px` Sun-Soft scalloped top wave; back-to-top uses a `52×62px` teardrop map-pin (`#ffd66b` -> `#1747c8` hover).

### 4.2 Section Blueprints (At a Glance)
- **Topbar + Sticky Royal Header (`#3157a4`):** White `44px` topbar (address, email, phone, solid pill portal link) above a sticky `64px` royal blue navbar with an **overlapping circular school crest** (`54px` mobile -> `112px` desktop dipping `-28px` below the bar), uppercase `Baloo 2` links with animated Sun (`#ffd66b`) underline, and a full-width mobile drawer.
- **Playful Hero + Asymmetric Stats Ribbon:** Full-bleed photo/illustrated backdrop with royal overlay gradient, `Birthstone` motto + uppercase `Baloo 2` H1 with Sun accent, 3 circular framed child-activity dots on the left, multi-layer royal SVG wave bottom, and an asymmetric rounded (`border-bottom-left-radius: 64px -> 120px`) 3-stat ribbon.
- **Program Pillar Cards & Interactive Numbered Slider:** Four pastel pillar cards (Sun / Mint / Coral / Sky) OR an interactive `01 / 02 / 03` slider with oversized faded step numbers (`opacity: 0.12`), tilted 3-photo stack, and pill pagination.
- **Weekly Menu & Daily Schedule:** Clean weekday tab pills (`Thứ 2`–`Thứ 6`) paired with a `16px`-bordered menu card (Sáng / Trưa / Xế / Dinh dưỡng) and a timeline daily schedule that stacks cleanly on mobile.
- **Circular Teacher Team Carousel & Group Showcase:** Horizontal snap-scroll track (`1 -> 2 -> 4` visible cards) with `44px` circular prev/next buttons and `50%` portraits wrapped in rotating dashed cobalt rings.
- **Enrollment Gradient CTA Banner (`#bfe3ff -> #a6d6f7`):** `24px` split panel with radial cobalt polka-dot corner accent, circular Sun-soft halo behind teacher-child art, tilted `-1.5deg` Sun speech bubble (`border-radius: 22px 22px 22px 4px`), checklist, and white `.mnc-btn--light` CTA.
- **News Cards, Notices Date-Rows & Gallery:** `4:3` image cards with `scale(1.05)` hover + category filter pills; high-scan notice rows with `62×62px` Sun-Soft date blocks (`26px` day + `m/Y`) sliding `6px` right on hover; `4:3` gallery items with navy bottom gradient captions.
- **Underline Contact Form & Navy Footer (`#29477f`):** Mint-wash `24px` split panel with bottom-bordered `2px` underline fields (`:focus-visible` royal bottom rule) + circular photo badge art; 4-column navy footer with scalloped wave, large circular crest, `Birthstone` motto, contact list with Sun icons, and bottom divider rule.

> *Full markup patterns and CSS blueprints live in [`references/layout-and-navigation.md`](./references/layout-and-navigation.md) and [`references/components-and-sections.md`](./references/components-and-sections.md).*

---

## 5. Mobile-First Responsive Ladder & Motion

- **Zero `zoom` Hacks:** Base CSS targets **`320px–479px` phones** first (`16px` body, `1fr` stacking, `54px` header logo, `44×44px` tap targets, `16px` form inputs to block iOS auto-zoom, `0px` horizontal overflow), enhancing upward via `@media (min-width: ...)`:
  - `>= 480px` (Large Phone): 2-col compact utility grids, horizontal button groups.
  - `>= 640px` (Tablet Portrait): `16.5px` body, `24px` horizontal gutters, `2-col` program/news/gallery grids, `96px` overlapping header crest, `3-col` horizontal stats ribbon, full table view for weekly menus.
  - `>= 768px` (Tablet): Split notice/address panels, `2-col` footer grid, `3-col` teacher carousel.
  - `>= 900px` (Split Desktop): Side-by-side Hero overlay + orbiting photo dots, `5fr / 6fr` Enrollment banner, `1.25fr / 1fr` Contact panel, `3-col` underline form row, `5fr / 7fr` Program slider & Notices panel.
  - `>= 1024px` (Desktop): Full horizontal desktop navbar (`112px` overlapping crest), `4-col` teacher carousel & pillar grid, `4-col` navy footer (`1.1fr 0.8fr 1.5fr 1.1fr`).
  - `>= 1280px` / `>= 1536px` (Wide & Ultrawide): Content stays framed inside `--mnc-wrap: 1440px` (`--mnc-wrap-panel: 1320px`, `--mnc-wrap-narrow: 984px`) so lines never over-stretch on 2K/4K screens.
- **Motion:** Expressive spring-out `--mnc-ease: cubic-bezier(0.16, 1, 0.3, 1)` (`0.25s` buttons/borders, `0.35s` card lifts & hover transforms, `0.5s` image zooms, `0.7s` scroll reveals). Under `@media (prefers-reduced-motion: reduce)`, disable animations, transitions, hero auto-advance, and marquee scrolling gracefully.

---

## 6. Do's & Don'ts (Anti-Patterns)

### Do's
- **DO** pair `Baloo 2` (`600–800`) headings/CTAs with `Quicksand` (`400–700`) body copy and `Birthstone` (`400`) script accents.
- **DO** keep buttons as `999px` pills with a circular `.mnc-btn-dot` arrow container, cards at `16px`, panels at `24px`, and human portraits circular (`50%`).
- **DO** use `--mnc-warning` (`#946200`) for golden script/accent text on light surfaces and reserve Sun `#ffd66b` ink for dark royal/navy headers, footers, and hero overlays.
- **DO** enforce `:focus-visible` (`3px solid var(--mnc-brand)` on light, `var(--mnc-sun)` on dark) and full `prefers-reduced-motion` compliance.
- **DO** author mobile-first CSS (`min-width`) with `overflow-x: clip` and `min-width: 0` on grid/flex items.

### Don'ts
- **DON'T** emit legacy `html { zoom: .9 }` or fractional zoomed pixel sizes (`18.36px`, `15.12px`)—use native zoom-free `rem`/`px` tokens.
- **DON'T** set `font-weight: 800` or `900` on `Quicksand` (max real weight is `700`), or `font-weight: 900` on `Baloo 2` (max `800`).
- **DON'T** put `#ffd66b` Sun text directly on `#ffffff`, `#fafbff`, or pastel soft cards (fails WCAG at `1.43:1`).
- **DON'T** use sharp `0px` corporate corners, dark-mode surfaces, glassmorphism blur cards, raw Unicode emojis in chrome, or bare `outline: none` without `:focus-visible`.
- **DON'T** overload a single screen with dense ERP spreadsheets—for internal tuition/accounting portals, switch to `vschool-ui`.

---

## 7. Agent Prompt Guide

- **Kindergarten Homepage:** *"Build a Vietnamese Kindergarten homepage using `mam-non-cobalt-ui` (read `DESIGN.md` + `references/layout-and-navigation.md` + `references/components-and-sections.md`): white info topbar, sticky `#3157a4` header with overlapping circular school crest + mobile drawer, playful hero with `Birthstone` motto + 3 circular photo dots + SVG multi-wave + rounded stats ribbon, 4 pastel program pillar cards, enrollment gradient banner (`#bfe3ff -> #a6d6f7`), circular teacher grid with dashed rings, weekly menu tabs + news/notice cards, underline contact form, and scalloped `#29477f` navy footer."*
- **Nature / Bilingual Preschool (`emerald` variant):** *"Apply `mam-non-cobalt-ui` with `data-theme=\"emerald\"` (`#16794c` primary, `#1b6b4d` header, `#154e39` footer, `#c4f0db -> #9ee2c3` enrollment banner) while keeping the four classroom pastel washes, `Baloo 2` + `Quicksand` + `Birthstone` stack, pill buttons, and mobile-first responsiveness."*
