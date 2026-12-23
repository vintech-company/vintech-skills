# Tables, Forms & Modular UI Primitives (`mam-non-internal-ui`)

> Load this reference when building operational lists (`ListRow`), `RowMenu`, floating `BulkBar`, `FilterCombobox`, `Calendar` & `DatePicker`, native `<dialog>` `FormModal` & `PreviewModal`, `UnsavedToast`, KPI overview cards, and daily attendance / staff timekeeping tables.

---

## 1. `ListRow` + `ListRows` (Card-Hosted Scannable List)

Preferred over dense spreadsheet tables for shared documents, staff rosters, task assignments, and class folders because every row adapts smoothly from `320px` phones to `1440px` desktops.

### Structure & Grid Areas
- Outer container: `.mni-card.mni-list-rows` (`padding: 0 16px`).
- Optional header: `<label class="mni-list-rows-header">` housing 3-state `SelectAllCheckbox` aligned vertically with row checkboxes (`20px` column).
- Row grid:
  - **Mobile (`< 620px`):** `grid-template-areas: "select lead title actions" "select lead tags tags"` — tags expand across the full bottom track so titles never crush into narrow vertical strips. Hide secondary `.mni-list-row-extra` tags and `.mni-desktop-only` action buttons.
  - **Tablet/Desktop (`>= 620px`):** `grid-template-areas: "select lead title actions" "select lead tags actions"`, `align-items: center`.
  - **Compact Desktop (`>= 769px`):** Lead shrinks `36px → 32px`, vertical padding tightens to `8px`, title `13px / 600`.
- **Lead Slot:** Either circular `.mni-avatar` (staff initials in `--mni-green-soft` / `--mni-green-ink`) or `.mni-file-icon` (`PDF` pink, `XLSX` green, `DOCX` sky, `PPTX`/folder sun).
- **Selected State:** Add `.is-selected` for subtle `--mni-accent-tint` row wash spanning edge-to-edge inside `.mni-list-rows`.

---

## 2. `RowMenu` Overflow Action Popover

Replaces crowded 4-button table cells on narrow screens while keeping secondary actions accessible:
- Trigger: `36px` desktop / `44px` mobile `.mni-icon-btn` with `EllipsisVertical` icon (or `.mni-row-menu-text-trigger` pill with label + `ChevronDown` for toolbar actions like `"Xuất báo cáo"`).
- Popover: `role="menu"`, `min-width: 188px`, `border-radius: 14px`, `padding: 4px`, `background: var(--mni-surface)`, `border: 1px solid var(--mni-line)`, `box-shadow: var(--mni-shadow-popover)`.
- **Overflow-Safe Floating Mode (`floating`):** Whenever `RowMenu` lives inside an `overflow-x: auto` table wrapper, measure `getBoundingClientRect()` and position with `position: fixed; right: max(8px, innerWidth - rect.right)` — flip upward when `rect.bottom + 200 > innerHeight`. Close on scroll or resize so the popover never detaches from its anchor.
- **Focus Return:** Before executing `item.onSelect()`, close the menu and return focus to the `⋮` trigger button so any opened `<dialog>` restores focus cleanly on close.

---

## 3. `BulkBar` (Floating Multi-Select Action Bar)

- Appears only when `selectedCount > 0`.
- Anchoring: `position: fixed; left: 50%; transform: translateX(-50%); z-index: 40;`.
  - Mobile (`< 620px`): `bottom: calc(80px + env(safe-area-inset-bottom))` (clears mobile bottom tab bar!).
  - Tablet/Desktop (`>= 620px`): `bottom: max(24px, env(safe-area-inset-bottom))`.
- Contents:
  1. Live count: `<span class="mni-bulk-count" aria-live="polite">Đã chọn <b class="mni-tabular">3</b> mục</span>`
  2. Context CTAs: Secondary (`.mni-btn--secondary`, e.g., *Chuyển thư mục* / *Sửa đồng loạt*) and Danger (`.mni-btn--danger`, e.g., *Xóa* / *Khóa*).
  3. Clear icon button (`aria-label="Hủy chọn"`, `X` icon).
- Parent layout clearance: apply `main:has(.mni-bulk-bar:not([hidden])) { padding-bottom: 96px; }` (`150px` on mobile) so the final row remains clickable above the bar.

---

## 4. `FilterCombobox` (Vietnamese Searchable Select)

Superior to native `<select>` for classes, branches, staff members, and school years:
- **Diacritic-Insensitive Match:** Normalize query & option labels using:
  ```js
  const normalizeVi = (s) =>
    s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[đĐ]/g, 'd').toLowerCase().trim();
  ```
  So typing `"mam 1"` or `"thao vy"` immediately matches `"Lớp Mầm 1"` and `"Cô Trần Thảo Vy"`.
- **Single-Open Coordination:** Lift `openId` state to the filter bar so opening a second combobox dismisses the first.
- **Desktop vs. Touch Ergonomics:**
  - Fine pointer (desktop): auto-focus search `<input role="combobox">`, render top `5` matches (`VISIBLE_LIMIT = 5`) + muted overflow hint (`"Còn N lựa chọn, gõ để thu hẹp"`).
  - Coarse pointer (`(pointer: coarse)` phones/tablets): **do NOT auto-focus** the search input (keeps virtual keyboard from covering options), render the full option list inside a scrollable `max-height: min(50vh, 18rem)` container with `44px` option rows.
- **Keyboard:** `ArrowDown`/`ArrowUp` updates `aria-activedescendant`, `Enter` selects, `Escape` stops propagation and closes only the combobox (not a parent filter panel or modal).

---

## 5. `Calendar` & `DatePicker` (Vietnam Timezone `T2–CN`)

- **Timezone Consistency:** Compute `"today"` via `Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Ho_Chi_Minh' })` so staff browsers with misconfigured clocks still highlight the true Vietnam date.
- **Monday-First Grid:** Headers `['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN']`; out-of-month filler cells render as muted `<span>` (non-focusable).
- **Visual Day States:**
  - Today: `.is-today` (`box-shadow: inset 0 0 0 1.5px var(--mni-accent); font-weight: 600`)
  - Selected / Range endpoints: `.is-endpoint` (`background: var(--mni-accent); color: var(--mni-on-accent)`) — dark ink in Dark Mode!
  - Range interior: `.is-in-range` (`background: var(--mni-accent-tint)`)
  - Disabled future / out-of-bounds dates: `opacity: 0.4; cursor: not-allowed`
- **Quick Jump Mode:** Pass `years` range (e.g., child birth dates) to swap the static month heading for compact inline Month + Year `<select>` dropdowns.
- **Smart Flip Positioning:** Inside modals or bottom rows, detect available space below trigger; add `.is-upward` (`bottom: calc(100% + 4px)`) or use `position: fixed` floating mode inside horizontally scrolling tables.

---

## 6. Native `<dialog>` Modals (`FormModal` & `PreviewModal`)

- **Scroll Lock Without Layout Jump:** Combine `html { scrollbar-gutter: stable; }` with `dialog.showModal()` + `document.body.style.overflow = 'hidden'`; restore `overflow` and focus the triggering element on unmount/close.
- **`FormModal` (`560px` / `.is-roomy` `640px`):**
  - Wrap fields in `<fieldset disabled={busy}>` while submitting so all controls lock atomically.
  - Display server/validation errors in `<p class="mni-field-error" role="alert">` above `.mni-modal-foot`.
  - Guard unsaved edits via `beforeDismiss()` on `onCancel` and close button clicks.
- **`PreviewModal` (`1040px–1100px` desktop, full bottom sheet `< 620px`):**
  - Backdrop click closes immediately (`event.target === event.currentTarget`).
  - Document viewer preserves A4 proportions (`aspect-ratio: 210 / 297`) with sheet-tab strip (`.mni-view-toggle`) for multi-sheet Excel previews and direct download/open-in-tab buttons in the header.

---

## 7. `UnsavedToast` (Dirty-Form Floating Bar)

- Identical floating geometry to `BulkBar` (`bottom: 24px` desktop, `80px + safe-area` mobile).
- Leading `CircleAlert` icon + status message in `--mni-sun-ink` (`aria-live="polite"`), paired with `.mni-btn--secondary` (`Hủy`) and primary `.mni-btn` (`Lưu thay đổi`).
- Prevents teachers from losing half-filled meal counts or attendance edits when scrolling long class rosters.

---

## 8. Operational Tables, KPI Cards & Attendance Matrices

### 8.1 KPI Summary Cards (`.mni-kpi-grid` / `.mni-kpi-card`)
- `4px` semantic left accent strip (`--mni-tone`), `38×38px` tinted icon tile (`--mni-tone-soft`), `12px` muted label, `28px` `tabular-nums` bold value, `12px` supporting caption.
- Warning cards optionally tint background with `color-mix(in srgb, var(--mni-sun-soft) 55%, var(--mni-surface))`; urgent/danger cards tint with `color-mix(in srgb, var(--mni-danger) 8%, var(--mni-surface))`.

### 8.2 Standard Data Tables (`.mni-table-wrap` + `.mni-table`)
- `<thead> th`: `background: var(--mni-surface-muted)`, `color: var(--mni-muted)`, `12px / 600`, `border-bottom: 1px solid var(--mni-line-strong)`.
- `<tbody> td`: `padding: 8px 12px` (`4px 8px` compact desktop `>= 769px`), `13px`, row hover `var(--mni-surface-hover)`.
- Never set `display: flex` directly on `<td>` (breaks table cell alignment); wrap inline action buttons inside `<div class="mni-table-actions">`.
- Truncate only free-text name columns; keep status and action cells `overflow: visible`.

### 8.3 Monthly Staff Timekeeping & Meal Matrices
- Use `border-collapse: separate; border-spacing: 0;` so grid borders travel cleanly with sticky columns!
- Sticky left identity column (`position: sticky; left: 0; z-index: 3; background: var(--mni-surface)`) + sticky right total (`TC`) column (`position: sticky; right: 0; z-index: 1; background: var(--mni-surface)`).
- Semantic cells: Present/Work = `--mni-green-soft` / `--mni-green-ink`; Absent/Off = `--mni-danger-soft` / `--mni-danger`; Sunday divider = `2px solid var(--mni-line-strong)` right border + `--mni-surface-muted` fill.
