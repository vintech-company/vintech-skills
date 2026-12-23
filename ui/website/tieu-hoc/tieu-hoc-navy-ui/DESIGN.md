---
name: tieu-hoc-navy-ui
version: "1.0"
theme_default: navy
theme_variants: [navy, teal]
brand_primary_default: "#14306b"
brand_deep_default: "#0d2150"
brand_mid_default: "#2a4f9e"
brand_primary_teal: "#0f4c5c"
accent_crimson: "#c62828"
accent_gold: "#f2b632"
surface_paper: "#f8fafe"
surface_card: "#ffffff"
ink_heading: "#0f1f3d"
ink_body: "#263248"
ink_muted: "#5a6579"
border_line: "#dfe6f1"
border_hover: "#b6c6e2"
font_sans: "Be Vietnam Pro"
grid_tile: "84px 69px"
wrap_width: "1240px"
wrap_narrow: "900px"
header_topbar_height: "46px"
header_navbar_height: "64px"
responsive_strategy: "mobile-first"
legacy_zoom_policy: "forbidden (replaced by native rem + clamp)"
breakpoints: { base: "0px", xs: "480px", sm: "640px", md: "768px", lg: "900px", nav: "1060px", xl: "1280px", wide: "1536px" }
radii: { pill: "999px", input: "10px", card: "16px", panel: "24px" }
---

# Design System Core Specification: Tiểu học Navy UI (`tieu-hoc-navy-ui`)

> **Version:** 1.0 (Canonical Institutional School Portal — Progressive Disclosure Architecture)  
> **Deep-Dive References:** [`layout-and-navigation.md`](./references/layout-and-navigation.md) · [`components-and-sections.md`](./references/components-and-sections.md) · [`responsive-and-mobile-first.md`](./references/responsive-and-mobile-first.md) · [`framework-adapters.md`](./references/framework-adapters.md)  
> **Assets:** [`tokens.css`](./tokens.css) · [`preview.html`](./preview.html) · [`scripts/audit_tieu_hoc_navy_ui.py`](./scripts/audit_tieu_hoc_navy_ui.py)

---

## 1. Visual Theme & Atmosphere

**Tiểu học Navy UI** embodies the Vietnamese public-school design ethos ***"Trang trọng nhưng gần gũi"*** (dignified institutional authority paired with warm, approachable student-notebook craft) tailored for Primary (`Tiểu học`) and Lower-Secondary (`THCS`) electronic information portals (`Cổng thông tin điện tử`).

- **Ceremonial School-Crest Palette:** Deep Institutional Navy (`#14306b` / `#0d2150`) establishes civic trustworthiness across the sticky navigation bar, hero scrims, featured announcements, and footer; Flag Crimson (`#c62828`) marks official kickers, urgent notices, and active indicators; Torch Gold (`#f2b632`) highlights ceremony trim (`3px` header underline, `4px` footer rule, primary hero CTAs, and `Mới nhất` / award badges).
- **Student Notebook Grid Canvas:** Instead of sterile flat gray, the page body floats on `#f8fafe` paper tiled with a delicate `84px × 69px` dashed navy graph-paper pattern (`14%` stroke opacity), punctuated by dotted crimson arc underlines (`--thn-bg-deco-arc`), dashed panel dividers, subtle corner seal radials, and `-6deg` tilted square icon tiles that straighten on hover.
- **Vietnamese Editorial Clarity:** Clean, crisp **Be Vietnam Pro** typography (`400 / 600 / 700`) keeps stacked Vietnamese diacritics effortlessly legible for parents on phones, teachers updating documents, and district inspectors auditing public disclosures (`Văn bản công khai`).
- **Light-First Civic Clarity:** Strictly a bright, readable daytime portal (no dark mode, no neon glassmorphism, no kindergarten cartoon clutter, and no cramped ERP spreadsheets).

---

## 2. Color Palette & WCAG AA/AAA Contrast Audit

### 2.1 Themeable Institutional Brand Tokens
Override the brand ramp via `[data-theme="teal"]` or custom `:root` variables while keeping Crimson (`#c62828`) and Gold (`#f2b632`) ceremonial accents invariant:

| Token | Navy Default (`:root`) | Teal Secondary (`[data-theme="teal"]`) | Contrast Audit (Verified) | Role |
|---|---|---|---|---|
| `--thn-brand` | `#14306b` | `#0f4c5c` | `#fff` on Navy **`12.61:1` AAA** · on Teal **`9.51:1` AAA** | Sticky navbar, solid buttons, active tabs/chips, primary headings on light hero |
| `--thn-brand-rgb` | `20, 48, 107` | `15, 76, 92` | — | Drives soft shadows and hero overlay tints |
| `--thn-brand-deep` | `#0d2150` | `#09333f` | `#fff` on Deep **`15.55:1` AAA** · Deep on Gold **`8.52:1` AAA** (`7.39:1` Teal) | Footer canvas, hero gradient start, dark text on Gold surfaces, button hover |
| `--thn-brand-mid` | `#2a4f9e` | `#145e73` | On `#fff` **`7.75:1` AAA** (`7.30:1` Teal) · on Paper **`7.41:1` AAA** (`6.99:1` Teal) | Body links, document icons, hover title emphasis, 4th accent cycle |
| `--thn-brand-soft` | `#e6edf9` | `#e4f2f5` | `--thn-brand` on Soft **`10.72:1` AAA** (`8.29:1` Teal) | Image placeholders, focus glow, topic icon fills, corner seal wash |
| `--thn-brand-ultra` | `#f2f6fd` | `#f2f9fa` | `--thn-brand` on Ultra **`11.64:1` AAA** · Muted **`5.42:1` AA** (`5.87:1` Teal) | Activity/Links band backdrop, form input fill, table headers, hover rows |

### 2.2 Ceremonial Accents, Notebook Surfaces, Ink & Borders
| Category | Token | Hex Value | Contrast Audit | Role |
|---|---|---|---|---|
| **Ceremonial Accents** | `--thn-accent` / `--thn-accent-soft` | `#c62828` / `#fdecec` | `#c62828` on `#fff` **`5.62:1` AA** · on `#fdecec` **`4.92:1` AA** · on Paper **`5.38:1` AA** | Kickers, breadcrumbs, lead news top rule, notice board accent, required `*`, video play button |
| **Torch Gold** | `--thn-gold` / `--thn-gold-hover` / `--thn-gold-soft` | `#f2b632` / `#ffc94d` / `#fff4d6` | `#0d2150` on `#f2b632` **`8.52:1` AAA** · **`#fff` on `#f2b632` = `1.82:1` FAIL** | Navbar/footer trim, hero light CTA, `Mới nhất` & award ribbons, `:focus-visible` ring, total visits bar |
| **Canvas & Cards** | `--thn-paper` / `--thn-surface` | `#f8fafe` *(Teal `#f6fbfc`)* / `#ffffff` | — | Notebook graph-paper root canvas / Elevated white cards, boards & topbar |
| **Borders** | `--thn-line` / `--thn-line-hover` | `#dfe6f1` / `#b6c6e2` *(Teal `#d6e7ec` / `#a9cad3`)* | — | Default card/table hairlines, dashed dividers / Interactive borders, inputs, outline buttons |
| **Ink Hierarchy** | `--thn-heading` / `--thn-ink` / `--thn-muted` | `#0f1f3d` / `#263248` / `#5a6579` | Heading **`15.66:1` AAA** · Ink **`12.31:1` AAA** · Muted **`5.63:1` AA** on `#f8fafe` | `h1–h4` & card titles / Body prose & menus / Metadata, captions, dates, topbar info |
| **Dark-Surface Ink** | `--thn-on-dark` / `--thn-on-dark-soft` / `--thn-on-dark-muted` | `#ffffff` / `#dbe6f7` / `#c9d5ee` | `#c9d5ee` on `#0d2150` **`10.54:1` AAA** · `#dbe6f7` on `#14306b` **`10.02:1` AAA** | Hero titles, footer links, visit counter labels, featured notice body |

> **Gold Contrast Hard Law:** Never place `#ffffff` text or white icons directly on `#f2b632` (`1.82:1` fails WCAG). Always pair `--thn-gold` fills with `--thn-brand-deep` (`#0d2150`, `8.52:1` AAA).

### 2.3 Semantic Feedback & Document File-Type Badges
- **Form Feedback:** Success `--thn-success` (`#216b45`, `6.45:1` AA on white) · Error `--thn-error` (`#b32f3f`, `6.19:1` AA on white) · Live Online Pulse Dot `--thn-live` (`#3ddc84`, non-text `9px` dot only).
- **Document Extension Folded Badges (`.thn-file-type[data-ext]`):**
  - `PDF`: bg `#fdecec`, ink `#c62828` (`4.92:1` AA)
  - `DOC` / `DOCX`: bg `#e3edff`, ink `#1f57c3` (`5.55:1` AA)
  - `PPT` / `PPTX`: bg `#fff0e0`, ink `#a84a0b` (`5.15:1` AA — *darkened slightly from legacy `#b4530f` `4.49:1` to clear AA normal text*)
  - `XLS` / `XLSX`: bg `#e2f5ea`, ink `#216b45` (`5.68:1` AA)
  - Default `FILE`: bg `var(--thn-brand-soft)`, ink `var(--thn-brand)` (`10.72:1` AAA)

---

## 3. Typography, Notebook Background & Legacy `zoom` Migration

### 3.1 Why `tieu-hoc-navy-ui` Replaces Legacy `html { zoom: .8 }`
Legacy desktop builds applied `html { zoom: .8 }` above `1060px` and reset `zoom: 1` below `1060px`. While convenient as a quick scale factor, CSS `zoom` causes concrete engineering defects:
1. **Cross-Browser Inconsistency:** Firefox historically ignored `zoom` and even modern Firefox implementations differ in `getBoundingClientRect()`, `IntersectionObserver` thresholds, and sticky-offset calculations.
2. **Subpixel Blurring:** Scaling by `0.8` turns crisp `1px` borders (`--thn-line`) and dashed SVG grids into fuzzy `0.8px` anti-aliased strokes.
3. **Abrupt Breakpoint Snap:** Crossing `1060px` triggers an instant `+25%` visual jump across every heading, logo badge, and button.

**Canonical Solution:** `tieu-hoc-navy-ui` **prohibits `html { zoom }`**. All type, spacing, and chrome tokens are authored directly at crisp native `1rem = 16px` scale with fluid `clamp()` ramps that deliver the exact same airy institutional density on `1280px–1920px` desktops while remaining smooth and pixel-sharp in Chrome, Firefox, and Safari.

### 3.2 `Be Vietnam Pro` Font Stack & Scale
- **Font Stack:** `'Be Vietnam Pro', 'Segoe UI', Roboto, Arial, sans-serif` — load weights **`400; 600; 700`** (self-hosted Vietnamese/latin-ext/latin WOFF2 subsets or Google Fonts `display=swap`; avoid `800`/`900`).
- Apply `text-wrap: balance` to `h1–h4` and `font-variant-numeric: tabular-nums` to KPI stats, visit counters, and dates.

| Role | Token | Size (`rem` / `px`) | Weight | Line Height | Notes |
|---|---|---:|---:|---:|---|
| Hero Display H1 | `--thn-text-hero` | `clamp(1.875rem, 4.2vw, 3.125rem)` *(30–50px)* | `700` | `1.14` | `#fff`, subtle `0 2px 16px rgba(0,0,0,.45)` over photo, `<span>` highlight in `--thn-gold` |
| Page Hero H1 | `--thn-text-page-h1` | `clamp(1.5rem, 3vw, 2.25rem)` *(24–36px)* | `700` | `1.25` | `max-width: 30ch`, `overflow-wrap: anywhere` |
| Section H2 | `--thn-text-section` | `clamp(1.4375rem, 2.5vw, 2rem)` *(23–32px)* | `700` | `1.28` | Dotted crimson arc below centered titles; 6px crimson/gold bar beside row titles |
| Board / Panel H2 | `--thn-text-board` | `clamp(1.25rem, 2vw, 1.5625rem)` *(20–25px)* | `700` | `1.3` | Notice board, links header, address titles |
| Lead News Card H3 | `--thn-text-lead-card` | `1.25rem` *(20px)* | `700` | `1.4` | Featured news & modal/file titles |
| Prose / Hero Lead | `--thn-text-lead` | `1.0625rem` *(17px)* | `400` | `1.68` | Article body `.thn-prose`, intro lead, hero subtitle |
| **Canonical Body** | `--thn-text-base` | **`0.96875rem`–`1rem`** *(15.5–16px)* | `400` | `1.68` | `16px` base on phones (`<640px`), `15.5px` fluid comfort on desktop |
| Nav Link / Button / Card H3 | `--thn-text-ui` | `0.9375rem` *(15px)* | `600–700` | `1.35` | Top nav (`14.5–15px`), `.thn-btn`, news/activity card titles |
| Topbar / Submenu / Excerpt | `--thn-text-sm` | `0.875rem` *(14px)* | `400–600` | `1.5` | Contact topbar, dropdown links, card excerpts, pagination |
| Kicker / Meta / Badges | `--thn-text-xs` | `0.8125rem` *(13px)* | `600–700` | `1.35` | Uppercase kickers (`letter-spacing: 0.09em`), category pills, dates, file tags |

### 3.3 Notebook SVG Patterns & Iconography
- **Paper Grid (`deco-grid`):** `84px × 69px` repeating inline SVG data-URI (`--thn-bg-grid-paper`) drawing dashed `6 6` horizontal + vertical lines in brand color at `0.14` opacity over `--thn-paper`.
- **Dark Surface Grid (`deco-grid-light`):** Same `84px × 69px` tile in `#ffffff` at `0.10` opacity (`--thn-bg-grid-light`) layered over dark navy hero & stat bands.
- **Section Heading Arc (`deco-arc`):** `84px × 22px` centered dotted crimson arc (`stroke="#c62828" stroke-opacity=".7" stroke-dasharray="1 6"`) rendered via `::after` under centered `.thn-section-head`.
- **Iconography Standard:** **Phosphor Bold** (MIT) or clean `currentColor` inline SVGs (`1.1em` inline, `22–26px` inside `-6deg` rotated badges). **Hard Rule:** Zero raw Unicode emojis (`🏫`, `📢`, `📅`, `📞`, `✉`) in production UI chrome.

---

## 4. Core Shell & Portal Sections (At a Glance)

- **Two-Tier Header:**
  1. **Contact Topbar (`.thn-topbar`):** White `#ffffff`, `min-height: 46px`, `1px solid var(--thn-line)` bottom rule. Shows address (left), email/phone/social circle + solid pill `"Đăng nhập"` button (right).
  2. **Sticky Brand Navbar (`.thn-header`):** `position: sticky; top: 0; z-index: 40`, `min-height: 60–64px`, `background: var(--thn-brand)`, `box-shadow: inset 0 -3px 0 var(--thn-gold), 0 8px 20px -16px rgba(13,33,80,.45)`. Left circular emblem badge (`.thn-brand-badge`: `84px` mobile → `112px` desktop, `4–5px` white border, `margin-bottom: -24px / -30px` overhang). Right primary menu with `250px` rounded-bottom (`0 0 16px 16px`) dropdowns and `46×46px` mobile drawer toggle below `1060px`.
- **Hero Carousel + 4-Card Facts Overlap:** Full-bleed dark-navy grid hero (`min-height: 500px` mobile → `min(82vh, 660px)` desktop) with directional navy scrim (`90deg` left / `270deg` right), gold kicker pill, width-expanding gold active dot (`41px`), overlapped at the base (`margin-top: clamp(-52px, -4.5vw, -36px)`) by 4 Quick Facts cards rotating top borders (`Gold → Navy → Crimson → Brand-Mid`), corner seal radials, and `-6deg` rotated icon tiles.
- **Portal Content Rhythm:** Notice Board (`.thn-board`, `5px` top accent + dashed header + `Mới nhất` gold badge) · Public Document Table (`.thn-doc-table` `1fr 110px` CSS grid & `.thn-file-row` folded badges) · Asymmetric News (`1.25fr 1fr 1fr` lead card spanning 2 rows) · Boarding Meal Menu (`2fr 1fr`) · Tabbed Activities (`WAI-ARIA` pill bar + 4-card row) · Media Mosaic (`1.6fr 1fr` + crimson `44px` play buttons) · External Links + Live Visit Counter (`1.65fr 1fr`) · Ceremonial Deep-Navy Footer (`4px` gold top rule + repeating dashed gold bar + concentric radial rings + `48px` gold back-to-top button).

> *Full markup and interaction details live in [`references/layout-and-navigation.md`](./references/layout-and-navigation.md) and [`references/components-and-sections.md`](./references/components-and-sections.md).*

---

## 5. Radii, Elevation, Motion & Mobile-First Breakpoints

- **Strict 4-Token Radius Ladder:** `--thn-r-pill: 999px` (buttons, kickers, chips, tabs, pagination) · `--thn-r-input: 10px` (inputs, nav links, compact thumbs) · `--thn-r-card: 16px` (cards, doc tables, dropdowns) · `--thn-r-panel: 24px` (notice boards, featured notices, contact panels, link cards, visit widget).
- **Elevation & Easing:** `--thn-shadow: 0 1px 2px rgba(15, 31, 61, .06), 0 14px 34px -20px rgba(var(--thn-brand-rgb), .35)` · Hover lift `translateY(-4px)` with `--thn-ease: cubic-bezier(0.16, 1, 0.3, 1)` (`0.2s` color/border, `0.3s` card lift, `0.5s` image `scale(1.05)`). Respect `@media (prefers-reduced-motion: reduce)` unconditionally.
- **Z-Index Layers:** Overhanging crest `2` · Hero content `2` · Slider arrows/dots `5` · Dropdown submenu `5` · Back-to-top `30` · Sticky header `40` · Lightbox `<dialog>` `90` · Skip link `100`.
- **Mobile-First Breakpoint Ladder (`min-width`, `320px` → `1920px+`):**
  - **Base (`0–479px` Phone):** `1fr` stacking, `calc(100% - 32px)` wrap, `84px` logo badge, static active hero slide (arrows hidden), full-bleed horizontal-scroll tabs/chips, `120px 1fr` compact secondary news rows, 1-col document rows (`.thn-doc-th` hidden), `44px+` touch targets, `16px` inputs.
  - **`>= 480px` (Large Phone):** 2-col link logos, 2-col facts optional on phablet (`>= 640px`).
  - **`>= 640px` (Tablet Portrait):** `calc(100% - 48px)` wrap, 2-col facts/news/cards/footer/albums, carousel slides transition smoothly with arrows, 2-col `1fr 110px` document table headers appear, centered pill tabs wrap.
  - **`>= 900px` (Tablet Landscape):** 2-col `single-grid` (`minmax(0,1fr) 340px`), `page-grid` (`280px minmax(0,1fr)`), `contact-panel`, `media-grid`, `meal-grid`, 3-col contact form & album grid, 2-col news archive.
  - **`>= 1060px` (Desktop Nav Threshold):** Desktop horizontal navbar replaces mobile drawer, `112px` overhanging crest badge, 4-col facts/activities/facilities/awards, `1.25fr 1fr 1fr` asymmetric lead news, 4-col footer, `1.65fr 1fr` links+visits, 12-col values + center photo art, horizontal org-chart split & timeline.
  - **`>= 1280px` / `>= 1536px` (Wide & Ultrawide):** `1240px` wrapper stays cleanly centered with generous notebook grid margins; optional subtle desktop hand-drawn accents appear at `>= 1360px` without crowding content.

---

## 6. Do's & Don'ts (Anti-Patterns & Guardrails)

### Do's
- **DO** use `tokens.css` (`--thn-*`) and native `rem` + `clamp()` typography with `Be Vietnam Pro` (`400/600/700`).
- **DO** pair every `--thn-gold` (`#f2b632`) background with `--thn-brand-deep` (`#0d2150`) ink (`8.52:1` AAA).
- **DO** keep `3px solid var(--thn-gold); outline-offset: 3px` `:focus-visible` outlines and `.thn-skip-link` active on every page.
- **DO** provide the `.thn-is-logo` crest fallback whenever an editorial photo fails to load or is unset.
- **DO** apply `min-width: 0` on grid text columns and `overflow-wrap: anywhere` on long Vietnamese document titles/filenames so download buttons never overflow.

### Don'ts
- **DON'T** emit `html { zoom: .8 }` (breaks Firefox layout, blurs `1px` borders, snaps abruptly at `1060px`).
- **DON'T** put `#ffffff` white text or white icons on `#f2b632` gold (`1.82:1` contrast failure).
- **DON'T** use raw Unicode emojis in navigation, facts, contact lists, or badges; render crisp SVG icons only.
- **DON'T** apply dark-mode full-page surfaces, neon glows, heavy glassmorphism, comic/kindergarten fonts, or `font-weight: 800/900`.
- **DON'T** let horizontal tabs, long URLs, or wide tables trigger horizontal page scroll (`overflow-x: clip` on `body` + local horizontal scroll only inside `.thn-tab-list` / `.thn-chips`).

---

## 7. Agent Prompt Guide

- **School Front Page:** *"Build a Vietnamese Primary School home page using `tieu-hoc-navy-ui` (`DESIGN.md` + `references/layout-and-navigation.md` + `references/components-and-sections.md`): 2-tier white topbar + sticky navy navbar with overhanging circular crest, hero carousel with directional navy scrim and gold CTA, 4-card overlapping quick facts strip, notice board with `Mới nhất` gold badge, asymmetric `1.25fr 1fr 1fr` news grid, WAI-ARIA tabbed activities, album mosaic + video list, external links + live visit counter, and ceremonial deep-navy footer on `#f8fafe` dashed notebook paper."*
- **Public Disclosures & Notices Portal:** *"Build a `Văn bản công khai` & `Thông báo` portal using `tieu-hoc-navy-ui`: photo page-hero with breadcrumb, horizontal-swipe category filter chips, featured dark-navy notice card with concentric gold arc, `.thn-doc-table` CSS grid with `PDF`/`DOCX`/`PPTX`/`XLSX` folded badges and download buttons, plus sticky right contact sidebar."*
- **Secondary Institutional Portal (`teal` variant):** *"Apply `tieu-hoc-navy-ui` with `data-theme="teal"` (`#0f4c5c` deep teal chrome + matching teal notebook paper grid, keeping crimson `#c62828` & gold `#f2b632` ceremonial accents, `Be Vietnam Pro` typography, native `rem`/`clamp()` without `zoom`, and mobile-first responsive drawer)."*
