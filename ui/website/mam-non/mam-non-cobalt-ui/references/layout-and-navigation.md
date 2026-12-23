# Layout, Navigation & Section Architecture (`mam-non-cobalt-ui`)

> Load this reference when building page chrome, header/drawer navigation, the hero + stats ribbon, wave-seamed pastel story bands, inner page heroes, or the scalloped navy footer.

---

## 1. Container & Canvas Hierarchy

- **Notebook Paper Backdrop:** `body` paints `#fafbff` (`--mnc-paper`) with a repeating `84×69px` dashed cobalt grid tile (`12–14%` opacity). Keep `overflow-x: clip` (never `overflow-x: hidden`, which breaks `position: sticky` headers and sidebars).
- **Three Canonical Containers:**
  - `.mnc-wrap`: `width: min(1440px, calc(100% - 32px))` on mobile -> `calc(100% - 48px)` at `>= 640px`. Standard width for Header, Hero, Programs, Teachers, News, Gallery, and Footer.
  - `.mnc-wrap--panel`: `min(1320px, calc(100% - 32px))` for wide feature cards like Contact and Enrollment panels.
  - `.mnc-wrap--narrow`: `min(984px, calc(100% - 32px))` for long-form prose articles (`single.php` / `page.php`) and public documents lists.

---

## 2. Topbar + Sticky Royal Header + Overlapping Circular Crest

### 2.1 Info Topbar (`.mnc-topbar`)
- Light `#ffffff` bar (`min-height: 44px`, `border-bottom: 1px solid var(--mnc-line)`).
- Left slot: truncated campus address with cobalt map-pin icon (`flex: 1; min-width: 0; text-overflow: ellipsis`).
- Right slot: email + clickable phone (`display: none` below `640px`, visible at `>= 640px`) + solid royal pill CTA (`.mnc-topbar-pill`, e.g., `"Cổng phụ huynh"` or `"Đăng ký tham quan"`).

### 2.2 Sticky Royal Navigation Bar (`.mnc-header`)
- `position: sticky; top: 0; z-index: 40; background: var(--mnc-header-bg)` (`#3157a4` Cobalt / `#1b6b4d` Emerald), soft bottom shadow `0 8px 20px -16px rgba(25, 43, 82, 0.45)`.
- **Overlapping Circular School Crest (`.mnc-brand-badge`):**
  - Mobile (`< 640px`): sits cleanly inside the `60px` header (`54×54px`, `3px solid #fff`), paired with visible short school title `.mnc-brand-name`.
  - Tablet (`>= 640px`): expands to `92×92px` (`4px` border) dipping `-26px` below the navbar (`margin-bottom: -26px`).
  - Desktop (`>= 1024px`): signature `112×112px` circular crest (`5px` white border) dipping `-32px` into the hero—instantly giving the school emblem a friendly medallion silhouette.
- **Desktop Nav Links (`>= 1024px`):**
  - Uppercase `Baloo 2` `14px / 700 / letter-spacing: 0.04em`, white ink (`#ffffff`), gap `clamp(14px, 2vw, 28px)`.
  - Animated `3px` rounded Sun (`#ffd66b`) underline (`scaleX(0) -> scaleX(1)` on hover/active).
  - Active item ink switches to `--mnc-sun` (`#ffd66b`, `4.98:1` on `#3157a4`).
- **Mobile Drawer (`< 1024px`):**
  - Right-aligned `44×44px` menu toggle (`.mnc-nav-toggle`) with `aria-expanded` and `aria-controls="site-nav"`.
  - Full-width drop drawer anchored to `top: 100%` of `.mnc-header` (`background: var(--mnc-header-bg)`, top border `var(--mnc-footer-line)`).
  - Each link is a `44px`-tall tap row (`15.5px`, `border-radius: 10px`), active state indicated by a `3px` left Sun accent bar (`box-shadow: inset 3px 0 0 var(--mnc-sun)`). Close on link click or `Escape` key.

---

## 3. Hero Banner & Asymmetric Stats Ribbon

### 3.1 Playful Hero Architecture
- **Mobile (`< 900px`):** Stacked layout (`background: var(--mnc-header-bg)`) so text never collides with faces in photography:
  1. Top visual stage (`aspect-ratio: 2 / 1`, max-height `380px`).
  2. Centered hero copy below (`Birthstone` script motto in Sun `#ffd66b`, `Baloo 2` `800` uppercase H1 with second line highlighted in `#ffd66b`, concise subtitle, and light/outline CTA pills).
  3. Three circular child/classroom preview dots centered below (`width: 26vw`, center dot raised slightly larger).
- **Desktop (`>= 900px`):** Full-bleed stage (`min-height: clamp(500px, 74dvh, 660px)`) with:
  - Soft bottom royal scrim `linear-gradient(180deg, rgba(25,43,82,0.18), rgba(25,43,82,0.52))` for guaranteed text legibility.
  - Left corner: 3 circular framed photo dots (`136px`, center `162px` elevated `28px`) with `5px solid var(--mnc-sun)` borders and orbiting `2px dashed var(--mnc-sun)` outer rings (`inset: -10px`).
  - Right column (`width: min(580px, 48%)`): centered `Birthstone` eyebrow, bold uppercase H1, concise motto, and pill CTAs.
  - **Layered Multi-Wave Bottom:** 5 stacked translucent `#3157a4` bezier waves (`opacity: 0.12 -> 0.86`) smoothly transitioning into the Stats Ribbon below (static fallback under `prefers-reduced-motion`).
  - **Pre-Designed Banner Slide Mode:** When a slide contains baked-in typography (`data-banner`), add `.mnc-hero--banner` on desktop (`>= 900px`) to fade out `.mnc-hero-copy`, `.mnc-hero-dots`, and overlay waves so baked art stays unobstructed.

### 3.2 Asymmetric Stats Ribbon (`.mnc-stats-panel`)
- Floats directly beneath the Hero, left-indented (`margin-left: max(16px, calc((100vw - 1440px) / 2 - 24px))`), filled with `color-mix(in srgb, var(--mnc-header-bg) 88%, var(--mnc-paper))` and curved on its bottom-left corner (`border-bottom-left-radius: 56px` mobile -> `104px` desktop).
- Houses 3 equal stat items (`1fr` mobile stacked with horizontal rules -> `repeat(3, 1fr)` at `>= 640px` with vertical `1px solid rgba(255,255,255,0.28)` dividers).
- Each stat pairs a `44–48px` white outlined/bold icon with a `Baloo 2` `800` `tabular-nums` figure (`38px–54px`) and crisp bold subtitle.

---

## 4. Wave-Seamed Pastel Story Bands

Kindergarten homepages alternate gentle pastel washes so scrolling feels like turning storybook pages:

| Section Order | Recommended Wash Token | Visual Mood |
|---|---|---|
| 1. Intro / Philosophy | `--mnc-sky-wash` (`rgba(145, 201, 247, 0.25)`) | Open, fresh welcome |
| 2. Programs / Pillars | `--mnc-sun-wash` (`rgba(255, 214, 107, 0.24)`) | Warm creativity & play |
| 3. Core Values & Voices | `--mnc-coral-wash` (`rgba(244, 154, 158, 0.18)`) | Affectionate parent trust |
| 4. Weekly Menu & News | `--mnc-sky-wash` (`rgba(145, 201, 247, 0.25)`) | Clean informational clarity |
| 5. Notices / Announcements | `--mnc-brand-wash` (`rgba(23, 71, 200, 0.08)`) | Official school bulletin |
| 6. Teachers & Team | `--mnc-mint-wash` (`rgba(117, 207, 160, 0.18)`) | Calm, nurturing care |
| 7. Enrollment Banner | Gradient `#bfe3ff -> #a6d6f7` (`24px` panel) | High-focus registration CTA |
| 8. Contact Form Panel | `--mnc-mint-wash` (`24px` panel) | Friendly inquiry finish |

### Curved SVG Seam Pattern
Apply `.mnc-section-surface` (`position: absolute; inset: 0; z-index: -1; pointer-events: none;`) masked with a gentle `1000×56` cubic bezier wave (`M0 24 C180 52 300 52 500 28 S820 4 1000 24`) plus a `1.5px` cobalt seam hairline (`stroke-opacity: 0.22`). Pull adjacent pastel bands together by `margin-top: calc(-1 * clamp(24px, 4vw, 56px))` so waves interlock without white gaps while preserving crisp illustrations at `z-index: 1`.

---

## 5. Inner Page Hero & Breadcrumbs

For secondary pages (`Giới thiệu`, `Chương trình`, `Thực đơn`, `Tin tức`, `Thông báo`, `Thư viện`, `Liên hệ`):
- `min-height: 210px` mobile -> `260px` desktop, full-bleed school photo behind a directional navy wash (`linear-gradient(100deg, rgba(25,43,82,0.62) 20%, rgba(25,43,82,0.22))`).
- Decorative white (`40%`) and Sun (`80%`) concentric rings anchored top-right and bottom-right.
- Uppercase `Baloo 2` `800` `h1` (`clamp(28px, 4.2vw, 52px)`, `#ffffff`) above a breadcrumb strip (`Trang chủ / Chuyên mục`) with `--mnc-sun-soft` ancestor links and bold white current page label (`aria-current="page"`).

---

## 6. Navy Footer (`#29477f`) & Pin Back-to-Top

- **Scalloped Top Edge:** `30px` repeating SVG scallop (`#fff5d6`) overlaid along the top edge of `.mnc-footer`, giving a playful paper-cut transition out of the marquee or page body.
- **Responsive 4-Column Grid:**
  - `< 768px`: `1fr` vertical stack.
  - `768px–1023px`: `1fr 1fr` with `.mnc-footer-brand` spanning `1 / -1`.
  - `>= 1024px`: `1.1fr 0.8fr 1.5fr 1.1fr` (Circular `144px` crest + `Birthstone` motto | Quick links | Campus addresses, phone, hours with `#ffd66b` icons | Enrollment blurb + `.mnc-btn--light` CTA + circular social icons).
- **Bottom Rule:** `border-top: 1px solid rgba(255, 255, 255, 0.18)`, centered copyright line (`--mnc-footer-ink`).
- **Teardrop Pin Back-to-Top (`.mnc-to-top`):** Fixed bottom-right (`48×58px`), shaped like a yellow map pin (`#ffd66b` with `--mnc-brand-deep` upward arrow centered at `top: 59%`), toggling visible via `IntersectionObserver` after scrolling `400px` and inverting to Cobalt (`#1747c8`) with white arrow on hover.
