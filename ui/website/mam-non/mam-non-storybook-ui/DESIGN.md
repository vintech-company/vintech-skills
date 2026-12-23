---
name: mam-non-storybook-ui
version: "2.0"
layout_default: storybook-cutout
layout_modes: [storybook-cutout, classic-compact]
wrap_storybook: "1333px"
wrap_compact: "1200px"
brand_ocean: "#326f97"
brand_ocean_deep: "#24597d"
surface_sky_primary: "#bfe3ff"
surface_sky: "#bde9ff"
surface_sky_soft: "#eaf7ff"
accent_sun: "#ffd449"
accent_sun_soft: "#fff0b8"
surface_mint: "#e1f0d9"
surface_paper: "#f8fcff"
surface_white: "#ffffff"
ink_primary: "#1f3b4d"
ink_muted: "#4a6274"
border_line: "#cfe6f2"
font_head: "Baloo 2"
font_body: "Quicksand"
font_script: "Birthstone"
radii: { thumb: "16px", card: "24px", panel: "40px", stats_corner: "200px", pill: "999px", circle: "50%" }
shadow_ocean: "0 22px 40px -26px rgba(36, 89, 125, .55)"
responsive_strategy: "mobile-first"
breakpoints: { xs: "0px", phablet: "480px", sm: "640px", md: "768px", tablet: "900px", lg: "1100px", xl: "1280px", ultrawide: "1536px" }
---

# Design System Core Specification: Mầm Non Storybook UI (`mam-non-storybook-ui`)

> **Version:** 2.0 (Unified Dual-Mode Core — Progressive Disclosure Architecture)  
> **Deep-Dive References:** [`layout-and-navigation.md`](./references/layout-and-navigation.md) · [`components-and-sections.md`](./references/components-and-sections.md) · [`responsive-and-mobile-first.md`](./references/responsive-and-mobile-first.md) · [`framework-adapters.md`](./references/framework-adapters.md)  
> **Assets:** [`tokens.css`](./tokens.css) · [`preview.html`](./preview.html) · [`scripts/audit_mam_non_storybook_ui.py`](./scripts/audit_mam_non_storybook_ui.py)

---

## 1. Visual Theme & Storybook Atmosphere

**Mầm Non Storybook UI** is a warm, light-mode, picture-book design system tailored for Vietnamese kindergartens and preschools (*Trường Mầm non*). It blends the tactile joy of a child's sky-blue notebook with crisp, parent-friendly clarity:

- **Notebook Paper Canvas:** Every page rests on `--mns-paper` (`#f8fcff`) tiled with a subtle `84×69px` dashed sky grid (`deco-grid.svg`, `14%` opacity ocean hairlines) — warm, bright, and unmistakably educational without visual noise.
- **Sky, Sun & Mint Harmony:** Plush Sky Blue (`#bfe3ff` / `#bde9ff` / `#eaf7ff`) anchors the sticky navigation, stats sweep, notices, and footer; Sunny Yellow (`#ffd449` / `#fff0b8`) celebrates badges, speech bubbles, dates, and calls to action; Fresh Mint (`#e1f0d9`) calms contact panels and value cards; Deep Ocean (`#326f97` / `#24597d`) delivers confident institutional hierarchy.
- **Ultra-Plush Soft Geometry:** Sharp corners are banned from primary surfaces. Cards round to **`24px`**, stage panels round to **`40px`**, buttons/chips form **`999px`** pills with circular arrow dots, portraits are **`50%`** circles with dashed orbital halos, and the desktop hero stats band sweeps inward with a **`200px`** bottom-left curve.
- **Two Unified Layout Modes:**
  1. **`storybook-cutout` (Default — `1333px` wrap):** Rich illustrated storybook composition featuring die-cut white-bordered `.mns-cutout` stickers, translucent wave-seamed bands (`.mns-section-seam`), quick-topic discovery pills, a 4-step circular learning journey, an arched 5-tile bento activity mosaic, and highlighted public-document panels.
  2. **`classic-compact` (`[data-layout="compact"]` — `1200px` wrap):** Streamlined photo-grid composition featuring organic 4-blob intro collages, numbered `01–04` interactive program sliders, `16:9` leadership showcases + 5-group org grids, circular teacher carousels, merge-history timelines, split Sun-date notices, Mint contact panels, and sunny marquee ribbons.

---

## 2. Color Palette & WCAG AA Contrast Audit

### 2.1 Canonical Sky, Ocean, Sun & Mint Tokens

| Category | Token | Hex / Value | Role |
|---|---|---|---|
| **Ocean Brand** | `--mns-brand` / `--mns-brand-deep` | `#326f97` / `#24597d` | Primary headings, buttons, links, active underlines / Deep headings, hover states, WCAG AA ink on Sky & Sun |
| **Ocean RGB** | `--mns-brand-rgb` / `--mns-brand-deep-rgb` | `50, 111, 151` / `36, 89, 125` | Drives translucent overlays, grid tints, focus halos, and oceanic shadows |
| **Sky Surfaces** | `--mns-primary` / `--mns-primary-deep` | `#bfe3ff` / `#a6d6f7` | Sticky navbar, stats panel, footer, solid buttons, enrollment gradient (`140deg`) |
| **Sky Accents** | `--mns-sky` / `--mns-sky-soft` | `#bde9ff` / `#eaf7ff` | Pillar card 4, quote dot ring, hover pills / Notices panel, voice stage, empty cards, prose quotes |
| **Sunny Yellow** | `--mns-sun` / `--mns-sun-soft` | `#ffd449` / `#fff0b8` | Logo badge, hero highlight, marquee, speech bubble, notice date tile, back-to-top pin / Pillar card 2, chips, art halos |
| **Fresh Mint** | `--mns-mint` | `#e1f0d9` | Pillar card 3, contact panel fill, soft wave-seamed activity surface |
| **Canvas & Ink** | `--mns-paper` / `--mns-white` | `#f8fcff` / `#ffffff` | Root gridded canvas / Crisp cards, badges, buttons, modal frames |
| **Ink Hierarchy** | `--mns-ink` / `--mns-muted` | `#1f3b4d` / `#4a6274` | Primary body copy, nav text, checklist / Secondary prose, meta dates, subtitles |
| **Borders** | `--mns-line` / `--mns-input-line` | `#cfe6f2` / `#8fb5c9` | Card outlines (`2px`), topbar hairline, doc lists / Underlined contact form inputs |
| **Semantic Status** | `--mns-success` / `--mns-error` / `--mns-warning` | `#25683a` / `#a3262d` / `#8f5500` | Form confirmation (AA `5.66:1` on mint) / Form error & urgent tag (`6.15:1` on mint) / Warm alert (`5.31:1` on sun-soft) |
| **Journey Rings** | `--mns-ring-ocean` / `--mns-ring-sun` / `--mns-ring-mint` / `--mns-ring-rose` | `#326f97` / `#d98a00` / `#25683a` / `#c93842` | Numbered badges, dashed accents & quick-topic pills across 4-step journeys and bento tags |

### 2.2 Mathematically Verified WCAG AA Contrast Matrix

| Foreground on Background | Ratio | WCAG Grade | Binding Rule |
|---|---:|---|---|
| `--mns-ink` (`#1f3b4d`) on `--mns-paper` (`#f8fcff`) / `#ffffff` | **11.37:1** / **11.73:1** | AAA | Default body copy & checklist ink |
| `--mns-ink` (`#1f3b4d`) on `--mns-primary` (`#bfe3ff`) / `--mns-mint` (`#e1f0d9`) | **8.74:1** / **9.86:1** | AAA | Navbar links, stats labels, footer text, contact fields |
| `--mns-brand-deep` (`#24597d`) on `#ffffff` / `--mns-sun-soft` / `--mns-mint` | **7.50:1** / **6.57:1** / **6.31:1** | AAA / AA | Card titles, badges, prose headings, form labels |
| `--mns-brand-deep` (`#24597d`) on `--mns-primary` (`#bfe3ff`) / `--mns-sun` (`#ffd449`) | **5.59:1** / **5.27:1** | **AA** | **Required** for active nav, footer titles, marquee, speech bubble, notice dates |
| `--mns-muted` (`#4a6274`) on `#f8fcff` / `#eaf7ff` / `#e1f0d9` / `#bfe3ff` | **6.19:1** / **5.85:1** / **5.37:1** / **4.76:1** | **AA** | Safe across all pastel storybook surfaces |
| `--mns-brand` (`#326f97`) on `#ffffff` / `#f8fcff` / `#eaf7ff` | **5.45:1** / **5.28:1** / **4.99:1** | **AA** | Safe on white, paper, and soft-sky backgrounds |
| `#ffffff` on `--mns-brand` (`#326f97`) / `--mns-brand-deep` (`#24597d`) | **5.45:1** / **7.50:1** | AA / AAA | Login pills, button dots, hero text, featured value card |
| `--mns-sun` (`#ffd449`) on `--mns-brand-deep` (`#24597d`) | **5.27:1** | **AA** | Hero highlight spans & dark-wash script taglines ONLY |
| `--mns-brand` (`#326f97`) on `--mns-primary` (`#bfe3ff`) | 4.06:1 | AA-Large only | Use `--mns-brand-deep` (`#24597d`) for `<18px` links on `#bfe3ff` |
| `--mns-sun` (`#ffd449`) on `#ffffff` / `--mns-paper` (`#f8fcff`) | **1.42:1** | **FAIL** | **BANNED** — switch `.mns-script-line` on light surfaces to `--mns-brand` / `--mns-brand-deep` |

---

## 3. Three-Font Typography & Iconography

### 3.1 Font Stacks & Strict Weight Caps
- **Display / Headings (`--mns-font-head`):** `'Baloo 2', 'Segoe UI', sans-serif` — load weights **`600;700;800`**. Warm, rounded display letterforms with generous Vietnamese tone-mark clearance. Never declare `900`.
- **Body / UI (`--mns-font-body`):** `'Quicksand', 'Segoe UI', sans-serif` — load weights **`400;500;600;700`**. **Hard ceiling is `700`** — never emit `font-weight: 800` or `900` on Quicksand!
- **Storybook Script (`--mns-font-script`):** `'Birthstone', cursive` — weight **`400`**. Used sparingly for short 4–10 word ribbon taglines (`.mns-script-line`); always paired with `--mns-brand` on light surfaces or `--mns-sun` on dark hero washes.

### 3.2 Fluid `clamp()` Type Scale (Replaces Legacy `zoom` Hacks)

| Role | Font Family | Fluid Size | Weight | Line Height | Case / Tracking |
|---|---|---|---:|---:|---|
| Giant Program Watermark (`01`) | `Baloo 2` | `clamp(7.5rem, 15vw, 13.5rem)` | `800` | `1.0` | `opacity: .12`, decorative |
| Hero H1 (`storybook` / `compact`) | `Baloo 2` | `clamp(1.85rem, 3.6vw, 3.15rem)` | `800` | `1.06` | Uppercase, `text-wrap: balance` |
| Section Display H2 (`.mns-section-title`) | `Baloo 2` | `clamp(1.75rem, 3.4vw, 2.95rem)` | `800` | `1.15` | Uppercase, `letter-spacing: .01em` |
| Stats Counter Numeral (`data-count`) | `Baloo 2` | `clamp(2.25rem, 4.2vw, 3.65rem)` | `800` | `1.0` | `tabular-nums` |
| Pillar / Value Card Title | `Baloo 2` | `clamp(1.5rem, 2.8vw, 2.35rem)` | `800` | `1.12` | Natural Vietnamese case |
| Script Eyebrow (`.mns-script-line`) | `Birthstone` | `clamp(1.65rem, 2.6vw, 2.25rem)` | `400` | `1.1` | Natural case |
| Program / Card / Modal H3 | `Baloo 2` | `clamp(1.2rem, 1.8vw, 1.5rem)` | `800` | `1.25` | Natural case |
| Marquee Ribbon | `Baloo 2` | `clamp(1.35rem, 2.4vw, 2rem)` | `800` | `1.0` | Uppercase |
| Pill Button CTA (`.mns-btn`) | `Baloo 2` | `clamp(0.9375rem, 1vw, 1rem)` | `800` | `1.0` | Natural case |
| Primary Body Copy | `Quicksand` | `clamp(0.97rem, 0.95rem + 0.18vw, 1.0625rem)` | `500` | `1.68` | `--mns-ink` (`#1f3b4d`) |
| Nav Link / Kicker / Meta | `Baloo 2` / `Quicksand` | `0.875rem` (`14px`) / `0.8125rem` (`13px`) | `700` | `1.2` | Nav `uppercase`, `0.04em` |

### 3.3 Iconography Standard
- **Canonical Set:** **Phosphor Bold** (MIT) rendered either via CSS `mask: var(--mns-i) center / contain no-repeat; background: currentColor` or clean inline `<svg>` inheriting `currentColor`.
- **Core 21-Icon Inventory:** `map-pin`, `phone`, `envelope-simple`, `clock`, `list`, `arrow-right`, `arrow-left`, `arrow-up`, `check`, `paper-plane-tilt`, `quotes`, `heart`, `shield-check`, `users-three`, `lightbulb`, `baby`, `chalkboard-teacher`, `graduation-cap`, `facebook-logo`, `youtube-logo`, `tiktok-logo`.
- **Hard Rule:** Never place raw Unicode emojis (`📍`, `☎`, `📅`, `✨`) in production navigation, buttons, or contact lists.

---

## 4. Plush Geometry, Oceanic Elevation & Decorative SVG Language

- **Radius Ladder:** Thumbnails `16px` (`--mns-r-thumb`) · Notice date tile `18px` · Cards `24px` (`--mns-r-card`) · Stacked slider photos `32px` · Major Panels `40px` (`--mns-r-panel`) · Bento accent corners `90px` & hero arch `200px 200px 26px 26px` · Stats bottom-left curve `200px` desktop (`110px` tablet / `40px` mobile) · Pills `999px` · Portraits & Badges `50%`.
- **Oceanic Shadow Tokens:**
  - `--mns-shadow`: `0 22px 40px -26px rgba(36, 89, 125, .55)` (primary cards, portraits, hero dots, floating badges, leadership frames).
  - `--mns-shadow-header`: `0 8px 24px -18px rgba(36, 89, 125, .48)` (sticky `#bfe3ff` navbar).
  - `--mns-shadow-cutout`: `drop-shadow(3px 0 0 #fff) drop-shadow(-3px 0 0 #fff) drop-shadow(0 3px 0 #fff) drop-shadow(0 -3px 0 #fff) drop-shadow(0 10px 14px rgba(36, 89, 125, .20))` (die-cut sticker border on transparent PNG/SVG illustrations).
- **7-Piece Decorative SVG Vocabulary (all embedded zero-dependency in `tokens.css`):**
  1. **`deco-grid` (`84×69px`):** Dashed sky notebook grid (`#326f97` at `14%` opacity, `stroke-dasharray="6 6"`) repeated across `body`.
  2. **`deco-arc` (`84×44px` → `70×35px`):** Dotted smiling cradle arc (`stroke-dasharray="1 6"`) centered above `.mns-section-head`.
  3. **`deco-waves` / `deco-waves-static` (`1920×500`):** 5 layered translucent `#bfe3ff` waves gently rippling at the base of the Hero; automatically swaps to static vector under `prefers-reduced-motion: reduce`.
  4. **`deco-wave` (`160×34px` repeat-x):** Seamless scalloped wave along the top rim of `.mns-footer` (`#ffd449` under the Sun marquee or `#f8fcff` paper seam when marquee is omitted).
  5. **`.mns-section-seam` (`1000×56` masked top/bottom curves):** Wraps alternating sections in semi-transparent tints (`rgba(255,240,184,.42)`, `rgba(225,240,217,.44)`, `rgba(234,247,255,.52)`) so the notebook grid gently shows through!
  6. **`deco-rings` (`96×96` CSS mask):** Two rings + two dots masked onto hero dots, promise cards, pillar cards, enrollment banners, and voice stages using `background: var(--mns-sun | --mns-brand | #fff)`.
  7. **`deco-pin-sun` / `deco-pin-brand` (`75×90`):** Teardrop floating Back-to-Top pin (`#ffd449` → `#326f97` on hover); position the `arrow-up` icon at **`top: 59%; left: 50%`** (exact geometric center of the pin's circular head!).

---

## 5. Side-by-Side Layout Mode Blueprint

| Dimension | `storybook-cutout` (Default — `data-layout="storybook"`) | `classic-compact` (`data-layout="compact"`) |
|---|---|---|
| **Max Container (`--mns-wrap`)** | **`1333px`** (`calc(100% - 48px)` desktop, `32px` phone) | **`1200px`** (`calc(100% - 48px)` desktop, `32px` phone) |
| **Visual Personality** | Rich illustrated cutout scrapbook with translucent wave-seamed bands & floating stickers | Cohesive compact photo-grid portal with organic blobs, clean white cards & marquee rhythm |
| **Hero Composition** | Full-bleed sky/photo hero + orbital circular photo trio (`123px/145px`) + edge prev/next arrow buttons + bottom SVG waves | Full-bleed crossfade photo hero + orbital circular photo trio + smooth bottom SVG waves |
| **Below-Hero Navigation** | Sweeping `200px` Stats strip + centered **Quick Topic Pill Bar** (4 color-coded icon pills with downward arrows) | Sweeping `200px` Stats strip directly into Intro section |
| **Intro & School Story** | **3-Col Equal Promises** + layered tilted 3-photo collage (`+1.5° / -4° / +3°`) + **4-Step Cutout Learning Journey** (`.mns-journey` connected by dashed line) | **2-Col Organic 4-Blob Collage** (`7px solid #ffd449` sculpted blobs) + circled-check benefits list |
| **Programs & Values** | Translucent wave-seamed **12-Col Bento Values** (`7/5` · `5/7` with photo headers & corner `deco-rings`) | **Numbered Program Slider** (`01–04` giant watermark + 3 tilted stacked photos) + **4-Pillar Values (`7/5` · `5/7`)** |
| **Activities & Gallery** | **5-Tile Scalloped Bento Mosaic** (1 large arched `200px` hero tile + 4 `90px`-corner tiles with `42px` white arrow dots) | **3-Col Rounded `24px` Photo Gallery Grid** (`4:3` ratio with deep ocean bottom caption wash) |
| **Leadership & Team** | Tilted 3-photo **Community Collage** (`1.7:1` stage) + optional teacher carousel | **Leadership `16:9` 2-Col (`40px`)** + **5-Col Group Counters** + **Circular Teacher Carousel** (`220px` portraits with rotating dashed orbital rings) + 3-photo team showcase |
| **News, Notices & Docs** | **Editorial News Timeline** (featured thumbnail row) + **Public Documents Panel** (`10px` left Ocean accent bar & shield icon) | **3-Col News Cards** (`24px`) + **Split Notices Panel** (`40px` `#eaf7ff` with `66×66px` Sun calendar-day tiles) |
| **Enrollment & Contact** | `40px` Plush Sky/Ocean Enrollment Banner with die-cut white-bordered `.mns-cutout` illustration + Direct Contact Banner | `40px` Plush Sky Enrollment Panel with tilted Sun speech bubble + **`40px` Mint Contact Panel** (3-col underlined form + circular art disc + rotated badges) + **Sun Marquee** |
| **Floating Margin Doodles** | Enabled on `>= 1280px` wide monitors only; hidden on `< 1280px` | Disabled in compact mode for calm margin framing |

---

## 6. Mobile-First Breakpoints (`320px → 1920px+`) & Motion

- **Legacy `zoom` Replacement:** Never use `html { zoom: .972 }` or `zoom: .86 / 1.08`. Instead, pair fluid `clamp()` font/spacing tokens with clean `min-width` breakpoints:
  - **Base (`0–479px` Phone):** `1fr` stacking, `56px` logo badge (no negative overhang), `44×44px` nav toggle & controls, `16px` form inputs, `40px` stats corner, `16px` horizontal gutter (`calc(100% - 32px)`).
  - **`>= 480px` (Large Phone):** 2-col quick-topic pills, 2-col journey steps, horizontal action groups.
  - **`>= 640px` (Small Tablet):** `24px` gutter (`calc(100% - 48px)`), `84px` circular Sun badge begins subtle overhang, `2-col` gallery & notices date sizing (`66px`), `110px` stats corner.
  - **`>= 768px` (Tablet Portrait):** `2-col` promises & news archive, split editorial cards, `2-col` Bento activity grid.
  - **`>= 900px` (Tablet Landscape):** `3-col` Stats strip with subtle vertical dividers, `2-col` Intro/Enroll/Notices/Contact panels, `12-col` asymmetric Values (`7/5` · `5/7`), `4-step` horizontal Journey with dashed connector, `200px` sweeping stats corner.
  - **`>= 1100px` (Desktop):** Full horizontal uppercase navbar (`64px` height + `104px` overhanging `-34px` Sun logo badge), `4-col` circular teacher carousel, `4-col` footer grid, `4-col` Bento activity mosaic, `5-col` org groups.
  - **`>= 1280px` (Wide Desktop):** Optional margin stickers/doodles fade in safely outside the `1333px`/`1200px` content column.
  - **`>= 1536px` (Ultrawide 2K/4K):** Content stays anchored at `--mns-wrap` (`1333px` or `1200px`) while the notebook grid paper and wave seams span full viewport gracefully.
- **Motion Signature:** Decelerating storybook easing `--mns-ease: cubic-bezier(.16, 1, .3, 1)`. Interactive lifts (`-3px` to `-5px`), rotating dashed portrait halos (`rotate(40deg)`), gentle orbital bobbing (`5s`), and staggered `70ms` scroll reveals (opt-in only via `.mns-reveal-ready` so content is always visible without JS). Under `@media (prefers-reduced-motion: reduce)`, ALL animations/transitions stop, hero waves switch to static SVG, and the marquee wraps cleanly into static centered items.

---

## 7. Do's & Don'ts + Agent Prompt Recipes

### Do's
- **DO** keep the root canvas on `--mns-paper` (`#f8fcff`) with the `84×69px` dashed sky grid and let translucent `.mns-section-seam` bands reveal it softly.
- **DO** enforce `Baloo 2` (`600–800`) for display/buttons, `Quicksand` (`400–700`, max `700`) for body, and `Birthstone` (`400`) for short taglines.
- **DO** use `--mns-brand-deep` (`#24597d`) for all text over `--mns-primary` (`#bfe3ff`) and `--mns-sun` (`#ffd449`) to guarantee WCAG AA contrast.
- **DO** use `24px` cards, `40px` stage panels, `999px` pill buttons with `42px` arrow dots, and soft oceanic shadow `0 22px 40px -26px rgba(36, 89, 125, .55)`.
- **DO** style visible `:focus-visible` rings (`3px solid var(--mns-brand); outline-offset: 3px`) on every link, button, slide control, and underlined form input.

### Don'ts
- **DON'T** emit `html { zoom: ... }` anywhere — use mobile-first `min-width` queries + fluid `clamp()` tokens.
- **DON'T** use `font-weight: 800` or `900` on `Quicksand` (max `700`) or `900` on `Baloo 2` (max `800`).
- **DON'T** place `--mns-sun` (`#ffd449`) text on white or `#f8fcff` backgrounds (`1.42:1` contrast failure).
- **DON'T** use sharp `0px–4px` corporate cards, harsh `#000000` drop shadows, dark-mode backgrounds, or raw Unicode emojis in UI chrome.
- **DON'T** hide scroll-reveal sections by default in CSS without a JS-enabled gate (`.mns-reveal-ready`) so static/no-JS visitors never see blank sections.

### Agent Prompt Recipes
- **Storybook Cutout Portal (`1333px`):** *"Build a Vietnamese kindergarten homepage using `mam-non-storybook-ui` (`DESIGN.md` + `tokens.css`, default `storybook-cutout` `1333px` wrap): sticky `#bfe3ff` navbar with overhanging `#ffd449` circular crest, fullwidth Sky hero with orbital circular photo dots & bottom SVG wave, sweeping `200px`-corner Stats strip, centered Quick Topic pills, 3-col Promises, 4-step `.mns-journey` with die-cut white-bordered `.mns-cutout` illustrations, wave-seamed `7/5 · 5/7` Values, 5-tile arched Activity Bento, Public Documents panel, Enrollment banner, and scalloped wave Footer."*
- **Classic Compact Portal (`1200px`):** *"Build a compact preschool portal using `mam-non-storybook-ui` with `<html data-layout="compact">` (`1200px` wrap): Sky hero + `200px` Stats sweep, 4-blob Sun-bordered intro collage + checklist, numbered `01–04` interactive Program Slider, 4-pillar Values + Quote Stage, Circular Teacher Carousel (rotating dashed rings) + Leadership `16:9` & 5-Group org showcase, 3-col News Grid + Split `#eaf7ff` Notices with `66px` Sun calendar tiles, `40px` Mint Contact Panel, Sun Marquee, and scalloped Sky Footer."*
