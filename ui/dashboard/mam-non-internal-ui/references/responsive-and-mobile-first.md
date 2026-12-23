# Responsive Architecture & Mobile-First Guide (`mam-non-internal-ui`)

> Load this reference for every multi-device screen. `mam-non-internal-ui` is engineered **mobile-first (`min-width`)** from `320px` upward: kindergarten teachers frequently record meal counts, attendance, and incident notes one-handed on phones in the classroom, while principals and office staff review monthly summaries on laptops and wide desktop monitors.

---

## 1. Canonical Mobile-First Breakpoint Ladder (`320px → 1920px+`)

Author base styles for **`320px–479px` phones** first, then progressively enhance upward with `@media (min-width: ...)`:

| Tier | Min-Width | Target Devices | Shell, Density & Grid Behavior |
|---|---:|---|---|
| **Base (`xs`)** | `0px` (`320px+`) | Small & Standard Phones (`320–479px`) | Single-column workspace, `16px` horizontal padding, `64px` sticky header (+ safe-area top), fixed 5-slot bottom nav (or slide-over drawer), `44px` touch targets, `16px` (`1rem`) inputs (blocks iOS zoom), `2-col` compact KPI cards, full-width stacked filters, bottom-sheet `<dialog>` modals (`18px 18px 0 0`), `0px` horizontal page overflow. |
| **Phablet (`xs+`)** | `480px` | Large Phones (`480–619px`) | Horizontal modal action footers (`justify-content: flex-end`), `2-col` filter select pairs, wider date labels. |
| **Tablet Portrait (`sm`)** | `620px` | Small Tablets & Portrait iPad (`620–768px`) | Bottom tab bar hides; persistent **`72px` icon rail** appears on left; `24px` workspace padding; `<dialog>` modals center (`18px` all corners, `560px` / `1040px` preview); `ListRow` tags move inline beside action icons; `BulkBar` / `UnsavedToast` drop from `80px` to `24px` bottom offset; pagination totals appear. |
| **Desktop Density (`md+`)** | `769px` | Tablet Landscape & Laptops (`769–1023px`) | **Dual-density shift:** controls refine `44px → 36px` (`8px` radius), header refines `64px → 56px`, table padding tightens to `4px 8px`, `ListRow` lead tightens to `32px` (`13px` title), daily meal cards switch to summary tables. |
| **Desktop (`lg`)** | `1024px` | Standard Laptops & Monitors (`1024–1279px`) | Full **`236–248px` expanded sidebar** (user-collapsible to `72px` rail), `4-col` KPI strip (`repeat(4, minmax(0, 1fr))`), `2-col` manager overview & profile grids, split `280px + 1fr` document folder tree. |
| **Desktop Wide (`xl`)** | `1280px` | Full Desktop (`1280–1535px`) | `32px` horizontal workspace padding, `5-col` document tile grids, roomy side-by-side preview layouts. |
| **Ultrawide (`2xl`)** | `1536px+` | 2K / 4K / `1920px+` Displays | Standard pages center cleanly via `.mni-container` (`max-width: 1320px; margin-inline: auto`) so prose, forms, and `ListRow` cards never over-stretch; monthly timekeeping/meal matrices stay fluid via `.mni-container-fluid`. |

---

## 2. Dual-Density Ergonomics (Touch vs. Pointer-Fine)

Never compromise phone usability for desktop compactness or bloat desktop tables with giant phone padding:

| Surface / Control | Mobile / Touch (`< 769px` or `pointer: coarse`) | Desktop (`>= 769px` & `pointer: fine`) |
|---|---|---|
| **Buttons, Inputs, Selects** | `min-height: 44px`, `border-radius: 12px` | `min-height: 36px`, `border-radius: 8px` |
| **Input Font Size** | `1rem` (`16px`) — **mandatory iOS Safari anti-zoom** | `0.875rem` (`14px`) |
| **Header Height** | `64px` (+ `env(safe-area-inset-top)`) | `56px` |
| **Icon-Only Row Buttons** | `44×44px` hit box | `36×36px` compact button |
| **FilterCombobox Options** | `min-height: 44px`, scrollable full list, **no autoFocus** | `min-height: 36px`, top 5 + live search autoFocus |
| **ListRow Lead & Title** | `36px` icon, `14px` title, full-width bottom tag track | `32px` icon, `13px` title, inline tag track |
| **Modal Presentation** | Bottom sheet (`margin: auto 0 0`, `18px 18px 0 0`, `width: 100%`) | Centered dialog (`margin: auto`, `18px` all corners) |
| **Table Padding** | `8px 12px` (or card stack below `768px`) | `4px 8px` compact grid |

---

## 3. Safe Areas, Bottom Bars & Floating Clearance

Phones with gesture home indicators (`iPhone`, modern Android) and fixed bottom navigation require layered vertical math:
- **Bottom Nav:** `padding-bottom: max(8px, env(safe-area-inset-bottom))` (total height ~`68–76px`).
- **Workspace Bottom Reserve:** `padding-bottom: calc(80px + env(safe-area-inset-bottom))`.
- **Floating `BulkBar` & `UnsavedToast`:**
  - `< 620px`: `bottom: calc(80px + env(safe-area-inset-bottom))` — floats cleanly **above** the bottom tab bar without blocking navigation!
  - `>= 620px`: `bottom: max(24px, env(safe-area-inset-bottom))`.
- **Floating Primary Upload FAB (`< 768px` optional):** `56×56px` circular button pinned at `right: 16px; bottom: calc(80px + env(safe-area-inset-bottom)); z-index: 35` (collapses text label to icon + `aria-label`).

---

## 4. Mobile Table & List Adaptation Patterns

Guarantee `document.documentElement.scrollWidth <= window.innerWidth` on every viewport (`320px` to `1920px+`):

1. **Card-List First (`ListRow`):** Naturally wraps cleanly on `320px` without horizontal scroll — default choice for documents, teachers, notices, and tasks.
2. **Branch Cards → Desktop Table (Daily Attendance / Meals):** Render tappable `.mni-card` class cards (`3-col` mini metric grid inside each card + collapsible branch header) on `< 768px`, and toggle to `.mni-table` on `>= 768px`.
3. **Sticky-Column Horizontal Matrix (Monthly Timekeeping / Equipment):** Wrap inside `.mni-table-wrap` (`overflow-x: auto; overscroll-behavior-x: contain; -webkit-overflow-scrolling: touch`) with sticky identity column capped at `max-width: 40vw; min-width: 8rem` on `< 640px` so data columns always remain visible beside the frozen name.

---

## 5. Overflow Prevention Checklist

- Always place `min-width: 0` on CSS Grid tracks (`minmax(0, 1fr)`) and flex children containing text, breadcrumbs, or charts.
- Apply `overflow-wrap: anywhere` on dynamic Vietnamese titles, file names, and incident notes.
- Hide low-priority chrome gracefully on `< 620px`:
  - Topbar Vietnam greeting/clock hides to keep School Year + Notification Bell + Search + Theme controls on one uncrowded row.
  - Breadcrumb middle links collapse into an ellipsis popover (`...`) when depth exceeds `3` levels.
  - Pagination total string (`"48 hồ sơ"`) hides on `< 620px`, leaving compact `Prev · 1 / 5 · Next` controls.
- On `@media (hover: none)` touch screens, always keep selection checkboxes and `⋮` row-menu triggers visible (`opacity: 1`) instead of hiding them behind hover states.
