---
name: vschool-ui
version: "2.0"
theme_default: crimson
theme_variants: [crimson, sky]
brand_primary_default: "#B9392E"
brand_primary_sky: "#009BE5"
brand_secondary_navy: "#141D49"
ink_operational: "#000000"
ink_analytical: "#141D49"
ink_muted: "#64748B"
surface_body: "#FBFBFB"
surface_card: "#FFFFFF"
surface_hub: "#F4F6F9"
border_grid: "#D9D9D9"
border_card: "#E5E7EB"
font_sans: "Quicksand"
font_mono: "Consolas"
font_print: "Times New Roman"
density: excel-dense
table_header_height: "28px"
table_row_height: "26px"
shell_header_height: "46px"
shell_sidebar_expanded: "236px"
shell_sidebar_collapsed: "60px"
responsive_strategy: "mobile-first"
breakpoints: { xs: "0px", phablet: "480px", sm: "600px", tablet: "640px", md: "768px", banner: "900px", lg: "1024px", desktop: "1100px", xl: "1280px", ultrawide: "1536px" }
radii: { tag: "4px", control: "6px", card: "8px", kpi: "10px", modal: "15px" }
---

# Design System Core Specification: Vschool UI (`vschool-ui`)

> **Version:** 2.0 (Lean Core — Progressive Disclosure Architecture)  
> **Deep-Dive References:** [`tables-and-boards.md`](./references/tables-and-boards.md) · [`responsive-and-mobile-first.md`](./references/responsive-and-mobile-first.md) · [`dashboards-and-charts.md`](./references/dashboards-and-charts.md) · [`forms-modals-and-states.md`](./references/forms-modals-and-states.md) · [`print-and-auth.md`](./references/print-and-auth.md) · [`framework-adapters.md`](./references/framework-adapters.md)  
> **Assets:** [`tokens.css`](./tokens.css) · [`preview.html`](./preview.html) · [`scripts/audit_vschool_ui.py`](./scripts/audit_vschool_ui.py)

---

## 1. Visual Theme & Atmosphere

**Vschool UI** is a **light-only, high-density, spreadsheet-grade ERP & institutional CMS design system** engineered for accountants, school administrators, and teachers who scan and reconcile hundreds of financial, attendance, and student records daily.

- **Excel-First Operational Density:** Tables default to `28px` headers, `26px` compact rows, `4px 8px` cell padding, full `1px solid #D9D9D9` cell gridlines, and strict right-aligned `tabular-nums` currency columns.
- **High-Contrast Legibility:** Operational data, tables, and forms use **pure black `#000000`** ink paired with geometric rounded **Quicksand** typography so dense `12px–13px` Vietnamese diacritics stay crisp on bright office displays.
- **Dual Visual Register:** Operational workspaces stay ultra-compact and border-first (`8px` card padding, zero shadow); analytical dashboards step up to Deep Navy (`#141D49`) titles, `10px` KPI/chart cards with `4px` left semantic strips, `#64748B` muted captions, and restrained micro-shadows (`0 1px 3px rgba(15, 23, 42, 0.05)`).
- **Single Themeable Brand Accent:** One primary hue anchors the `46px` AppBar, primary buttons, active sidebar indicator, and active tabs: **School Crimson `#B9392E`** (default) or **Internal Sky `#009BE5`** (`data-theme="sky"`), while financial semantics (Paid, Debt, Warning, Summary) remain invariant across all themes.

---

## 2. Color Palette & WCAG AA Roles

### 2.1 Brand Accents (Dynamic Tint Derivation)
All 8 tint/rail/border tokens derive automatically from `--vs-brand-rgb` (`rgba(var(--vs-brand-rgb), 0.06..0.35)`). To re-theme for a new project, override only the 5 core brand tokens:

| Token | Crimson Default (`:root`) | Sky Variant (`[data-theme="sky"]`) | Role |
|---|---|---|---|
| `--vs-brand` | `#B9392E` | `#009BE5` *(AA-strict alt: `#0077B6`)* | Top AppBar fill, primary buttons, active indicator bars |
| `--vs-brand-rgb` | `185, 57, 46` | `0, 155, 229` | Drives `--vs-brand-tint-xs..strong`, `--vs-brand-rail`, `--vs-brand-border*` |
| `--vs-brand-hover` | `#A02A20` | `#007BB8` | Primary button hover/focus |
| `--vs-brand-dark` | `#962B22` | `#006DB3` | Deepened hover ink inside tinted pills |
| `--vs-brand-text` | `#B9392E` *(5.56:1)* | `#006DB3` *(5.47:1 white / 4.91:1 tint)* | **WCAG AA-safe brand text** on white & tinted surfaces (active nav, tabs, pills, pagination) |

> **WCAG Contrast Note on Sky (`#009BE5`):** White text on `#009BE5` is `3.08:1` (passes AA Large/UI, matches legacy Internal CMS parity). Use `--vs-brand-text` (`#006DB3`) for all brand-colored text on light/tinted surfaces, and optionally swap `--vs-brand` to `--vs-brand-aa-sky` (`#0077B6`, `4.87:1`) when strict WCAG AA normal text on buttons/headers is required.

### 2.2 Surfaces, Neutrals & Ink Hierarchy
| Category | Token | Hex / Value | Role |
|---|---|---|---|
| **Surfaces** | `--vs-bg-body` / `--vs-bg-surface` / `--vs-bg-hub` | `#FBFBFB` / `#FFFFFF` / `#F4F6F9` | Root canvas / Cards & tables / Split hub backdrop |
| **Subtle Fills** | `--vs-bg-table-head` / `--vs-bg-panel` / `--vs-bg-group` / `--vs-bg-zebra` | `#F4F5F7` / `#F8FAFC` / `#F4F6F8` / `#F7F9FA` | Table `<thead>` / Lookup bars & chips / Inactive nav groups / Matrix zebra |
| **Operational Ink** | `--vs-ink-primary` / `--vs-ink-charcoal` | `#000000` / `#262626` | Tables, forms, inputs, active labels / Dense sub-dates & tiles |
| **Analytical Ink** | `--vs-ink-heading` / `--vs-ink-strong` | `#141D49` / `#0F172A` | Dashboard & chart titles / KPI hero values, totals, tooltip titles |
| **Secondary Ink** | `--vs-ink-body` / `--vs-ink-nav` / `--vs-ink-secondary` | `#1E293B` / `#334155` / `#475569` | Group titles / Nav items / Secondary labels & chip text |
| **Muted Ink** | `--vs-ink-muted` / `--vs-ink-tertiary` / `--vs-ink-disabled` | `#64748B` / `#595959` *(AA 7:1)* / `#BFBFBF` | Captions, axes, KPI labels / Timestamps & micro-headers / Disabled |
| **Borders** | `--vs-border-grid` / `--vs-border-card` / `--vs-border-panel` / `--vs-border-strong` | `#D9D9D9` / `#E5E7EB` / `#E2E8F0` / `#CBD5E1` | Excel grid & inputs / Cards / Filter panels / Tooltips & total top rule |
| **Interactive Blue** | `--vs-link` / `--vs-link-text` / `--vs-link-strong` / `--vs-select-tint` / `--vs-select-focused` | `#1677FF` / `#0958D9` *(AA 6.16:1)* / `#096DD9` / `#E6F4FF` / `#BAE0FF` | Borders & focus / Link text / Code badges & selected master row / Hover wash / Focused row |

### 2.3 Invariant Semantic Financial & Chart Palette
Never re-color these when switching brand themes:
- **Paid / Surplus / Present:** Text `--vs-success-text` (`#237804`, AA `5.59:1`), Fill/KPI `--vs-success` (`#2E7D32`, AA `5.13:1`), Tint `#F6FFED`, Border `#B7EB8F`.
- **Debt / Absent / Danger:** Text `--vs-danger` (`#CF1322`, AA `5.57:1`), KPI/Alert `--vs-danger-kpi` (`#DC2626`, AA `4.83:1`), Chart Debt `--vs-chart-debt` (`#B9392E`), Tint `#FFF1F0` / `#FEF2F2`, Border `#FFA39E` / `#FECACA`.
- **Pending / Carry / Warning:** Text `--vs-warning-text` (`#B45309`, AA `5.02:1`), Banner Body `--vs-warning-ink` (`#92400E`, AA `6.82:1`), Chart/Strip `--vs-warning` (`#D48806`), Tint `#FFFBEB` / `#FFF7E6`, Border `#FCD34D` / `#FFD591`.
- **Editable Total / Annual:** Ink `#531DAB`, Border/KPI `#722ED1`, Tint `#F9F0FF`, Border `#D3ADF7`.
- **Special Rows:** Group `#EFF6FF` · Summary/Total `#FEF9C3` (`border-top: 2px solid #CBD5E1`) · Vintage Ledger Header `#FAF0DF` / Ink `#8C4E00`.
- **7-Color Chart Series:** `1: var(--vs-chart-1)` (adapts to brand) · `2: #1E3A5F` · `3: #2E7D32` · `4: #D48806` *(use `#0F172A` dark ink for inner slice labels!)* · `5: #0F766E` · `6: #7C5846` · `7: #64748B`.

---

## 3. Typography & Iconography

### 3.1 Font Stacks & Scale
- **UI Sans:** `'Quicksand', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif` — load Google Fonts weights **`300;400;500;600;700`** (maximum real weight is `700`; never use `800`/`900`).
- **Monospace IDs:** `Consolas, 'SFMono-Regular', Menlo, Monaco, monospace` (receipt/invoice/tax codes).
- **A4 Print Serif:** `'Times New Roman', Times, serif` (strictly for formal print sheets).

| Role | Token | Size | Weight | Line Height | Color |
|---|---|---:|---:|---:|---|
| Auth Brand Wordmark | `--vs-text-splash` | `60px` | `700` | `1.1` | `#000000` |
| Dashboard KPI Hero | `--vs-text-4xl` | `22px` | `700` | `1.25` | `#0F172A` *(tabular)* |
| Page H1 / Popup Title / Ledger KPI | `--vs-text-3xl` | `20px` | `600–700` | `1.3` | `#141D49` / `#000000` |
| Sidebar Wordmark / Compact KPI | `--vs-text-2xl` | `17px` | `700` | `1.25` | `#000000` |
| Report Title (H2) / Modal Summary | `--vs-text-xl` | `16px` | `600–700` | `1.35` | `#000000` |
| Top AppBar / Chart Card Title | `--vs-text-lg` | `15px` | `600–700` | `1.35` | `#FFFFFF` / `#141D49` |
| Breadcrumbs / Inputs / Modal CTA | `--vs-text-md` | `14px` | `500–600` | `1.4` | `#000000` |
| **Canonical Body / Table / Nav / Tab** | `--vs-text-base` | **`13px`** | `400–600` | `1.3` | `#000000` |
| Inline Actions / Matrix TH / Chips / Group Title | `--vs-text-dense` | `12.5px` | `500–700` | `1.3` | `#000000` / `#1E293B` |
| Captions / Pagination / Legends / Uppercase KPI Label | `--vs-text-sm` | `12px` | `500–700` | `1.35` | `#64748B` |
| Table Tags / Axis Ticks / Micro Timestamps | `--vs-text-xs` / `2xs` | `11.5px` / `11px` | `500–700` | `1.15–1.3` | `#595959` / `#64748B` |

- **Numeric & Vietnamese Formatting Rules:** Always apply `font-variant-numeric: tabular-nums; font-feature-settings: "tnum";` on every right-aligned numeric cell, KPI figure, and stacked datetime. Format VND with dot separators (`1.250.000 đ`), compact axes (`500k`, `12,5tr`, `1,2 tỷ`), dates (`DD/MM/YYYY`), periods (`T03/2026`). Keep standard buttons in natural sentence case (`text-transform: none`).

### 3.2 Iconography Standard
- **Style:** **Outlined line icons only** — `@mui/icons-material/*Outlined` for navigation/shell, `@ant-design/icons` Outlined for tables/forms/buttons, or **Lucide** (`stroke-width: 1.75`) for framework-agnostic builds.
- **Canonical Sizes:** `24px` (summary strip icons) · `19px` (Home nav item) · `18px` (sidebar collapse toggle, form input prefixes) · `17px` (sidebar child nav items & chevrons) · `14px` (buttons, filter prefixes, inline badges) · `11px` (micro edit hint inside pills).
- **Hard Rule:** Never use raw Unicode emojis (`📅`, `⚠`, `⌂`, `▤`, `✎`) in production UI chrome — always render crisp vector icons inheriting `currentColor`.

---

## 4. Core Shell & Mode A Table (At a Glance)

### 4.1 Application Shell
- **Sticky Top AppBar:** `height: 46px`, `position: sticky; top: 0; z-index: 999`, solid `var(--vs-brand)`, `box-shadow: none`, `padding: 0 16px` (`0 8px` on `<600px`). Title `15px / 600 / #FFFFFF`; avatar `30×30px` with `1.5px solid #FFFFFF`; optional on-brand controls in translucent `rgba(0,0,0,0.16)` `8px`-radius capsule; account dropdown items `padding: 12px 10px` with `1px solid var(--vs-border-menu-divider)` (`#CCCCCC`).
- **Collapsible Sidebar Drawer:** Expanded `236px` · Collapsed `60px` · `transition: width 0.25s cubic-bezier(0.4, 0, 0.2, 1)` · `#FFFFFF` bg · `border-right: 1px solid rgba(0,0,0,0.12)` · `z-index: 900`.
  - Logo bar `46px` (aligns 1:1 with AppBar); when collapsed, logo fades to `opacity: 0.15` on hover revealing `20px` `--vs-brand` expand arrow, plus a centered expand button in the collapsed footer.
  - Accordion group headers (`36px`, `radius: 7px`, `#F4F6F8` default → `--vs-brand-tint-sm` + `--vs-brand-border` + `--vs-brand-text` when active); **hidden in `60px` collapsed mode**, leaving centered child icons separated by `1px solid rgba(0,0,0,0.08)` dividers and right-placed tooltips.
  - Child list rail: `margin-left: 16px; padding-left: 6px; border-left: 2px solid var(--vs-brand-rail)`.
  - Child item (`34px`, `radius: 6px`, `13px / 500`): selected uses `--vs-brand-tint-md`, `--vs-brand-text`, `600`, and a `3px × 60%` (`top: 20%`) vertical left indicator pill (`background: var(--vs-brand)`).
  - **Auto-Collapse Rule:** Automatically collapse to `60px` on detail sub-routes and split analytical hubs (Reports Hub); restore `localStorage` preference on list pages.
- **Breadcrumb Bar + Work Period Chip + Sub-Tabs:** Breadcrumb `margin: 12px 16px 12px 24px` (`14px`, ancestor `--vs-link-text`, current `#000000 / 600`), right-aligned `30px` Work Period chip (current `#E6F4FF`/`#91CAFF`/`#0958D9`; historical `#FFFBE6`/`#FFE58F`/`#92400E`). Optional Sub-Tab bar `min-height: 40px`, `border-bottom: 1px solid #E0E0E0`, selected tab `--vs-brand-text` + `2px` `--vs-brand` indicator.

### 4.2 Mode A — Excel-Dense Standard Table (Core Primitive)
- Outer `1px solid #D9D9D9` container (`margin: 4px 0`).
- `<thead> th`: `height: 28px`, `padding: 4px 8px`, `13px / 600 / #000000`, `background: #F4F5F7`, `1px solid #D9D9D9` right + bottom borders, `white-space: nowrap`, sortable header alignment mirrored to column alignment.
- `<tbody> td`: `min-height: 26px` (`~30–32px` when hosting a 2-line stacked datetime), `padding: 4px 8px`, `13px / #000000`, `1px solid #D9D9D9` gridlines.
- **Truncation & Clipping Discipline:** Apply `white-space: nowrap; overflow: hidden; text-overflow: ellipsis` ONLY on free-text columns (paired with hover tooltip). **Status badge columns (`.vs-td-badge`) and Action columns (`.vs-td-actions`) MUST set `overflow: visible` and explicit `min-width`** so badges and inline action links never clip!
- **In-Cell Sizing:** Buttons `22px` (`padding: 0 6px; font-size: 12px; radius: 4px`); Tags `20px` (`padding: 0 6px; font-size: 11.5px; radius: 4px`); Inline text actions `padding: 2px 6px; radius: 4px; hover bg: rgba(0,0,0,0.06)`.
- **Compact Pagination:** `margin: 6px 0`, `26×26px` buttons (`radius: 4px`, `12px`), active button `border-color: var(--vs-brand); color: var(--vs-brand-text); font-weight: 700`.

> *For Mode B Matrix, Mode C Vintage Ledger, Inline Editable Spreadsheets, `FilterField`, Bulk Bars, Attendance Toggles, and Progress Popovers → read [`references/tables-and-boards.md`](./references/tables-and-boards.md).*

---

## 5. Layout, Elevation, Motion & Responsive Breakpoints

- **Spacing Scale (`4px` grid + `2/6/10px` dense half-steps):** Content wrapper `padding: 0 8px`; CRUD/Config page inner wrapper `padding: 4px 16px 24px`; Home dashboard `padding: 12px 16px 24px 16px`; filter gaps `8px`; card/section gaps `12px–16px`; compact card body `8px`; KPI card `14px 16px`; Chart card `16px 18px`; Modal `24px 32px`.
- **Elevation Ladder:** `L0` Flat `none` (AppBar, Sidebar, Buttons, Tables) · `L1` Micro `0 1px 3px rgba(15,23,42,0.05)` (KPI/Chart cards) · `L2` Hover Lift `0 4px 12px rgba(20,29,73,0.09)` + `translateY(-1px)` (tint only top/right/bottom border, preserve `4px` left accent!) · `L3` Popover/Tooltip `0 8px 20px rgba(15,23,42,0.12)` · `L4` Modal `0 6px 16px rgba(0,0,0,0.08), 0 3px 6px -4px rgba(0,0,0,0.12)` · Sticky Edge `inset 10px 0 8px -8px rgba(0,0,0,0.15)`.
- **Z-Index Layers:** Sticky cell `2` · Sticky head `3` · Auth bg `100` · Auth form `200` · Sidebar `900` · AppBar `999` · Modal `1000` · Fullscreen popup `2000` · Floating chart tooltip `9999`.
- **Motion:** `cubic-bezier(0.4, 0, 0.2, 1)` — `0.12s` hover bands, `0.15s` card lifts & pills, `0.20s` nav & inputs, `0.25s` sidebar width & bar heights. Respect `@media (prefers-reduced-motion: reduce)`.
- **Mobile-First Breakpoint Ladder (`min-width`, `320px` → `1920px+`):**
  - **Base (`0–479px` Phone):** `1fr` stacking, `52px` AppBar (+ `env(safe-area-inset-top)`), `44×44px` icon touch targets, `40px` mobile inputs (`16px` font to block iOS zoom), `236px` slide-over drawer, bottom-sheet modals (`border-radius: 15px 15px 0 0`), swipeable sub-tabs, and tables using either `.vs-table-scroll` (sticky first column) or `.vs-table-responsive-cards` (`data-label` stacked cards).
  - **`>= 480px` (Large Phone):** Summary strip → `2 cols`, horizontal modal footers.
  - **`>= 600px / 640px` (Tablet Portrait):** Persistent `60px` collapsed sidebar rail appears, AppBar returns to `46px`, KPI grid → `2 cols`, Donut → 2-col (`minmax(165px, 44%) 1fr`), `.vs-table-responsive-cards` switches to full Mode A Excel-Dense grid, modals center (`15px` all corners), vertical forms → `2 cols`.
  - **`>= 768px / 900px` (Tablet Landscape):** Warning banner aligns horizontally (`>=900px`), inline filter bars, desktop `32px` control density.
  - **`>= 1024px / 1100px / 1150px` (Desktop):** Expanded `236px` sidebar (auto-collapses to `60px` on detail/report hubs), `7fr / 5fr` charts (`>=1024px`), `4-col` KPI & split Reports Hub (`>=1100px`), `1.4fr / 0.9fr` master-preview (`>=1150px`).
  - **`>= 1280px` (Wide Desktop):** `5-col` accounting KPI grid, `1200–1380px` operational modals.
  - **`>= 1536px` (Ultrawide 2K/4K):** Analytical dashboards & forms cap at `max-width: 1680px; margin: 0 auto` (`.vs-container-analytical`); wide accounting tables stay `100%` fluid (`.vs-container-fluid`).
  - *Always set `min-width: 0; max-width: 100%` on flex main columns and verify `0px` horizontal page overflow on every screen size. Full details in [`references/responsive-and-mobile-first.md`](./references/responsive-and-mobile-first.md).*

---

## 6. Do's & Don'ts (Anti-Slop & Legacy Guardrails)

### Do's
- **DO** enforce `Quicksand` (`400–700`), `#000000` operational ink, `#141D49` analytical headings, and `tabular-nums` right-aligned numeric columns.
- **DO** bind brand accents to `--vs-brand*` and use `--vs-brand-text` on light/tinted surfaces so Crimson, Sky, and custom themes all stay WCAG AA compliant.
- **DO** provide visible `:focus-visible` outlines (`2px solid #1677FF; outline-offset: 2px`) on every focusable control.
- **DO** keep buttons flat (`box-shadow: none`, sentence case) and rely on `1px` crisp borders (`#D9D9D9`, `#E5E7EB`, `#E2E8F0`).
- **DO** give status-badge and row-action table cells `overflow: visible` and sufficient `min-width` so badges and links never clip.

### Don'ts
- **DON'T** bind semantic Debt/Unpaid metrics or bars to `--vs-brand` (use invariant `--vs-chart-debt` / `--vs-danger` so Debt never turns sky-blue).
- **DON'T** use `outline: none` without a `:focus-visible` replacement, or `font-weight: 900` on Quicksand, or raw Unicode emojis in UI chrome.
- **DON'T** emit legacy CSS hacks (`div[style*="marginBottom: 16"]`, blanket `!important`, non-standard `:contains(...)` selectors, or hardcoded `#B9392E`/`#009BE5` inline).
- **DON'T** use `999px` pill status tags inside tables (must be `4px`), loose `16px+` vertical table cell padding, dark mode, glassmorphism, or gradient headers.
- **DON'T** let AntD's hidden `tr.ant-table-measure-row` render stray top gaps — collapse its height/padding/border to `0`.

---

## 7. Agent Prompt Guide

- **CRUD Management Page:** *"Build a Student Billing List using `vschool-ui` (read `DESIGN.md` + `references/tables-and-boards.md`): 46px sticky header, 236px/60px collapsible sidebar, breadcrumb + Work Period chip, `FilterField` toolbar (`gap: 8px`), bulk-selection info bar, Mode A Excel-Dense table (`28px` `#F4F5F7` head, `26px` rows, `1px #D9D9D9` grid, `tabular-nums` VND, 4-color inline row actions with `overflow: visible`), and `26px` pagination."*
- **Executive Finance Dashboard:** *"Create a Finance Dashboard using `vschool-ui` (read `DESIGN.md` + `references/dashboards-and-charts.md`): compact period switcher, 4-card staff summary strip, 4-column `4px`-left-accent KPI cards, amber `#FFFBEB` warning banner, `7fr/5fr` SVG Combo Bar+Line & Donut cards (stacked value/pct legend, invariant `--vs-chart-debt` red), plus `Skeleton` loading states."*
- **Internal Admin Portal (`sky` variant):** *"Apply `vschool-ui` with `data-theme="sky"` (`#009BE5` chrome, `#006DB3` `--vs-brand-text` on light surfaces). Keep Debt red (`--vs-chart-debt`), Quicksand `400–700`, `#000000` operational ink, Mode A tables, and `15px` modals."*
