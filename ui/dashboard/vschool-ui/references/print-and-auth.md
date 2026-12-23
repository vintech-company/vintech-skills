# Formal A4 Print Preview, Print CSS & Authentication (`vschool-ui`)

> Load this reference when building A4 accounting report print previews, printable receipts/slips, or login / role-selection screens.

---

## 1. Formal A4 Accounting Print Preview System

### 1.1 Modal Control Toolbar & Slate Viewport
- **Preview Toolbar:** `display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; padding: 10px 14px; background: #F1F5F9; border: 1px solid #CBD5E1; border-radius: 8px; margin-bottom: 14px;` (holds Orientation Portrait/Landscape toggle, Font-size / Signature toggles, and Print / Download PDF buttons).
- **Dark Slate Viewport (`.vs-a4-viewport`):** `background: #475569; padding: 20px; border-radius: 8px; max-height: 72vh; overflow: auto;`

### 1.2 Paper Sheet & Accounting Print Table (`.vs-a4-sheet`)
- **Dimensions:** Portrait `width: 210mm; min-height: 297mm` · Landscape `width: 297mm; min-height: 210mm`.
- **Typography & Surface:** `#FFFFFF` paper, `#000000` ink, `font-family: 'Times New Roman', Times, serif`, body `10.5pt`, table `9.2pt`, padding `14mm 12mm`, shadow `0 8px 24px rgba(0, 0, 0, 0.35)`.
- **Vietnamese Administrative Header Block:** 2-column flex (`justify-content: space-between`):
  - Left: Issuing Unit / School Name (bold uppercase) + Department (`Phòng Kế toán – Tài vụ`).
  - Right (centered): `CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM` (bold) + `Độc lập - Tự do - Hạnh phúc` + short rule.
- **Print Table (`table.acc-print-table`):**
  - `width: 100%; border-collapse: collapse; margin-top: 6px;`
  - Cells: `border: 1px solid #000000; padding: 4px 5px; vertical-align: middle;` (pure `#000000` gridlines are strictly for print, never screen UI).
  - Header `th`: `background-color: #E2E8F0; font-weight: bold; text-align: center;`.
  - Group Row: `background-color: #EFF6FF; font-weight: bold; color: #1E3A8A;`.
  - Total Row: `background-color: #FEF9C3; font-weight: bold;`.
- **Amount-in-Words & 3-Column Signature Block:**
  - Italic summary line beneath table: *"Bằng chữ: ... đồng chẵn."*
  - Optional dashed legend box: `margin-top: 12px; padding: 8px 11px; border: 1px dashed #64748B; background: #F8FAFC; font-size: 9.2pt; line-height: 1.45`.
  - 3-column signature block (`display: grid; grid-template-columns: repeat(3, 1fr); text-align: center; margin-top: 20px; break-inside: avoid`): `NGƯỜI LẬP BIỂU` / `KẾ TOÁN TRƯỞNG` / `HIỆU TRƯỞNG`, bold role title + italic `(Ký, ghi rõ họ tên)` + **`65px` vertical signature gap** + printed full name.

### 1.3 Actual `@media print` & Iframe A4 Stylesheet
```css
@media print {
  @page { size: A4 portrait; margin: 10mm; } /* or A4 landscape */
  body {
    background: #FFFFFF !important;
    color: #000000 !important;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  .vs-no-print, nav, header, aside, footer { display: none !important; }
  thead { display: table-header-group; }
  tr, .vs-print-keep { break-inside: avoid; page-break-inside: avoid; }
}
```
> **Legacy Anti-Pattern to Avoid:** Never copy `:contains("...")` selectors from legacy `BillInfo.css` — `:contains()` is non-standard and ignored by browsers. Use explicit `.vs-no-print` classes instead.

---

## 2. Authentication Screen (`Login` & `ChoseRole`)

- **Background Layering:** Full-viewport soft illustration backdrop (`position: relative; width: 100%; height: 100%; background-size: cover`) + optional right decorative layer (`z-index: 100`) + centered vertical flex foreground (`z-index: 200; align-items: center`).
- **Brand Lockup:** Logo `100×100px` (`margin-top: 40px`) + `60px / 700` Quicksand wordmark (never `900`).
- **Grouped Input Card:** `#FFFFFF`, `border-radius: 8px`, `padding: 5px`, `margin-top: 20px`, borderless `300px`-wide inputs (`padding: 10px 7px`) with `18px` outlined prefix icons (`margin-right: 10px`), separated by `90%`-wide `1px rgba(0, 0, 0, 0.15)` divider (`margin: 5px 5%`).
- **Submit CTA:** `width: 310px; margin-top: 30px; padding: 8px 0; border-radius: 8px; font-size: 20px; font-weight: 600; text-transform: uppercase; background: var(--vs-brand); color: #FFFFFF; box-shadow: none`.
