---
name: vschool-ui
description: >-
  Canonical UI/UX Design System for Vschool ERP and institutional CMS applications
  (school management, accounting, tuition billing, attendance, gradebooks, internal
  admin portals; giao diện vschool, học phí, biên lai, bảng dày kiểu Excel, quản lý
  trường học). Activate whenever the user mentions "vschool-ui", asks to match Vschool's
  style or design system, or wants an Excel-dense Quicksand ERP/CMS UI with School
  Crimson (#B9392E) default or Internal Sky (#009BE5) theme variant. Not for consumer
  marketing landing pages, editorial portfolios, or dark-mode developer tools.
---

# Vschool UI (`vschool-ui`) Design System Skill

Apply the canonical **Vschool UI** visual language consistently across any frontend stack (React, Ant Design v5, MUI v5, Tailwind CSS v3/v4, Vue, or plain HTML/CSS).

## Progressive Disclosure Map (Read Only What Your Task Needs)

| File | When to Read |
|---|---|
| **[`DESIGN.md`](./DESIGN.md)** | **Always read first.** Compact core spec (~240 lines): YAML token header, visual philosophy, WCAG-audited color palette, typography, iconography, app shell, Mode A Excel-Dense table, layout, elevation, and guardrails. |
| **[`tokens.css`](./tokens.css)** | Copy/import directly into plain CSS, React, Vue, or Tailwind v4 (`@layer`-safe tokens + core primitives + `:focus-visible` + `@media print`). |
| **[`references/tables-and-boards.md`](./references/tables-and-boards.md)** | Building CRUD tables, Mode B interactive matrices, Mode C vintage accounting ledgers, inline editable spreadsheets (`QuickFillColumnHeader`), `FilterField`, bulk-selection bars, 4-color row actions, attendance boards, or class progress popovers. |
| **[`references/responsive-and-mobile-first.md`](./references/responsive-and-mobile-first.md)** | **Required for all multi-device / mobile-first screens:** 7-tier `min-width` breakpoint ladder (`320px` to `1920px+`), `44px` touch adaptation, mobile card-to-table pattern (`.vs-table-responsive-cards`), sticky horizontal scroll sheets, bottom-sheet modals, safe-area insets, and ultrawide caps. |
| **[`references/dashboards-and-charts.md`](./references/dashboards-and-charts.md)** | Building executive dashboards, period switchers, staff summary strips, 4px-accent KPI cards, warning banners, custom SVG Combo/Stacked/Donut charts, or split Reports Hubs. |
| **[`references/forms-modals-and-states.md`](./references/forms-modals-and-states.md)** | Building vertical/horizontal forms, validation errors, modals (`15px`), `Popconfirm` vs `Modal.confirm`, `Alert`, `Empty`, `Spin`/`Skeleton`, async `Progress` bars, `Switch` permission matrices, workflow tags, or flexible `DatePicker`. |
| **[`references/print-and-auth.md`](./references/print-and-auth.md)** | Building A4 formal accounting print previews, `@media print` layouts, 3-column signature blocks, or login/role-selection screens. |
| **[`references/framework-adapters.md`](./references/framework-adapters.md)** | Configuring Ant Design v5 `ConfigProvider`, MUI v5 `createTheme`, or Tailwind CSS v4/v3 theme mappings. |
| **[`preview.html`](./preview.html)** | Human visual catalog (open in browser to inspect both Crimson & Sky themes interactively). |
| **[`scripts/audit_vschool_ui.py`](./scripts/audit_vschool_ui.py)** | Optional automated static checker: run `python3 ~/.agents/skills/vschool-ui/scripts/audit_vschool_ui.py <file_or_dir>` on generated UI code to verify compliance. |

## Activation Workflow

1. **Replicate Closest Sibling First:** When working inside an existing repo, inspect one existing page of the same archetype (list, dashboard, board, or config) before writing new markup so local conventions align with `vschool-ui`.
2. **Select the Brand Theme:**
   - **Default (`crimson`):** `#B9392E` (`:root`) — School CMS standard.
   - **Built-in Variant (`sky` / `internal`):** `#009BE5` (`data-theme="sky"` or `data-theme="internal"`) — Internal Admin CMS.
   - **Custom Brand:** Override only 5 variables (`--vs-brand`, `--vs-brand-rgb`, `--vs-brand-hover`, `--vs-brand-dark`, `--vs-brand-text`); all 8 tint/rail/border tokens derive automatically from `--vs-brand-rgb`. Never alter semantic financial colors (`paid`, `debt`, `warning`, `summary`).
3. **Load Core Tokens + On-Demand References:** Read [`DESIGN.md`](./DESIGN.md), then load only the `references/*.md` files matching the screen being built.
4. **Run the 5-Point Verification Checklist** before finishing.

## Non-Negotiable Invariants

- **Font:** `Quicksand` (`300–700`, max weight `700` — never `900`) everywhere in UI; `Consolas, monospace` for receipt/machine codes; `Times New Roman` strictly for A4 print sheets.
- **Dual Ink & Contrast:** `#000000` operational tables/forms; `#141D49` analytical headings; `#0F172A` KPI figures; `#64748B` captions/axes. Use `--vs-brand-text` (`#B9392E` Crimson / `#006DB3` Sky) for brand-colored text on light or tinted backgrounds to maintain WCAG AA contrast.
- **Debt vs Brand Separation:** Always bind Debt / Unpaid charts and KPIs to invariant `--vs-chart-debt` (`#B9392E`) / `--vs-danger` (`#CF1322`), never `--vs-brand` — Debt must stay red even in Sky theme.
- **Shell Geometry:** Sticky `46px` flat (`box-shadow: none`) solid-brand Top AppBar + white `236px` / `60px` collapsible Sidebar with `3px` active vertical bar, `2px` child rail, and auto-collapse on detail/report routes.
- **Excel-Dense Table Standard (Mode A):** `28px` `#F4F5F7` headers, `min-height: 26px` rows (`~30–32px` for 2-line datetimes), `4px 8px` cell padding, `13px` font, full `1px solid #D9D9D9` borders, `tabular-nums` right-aligned numbers, `22px` row buttons, `20px` `4px`-radius tags, `26px` compact pagination. Never truncate action or status-badge columns with `overflow: hidden`.
- **Flat Border-First Depth & Crisp Radii:** `4px` tags/inline hover pills/pagination · `6px` controls/nav items/chips · `8px` cards/banners/modal buttons · `10px` KPI/chart cards · `15px` modal dialogs.
- **Icons & Accessibility:** Outlined icons only (MUI Outlined / AntD Outlined / Lucide `stroke-width: 1.75`); never raw Unicode emojis in production UI chrome. Always provide visible `:focus-visible` outlines (never bare `outline: none`).
- **Mobile-First & All-Screen Responsiveness:** Author CSS mobile-first (`320px+` base → `@media (min-width: ...)` upward to `1920px+`). Guarantee `0px` horizontal page overflow on all viewports, `40–44px` touch targets on mobile/coarse pointers (while keeping desktop Excel `26px/32px` density), bottom-sheet modals on `<600px`, either sticky-scroll sheets (`.vs-table-scroll`) or stacked card tables (`.vs-table-responsive-cards`) on phones, and `max-width: 1680px` caps for analytical dashboards on ultrawide displays.

## 5-Point Pre-Flight & Post-Build Verification Checklist

1. **Theme Integrity:** Toggle default Crimson and Sky (`data-theme="sky"`): AppBar, primary buttons, active nav, tabs, and categorical Slice 1 switch cleanly while Debt/Absent stays red and brand text on light tints stays readable (`--vs-brand-text`).
2. **Table & Truncation Audit:** Every numeric/VND column is right-aligned with `tabular-nums`, sortable header alignment matches its column, zero badge/action columns clip (`scrollWidth <= clientWidth`), and long text columns truncate with hover tooltips.
3. **States & Feedback Coverage:** Empty (`Empty`), loading (`Skeleton` / `Spin`), inline validation error (`.vs-input--error` + `.vs-field-error`), and destructive confirmation (`Popconfirm` vs `Modal.confirm`) are all styled per spec.
4. **All-Screen Responsive Audit (Mobile-First):** Test across `375px` (phone), `640px` (phablet/small tablet), `768px` (iPad portrait), `1024px` (laptop/tablet landscape), `1440px` (desktop), and `1920px` (ultrawide): confirm `0px` horizontal page overflow (`scrollWidth <= innerWidth`), `44px` mobile touch triggers, mobile drawer/bottom-sheet modals, non-crushed charts, and clean `1680px` analytical cap on ultrawide.
5. **Keyboard & Static Lint:** Tab through interactive controls to confirm `:focus-visible` outlines appear; optionally run `python3 ~/.agents/skills/vschool-ui/scripts/audit_vschool_ui.py <path>`.
