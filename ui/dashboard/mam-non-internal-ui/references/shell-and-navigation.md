# App Shell, Navigation & Header Architecture (`mam-non-internal-ui`)

> Load this reference when building the persistent internal school portal layout: Sidebar, Tablet Rail, Mobile Bottom Navigation + More Sheet, Mobile Slide-Over Drawer, Sticky Topbar, Account Menu, Notification Bell Drawer, `PageBreadcrumb`, `PageInfo`, and `PageNav`.

---

## 1. Unified Container Axis

Header controls, page title row, breadcrumb, and main page content MUST share a single horizontal axis via two tokens:
- `--mni-workspace-max: 1320px` (standard pages, dashboards, document folders, profile)
- `--mni-workspace-px`: `16px` (`0–619px`) → `24px` (`620–1279px`) → `32px` (`>= 1280px`)
- Use `.mni-container-fluid` only for wide monthly matrices (Staff Timekeeping, Monthly Meal Rollups) that require 31+ horizontal day columns.

---

## 2. Three-State Adaptive Sidebar

### 2.1 Desktop Expanded (`>= 1024px`)
- **Width:** `248px` spacious (`236px` compact desktop via `--mni-sidebar-width`), `position: sticky; top: 0; height: 100dvh;`.
- **Surface:** `var(--mni-surface)`, `border-right: 1px solid var(--mni-line)`, zero shadow.
- **Brand Header (`.mni-brand`):** Circular `40–44px` emblem (`border: 1px solid var(--mni-line)`) + school name (`<b>` in `--mni-green-ink`) + uppercase `"Nội bộ"` subtitle (`11px / --mni-muted`). A `2px` hairline ribbon underneath blends `--mni-green-ink → --mni-accent` at `0.45` opacity.
- **Primary Navigation (`.mni-sidebar-nav`):** Scrollable vertical list (`flex: 1; min-height: 0; overflow-y: auto; gap: 3px`).
  - Item: `min-height: 36px` desktop (`44px` touch), `border-radius: 10px`, `padding: 0 12px`, `gap: 10px`, `13px / 500`, `color: var(--mni-muted)`.
  - Hover: `background: var(--mni-accent-tint); color: var(--mni-accent-dark)`.
  - Active (`aria-current="page"`): `background: var(--mni-accent-soft); color: var(--mni-accent-dark); font-weight: 600`.
- **Pinned Footer (`.mni-sidebar-footer`):** Separated by `1px solid var(--mni-line)`; holds secondary utility routes (e.g., *Thùng rác*) directly above `AccountMenu` — the **single canonical location** showing the signed-in staff member.
- **Desktop Collapse Toggle:** Toggling `.is-collapsed` on `.mni-shell` transitions cleanly to the `72px` icon rail while keeping tooltips via `title` / `aria-label`.

### 2.2 Tablet Icon Rail (`620px–1023px`)
- Automatically collapses to `72px` width (`grid-template-columns: 72px minmax(0, 1fr)`).
- Brand text, nav labels, and account text hide; icons center (`min-width: 44px; min-height: 44px`).
- `AccountMenu` popover repositions beside the rail (`left: calc(100% + 8px); bottom: 0; width: 220px`) and reveals `.mni-account-menu-head` with the user's full name and role.

### 2.3 Mobile Navigation (`< 620px`): Two Approved Patterns
Pick the pattern that best matches the app's route count:

1. **Canonical 5-Slot Fixed Bottom Tab Bar + Native `<dialog>` More Sheet** *(preferred for teacher/kitchen PWA portals)*:
   - Shows `4` high-frequency daily destinations (*Tổng quan*, *Báo cáo*, *Tài liệu*, *Chấm công*) + `"Thêm"` (`Ellipsis` icon).
   - Each item stacks icon inside a `44×26px` `999px`-radius active pill (`var(--mni-accent-soft)`) above an `11px` short label (`min-height: 52px`).
   - Safe-area bottom padding: `padding-bottom: max(8px, env(safe-area-inset-bottom))`. Workspace reserves `padding-bottom: calc(80px + env(safe-area-inset-bottom))`.
   - `"Thêm"` opens a bottom-docked `<dialog class="mni-modal">` (`border-radius: 18px 18px 0 0; max-height: 80dvh`) containing profile header, overflow routes, theme switcher, and danger Logout action (`--mni-danger`).
2. **Slide-Over Mobile Drawer** *(preferred for admin-heavy portals with 8+ equal-priority routes)*:
   - Triggered from a `44×44px` hamburger button on the left of `.mni-header`.
   - Slides in (`width: min(280px, 84vw); z-index: 60`) above a `--mni-backdrop` scrim (`z-index: 59`). Closes on backdrop tap, `Escape`, or route click.

---

## 3. Sticky Workspace Header (Topbar)

- **Geometry:** `min-height: 56px` desktop (`64px` mobile + `env(safe-area-inset-top)`), `position: sticky; top: 0; z-index: 20;`, `background: var(--mni-surface); border-bottom: 1px solid var(--mni-line)`.
- **Left Cluster:**
  - Mobile `< 620px`: `44×44px` drawer trigger or `36×36px` circular school mark.
  - Year-scoped pages: inline **School Year `FilterCombobox`** (`Năm học: 2026–2027`). When viewing an archived year, highlight the trigger border & text in `--mni-sun-ink` and display a muted `.mni-year-notice` banner below `<h1>`.
- **Right Cluster (`.mni-header-right`):**
  1. **Notification Bell (`<details>` or button popover):** `40×40px` (`36px` desktop) bordered button with absolute red unread counter badge (`#dc2626` fill, `#ffffff` ink, `2px solid var(--mni-bg)` halo, `tabular-nums`, caps at `99+`). Opens a fixed-height (`max-height: min(calc(100vh - 96px), 720px)`) flex panel with sticky header, `"Đọc tất cả"` pill, and scrollable `.mni-notice-card` items (unread cards carry a `3px` left danger bar + `--mni-accent-tint` background).
  2. **Quick Search Launcher:** Collapses to a magnifying glass icon button opening a right-anchored `480px` popover (`fixed; left: 16px; right: 16px; top: 64px` on `< 620px`) with file-type icons and `"Xem tất cả kết quả"` footer link.
  3. **Theme Switcher:** Compact 3-state selector (`Staff` / `Family` / `Dark`) or Light/Dark toggle inside `AccountMenu`.
  4. **Vietnam Clock & Mini Calendar Trigger (hidden `< 620px`):** Two-line right-aligned button showing greeting + `Asia/Ho_Chi_Minh` clock (`tabular-nums`); clicking opens a read-only `280px` `Calendar` popover.

---

## 4. `AccountMenu` Keyboard & Accessibility Spec

- Trigger: `aria-haspopup="menu"`, `aria-expanded`, `aria-controls`, `aria-label="Cài đặt tài khoản: <Tên>, <Vai trò>"`.
- Menu container: `role="menu"`, opens upward (`bottom: calc(100% + 8px); left: 0; min-width: 220px; border-radius: 14px`).
- Items: `role="menuitem"`, `min-height: 38px` (`44px` touch), `ArrowDown` / `ArrowUp` wrap-around focus, `Escape` closes and returns focus to trigger, pointerdown outside closes.
- Separator: `<div role="separator">` (`height: 1px; background: var(--mni-line)`).
- Destructive item (`Đăng xuất`): `--mni-danger` text & icon, `--mni-danger-soft` hover.

---

## 5. `PageBreadcrumb`, `PageInfo` & `PageNav`

### 5.1 `PageBreadcrumb`
```html
<nav class="mni-breadcrumb" aria-label="Đường dẫn trang">
  <ol>
    <li><a href="#tong-quan">Trang chủ</a><span aria-hidden="true">/</span></li>
    <li><a href="#cau-hinh">Quản trị nội bộ</a><span aria-hidden="true">/</span></li>
    <li aria-current="page">Hồ sơ &amp; tài liệu lớp</li>
  </ol>
</nav>
```
- Links maintain `min-height: 36px` desktop (`44px` mobile) for reliable tapping.

### 5.2 `PageInfo` Contextual Guidance Tooltip
- Rendered directly beside `<h1>` inside `.mni-title-row`.
- Trigger: `26×26px` circular ghost button (`aria-label="Hướng dẫn trang"`, `aria-expanded`, `aria-describedby`).
- Auto-hide empty state: `.mni-page-info:has(.mni-page-info-tip:empty) { display: none; }` so pages without tips incur zero visual clutter.
- Opens on hover, keyboard focus-within, or click/tap; closes on `Escape` or outside pointerdown. On `< 620px`, docks `position: fixed; left: 16px; right: 16px`.

### 5.3 `PageNav` Detail Back Bar
- Sits above detail page content (`padding-top: var(--mni-space-2)`): pill links (`min-height: 38px; border: 1px solid var(--mni-line); border-radius: 10px; background: var(--mni-surface)`), leading `ChevronLeft` icon in `--mni-accent`, `-2px` horizontal hover nudge (disabled under `prefers-reduced-motion`).
