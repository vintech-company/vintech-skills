# Layout & Navigation Patterns (`mam-non-pastel-ui`)

> Load this reference when building topbars, sticky translucent headers, multi-level dropdown menus, mobile navigation drawers, sub-page heroes with breadcrumbs, category filter bars, article+sidebar templates, or wave footers.

---

## 1. Skip Link & Document Landmark Shell

Every page opens with an accessible keyboard skip link before the topbar and wraps primary content inside `<main id="main">`:

```html
<a class="mnp-skip-link" href="#main">Bỏ qua, tới nội dung</a>
<div class="mnp-topbar">...</div>
<header class="mnp-header" id="header">...</header>
<main id="main">
  <!-- Hero + alternating sections -->
</main>
<footer class="mnp-footer">...</footer>
<button class="mnp-to-top" id="toTop" type="button" aria-label="Lên đầu trang">↑</button>
```

- **Skip Link Geometry:** Hidden off-canvas (`top: -4rem`), snaps into view on `:focus` (`top: 1rem; left: 1rem; background: var(--mnp-ink); color: #ffffff; border-radius: 14px; z-index: 100`).
- **Scroll-to-Top FAB (`.mnp-to-top`):** Fixed `46×46px` circular pill (`right: 20px; bottom: 20px; z-index: 40`), solid `--mnp-primary`, fades in when `window.scrollY > 500`, uses `prefers-reduced-motion`-aware scrolling (`auto` vs `smooth`).

---

## 2. Pastel Info Topbar (`.mnp-topbar`)

Sits above the sticky header (scrolls away naturally so sticky header stays lean).

- **Rose Default:** `background: var(--mnp-primary-soft)` (`#ffe6ef`), no bottom border.
- **Botanical Variant:** `background: var(--mnp-sun-soft)` (`#fff7d1`), `border-bottom: 2px dashed var(--mnp-sun)` (`#f7d85c`).
- **Content Layout:**
  - Left: School address link with `pin` icon (hidden below `640px` when phone + login are present, or wrapped cleanly onto its own `flex-basis: 100%` line if a school has no hotline).
  - Right: Phone link (`tel:`), Email link (`mailto:`), optional `VI / EN` segmented pill toggle (`.mnp-lang-switch`), and Login portal link (`font-weight: 600; color: var(--mnp-primary)`).

```css
.mnp-lang-switch {
  display: inline-flex;
  gap: 1px;
  padding: 2px;
  border: 1px solid var(--mnp-primary-soft);
  border-radius: 999px;
  background: var(--mnp-surface);
}
.mnp-lang-switch button {
  min-width: 2rem;
  min-height: 24px;
  padding: 0 0.45rem;
  border: 0;
  border-radius: 999px;
  background: transparent;
  color: var(--mnp-ink);
  font: inherit;
  font-size: 0.72rem;
  font-weight: 700;
  cursor: pointer;
}
.mnp-lang-switch button[aria-pressed="true"] {
  background: var(--mnp-primary);
  color: var(--mnp-on-primary);
}
```

---

## 3. Sticky Translucent Header & Crest Logo (`.mnp-header`)

- **Surface:** `position: sticky; top: 0; z-index: 50; background: rgba(255, 255, 255, 0.94); backdrop-filter: blur(10px); border-bottom: 1px solid var(--mnp-line);`.
- **Scroll Elevation:** Toggle `.is-scrolled` when `window.scrollY > 10` to reveal `box-shadow: var(--mnp-shadow-sm)`.
- **Height:** `70px` mobile → `78px` at `>= 640px`.
- **Container Width:** Standard `min(1180px, 92%)`, expanding to `min(1320px, 96%)` at `>= 1101px` so 6–8 Vietnamese navigation labels breathe comfortably beside the school crest.
- **Logo Wrapping Discipline:**
  - Circular `.mnp-logo-mark` (`48px` mobile → `56px` tablet+, `3px solid #fff`, `var(--mnp-shadow-sm)`), tilts `rotate(-10deg) scale(1.08)` on hover.
  - Slogan wrapping trick on desktop (`>= 1101px`): set `width: 0; min-width: 100%` on `.mnp-logo-text small` so a long motto wraps strictly inside the width of the school name rather than widening the logo block and squeezing the menu.
  - Below `1101px`: give `.mnp-logo` `min-width: 0; flex-shrink: 1` and keep `.mnp-burger` `flex-shrink: 0` so long Vietnamese school names wrap gracefully without ever crushing the `46×46px` menu toggle.

---

## 4. Multi-Level Desktop Dropdowns & Mobile Drawer

### 4.1 Desktop Inline Navigation (`>= 1101px`)
- Top-level links are pill-shaped (`border-radius: 999px`), active route filled with `var(--mnp-primary)` + `#ffffff` text.
- **Dropdown Panel (`.mnp-sub-menu`):**
  - `min-width: 260px`, `padding: 0.5rem`, `border-radius: 18px`, `background: var(--mnp-surface)`, `box-shadow: var(--mnp-shadow)`.
  - **Invisible Hover Bridge:** Add `.mnp-sub-menu::before { content: ''; position: absolute; left: 0; right: 0; top: -8px; height: 8px; }` so moving the pointer from parent pill across the `6px` vertical gap never closes the submenu.
  - Open on BOTH `:hover` and `:focus-within` so keyboard Tab navigation reaches every child item.
- **Right-Edge Overflow Guard (Critical):**
  - Anchor dropdowns of the **last 4 top-level menu items** to the right edge (`left: auto; right: 0;`) so hidden `visibility: hidden` submenus never widen scroll width past `100vw`.
  - Level-3 nested submenus open to the **left** (`right: calc(100% + 0.4rem); left: auto;`) for the same zero-horizontal-overflow guarantee.

```css
@media (min-width: 1101px) {
  .mnp-menu > li { position: relative; }
  .mnp-sub-menu {
    position: absolute;
    top: calc(100% + 6px);
    left: 0;
    min-width: 260px;
    padding: 0.5rem;
    list-style: none;
    background: var(--mnp-surface);
    border-radius: var(--mnp-radius-md);
    box-shadow: var(--mnp-shadow);
    opacity: 0;
    visibility: hidden;
    transform: translateY(8px);
    transition: opacity 0.2s, transform 0.2s, visibility 0.2s;
  }
  .mnp-sub-menu::before {
    content: '';
    position: absolute;
    left: 0; right: 0; top: -8px; height: 8px;
  }
  .mnp-menu > li:nth-last-child(-n + 4) > .mnp-sub-menu {
    left: auto;
    right: 0;
  }
  .mnp-menu > li:hover > .mnp-sub-menu,
  .mnp-menu > li:focus-within > .mnp-sub-menu {
    opacity: 1;
    visibility: visible;
    transform: none;
  }
  .mnp-sub-menu a {
    border-radius: 12px;
    font-weight: 500;
    white-space: normal;
  }
}
```

### 4.2 Mobile Drawer (`< 1101px`)
- Triggered by circular `46×46px` `.mnp-burger` (`background: var(--mnp-primary-soft)` with three `3px` `--mnp-primary` bars morphing into an `X` when `.is-open`).
- Drawer opens full-width right beneath the sticky header (`max-height: calc(100dvh - 72px); overflow-y: auto;`).
- Nested mobile submenus display inline with left indentation (`padding-left: 1rem`) and a dashed pastel left rail (`border-left: 2px dashed var(--mnp-primary-soft)`).
- **Focus & Keyboard Contract:**
  - Opening the drawer moves focus to the first link inside `.mnp-nav`.
  - Pressing `Escape` closes the drawer and returns focus to `#burger` when focus was inside the menu.

---

## 5. Sub-Page Hero, Breadcrumbs & Category Filter Bars

### 5.1 Sub-Page Hero (`.mnp-page-hero`)
- Uses the exact same 3-stop diagonal pastel gradient (`var(--mnp-hero-bg)`) and bottom SVG wave as the homepage hero, centered with `padding-block: 2.6rem 4.2rem`.
- Breadcrumb (`0.85rem`, `--mnp-muted`, `›` separator) sits directly above the `h1` (`clamp(1.7rem, 3.6vw, 2.6rem)`), followed by an optional short lead paragraph (`max-width: 40em`).

```html
<section class="mnp-page-hero">
  <div class="mnp-container">
    <nav class="mnp-breadcrumb" aria-label="Đường dẫn">
      <a href="/">Trang chủ</a>
      <span aria-hidden="true">›</span>
      <a href="/tin-tuc/">Thông tin - Sự kiện</a>
    </nav>
    <h1>Hoạt động của bé</h1>
    <p>Ghi lại những khoảnh khắc học mà chơi đáng yêu tại Trường Mầm non Hoa Hồng.</p>
  </div>
  <svg class="mnp-wave" viewBox="0 0 1440 60" preserveAspectRatio="none" aria-hidden="true">
    <path d="M0 40c160-30 320-30 480-10s320 30 480 10 320-30 480-20V60H0z"/>
  </svg>
</section>
```

### 5.2 Primary & Secondary Category Filter Bars
- Primary pill row (`.mnp-filter-bar`): centered flex-wrap pills (`min-height: 44px; padding: 0.5rem 1.15rem; border: 2px solid var(--mnp-primary-soft); border-radius: 999px; background: #fff`). Active item (`aria-current="page"`) fills with `--mnp-primary` + `#ffffff`.
- Secondary sub-category bar (`.mnp-filter-bar--sub`): fits tightly beneath the primary row (`margin-top: -1.4rem`) inside a soft `--mnp-primary-soft` rounded capsule (`border-radius: 24px; padding: 0.5rem`) with smaller `40px` white sub-pills.
- Pagination (`.mnp-pagination`): `min-width: 44px; min-height: 44px` circular pills (`background: #fff; box-shadow: var(--mnp-shadow-sm)`), active page solid `--mnp-primary` with white bold numeral.

---

## 6. Two-Column Article + Sidebar Layout

- **Base (`< 900px`):** Single column (`1fr`) with article above sidebar widgets.
- **Desktop (`>= 900px`):** `display: grid; grid-template-columns: minmax(0, 1fr) 320px; gap: clamp(1.5rem, 4vw, 2.6rem); align-items: start;`.
- **Main Article Card:** `padding: clamp(1.3rem, 3.5vw, 2.4rem); border-radius: 24px; background: #fff; box-shadow: var(--mnp-shadow-sm);` with category chip + `<time>` metadata row, `.mnp-prose` typography (`1.02rem / 1.75`, `overflow-wrap: anywhere`), dashed top-bordered prev/next post links.
- **Sidebar Boxes (`.mnp-side-box`):** Stacked white `24px` cards for metadata `<dl>`, 72×72px thumbnail recent post list, and a soft gradient support CTA box (`linear-gradient(150deg, var(--mnp-primary-soft), var(--mnp-sun-soft))`).

---

## 7. Deep Wave Footer (`.mnp-footer`)

- Topped by a `50px`-tall seamless upward SVG wave (`top: -49px; fill: var(--mnp-footer-bg)`):
  ```html
  <svg class="mnp-footer-wave" viewBox="0 0 1440 60" preserveAspectRatio="none" aria-hidden="true">
    <path d="M0 30c120 20 240 30 360 20S600 10 720 20s240 30 360 25 240-25 360-20V60H0z"/>
  </svg>
  ```
- **Grid Progression:** `1fr` (`< 640px`) → `repeat(2, 1fr)` (`>= 640px`) → `1.4fr 1fr 1fr 1fr` (`>= 900px`).
- **Four Canonical Columns:**
  1. **Brand Column:** Crest logo + white school title + short philosophy paragraph + translucent pill social links (`background: rgba(255,255,255,0.1); border-radius: 999px`).
  2. **Multi-Campus Contact Column:** Campus title bold white, address with `pin` icon, inline `/` separated clickable phone numbers, and clickable email.
  3. **Quick Links Column:** Top-level portal navigation links.
  4. **Education Links / Working Hours Column:** Admissions hours, parent portal links, or municipal education portal links.
- **Theme Behavior:** Rose theme renders deep plum `#3a2e48` with `#eadff0` ink (`9.80:1`); Botanical theme renders deep forest `#2a5a3c` with `#e8f4e6` ink (`7.05:1`) plus subtle scattered golden `--mnp-sun` radial-gradient dots (`opacity: 0.55`).
