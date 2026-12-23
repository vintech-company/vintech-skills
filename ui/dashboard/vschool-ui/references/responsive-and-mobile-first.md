# Responsive Architecture & Mobile-First Guide (`vschool-ui`)

> Load this reference for every multi-device or mobile-first project. Vschool UI builds **mobile-first (`min-width`)** from `320px` upward while preserving desktop Excel-Dense productivity (`26px` rows) on pointer-fine screens and scaling cleanly up to `1920px+` ultrawide monitors.

---

## 1. Canonical Mobile-First Breakpoint Ladder

Write base CSS for **`320px–479px` (Mobile Portrait)** first, then progressively enhance upward with `@media (min-width: ...)`:

| Tier | Token / Tailwind | Min-Width | Target Devices | Core Shell & Grid Behavior |
|---|---|---|---|---|
| **Base (`xs`)** | `default` | `0px` (`320px+`) | Small & Standard Phones (`320–479px`) | Single-column (`1fr`), hidden persistent sidebar + `52px` AppBar with `44×44px` hamburger → `236px` overlay drawer, stacked filters, bottom-sheet modals, `40–44px` touch targets, `0px` horizontal page overflow. |
| **SM-Phone (`xs+`)** | `480px` | `480px` | Large Phones / Landscape (`480–599px`) | Staff summary cards → `2 cols`, modal footer buttons sit side-by-side (`flex-direction: row`), wider search inputs. |
| **Tablet Portrait (`sm`)** | `sm` / `600px–640px` | `600px` (shell) / `640px` (content) | Small Tablets & Portrait iPad (`600–767px`) | Persistent sidebar rail appears (`60px` collapsed default on tablets; expandable to `236px`), AppBar returns to compact `46px`, 4-col KPI → `2 cols`, Donut switches to 2-col (`minmax(165px, 44%) 1fr`), 4-col progress tile grid enabled, vertical forms → `2 cols`. |
| **Tablet Landscape (`md`)** | `md` / `768px–900px` | `768px` / `900px` | iPad Landscape & Netbooks (`768–1023px`) | Warning banner switches to single horizontal row (`>=900px`), filter toolbars align left/right inline, modals center cleanly (`border-radius: 15px`, `max-width: 92vw`), standard desktop `32px` control height. |
| **Desktop (`lg`)** | `lg` / `1024px–1150px` | `1024px` / `1100px` | Standard Laptops & Monitors (`1024–1279px`) | Sidebar defaults to `236px` expanded (auto-collapses to `60px` on detail/report hubs), Dashboard charts → asymmetric `7fr / 5fr` (`>=1024px`), KPI grid → `4 cols` & Reports Hub split `225px + 1fr` (`>=1100px`), Master-Preview split `1.4fr / 0.9fr` (`>=1150px`). |
| **Desktop Wide (`xl`)** | `xl` / `1280px` | `1280px` | Full Desktop (`1280–1535px`) | 5-col accounting KPI strip (`repeat(5, minmax(150px, 1fr))`), wide operational modals (`1200–1380px`), full horizontal breathing room for 10–14 column Mode A tables without scroll. |
| **Ultrawide (`2xl`)** | `2xl` / `1536px+` | `1536px` / `1920px+` | 2K / 4K / Ultrawide Monitors | Analytical dashboards, config pages, and single-entity forms cap width via `.vs-container-analytical` (`max-width: 1680px; margin: 0 auto`) so KPI cards & charts never over-stretch; wide accounting matrices & Excel tables stay `100%` fluid via `.vs-container-fluid`. |

---

## 2. Dual-Density Touch vs Desktop Pointer Adaptation

Excel-dense `26px` rows and `22px` row buttons excel with a mouse (`pointer: fine`) but cause mis-taps on phones (`pointer: coarse`). Solve this cleanly without sacrificing desktop density:

| Control | Mobile / Touch (`<640px` or `pointer: coarse`) | Desktop (`>=640px` & `pointer: fine`) |
|---|---|---|
| **AppBar Height** | `52px` (+ `env(safe-area-inset-top)`) | `46px` |
| **Icon Triggers (Hamburger, Avatar, Close)** | `44×44px` hit box (`.vs-touch-target`) | `30–34px` compact |
| **Inputs, Selects, Primary Buttons** | `min-height: 40px`, `font-size: 14–16px` *(prevents iOS Safari auto-zoom on focus!)* | `height: 32px`, `font-size: 13–14px` |
| **In-Table Row Buttons** | `min-height: 32px; padding: 0 10px` | `height: 22px; padding: 0 6px` |
| **Sidebar Drawer Nav Items** | `min-height: 42px` inside `236px` mobile overlay drawer | `min-height: 34px` |
| **Pagination Controls** | Compact mobile (`Prev` · `Trang 1 / 15` · `Next`, `34px` height) | Full `26×26px` page strip + page-size select |
| **Attendance Day Toggle Cell** | `34×34px` tap target | `28×28px` compact matrix cell |

> **iOS Auto-Zoom Rule:** On `< 640px` touch devices, set `font-size: 16px` on `<input>`, `<select>`, and `<textarea>` (or `14px` if acceptable in WebViews) so iOS Safari never unexpectedly zooms the viewport when focusing search or filter fields.

---

## 3. Two Canonical Mobile Table Strategies

Operational tables MUST never cause horizontal page overflow (`document.documentElement.scrollWidth <= window.innerWidth` at every viewport from `320px` to `1920px+`). Choose the pattern that matches the table's task:

### Strategy A: Sticky-Column Horizontal Scroll Sheet (`.vs-table-scroll`)
**Use for:** Financial ledgers, attendance matrices, fee breakdown sheets, and multi-column accounting comparisons where column alignment matters.
- Wrap `<table>` inside `.vs-table-scroll` (`width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch;`).
- Pin the identity column (`STT` or `Học sinh`) with `position: sticky; left: 0; z-index: 2; background: inherit;` + trailing scroll edge shadow (`var(--vs-shadow-sticky-left)`).
- Keep a crisp horizontal scroll hint on mobile (either visible `6px` thumb or subtle gradient fade on right edge).

### Strategy B: Mobile-First Stacked Card Table (`.vs-table-responsive-cards`)
**Use for:** CRUD lists (Students, Receipts, Accounts, Classes, Schools, Notifications) used by teachers, parents, or admins on phones.
- Add `data-label="<Column Header>"` to each `<td>` in standard Mode A HTML table markup.
- **Below `640px`:**
  - `<thead>` hides visually (`display: none`).
  - Each `<tbody> tr` becomes a crisp bordered `#FFFFFF` card (`display: block; border: 1px solid #D9D9D9; border-radius: 8px; margin-bottom: 8px; padding: 8px 10px; box-shadow: 0 1px 2px rgba(0,0,0,0.04)`).
  - Each `<td>` renders as a `display: flex; justify-content: space-between; align-items: center; gap: 10px; padding: 4px 0; border: none; border-bottom: 1px dashed #F0F0F0; white-space: normal;` with `td::before { content: attr(data-label); font-size: 12px; font-weight: 600; color: #64748B; flex-shrink: 0; }`.
  - Group rows (`.vs-row-group`) stay full-width `#EFF6FF` section headers (`border-radius: 6px; padding: 6px 10px; margin: 10px 0 6px`).
  - Summary `tfoot` row (`.vs-row-summary`) renders as a `#FEF9C3` sticky/footer summary card (`border: 1px solid #CBD5E1; border-radius: 8px; padding: 8px 10px`).
  - Action cell (`.vs-td-actions`) drops the bottom border, spans full width (`padding-top: 8px; justify-content: flex-end; gap: 8px`), and renders `32px`-tall touch-friendly buttons.
- **At `>= 640px`:** Automatically reverts to the exact canonical Mode A Excel-Dense `28px/26px` gridlined table with zero duplicate DOM markup!

---

## 4. Component-by-Component Mobile-First Behavior

### 4.1 App Shell, Mobile Drawer & Safe Areas
- **Mobile (`< 600px`):**
  - AppBar: `min-height: 52px; padding: env(safe-area-inset-top) 8px 0 8px`. Show `44×44px` hamburger button on left, truncated page title (`flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap`), compact right controls (hide text labels inside theme switcher pills, keep color dots + `30px` avatar).
  - Sidebar: slides in from left as a `236px` (`max-width: 82vw`) overlay (`position: fixed; inset: 0 auto 0 0; z-index: 1050`) over a `#00000073` scrim (`z-index: 1040`); locks body scroll while open; closes on backdrop click, Escape key, or route selection.
  - Content padding: `padding: 8px 10px calc(20px + env(safe-area-inset-bottom))` (expands to `12px 16px 24px` at `>= 640px`).
- **Tablet (`600px–1023px`):**
  - Persistent sidebar defaults to **collapsed `60px`** to maximize table/dashboard canvas width; user can still click expand to `236px`.
- **Desktop (`>= 1024px`):**
  - Persistent sidebar defaults to **`236px` expanded** (and auto-collapses to `60px` on detail routes & Reports Hub).

### 4.2 Breadcrumb, Work Period Chip & Sub-Tabs on Mobile
- Breadcrumb wraps cleanly (`margin: 8px 12px`, `font-size: 13px`); on `< 480px`, collapse middle ancestor items to `…` if path depth `>= 3`.
- Work Period Chip stays full visibility (`height: 30px`, `font-size: 12.5px`); wraps onto its own row cleanly without pushing page width.
- Sub-Tabs use horizontal swipe scroll (`overflow-x: auto; scrollbar-width: none; white-space: nowrap; -webkit-overflow-scrolling: touch`) so 4–6 tabs never wrap awkwardly into 2 rows.

### 4.3 Mobile Filter Bars & Collapsible Filter Drawer
- On `< 640px`, filter controls become `width: 100%` (or 2-column CSS grid `grid-template-columns: repeat(2, minmax(0, 1fr))` for short selects like `Khối` + `Lớp` paired above a full-width search bar).
- When a screen has **> 3 filter inputs**, wrap secondary filters inside a collapsible `"Bộ lọc (N)"` toggle button on `< 640px` so the first screen shows the search input, primary CTA, and data rows immediately without pushing tables below the fold.

### 4.4 Modals & Popovers on Mobile (`< 600px`)
- **Bottom-Sheet Modal (`.vs-modal-scrim` + `.vs-modal`):**
  - Scrim aligns items to `flex-end` (`padding: 0`) on `< 600px`.
  - Modal sheet anchors to the bottom: `width: 100%; max-width: 100%; border-radius: 15px 15px 0 0; max-height: 90dvh; padding: 16px 16px calc(16px + env(safe-area-inset-bottom));`.
  - Footer buttons stack or share equal `flex: 1` width (`height: 40px`).
  - At `>= 600px`: centers vertically & horizontally with full `15px` all-corner radius and `24px 32px` padding.
- **Popovers (`ClassProgressSelect`, `QuickFillColumnHeader`):** Clamp width to `min(560px, calc(100vw - 24px))`; tile grid uses `2 cols` on `< 640px` and `4 cols` on `>= 640px`.

### 4.5 Charts, Warning Banners & Toasts Across Screens
- **SVG Bar/Combo Charts:** Wrap SVG in `.vs-table-scroll` (`min-width: 480px` plot when `> 6` bars) so narrow `320px–390px` phones stay crisp instead of squashing X-axis labels together. Rotate labels `-30deg` when `> 8` bars on mobile or `> 14` on desktop.
- **Donut Charts:** Base `< 640px` stacks `176×176px` SVG centered above full-width stacked legend cards; `>= 640px` enters `minmax(165px, 44%) 1fr`.
- **Warning Banners:** Base `< 900px` stacks vertically (`flex-direction: column; align-items: flex-start; gap: 8px`) with wrapped text and full-width or left-aligned CTA; `>= 900px` aligns single horizontal row with ellipsis text.
- **Toasts:** Base `< 600px` uses `width: calc(100vw - 24px); left: 12px; right: 12px; top: calc(8px + env(safe-area-inset-top));` and limits visible stack to **max 2 concurrent toasts** so alerts never obscure mobile modals.

### 4.6 A4 Print Preview on Mobile
- On `< 768px`, scale the `210mm` A4 preview sheet cleanly via CSS `transform: scale(...)` or horizontal scroll inside `.vs-a4-viewport` (`padding: 10px`) with a prominent `"Tải PDF / In"` CTA in the toolbar.

---

## 5. Mobile-First Utility Grid Map (Available in `tokens.css`)

```html
<!-- 1. Responsive Page Wrapper (capped at 1680px on ultrawide for dashboards/forms) -->
<div class="vs-container-analytical">
  <!-- 2. Summary Strip: 1 col (320px) -> 2 cols (480px) -> 4 cols (1024px) -->
  <div class="vs-grid-summary">...</div>

  <!-- 3. Financial KPI Grid: 1 col (320px) -> 2 cols (600px) -> 4 cols (1100px) -->
  <div class="vs-grid-kpi">...</div>

  <!-- 4. Asymmetric Charts Row: 1 col (320px) -> 7fr / 5fr (1024px) -->
  <div class="vs-grid-charts">...</div>

  <!-- 5. Mobile-First Card-to-Table: Cards (<640px) -> Mode A Excel Table (>=640px) -->
  <table class="vs-table-dense vs-table-responsive-cards">
    ...
    <td data-label="Phải thu" class="vs-cell-right">1.850.000 đ</td>
  </table>
</div>
```

### Tailwind CSS Mobile-First Class Cheatsheet
- KPI Grid: `grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-3.5`
- Summary Strip: `grid grid-cols-1 min-[480px]:grid-cols-2 lg:grid-cols-4 gap-2.5 sm:gap-3`
- Charts Split: `grid grid-cols-1 lg:grid-cols-[minmax(0,7fr)_minmax(0,5fr)] gap-3 sm:gap-4`
- Master-Preview Split: `grid grid-cols-1 xl:grid-cols-[minmax(0,1.4fr)_minmax(340px,0.9fr)] gap-4 items-start`
- Form 2-Column Grid: `grid grid-cols-1 sm:grid-cols-2 gap-3.5`
- Page Analytical Container: `w-full max-w-[1680px] mx-auto px-2.5 sm:px-4 pt-2 sm:pt-3 pb-6`
