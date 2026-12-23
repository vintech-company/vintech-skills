---
name: mam-non-pastel-ui
version: "2.0"
theme_default: rose
theme_variants: [rose, botanical]
primary_text_rose: "#c2306b"
accent_decor_rose: "#ec4d8b"
primary_text_botanical: "#1f7a45"
accent_decor_botanical: "#2a8450"
accent_butter_botanical: "#f7d85c"
ink_rose: "#3a2e48"
muted_rose: "#76698a"
surface_cream_rose: "#fffaf7"
surface_blush_rose: "#fff3f7"
ink_botanical: "#34443a"
muted_botanical: "#62725f"
surface_ivory_botanical: "#fbfdf6"
surface_butter_botanical: "#fff9e0"
surface_mint_botanical: "#e9f6e2"
font_sans: "Be Vietnam Pro"
font_weights: [400, 500, 600, 700]
radii: { xs: "6px", sm: "14px", md: "18px", card: "24px", cta: "32px", pill: "999px" }
responsive_strategy: "mobile-first"
breakpoints: { base: "0px", sm: "640px", md: "900px", nav: "1101px", xl: "1280px", ultrawide: "1536px" }
container_max: "1180px"
header_max: "1320px"
---

# Design System Core Specification: Mầm Non Pastel UI (`mam-non-pastel-ui`)

> **Version:** 2.0 (Warm Pastel Rose & Botanical Collage — Progressive Disclosure Architecture)  
> **Deep-Dive References:** [`layout-and-navigation.md`](./references/layout-and-navigation.md) · [`components-and-sections.md`](./references/components-and-sections.md) · [`responsive-and-mobile-first.md`](./references/responsive-and-mobile-first.md) · [`framework-adapters.md`](./references/framework-adapters.md)  
> **Assets:** [`tokens.css`](./tokens.css) · [`preview.html`](./preview.html) · [`scripts/audit_mam_non_pastel_ui.py`](./scripts/audit_mam_non_pastel_ui.py)

---

## 1. Visual Theme & Atmosphere

**Mầm Non Pastel UI** is a **warm, tactile, storybook-inspired kindergarten portal design system** crafted for Vietnamese preschools, childcare centers, and parent-facing institutional websites.

- **Tactile Pastel Collage:** Soft cream (`#fffaf7`) and blush (`#fff3f7`) canvases host generously rounded `24px` paper/pastel cards, `9px`-inset dashed sticker frames, Polaroid photos pinned with tilted washi tape, organic wave dividers, and six cheerful pastel category hues.
- **Hand-Drawn Botanical Charm:** Lightweight inline/CSS SVG wildflowers (daisies, flower, tulip, marigold) and songbirds float gently along wide section margins (`z-index: -1; pointer-events: none`), bringing storybook warmth without ever competing with photography or text.
- **WCAG AA Accessibility Behind Soft Pastels:** Every playful pastel color has a strictly paired AA-compliant ink/button counterpart (`#c2306b` Rose `5.34:1`, `#1f7a45` Botanical `5.35:1`, plum `#3a2e48` `12.18:1`, muted `#76698a` `4.87:1`) so parents and grandparents read effortlessly on bright outdoor mobile screens.
- **Dual Built-In Kindergarten Palettes:**
  1. **Rose Pastel (`:root`, default):** Petal rose `#ec4d8b` / `#c2306b` on warm cream `#fffaf7` and blush `#fff3f7`, anchored by deep plum `#3a2e48` ink and footer.
  2. **Botanical Green (`[data-theme="botanical"]` / `[data-theme="green"]`):** Leaf green `#2a8450` / `#1f7a45` + Butter Yellow `#f7d85c` on meadow ivory `#fbfdf6`, butter wash `#fff9e0`, and mint `#e9f6e2`, anchored by deep forest `#34443a` ink and `#2a5a3c` polka-dotted footer.

---

## 2. Color Palette & WCAG AA Roles

### 2.1 Dual-Theme Core & Surface Tokens

| Token | Rose Pastel (`:root`) | Botanical Green (`[data-theme="botanical"]`) | Contrast & Canonical Role |
|---|---|---|---|
| `--mnp-primary` | `#c2306b` | `#1f7a45` | **WCAG AA text & solid CTA fill** (`5.34:1` / `5.35:1` white; `4.53:1` / `4.74:1` on `--mnp-primary-soft`) |
| `--mnp-accent` | `#ec4d8b` *(3.50:1)* | `#2a8450` *(4.65:1)* | **Decorative accent ONLY** (polka-dot heading underlines, borders, blobs, 404 hero glyph, hover borders) |
| `--mnp-primary-soft` | `#ffe6ef` | `#e3f6e8` | Pastel eyebrow fill, rose/leaf sticker bg, hover pill wash, topbar bg (Rose) |
| `--mnp-btn-hover-bg` | `#a62559` (white text) | `#f7d85c` (`#34443a` text, `7.34:1`) | Primary button hover fill (`Botanical` flips to Butter Yellow!) |
| `--mnp-ink` | `#3a2e48` | `#34443a` | Primary headings & body copy (`12.18:1` on `#fffaf7` / `9.77:1` on `#fff9e0`) |
| `--mnp-muted` | `#76698a` | `#62725f` | Lead text, excerpts, metadata (`4.87:1` / `4.67:1` Rose; `5.01:1` / `4.58:1` Botanical) |
| `--mnp-line` | `#f1e6ee` | `#dcebd6` | Header hairline, dashed card frames, table rules |
| `--mnp-bg` | `#fffaf7` | `#fbfdf6` | Root page canvas & hero bottom wave fill |
| `--mnp-bg-wash` | `#fffaf7` | `#fff9e0` *(Butter wash)* | Standard `<section>` background |
| `--mnp-bg-alt` | `#fff3f7` *(Blush)* | `#e9f6e2` *(Mint)* | Alternating `.mnp-section--alt` background |
| `--mnp-surface` | `#ffffff` | `#ffffff` | Elevated cards, polaroids, dropdowns, modals, nutrition tables |
| `--mnp-footer-bg` | `#3a2e48` | `#2a5a3c` *(+ butter polka dots)* | Deep wave footer canvas |
| `--mnp-footer-ink` | `#eadff0` *(9.80:1)* | `#e8f4e6` *(7.05:1)* | Primary footer links & body text |
| `--mnp-footer-muted` | `#cbbfd7` *(7.19:1)* | `#c3dac5` *(5.39:1)* | Secondary footer brand intro & descriptions |

### 2.2 Strict WCAG AA Text-Safe vs Decorative Rule
- **NEVER** assign `#ec4d8b` (`--mnp-accent` Rose, `3.50:1`) or `#f8b54d` / `#f7d85c` (`--mnp-sun`, `1.79:1`) to body text, links, pill labels, or solid buttons carrying white text.
- **ALWAYS** use `--mnp-primary` (`#c2306b` Rose / `#1f7a45` Botanical) for primary text links, solid buttons, active navigation items, pagination active pills, eyebrows, and date-badge numbers.
- **ALWAYS** use `--mnp-*-text` or `--mnp-ink` inside pastel cards, chips, and circular icon badges (`>= 4.79:1` across every soft tint).

### 2.3 Six-Color Pastel Program & Category Palette

| Hue Slot | Role / Age Group / Category | Rose Decor / Soft / AA Text | Botanical Decor / Soft / AA Text |
|---|---|---|---|
| **1. Rose** | Primary / Nursery 18–24m / Announcements | `#ec4d8b` / `#ffe6ef` / `#c2306b` *(4.53:1)* | `#2a8450` / `#e3f6e8` / `#1f7a45` *(4.74:1)* |
| **2. Green** | Green Campus / Nursery 24–36m / Nature | `#3dae6b` / `#e3f6ea` / `#227947` *(4.79:1)* | `#2f8a5a` / `#e6f7df` / `#1f7a45` *(4.86:1)* |
| **3. Sun** | Nutrition & Routine / Preschool 3–4y / Quotes | `#f8b54d` / `#fff2da` / `#945d05` *(4.96:1)* | `#f7d85c` / `#fff7d1` / `#875900` *(5.63:1)* |
| **4. Sky** | Safe & Friendly / Preschool 4–5y / Focus Ring | `#19a4c6` / `#dcf2f9` / `#0e6f87` *(4.97:1)* | `#2c8574` / `#e0f5ef` / `#1f6a5c` *(5.64:1)* |
| **5. Coral** | Creative & Active / Preschool 5–6y / PDF Badge | `#fc5b4e` / `#ffe5e2` / `#bf2e23` *(4.84:1)* | `#c2474f` / `#ffe9e4` / `#b0363e` *(5.24:1)* |
| **6. Grape** | Gifted & Life Skills / Public Docs / CTA Stop | `#8373ce` / `#ece8fb` / `#5847a8` *(6.07:1)* | `#5e8a22` / `#f0f7da` / `#476b16` *(5.62:1)* |

---

## 3. Typography & Iconography

### 3.1 `Be Vietnam Pro` Scale
- **Font Family:** `'Be Vietnam Pro', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif` — designed natively for crisp Vietnamese stacked diacritics (`ấ, ệ, ữ, ộ`). Load weights **`400;500;600;700`** (self-hosted WOFF2 Vietnamese/Latin subsets or Google Fonts; avoid `800`/`900`).

| Role | Token / Size | Weight | Line Height | Tracking / Color |
|---|---|---:|---:|---|
| Hero Display (`h1` / `.mnp-hero-title`) | `clamp(1.95rem, 4.2vw, 3.15rem)` | `700` | `1.25` | `-0.01em` · `--mnp-ink` |
| Sub-Page Hero `h1` | `clamp(1.7rem, 3.6vw, 2.6rem)` | `700` | `1.25` | `-0.01em` · `--mnp-ink` |
| Section Heading `h2` | `clamp(1.55rem, 3vw, 2.3rem)` | `700` | `1.25` | `-0.01em` · `--mnp-ink` + `64×8px` polka-dot rule |
| CTA Banner Heading | `clamp(1.25rem, 2.6vw, 1.8rem)` | `700` | `1.25` | `--mnp-cta-ink` |
| Card Title `h3` / Brand Name | `1.04rem–1.15rem` | `700` | `1.3` | `--mnp-ink` / `--mnp-primary` |
| Hero Lead / Section Intro | `1.02rem–1.08rem` | `400` | `1.65` | `--mnp-muted` |
| **Canonical Body / Prose** | **`1rem` (`16px`)** | `400` | `1.65–1.75` | `--mnp-ink` (`max-width: 820px` in long prose) |
| Navigation Links / Buttons | `0.9rem–0.96rem` | `600` | `1.2` | `--mnp-ink` / `--mnp-on-primary` |
| Eyebrow Pills / Topbar / Captions | `0.82rem–0.85rem` | `500–600` | `1.35` | `--mnp-primary` / `--mnp-muted` |
| Category Chips / Date Badge Meta | `0.72rem–0.75rem` | `600` | `1.2` | Semantic `--mnp-*-text` |

### 3.2 Iconography Standard
- **Style:** Rounded outlined line SVGs (`viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"`).
- **Sizes:** `1.05em` (`vertical-align: -0.18em`) inline with text · `28px` inside `64–68px` circular `.mnp-icon-badge` (`2px solid var(--sticker-accent)` + `5px solid #fff` double ring) · `48px` for empty/404 illustrations.
- **Hard Rule:** Zero raw Unicode emojis (`🌸`, `📞`, `📍`, `🎨`, `👶`) in production UI chrome — emojis render inconsistently across Windows/Android/iOS.

---

## 4. Botanical Sticker & Collage Decoration Rules

Five lightweight hand-drawn SVG motifs form the signature botanical collage layer:
1. **`sticker-songbird.svg`** (`viewBox="0 0 220 180"`): Soft sky-blue songbird with musical note — placed top-left (`::before`) of sections.
2. **`sticker-flower.svg`** (`viewBox="0 0 160 240"`): Blush wildflower on curved sage stem — bottom-right (`::after`, `nth-of-type(1n)`).
3. **`sticker-daisies.svg`** (`viewBox="0 0 170 240"`): Trio of pastel daisies — bottom-right (`nth-of-type(2n)`).
4. **`sticker-tulip.svg`** (`viewBox="0 0 150 220"`): Peach tulip with slate-blue leaves — bottom-right (`nth-of-type(3n)`).
5. **`sticker-marigold.svg`** (`viewBox="0 0 170 230"`): Terracotta marigold with golden buds — bottom-right (`nth-of-type(4n)`).

**Placement & Safety Rules:**
- Every decorated `<section>` sets `position: relative; isolation: isolate;`.
- Stickers use `position: absolute; z-index: -1; pointer-events: none; aria-hidden="true"` so they NEVER intercept clicks or overlap readable content.
- **Responsive Margin Scaling:** `54×42px` (songbird) / `38×48px` (flower) tucked at `6px` / `2%` corners on mobile; expands to `100×82px` / `90×135px` anchored at `max(8px, calc((100% - 1420px) / 2))` on `>= 1280px` wide screens.
- **Polaroid & Sticker Cards:** Pin featured photography in `.mnp-polaroid` (`#fff`, `24px` radius, rotated `116×28px` `.mnp-polaroid-tape` using `--mnp-sun-soft` + dashed `--mnp-sun` ends); give program/value/contact cards `.mnp-sticker` with `inset: 9px` `1px dashed` inner border at `0.55` opacity.

---

## 5. Core Section & Page Blueprints (At a Glance)

1. **Topbar + Sticky Header:** Pastel topbar (`--mnp-primary-soft` Rose / `--mnp-sun-soft` + `2px dashed --mnp-sun` Botanical) with address, phone, email, optional VI/EN pill, and login link → sticky `78px` translucent header (`rgba(255,255,255,0.94)`, `backdrop-filter: blur(10px)`), circular `56px` crest logo, pill nav (`<= 1100px` collapses into `46px` burger drawer).
2. **Hero Slider:** Pastel 3-stop diagonal wash (`--mnp-primary-soft` → `--mnp-sky-soft` → `--mnp-sun-soft`), `1.05fr / 0.95fr` split, morphing blob photo frame (`42% 58% 55% 45% / 45% 40% 60% 55%`), floating sun & green blobs, `44×44px` controls + Pause button, bottom SVG wave transitioning into `--mnp-bg`.
3. **Core Values & 6-Color Program Cards:** 4 circular `200px` value medallions with `8px` pastel rings OR 6 `.mnp-sticker` age-group cards (Nhà trẻ 18–24T → Mẫu giáo Lớn 5–6T + Năng khiếu) cycling Rose → Green → Sun → Sky → Coral → Grape.
4. **Daily Schedule & Weekly Nutrition Menu:** Accessible ARIA `tablist` pill buttons (`min-height: 44px`) toggling between daily preschool timetable cards and a horizontally scrollable `.mnp-table-scroll` weekly nutrition menu (`Bữa sáng / Phụ sáng / Bữa trưa / Bữa chiều`).
5. **Notices Carousel & Highlight Grid:** Horizontal scroll-snap `.mnp-post-card` track (dashed border, floating date badge, category chip, 3-line clamp) + 12-col square image-overlay highlight cards (dark bottom gradient scrim) paired with pastel sun/green pull-quotes.
6. **Admissions CTA & Deep Wave Footer:** Full-width `32px`-radius CTA banner (`#c2306b → #715fc0` white ink in Rose; `#fff7d1 → #f0f7da → #e0f5ef` forest ink in Botanical) → top SVG wave into deep plum (`#3a2e48`) or forest (`#2a5a3c` + butter dots) 4-column footer + floating `46px` back-to-top button.

> *Full markup, ARIA patterns, and CSS details → [`references/layout-and-navigation.md`](./references/layout-and-navigation.md) & [`references/components-and-sections.md`](./references/components-and-sections.md).*

---

## 6. Layout, Elevation, Motion & Mobile-First Ladder

- **Containers:** Content `min(1180px, 92%)` · Wide Desktop Header `min(1320px, 96%)` · Prose `max-width: 820px` · Botanical Sticker Orbit `1420px`.
- **Warm Shadows:** Soft card `0 4px 16px rgba(58,46,72,0.08)` (Rose) / `rgba(52,68,58,0.08)` (Botanical) · Elevated/Hover `0 14px 34px rgba(214,58,120,0.14)` (Rose) / `rgba(42,132,80,0.12)` (Botanical).
- **Playful Motion (`--mnp-spring: cubic-bezier(0.34, 1.56, 0.64, 1)`):** Buttons spring `translateY(-3px) scale(1.03)`, cards tilt `±0.6deg` on hover, logo tilts `-10deg`, icon badges tilt `-12deg`, ambient stickers float `6s–7s`. **Every animation and transform disables cleanly under `@media (prefers-reduced-motion: reduce)`.**
- **Mobile-First Breakpoint Ladder (`320px → 1920px+`):**
  - **Base (`0–639px`):** `1fr` grids, `2×2` photo collage, `46px` burger drawer, `44px` tap targets, condensed topbar, `85%` peek carousel, `38px` corner stickers.
  - **`>= 640px`:** `2-col` cards/footer, `56px` logo + slogan shown, full topbar address/email, horizontal CTA alignment.
  - **`>= 900px`:** `1.05fr / 0.95fr` hero, `3-col` programs/notices, `4-col` values/photos/footer (`1.4fr 1fr 1fr 1fr`), `minmax(0,1fr) 320px` article sidebar.
  - **`>= 1101px`:** Inline horizontal desktop nav (`1320px` header cap), hover/focus dropdowns with last-4 right-alignment.
  - **`>= 1280px` / `>= 1536px`:** Full `100×82px` & `90×135px` margin botanical stickers, `1180px` content cap preserved cleanly on 2K/4K monitors.

---

## 7. Anti-Patterns (Do's & Don'ts)

### Do's
- **DO** use `--mnp-primary` (`#c2306b` / `#1f7a45`) and `--mnp-*-text` tokens for every readable label and solid button fill.
- **DO** anchor typography to `Be Vietnam Pro` (`400–700`), warm ink (`#3a2e48` / `#34443a`), and warm cream surfaces (`#fffaf7` / `#fbfdf6`).
- **DO** keep all interactive controls `>= 44×44px` on touch devices, include skip links, visible `:focus-visible` rings, and `prefers-reduced-motion` guards.

### Don'ts
- **DON'T** put `#ec4d8b` (`3.50:1`), `#f8b54d` (`1.79:1`), or `#f7d85c` on body text or white-text buttons.
- **DON'T** use harsh pure black (`#000000`), cold corporate gray (`#F1F5F9`), razor-sharp `0px–4px` cards, dark-mode pages, or raw Unicode emojis in UI chrome.
- **DON'T** allow decorative botanical stickers to intercept pointer events, overlap copy on narrow phones, or trigger horizontal scrollbars.
- **DON'T** ship unpaused auto-playing sliders without hover/focus pause AND a visible Pause button.

---

## 8. Agent Prompt Guide

- **Rose Pastel Kindergarten Homepage:** *"Build a Vietnamese Kindergarten homepage with `mam-non-pastel-ui` (read `DESIGN.md` + `references/components-and-sections.md`): warm cream `#fffaf7`, plum ink `#3a2e48`, WCAG AA Rose `#c2306b` buttons/links, `Be Vietnam Pro`, morphing-blob hero slider with bottom wave, 6-color `.mnp-sticker` age-group cards, ARIA daily-schedule + weekly-nutrition tabs, dashed `.mnp-post-card` news grid, Rose-to-Grape CTA, and deep plum wave footer."*
- **Botanical Green Kindergarten Portal:** *"Apply `mam-non-pastel-ui` with `data-theme="botanical"` (`#1f7a45` AA leaf green, `#f7d85c` butter yellow button hover with `#34443a` forest ink, `#fff9e0` butter & `#e9f6e2` mint alternating sections, pastel butter-mint CTA banner, and `#2a5a3c` polka-dot footer)."*
