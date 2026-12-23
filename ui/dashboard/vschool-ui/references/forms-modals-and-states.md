# Forms, Modals, Feedback States & Configuration Patterns (`vschool-ui`)

> Load this reference when building forms, validation states, modals/popups, confirmation dialogs, loading/empty states, background progress bars, workflow tags, or switch permission matrices.

---

## 1. Forms & Validation States

### 1.1 Two Canonical Form Layouts
1. **Horizontal Detail Form (`FormItemRow` — Account/Student/Class/School info cards):**
   - 24-col split: `8 cols` label (`display: flex; align-items: center; gap: 8px; font-weight: 600–700; margin-top: 3px`) + `16 cols` input/select (`font-weight: 600–700` for entity values).
   - Required asterisk: `#FF4D4F`, `margin-left: 3px`, `font-weight: 700`.
   - Entity detail card: `max-width: 500px`; related list/org card: `min-width: 400px; max-width: 700px`.
2. **Vertical Multi-Column Modal Form (`SchoolStaffFormModal`, Notification Composer):**
   - `Form layout="vertical"` inside a 2-column grid (`gutter: 14`, `xs={24} sm={12}`).
   - Textareas / SMS / Push Notification inputs include `showCount` + `maxLength` and optional live mobile preview box (`border: 1px dashed #D9D9D9; background: #FAFAFA; border-radius: 6px; padding: 10px 12px`).
3. **Bordered Read-Only Key-Value Descriptions (Config & Receipt Details):**
   - Label column: `width: 38%; background: #FAFBFC; color: #475569; font-weight: 500`.
   - Value column: `color: #1E293B; font-size: 14px`.

### 1.2 Input States & Inline Validation Errors
- **Default:** `height: 32px; padding: 0 10px; border: 1px solid #D9D9D9; radius: 6px; 13–14px; #000000; #FFFFFF`.
- **Hover:** `border-color: #4096FF`.
- **Keyboard Focus (`:focus-visible`):** `border-color: #1677FF; box-shadow: 0 0 0 2px rgba(22, 119, 255, 0.24)`.
- **Readonly / Disabled Info:** `background: #F8FAFC; color: #334155; font-weight: 500; cursor: not-allowed`.
- **Validation Error (`.vs-input--error` + `.vs-field-error`):** Input border `#FF4D4F` (focus `#CF1322` + `0 0 0 2px rgba(255, 77, 79, 0.18)`); error message directly beneath in `12px / #CF1322 / margin-top: 4px`.

### 1.3 Flexible Vietnamese `DatePicker` & Multi-Template Export `Dropdown`
- Custom `DatePicker` accepts keyboard paste & multiple Vietnamese formats (`DD/MM/YYYY`, `MM/YYYY`, `YYYY-MM-DD`) and normalizes to `dayjs` (`locale('vi')`).
- When a table offers >1 export template (e.g., standard Excel, accounting summary, bank template), consolidate into a single `<Dropdown>` secondary button (`Xuất Excel ▾`) rather than cluttering the toolbar with 3–4 export buttons.

---

## 2. Modals, Popups & Destructive Confirmation Heuristic

### 2.1 Modal & Popup Shell (`.vs-modal`)
- **Container:** `border-radius: 15px; background: #FFFFFF; box-shadow: 0 6px 16px rgba(0, 0, 0, 0.08), 0 3px 6px -4px rgba(0, 0, 0, 0.12)`; scrim `rgba(0, 0, 0, 0.45)`.
- **Buttons inside Modals:** `border-radius: 8px; height: 32–36px` (form popup CTA `min-width: 120px; height: 36px; 14px / 600`).
- **Standard Form Modal:** `min-width: 460px; max-width: 92vw; padding: 24px 32px`, title `20px / 700 / #000000 / mb: 12px`, close icon `top: 16px; right: 16px; padding: 4px; radius: 6px`.
- **Wide Operational Modal (Refund / Import Preview / Unbilled Classes / A4 Print):** `width: 1200–1380px; top: 24px; max-width: 96vw`, scrollable body `max-height: 76vh; overflow-y: auto; padding-right: 4px`, top summary strip (`background: #FAFAFA; border: 1px solid #E8E8E8; radius: 6px; padding: 12px 16px; mb: 16px`).

### 2.2 `Popconfirm` vs `Modal.confirm` Heuristic
| Action Risk Level | Pattern | Spec |
|---|---|---|
| **Low/Medium Reversible** (delete single row, reset filter/menu, remove draft item) | `Popconfirm` | Inline anchored popover directly on trigger button; concise Vietnamese question + `"Xác nhận"` / `"Hủy"`. |
| **High / Financial / Batch** (cash payment collection, bulk refund, delete school/account, logout, cancel paid receipt) | `Modal.confirm` | `width: 460–540px`, `ExclamationCircleFilled` icon, `okType: 'danger'` for destructive ops, and a structured `#F8FAFC` (`1px solid #E2E8F0; radius: 8px; padding: 12px 16px`) or green `#F6FFED` (`#B7EB8F`) financial summary card showing exact count & VND total. |

---

## 3. Feedback States: Toast, Alert, Empty, Loading & Async Progress

### 3.1 Toast Notifications
- Position `top-center`, `autoClose: 3000ms`, light theme, progress bar visible, pause-on-hover enabled. Keep concurrent stack capped cleanly on narrow mobile viewports (`max-width: calc(100vw - 24px)`).

### 3.2 Contextual `Alert` Banners
- Info / Bulk Selection: `#E6F7FF` bg, `1px solid #91CAFF`, `radius: 8px`.
- Warning: `#FFFBEB` bg, `1px solid #FCD34D`, `4px` `#D97706` left border, `#92400E` ink.
- Error / Rejected Submission: `#FFF1F0` bg, `1px solid #FFA39E`, `#CF1322` ink.

### 3.3 Empty States (`.vs-empty`)
- Inside tables/cards: `Empty.PRESENTED_IMAGE_SIMPLE` (compact outline icon + muted `#64748B` 1-line explanation + optional primary CTA).
- Standalone panels: `padding: 36px 16px; text-align: center; color: #64748B; font-size: 13px`.

### 3.4 Loading States (`Skeleton` & `Spin`)
- **Dashboard KPI Cards:** `<Skeleton.Button active size="small" style={{ width: 120–150, height: 24 }} />` (or `.vs-skeleton` shimmer bar) preserving card height so zero layout shift occurs.
- **Chart Cards:** `<Skeleton active paragraph={{ rows: 5 }} title={false} />` inside `min-height: 220px` chart body.
- **Detail / Config / Table Reload:** `<Spin spinning={loading}>` overlay (or `18px` inline spinner on compact summary strips).

### 3.5 Async Background Job Progress
Used for batch invoice export, bulk refunds, and mass QR generation:
- Active progress bar: `strokeColor: var(--vs-brand)`, `trailColor: #E8E8E8`, `tabular-nums` counter (`completed / total`).
- Minimizable Floating Progress Banner (bottom-right or top-bar): compact bar (`size="small"`, `showInfo={false}`) + `height: 24px` `"Mở rộng"` restore button so accountants can continue working while jobs finish.

---

## 4. Workflow Editorial Tags & Role/Permission `Switch` Matrix

### 4.1 5-State Editorial / Approval Workflow Tags (`20px` height, `4px` radius)
- `Chưa nhập`: `.vs-tag--neutral` (`#FAFAFA` / `#D9D9D9` / `#475569`)
- `Bản nháp`: `.vs-tag--amber` (`#FFF7E6` / `#FFD591` / `#B45309`)
- `Chờ duyệt`: `.vs-tag--purple` (`#F9F0FF` / `#D3ADF7` / `#531DAB`)
- `Cần sửa lại` / `Đã thu hồi`: `.vs-tag--red` (`#FFF1F0` / `#FFA39E` / `#CF1322`) — recalled row titles render with `text-decoration: line-through; color: #595959`
- `Đã phát hành` / `Đã thanh toán`: `.vs-tag--green` (`#F6FFED` / `#B7EB8F` / `#237804`)

### 4.2 Role/Permission `Switch` Category Card Matrix (`MenuConfig`)
- 2-column responsive grid (`xs={24} lg={12}`, `gutter: 14`).
- Each category card: `#FFFFFF`, `1px solid #E5E7EB`, `radius: 8px`, `padding: 10px 14px`.
  - Card header: category title `14px / 700 / var(--vs-brand-text)` + `(enabled/total)` counter + group master `<Switch size="small" />`.
  - Child permission rows: `padding: 6px 4px`, separated by `1px dashed #F1F5F9`, left outlined icon (`var(--vs-brand-text)` when ON, `#94A3B8` when OFF) + label (`#000000 / 500` when ON, `#64748B / 400` when OFF), right `<Switch checkedChildren="Hiện" unCheckedChildren="Ẩn" />`.
- Bottom footer: `<Divider style={{ margin: '18px 0 14px' }} />` + right-aligned Primary Save CTA.
