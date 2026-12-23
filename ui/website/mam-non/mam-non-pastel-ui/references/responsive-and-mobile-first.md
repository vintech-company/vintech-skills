# Responsive Architecture & Mobile-First Guide (`mam-non-pastel-ui`)

> Load this reference for every multi-device kindergarten portal. Parents browse school announcements, menus, and photos predominantly on smartphones (`360px–430px`), while teachers and administrators inspect notices on tablets (`768px–1024px`) and desktops (`1280px–1920px+`).

---

## 1. Canonical Mobile-First Breakpoint Ladder

Write base CSS for **`320px–639px` (Mobile Portrait)** first, then progressively enhance upward with `@media (min-width: ...)`:

| Tier | Min-Width | Target Devices | Core Layout & Component Behavior |
|---|---|---|---|
| **Base (`xs`)** | `0px` (`320px+`) | Small & Standard Phones (`320–479px`) | `1fr` cards/programs/footer, `2×2` photo collage, `70px` sticky header with `46×46px` burger drawer, condensed topbar (hotline + theme/login), `85%` peek swipe carousel (side arrows hidden), `38–54px` corner stickers, horizontally scrollable `.mnp-table-scroll` nutrition menu, `0px` horizontal page overflow. |
| **Large Phone (`xs+`)** | `480px` | Large Phones / Landscape (`480–639px`) | CTA button pairs sit side-by-side cleanly, wider touch pills, `2-col` compact stats when appropriate. |
| **Small Tablet (`sm`)** | `640px` | Portrait Tablets & Phablets (`640–899px`) | Full topbar (address + phone + email visible), `56px` crest logo + school slogan visible, `78px` sticky header, `2-col` program/news/contact/footer grids, horizontal CTA banner (`justify-content: space-between`), carousel arrows appear (`2` visible cards), highlight grid `2×2` (odd last card spans full width at `2:1`). |
| **Tablet Landscape (`md`)** | `900px` | iPad Landscape & Small Laptops (`900–1100px`) | Hero enters `1.05fr / 0.95fr` 2-col split, `3-col` program & news grids, `4-col` values & photo gallery, `4-col` wave footer (`1.4fr 1fr 1fr 1fr`), article+sidebar `minmax(0, 1fr) 320px`, care tab panel splits `1fr 1fr`, leadership Principal card enters horizontal row. |
| **Desktop Nav (`lg`)** | `1101px` | Laptops & Desktop Monitors (`1101–1279px`) | Burger button hides; inline horizontal pill nav appears inside `min(1320px, 96%)` header; hover/focus dropdowns activate with last-4 right-alignment (`left: auto; right: 0`) and left-opening level-3 menus. |
| **Wide Desktop (`xl`)** | `1280px` | Standard & Wide Desktops (`1280–1535px`) | Botanical margin stickers expand from subtle corner accents to full storybook scale (`100×82px` songbird, `90×135px` wildflowers) anchored at `max(8px, calc((100% - 1420px) / 2))` outside the `1180px` content column. |
| **Ultrawide (`2xl`)** | `1536px+` | 2K / 4K / Ultrawide (`1920px+`) | Content stays anchored at `max-width: 1180px`, desktop header caps at `1320px`, botanical stickers frame the outer `1420px` orbit, prose caps at `820px` so line lengths remain comfortable (`~65–75ch`). |

---

## 2. Touch Target & Mobile Ergonomics Standard (`>= 44×44px`)

Parents frequently hold a child in one arm and browse with one thumb. Enforce comfortable hit boxes across every interactive primitive:

| Control | Mobile Size (`< 640px`) | Desktop Size (`>= 1101px`) | Implementation Note |
|---|---|---|---|
| **Mobile Burger Toggle** | `46×46px` (`flex-shrink: 0`) | Hidden | Circular `--mnp-primary-soft` hit target; never shrinks under long school names. |
| **Primary / Ghost Buttons** | `min-height: 44px` | `min-height: 44px` | Full pill `border-radius: 999px`; wrap gracefully in `.mnp-hero-actions`. |
| **Hero Slider Dots** | `44×44px` outer button | `44×44px` outer button | Visual `10px / 28px` pill lives on `::before` so hit box stays generous. |
| **ARIA Tabs & Filter Pills** | `min-height: 44px` | `min-height: 44px` | `display: inline-flex; align-items: center; gap: 0.5rem`. |
| **Pagination Pills** | `min-width: 44px; min-height: 44px` | `min-width: 44px; min-height: 44px` | Never tiny `24px` numbered text links. |
| **Contact Phone / Email Pills** | `min-height: 44px` (`40px` dense list) | `min-height: 44px` | White rounded pill chips inside pastel contact cards. |
| **Lightbox Close & Back-to-Top** | `44×44px` / `46×46px` | `44×44px` / `46×46px` | High-contrast white or `--mnp-primary` circle. |
| **Form Inputs (Admissions)** | `min-height: 44px; font-size: 16px` | `min-height: 44px; font-size: 1rem` | `16px` prevents iOS Safari automatic zoom when focusing fields. |

---

## 3. Zero Horizontal Overflow Guardrails

Overflow on `320px–375px` viewports is the #1 bug in decorative kindergarten sites. Enforce all 6 rules:

1. **Root Clip:** Apply `overflow-x: clip;` (never `overflow-x: hidden` on `html`, which breaks `position: sticky` headers!) on `html` and `body`.
2. **Hero & Wave Isolation:** Give `.mnp-hero` and `.mnp-page-hero` `overflow: hidden` so floating `.mnp-blob` circles positioned at `left: -14px` never widen page scroll width.
3. **Grid Children `min-width: 0`:** Set `min-width: 0` on split grid columns (`.mnp-hero-grid > *`, `.mnp-article-wrap > *`, `.mnp-logo`) and `minmax(0, 1fr)` on all CSS grids so long Vietnamese words or unbroken URLs never push columns past `100%`.
4. **Prose & Long Strings:** Set `overflow-wrap: anywhere` on `.mnp-prose`, email links, and PDF attachment lists.
5. **Nutrition & Schedule Tables:** Wrap every `<table>` inside `.mnp-table-scroll` (`width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch;`) instead of letting tables stretch the viewport.
6. **Desktop Dropdown Right-Anchor:** Anchor the last 4 top-level dropdowns to `right: 0` (`>= 1101px`) so hidden `visibility: hidden` submenus never trigger horizontal scrollbars on `1101px–1366px` laptops.

---

## 4. Botanical Sticker Scaling Strategy

Decorative stickers must enhance wide canvases without cluttering `320px–390px` phones:

```css
/* Base mobile: compact corner accent safely behind content */
.mnp-section::before {
  width: 48px;
  height: 38px;
  top: 6px;
  left: 2%;
  z-index: -1;
  pointer-events: none;
  opacity: 0.72;
}
.mnp-section::after {
  width: 36px;
  height: 46px;
  right: 2%;
  bottom: 4px;
  z-index: -1;
  pointer-events: none;
  opacity: 0.72;
}

/* >= 1280px: wide margins hold full storybook scale beside the 1180px container */
@media (min-width: 1280px) {
  .mnp-section::before {
    top: 38px;
    left: max(8px, calc((100% - 1420px) / 2));
    width: 100px;
    height: 82px;
    opacity: 0.95;
  }
  .mnp-section::after {
    right: max(8px, calc((100% - 1420px) / 2));
    bottom: 14px;
    width: 90px;
    height: 135px;
    opacity: 0.95;
  }
}
```

---

## 5. Multi-Viewport Verification Matrix

Before shipping any `mam-non-pastel-ui` site, verify these 6 widths:

| Width | Check |
|---|---|
| **`320px`** | Zero horizontal overflow, burger button stays `46px`, hero title wraps cleanly (`clamp(1.95rem, ...)`), nutrition table scrolls inside `.mnp-table-scroll`. |
| **`375px`** | Carousel shows `85%` card + peek, 6-color program cards stack cleanly in `1fr`, tap targets `>= 44px`. |
| **`640px`** | Topbar reveals address, logo reveals slogan, program/news/footer enter `2 cols`, CTA aligns horizontally. |
| **`900px`** | Hero splits `1.05fr / 0.95fr`, programs enter `3 cols`, footer enters `4 cols`, article sidebar docks right. |
| **`1280px`** | Inline nav fits inside `1320px` header, botanical stickers expand cleanly in outer margins, last-4 dropdowns align right without overflow. |
| **`1920px`** | Content stays centered at `1180px`, waves span edge-to-edge smoothly without gaps, contrast & readability hold across both Rose and Botanical themes. |
