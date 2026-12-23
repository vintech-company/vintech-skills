# Dashboards, KPI Cards, SVG Charts & Reports Hub (`vschool-ui`)

> Load this reference when building Home/Executive dashboards, KPI strips, actionable warning banners, SVG data visualizations, or split Reports Hubs.

---

## 1. Dashboard Vertical Rhythm (`padding: 12px 16px 24px 16px`, `gap: 16px`)

1. **Compact Period Header & Switcher Bar** (`margin-bottom: 14px`)
   - Left heading: `15px / 700 / #141D49`.
   - Right inline Period Switcher capsule: `display: inline-flex; align-items: center; gap: 8px; padding: 4px 10px; border-radius: 8px; background: var(--vs-brand-tint-xs); border: 1px solid var(--vs-brand-border);` with `--vs-brand-text` `12.5px / 600` calendar label and compact `24–26px` month picker (`width: 112px; radius: 6px; font-weight: 600`). When viewing a non-current month, append `#B45309` posting-date picker (`118px`) + `22px` reset icon button.
2. **Compact Staff / Entity Summary Strip**
   - Grid: `grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 12px; margin-bottom: 16px`.
   - Horizontal link card: `#FFFFFF`, `1px solid #E5E7EB`, `radius: 10px`, `padding: 10px 16px`, `box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04)`, flex justify-between align-center.
   - Left stack: uppercase label `11.5px / 700 / #64748B`, figure `20px / 700 / #141D49 / margin-top: 2px / tabular-nums`. Right icon: `24px` `#64748B` (or `--vs-brand` on primary entity).
3. **4-Column Financial KPI Grid** (`repeat(4, minmax(0, 1fr))`, `gap: 14px`; `2 cols` `<=1100px`, `1 col` `<=580px`)
4. **Optional Actionable Warning Banner** (`min-height: 38px`)
5. **Asymmetric Charts Row** (`grid-template-columns: minmax(0, 7fr) minmax(0, 5fr); gap: 16px`; `1fr` `<=1024px`)

---

## 2. KPI Cards & Warning Banners

### 2.1 Dashboard KPI Card (`.vs-kpi-card`)
- **Shell:** `#FFFFFF`, `1px solid #E5E7EB`, **`border-left: 4px solid <accent>`**, `radius: 10px`, `padding: 14px 16px`, `box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05)`.
- **Semantic Left Accents (Invariant):** Navy `#141D49` (Total/Must-Collect) · Green `#2E7D32` (Paid) · Amber `#D48806` (Pending) · Red `#DC2626` / `#B9392E` (Debt — never turn Sky Blue!).
- **Clickable Hover:** `transform: translateY(-1px)`, `box-shadow: var(--vs-shadow-card-hover)`, tint **only** `border-top-color`, `border-right-color`, `border-bottom-color` to `var(--vs-brand-border-strong)` so the `4px` semantic left border stays intact.
- **Typography:**
  - Label: `12px / 700 / uppercase / letter-spacing: 0.02em / #64748B`.
  - Hero Figure: `22px / 700 / lh: 1.25 / margin-top: 6px / #0F172A / tabular-nums` *(keep primary figure `#0F172A` or AA-safe `#237804` / `#CF1322` — never low-contrast `#D48806` on white)*.
  - Sub-metadata: `12.5px / 400 / lh: 1.45 / margin-top: 6px / #64748B`.
  - Urgent Note: `13px / 600 / #B45309 / margin-top: 5px`.
- **Compact Report KPI Variant:** `radius: 8px; padding: 10px 14px`, label `12px / 500 / #000000`, value `17px / 700 / #000000`, sub `11.5px / #475569`.
- **Top-Border Ledger Stat Variant:** `border-top: 3px solid <semantic>; radius: 8px`, label `12px / 600 / uppercase`, value `20px / 700`.

### 2.2 Actionable Warning Banner (`.vs-banner-warning`)
- `display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 38px; padding: 8px 14px;`
- `#FFFBEB` bg, `1px solid #FCD34D`, `border-left: 4px solid #D97706`, `radius: 8px`, text `13.5px / #92400E / lh: 1.5` (ellipsis on desktop; wraps cleanly `<=900px`).
- Right CTA: `#FFFFFF` bg, `1px solid #F59E0B`, `radius: 6px`, `padding: 3px 10px`, `13px / 600 / #B45309` (hover `#FEF3C7` / `#78350F`).

---

## 3. Chart Cards & Custom SVG Data Visualization

### 3.1 Chart Card Shell (`.vs-chart-card`)
- `#FFFFFF`, `1px solid #E5E7EB`, `radius: 10px`, `padding: 16px 18px`, `box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05)`, full-height flex column.
- **Header (`gap: 10px; mb: 10px`):** Title `15px / 700 / #141D49`, Subtitle `12px / #64748B / mt: 2px`.
- **Right Controls:**
  - Compact Segmented Toggle: `height: 26px; border: 1px solid #D9D9D9; radius: 6px; overflow: hidden`, segments `padding: 0 10px; 12px / 500; #FFFFFF`, active `border-color: var(--vs-brand); color: var(--vs-brand-text); background: var(--vs-brand-tint-xs); font-weight: 600`.
  - Tinted Detail Link Pill: `padding: 3px 9px; radius: 6px; 12.5px / 600; background: var(--vs-brand-tint-sm); color: var(--vs-brand-text)` → Hover `var(--vs-brand-tint-strong)` / `var(--vs-brand-dark)`.
- **Interactive Legend Row (`mb: 8px; gap: 6px`):** Toggle pills `padding: 2px 8px; 12px / 500 / #334155; #F8FAFC; 1px solid #E2E8F0; radius: 6px`. Hidden state: `opacity: 0.42; text-decoration: line-through`. Bar swatch `9×9px` (`radius: 2px`); line swatch `14×2.5px`.
- **Chart Footer (`mt: 10px; pt: 8px; border-top: 1px dashed #E2E8F0; 12px; #475569`).**

### 3.2 SVG Plot Geometry & Donut Legend Discipline
- **Combo / Stacked Bar Plot:** Default height `252px` (`min-height: 220px`), `barRadius: 4`, dashed horizontal gridlines `#E5E7EB` (`stroke-dasharray="3 3"`), Y-axis ticks `11.5–12px` `#64748B` (nice rounded steps `1, 2, 2.5, 5, 10 × 10^n`, compact VND `500k / 12,5tr / 1,2 tỷ`), X-axis `#141D49` (rotate `-30deg` when `>14` items).
- **Series Color Rule:** Paid `#2E7D32`, Pending `#D48806`, **Debt `--vs-chart-debt` (`#B9392E`, invariant!)**, Plan/Trend line `#1E3A5F` (`stroke-width: 2.5`, hollow white circles `r: 4`, hover `r: 6`), hover band `#0F172A` at `opacity: 0.045` (`rx: 6`).
- **Donut Chart (`minmax(165px, 44%) 1fr`, `gap: 14px`; `1fr` `<=640px`):**
  - SVG `196×196px` (`viewBox 0 0 200 200`), empty track `#F1F5F9`, sibling dim `opacity: 0.72` on slice hover.
  - Inner percentage labels (`11px / 700`) rendered when slice `>= 9%`: `#FFFFFF` on dark slices, **`#0F172A` dark ink on Amber `#D48806` slice** (6.23:1 vs failing 2.87:1 white).
  - **Legend Cards (`padding: 6px 10px; radius: 8px; #F8FAFC; 1px solid #E2E8F0`):** Active/hover `--vs-brand-tint-xs` + `--vs-brand-border-strong`. **Stack `.donutValueText` (`12.5px / 700 / #0F172A / tabular-nums`) ABOVE `.donutPctText` (`11px / #64748B`) inside right-aligned `.donutLegendRight`** so the left label gets full horizontal width without aggressive truncation!
- **Floating Cursor Tooltip:** `position: fixed; z-index: 9999; pointer-events: none; min-width: 190px; max-width: 280px; padding: 8px 12px; radius: 8px; background: rgba(255,255,255,0.98); border: 1px solid #CBD5E1; box-shadow: 0 8px 20px rgba(15,23,42,0.12); 12px; #1E293B`.

---

## 4. Split Analytical Hubs (Reports Hub & Master-Preview)
- **Reports Hub:** `display: flex; gap: 14px; min-height: calc(100vh - 110px); background: #F4F6F9; padding: 4px;`
  - Left Report Tree Card: `width: 225px; flex-shrink: 0; #FFFFFF; radius: 8px; border: 1px solid #E5E7EB`. Header `padding: 12px 14px; border-bottom: 1px solid #F0F0F0; 13px / 700 / uppercase`. Active item: `#E6F4FF` bg, `#0958D9` ink `600`, `radius: 4px; padding: 6px 10px`.
  - Right Main Panel: Flex column `gap: 10px` (Top Bar card `radius: 10px; padding: 10px 16px` → Filter card → 4-col or 5-col KPI grid → Table card `radius: 10px; padding: 12px`).
- **Master-Preview Split (QR Payment Slip):** `grid-template-columns: minmax(0, 1.4fr) minmax(340px, 0.9fr); gap: 16px; align-items: start` (`1fr` `<=1150px`). Right sticky preview card: `position: sticky; top: 12px; border: 1px solid #D9D9D9; radius: 6px; padding: 12px 14px`, QR frame `200×200px` (`border: 1px solid #E5E7EB; radius: 4px; padding: 6px`).
