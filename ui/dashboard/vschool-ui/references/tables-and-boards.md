# Tables, Toolbars & Operational Boards (`vschool-ui`)

> Load this reference when building CRUD data lists, multi-column matrices, fee breakdowns, inline spreadsheets, attendance grids, or bulk-action toolbars.

---

## 1. Filter Toolbars, Stacked `FilterField`, & Bulk Selection Bar

### 1.1 Standard Flat Filter Toolbar
- Layout: `display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 8px;`
- Left filter group (`gap: 8px`): Search Name `220–250px`, Code/CCCD `140px`, Phone `150px`, Class Level `130px`, Class Select `140–180px`, Revenue Block auto-grow `min-width: 220px; max-width: min(520px, 85vw)`.
- Right action group (`gap: 8px`): Export Dropdown / Bulk actions / Primary `+ Tạo mới`.
- Highlighted lookup bar (e.g., cash lookup / connection bar): `padding: 10px 14px` (or `12px 18px`), `background: #F8FAFC`, `border: 1px solid #E2E8F0`, `border-radius: 8px`, `gap: 12px`.

### 1.2 Stacked Micro-Label Filter (`FilterField`)
Used on multi-filter boards (`FoodMenuBoard`, `ReportCardBoard`, `StudentHealthBoard`, `ClassScheduleBoard`):
- Container: `display: inline-flex; flex-direction: column; gap: 3px;` (`.vs-filter-field`).
- Label: `font-size: 12px; font-weight: 600; line-height: 1.15; color: #434343;` (`.vs-filter-field__label`).
- Control below: standard `32px` Select / DatePicker / Input (`border-radius: 6px`).

### 1.3 Toolbar Summary Stat Capsules (`32px`) vs Board Stat Chips (`26px`)
- **Toolbar Stat Capsule (`32px`, inline with filters):** `height: 32px; padding: 2px 12px; border-radius: 6px; font-size: 13px; display: inline-flex; align-items: center; gap: 6px;`
  - *Alert / Unpaid total:* `#FFF1F0` bg, `1px solid #FFA39E`, bold figure `#CF1322`.
  - *Info / Entity count:* `#F0F5FF` bg, `1px solid #ADC6FF`, bold figure `#0958D9`.
- **Compact Board Stat Chip (`26px`, Attendance/Settlement):** `height: 26px; padding: 2px 10px; border-radius: 6px; background: #F8FAFC; border: 1px solid #E2E8F0; font-size: 12.5px; color: #475569; gap: 5px`.

### 1.4 Bulk-Selection Contextual Info Bar (`.vs-bulk-bar`)
Displayed directly above a table whenever `selectedRowKeys.length > 0`:
- Container: `padding: 8px 16px; margin-bottom: 12px; background: #E6F7FF; border: 1px solid #91CAFF; border-radius: 8px; display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 10px;`
- Left cluster: selected count (`13px`) + vertical divider (`width: 1px; height: 16px; background: #D9D9D9`) + red bold total (`16px / 700 / #CF1322 / tabular-nums`) + `"Bỏ chọn tất cả"` link (`#0958D9`).
- Right cluster: `32–36px` semantic batch CTAs (e.g., Emerald Cash Payment `#059669`, Action Blue Notify `#1677FF`, Danger Cancel `#CF1322`).

---

## 2. The Four Canonical Table Modes

### Mode A: Excel-Dense Standard Table (Default CRUD Lists)
- **Container:** Outer `1px solid #D9D9D9` on all 4 sides, `margin: 4px 0`, `background: #FFFFFF`.
- **Header (`<thead>`):** `height: 28px`, `padding: 4px 8px`, `13px / 600 / #000000`, `background: #F4F5F7`, `white-space: nowrap`, `1px solid #D9D9D9` right & bottom. Merged group headers (`colspan > 1`) centered; sortable headers mirror column alignment (`flex-start | center | flex-end`, `gap: 4px`).
- **Body Rows (`<tbody>`):** `min-height: 26px` (`~30–32px` with 2-line datetime stack), `padding: 4px 8px`, `13px / #000000`, `1px solid #D9D9D9` borders. Hover row: `#F8FAFC`.
- **Truncation & Overflow Rules (Critical):**
  - Use `table-layout: fixed` only when explicit column widths are defined AND free-text cells use overflow-gated `EllipsisTooltip` (`scrollWidth > clientWidth + 1`, `maxWidth: 450px`).
  - **NEVER clip Status Badges or Row Actions:** apply `.vs-td-badge` / `.vs-td-actions` (`overflow: visible; text-overflow: clip; white-space: nowrap;`) and allocate adequate `min-width` (e.g., `125px+` for Vietnamese multi-word badges, `165px+` for button + link action cells).
- **Stacked 2-Line Datetime Cell (`.vs-td-datetime` + `.vs-datetime-stack`):**
  - Cell padding `2px 4px`, centered flex column (`line-height: 1.15`, `tabular-nums`): top time `11px / 500 / #595959`, bottom date `12.5px / 600 / #262626`. Semantic modifiers: `--danger` (`#CF1322`), `--success` (`#237804`).
- **4-Color Semantic Inline Row Actions (`.vs-table-action`):**
  - Action cell `gap: 10–14px`, all sharing `padding: 2px 6px; margin: -2px 0; border-radius: 4px; font-size: 12.5px; hover bg: rgba(0, 0, 0, 0.06)`:
    - Detail / View: `--vs-link-text` (`#0958D9`)
    - Edit / Update: `.vs-table-action--edit` (`#237804`)
    - Reset Password / Remind / Transfer: `.vs-table-action--warn` (`#B45309`)
    - Delete / Cancel / Recall: `.vs-table-action--danger` (`#CF1322`)
- **Special Row Highlights:**
  - Group Header Row (`.vs-row-group`): `#EFF6FF`, `font-weight: 600`.
  - Summary / Total Row (`.vs-row-summary`): `#FEF9C3`, `font-weight: 700`, `#0F172A`, `border-top: 2px solid #CBD5E1`.
  - Superseded / Archived Row: `#F8FAFC`, `#64748B`.
- **Expanded Nested Sub-Table:**
  - Host cell: `padding: 0; background: #FBFCFD`.
  - Sub-table inset wrapper: `margin-left: 12–16px; padding: 4px 8px 4px 12px; background: #FAFAFA; border-left: 3px solid #1677FF; border-radius: 0 4px 4px 0`.
  - Child `<thead>`: `#ECEEF1`, `12px / 600`.
- **Measure-Row Reset (AntD):** Always zero `tr.ant-table-measure-row` (`height: 0; padding: 0; border: 0; line-height: 0; font-size: 0; visibility: collapse`).

### Mode B: Interactive Matrix & Master-Detail Table
Used for wide multi-column boards (`ClassIncomeBoard`, `QrPaymentSlip`, `ClassPaymentStatistics`):
- **Border Collapse Rule:** Use `border-collapse: separate; border-spacing: 0;` when columns use `position: sticky` so cell borders stay glued to sticky columns during horizontal scroll.
- **Header:** Row 1 `padding: 5px 6px; 12.5px / 600; background: #F4F5F7; white-space: normal; line-height: 1.25`. Optional Row 2 (bulk checkbox + `(x/n)` counters): `height: 28px; padding: 2px 4px; background: #ECEFF4`.
- **Body:** `height: 34px; padding: 4px 6px; border: 1px solid #E8E8E8`. Zebra striping: odd `#FFFFFF`, even `#F7F9FA` (explicitly duplicated on sticky-left cells!).
- **Row Interaction Ladder (low → high priority):**
  1. Hover: `#E6F4FF`
  2. Multi-select checked (`.vs-row-selected`): `#F0F5FF`
  3. Focused master row (`.vs-row-focused`): `#BAE0FF` (`font-weight: 500`) — or high-contrast `#096DD9` with `#FFFFFF` ink on single-focus accounting ledgers.
- **Sticky Left Columns:** `z-index: 2` (cells) / `3` (headers), trailing edge shadow `inset 10px 0 8px -8px rgba(0, 0, 0, 0.15)` (`width: 30px`).
- **Visible Horizontal Scrollbar:** `height: 10px; width: 10px`, track `#E8E8E8`, thumb `#999999` (hover `#555555`), `border-radius: 5px; border: 2px solid #F5F5F5`.

### Mode C: Vintage Accounting Ledger Table
Used for line-item student fee details & classic accounting breakdowns:
- **Header:** `height: 36px; padding: 6px 8px; background: #FAF0DF` (alt `#FFFBE6`), `color: #8C4E00` (alt `#873800`), `font-weight: 600–700`, `text-align: center`, borders `#D4B896` (bottom) / `#E5CCAA` (right).
- **Body:** `height: 30px; padding: 4px 6px` (or `6px 8px`), borders `1px solid #F0E6D6`, row hover `#FFF9E6`.
- **Inline Editable Cell:** Hover `background: #FFF1B8; outline: 1px dashed #FAAD14; border-radius: 4px; transition: 0.15s ease-in-out`.
- **Summary Footer:** `#FAF0DF`, `border-top/bottom: 1px solid #D4B896`, `padding: 8px 8px`, `font-weight: 700`.

### Mode D: Inline Spreadsheet Editing Grid & `QuickFillColumnHeader`
Used on `FoodMenuBoard`, `ReportCardBoard`, `StudentHealthBoard`, `ClassScheduleBoard`:
- **Auto-Growing Cell Textarea:** `min-height: 30px; max-height: 160px; padding: 4px 7px; font-size: 13px; border-radius: 4px; border: 1px solid #D9D9D9;`
  - Focus: `#1677FF` border + `--vs-focus-ring`.
  - Rejected / Needs Revision: `#FF7875` border + inline red callout beneath (`#FFF1F0` bg, `1px solid #FFA39E`, `12px`, `#CF1322`).
  - Inherited / Auto-Filled Value: soft green tint `#F6FFED`.
- **Keyboard Navigation:** `Enter` / `ArrowDown` moves to next row in same column; `ArrowUp` moves to previous row (`Shift+Enter` inserts newline).
- **`QuickFillColumnHeader`:** Column header label accented with `border-bottom: 1px dashed var(--vs-brand); cursor: pointer`, opening a `260–320px` Popover containing a scope `Radio.Group` ("Chỉ ô trống" / "Ghi đè tất cả") + value input + Clear / Apply buttons.

---

## 3. Attendance Board Primitives & Progress Matrix Selector

### 3.1 Attendance Toggle Cells & Editable Total Pills
- **Day Toggle Cell (`28×28px`, `radius: 6px`, `12px / 600`, `0.16s ease`):**
  - *Present:* `#F6FFED` bg, `#237804` ink, `1px solid #B7EB8F` → Hover `#2E7D32` bg, `#FFFFFF` ink (AA `5.13:1`).
  - *Absent:* `#FFF1F0` bg, `#CF1322` ink, `1px solid #FFA39E` → Hover `#CF1322` bg, `#FFFFFF` ink (AA `5.57:1`).
  - *Weekend Zero:* `rgba(0,0,0,0.025)` bg, `#BFBFBF` ink, `1px dashed #D9D9D9` → Hover `#CF1322` bg, `#FFFFFF` ink.
  - Weekend column background tints: Saturday `#F2F7FF` (header `#0958D9`), Sunday `#FFF7F7` (header `#CF1322`).
- **Editable Total Pill (`min-width: 56px; height: 28px; padding: 0 8px; radius: 6px; 13px / 700`):**
  - *Clean:* `#F9F0FF` bg, `1px solid #D3ADF7`, `#531DAB` ink (hover `#EFDBFF` / `#9254DE`).
  - *Dirty (unsaved):* `#FFF7E6` bg, `1px solid #FFD591`, `#B45309` ink (hover `#FFE7BA` / `#FA8C16`).
  - *Inline Editing Input:* `width: 60px; height: 28px; border: 1.5px solid #722ED1; radius: 6px; box-shadow: var(--vs-purple-focus); text-align: center; font-weight: 700`.
- **Accounting Code Badge:** `min-width: 40px; padding: 2px 6px; radius: 4px; background: #096DD9; color: #FFFFFF; font-weight: 700; text-align: center`.

### 3.2 Progress Matrix Popover Selector (`ClassProgressSelect`)
- **Trigger (`32px`, `min-width: 175px`, `padding: 0 11px`, `radius: 6px`):** Bold selected class + 3-dot cluster (`8×8px`, `gap: 4px`: Pending `#D9D9D9`, Partial `#FA8C16`, Done `#52C41A`, Loading pulsing `#ADC6FF`).
- **Popover Panel (`560px`, `max-width: calc(100vw - 32px)`, `padding: 12px 14px`, `radius: 10px`, `0 6px 24px rgba(0,0,0,0.12)`):**
  - Filter pills (`radius: 16px; padding: 3px 10px; 12px`): active `#E6F4FF` / `#1677FF` border / `#0958D9` ink `600`.
  - 4-column tile grid (`2 cols` at `<=640px`, `gap: 6px`, `max-height: 340px` scroll): level header `11px / 700 / uppercase / #595959`; tile `padding: 6px 9px; radius: 6px; border: 1px solid #EBEDF0; 13px / 600 / #262626`. States: Hover `#F0F7FF`/`#69B1FF`, Selected `#E6F4FF`/`#1677FF`, Done `#F6FFED`/`#D9F7BE`, Empty `opacity: 0.6; #FAFAFA`.
  - Footer detail bar (`#F8FAFC`, `border: 1px solid #E2E8F0`, `radius: 6px`) + dashed top-bordered legend (`11.5px / #64748B`).
