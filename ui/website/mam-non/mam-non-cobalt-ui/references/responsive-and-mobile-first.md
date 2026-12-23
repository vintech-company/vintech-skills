# Responsive Architecture & Mobile-First Guide (`mam-non-cobalt-ui`)

> Load this reference for every multi-device or mobile-first kindergarten website. `mam-non-cobalt-ui` builds **mobile-first (`min-width`)** from `320px` upward to `1920px+` with zero legacy `zoom` hacks, comfortable parent-friendly touch targets, and strict `0px` horizontal overflow.

---

## 1. Eliminating Legacy `zoom` Hacks

Legacy desktop-first templates sometimes applied `html { zoom: .9 }` on viewports `> 640px` and inflated every pixel size by `~1.11×` (`18.36px`, `15.12px`, `34.56px`, `56.16px`). That approach creates three production bugs:
1. Inconsistent rendering and subpixel font blur between Chromium, Safari, and Firefox.
2. Broken `rem`, `vh`, `vw`, and `position: sticky` coordinate math.
3. Jarring visual scale jumps when crossing the `640px` media query.

**Canonical Rule in `mam-non-cobalt-ui`:** Never use CSS `zoom`. Author clean native sizes on a standard `1rem = 16px` scale (`16px` mobile body -> `16.5px` desktop body, `clamp()` fluid headings, `44px+` touch controls).

---

## 2. Seven-Tier Mobile-First Breakpoint Ladder (`320px -> 1920px+`)

Write base rules for **`320px–479px` (Mobile Portrait)** first, then layer `@media (min-width: ...)` enhancements upward:

| Tier | Min-Width | Target Devices | Shell, Typography & Grid Behavior |
|---|---|---|---|
| **Base (`xs`)** | `0px` (`320px+`) | Compact & Standard Phones (`320–479px`) | `16px` gutters, `16px` body, `1fr` stacking everywhere, `54px` header crest + school name, `44×44px` menu toggle -> full-width royal drawer, stacked Hero (visual top, copy + 3 circular dots below), stacked Stats, card-stacked weekly menu, `16px` form inputs (no iOS zoom), `0px` horizontal overflow. |
| **Phablet (`xs+`)** | `480px` | Large Phones (`480–639px`) | Button rows align horizontally (`flex-wrap: wrap`), compact stat/department tiles shift to `2 cols`, hero circular dots breathe cleanly. |
| **Tablet Portrait (`sm`)** | `640px` | Small Tablets & Portrait iPad (`640–767px`) | `24px` gutters, `16.5px` body, Topbar email + phone appear, circular crest grows to `92px` overlapping `-26px`, Stats ribbon shifts to `3 cols` horizontal with vertical rules, Pillar/News/Gallery grids shift to `2 cols`, Weekly Menu switches from mobile cards to full `4-col` table, Teacher carousel reveals `44px` circular prev/next buttons (`2` visible cards). |
| **Tablet (`md`)** | `768px` | iPad & Mid Tablets (`768–899px`) | Footer shifts to `2 cols` (brand full-width across top), Address panel enters `1.3fr / 1fr` split, Teacher carousel shows `3` cards. |
| **Split Desktop (`split`)** | `900px` | Tablet Landscape & Compact Laptops (`900–1023px`) | Hero enters full-bleed overlay composition (3 circular photo dots bottom-left, copy bottom-right, multi-layer wave bottom); Intro, Programs (`5fr / 7fr`), Enrollment (`5fr / 6fr`), Notices (`5fr / 7fr`), Single Post + Sticky Sidebar (`1fr / 320px`), and Contact (`1.25fr / 1fr` with `3-col` underline form row) all enter split layouts. |
| **Desktop (`lg`)** | `1024px` | Standard Laptops (`1024–1279px`) | Full horizontal royal navbar replaces hamburger drawer; circular crest scales to `112px` dipping `-32px`; Program pillars and Teacher carousel display `4` columns; News & Gallery display `3` columns; Navy Footer enters `4-col` (`1.1fr 0.8fr 1.5fr 1.1fr`) grid. |
| **Desktop Wide (`xl`)** | `1280px` | Full HD Monitors (`1280–1535px`) | Full `1440px` container breathing room (`--mnc-wrap`), optional side decorative accents visible without colliding with content. |
| **Ultrawide (`2xl`)** | `1536px+` | 2K / 4K / Ultrawide (`1920px+`) | All content stays centered inside `1440px` (`--mnc-wrap`), feature panels inside `1320px` (`--mnc-wrap-panel`), and long-form reading inside `984px` (`--mnc-wrap-narrow`). Pastel wave bands still span `100%` viewport width cleanly. |

---

## 3. Touch Targets, Safe Areas & Mobile Input Rules

Parents overwhelmingly browse kindergarten websites on phones while commuting or picking up children:

| Control | Mobile (`< 640px` or `pointer: coarse`) | Desktop (`>= 640px` & `pointer: fine`) |
|---|---|---|
| **Header Menu Toggle & Carousel Arrows** | `44×44px` minimum hit box | `44×44px` circular buttons |
| **Mobile Drawer Links** | `min-height: 44px`, full-width `10px` radius rows | Inline links with `8px` vertical padding |
| **Pill CTA Buttons (`.mnc-btn`)** | `min-height: 48px`, `padding: 5px 5px 5px 20px` | `min-height: 50px`, `padding: 5px 5px 5px 24px` |
| **Weekday Menu / Category Pills** | `min-height: 40px`, horizontal swipe scroll (`scrollbar-width: none`) | Wrapped or inline `40px` pills |
| **Underline Inputs & Textarea** | **`font-size: 16px`**, `min-height: 44px` *(blocks iOS Safari focus zoom)* | `16px`, `min-height: 44px` |
| **Sticky Header & Footer Safe Areas** | `padding-top: env(safe-area-inset-top)` / `padding-bottom: env(safe-area-inset-bottom)` | `0px` fallback |

---

## 4. Responsive Patterns for Complex Sections

### 4.1 Weekly Menu Table (`data-label` Mobile Stacking)
- Below `640px`: hide `<thead>`, turn each `<tbody> tr` into a `16px`-radius bordered block (`padding: 14px; margin-bottom: 12px`), and display each `<td>` as a clean vertical or flex row prefixed by `td::before { content: attr(data-label); font-size: 12.5px; font-weight: 700; color: var(--mnc-muted); }`.
- At `>= 640px`: automatically restores the crisp 4-column table grid with zero duplicated HTML.

### 4.2 Circular Portraits, Images & `object-position`
- Always set explicit `width`, `height`, and `aspect-ratio` on cards and portraits to prevent Cumulative Layout Shift (CLS).
- For portraits of teachers and children inside circular frames, default to `object-fit: cover; object-position: 50% 22%` so faces stay framed cleanly rather than getting sliced at the top edge.
- Never let tilted decorative cards or negative-inset dashed rings trigger horizontal page scroll: keep `overflow-x: clip` on `body` and `minmax(0, 1fr)` on every CSS grid track.

### 4.3 Reduced Motion & Performance Guardrails
- Respect `@media (prefers-reduced-motion: reduce)` across both CSS and JavaScript:
  - Disable bobbing hero dots, rotating teacher rings, animated wave `<animate>` paths, scroll-reveal transitions, and hero auto-advance timers.
  - Collapse marquee ticker into a static centered enrollment notice.
  - Switch `scrollTo({ behavior })` from `'smooth'` to `'auto'`.

---

## 5. Mobile-First Utility Grid Cheatsheet (`tokens.css` & Tailwind v4)

| Layout | `tokens.css` Primitive | Tailwind CSS v4 Equivalent |
|---|---|---|
| Standard Container | `.mnc-wrap` | `w-[min(1440px,calc(100%-32px))] sm:w-[min(1440px,calc(100%-48px))] mx-auto` |
| 2-Col Split (`>=640px`) | `.mnc-grid-2` | `grid grid-cols-1 sm:grid-cols-2 gap-4 sm:gap-6` |
| 3-Col News / Gallery | `.mnc-grid-3` | `grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-6` |
| 4-Col Pillars / Teachers | `.mnc-grid-4` | `grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-6` |
| Enrollment Split | `.mnc-enroll-panel` | `grid grid-cols-1 min-[900px]:grid-cols-[5fr_6fr] items-center rounded-[24px]` |
| Contact Split | `.mnc-contact-panel` | `grid grid-cols-1 min-[900px]:grid-cols-[1.25fr_1fr] items-center gap-8 rounded-[24px]` |
