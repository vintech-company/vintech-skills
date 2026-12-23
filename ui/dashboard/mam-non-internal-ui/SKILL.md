---
name: mam-non-internal-ui
description: >-
  Canonical UI/UX Design System for Internal Kindergarten Operations & Management
  Portals (hệ thống quản trị nội bộ trường mầm non: chấm công, điểm danh, chấm cơm,
  sổ sức khỏe, thực đơn, kho tài liệu, thông báo nội bộ, hồ sơ cán bộ/giáo viên/trẻ).
  Activate whenever the user mentions "mam-non-internal-ui" or builds an internal
  kindergarten/preschool staff, teacher, or principal operations dashboard using
  Be Vietnam Pro, 12px calm rounded surfaces, modular list/modal/calendar primitives,
  and 3 built-in themes: Clean Staff Slate+Rose (#db2777 default), Warm Family
  Cream+Rose (data-theme="family", #fffaf7/#c2306b), and Plum Dark Mode
  (data-theme="dark", #1c1822/#ec79a7). Unlike vschool-ui (which targets Excel-dense
  light-only tuition/accounting ERP grids), mam-non-internal-ui targets airy,
  mobile-first daily staff workflows across desktop, tablet, and phone.
allowed-tools: Read
---

# Mam Non Internal UI (`mam-non-internal-ui`) Design System Skill

Apply the canonical **Mam Non Internal UI** visual language consistently across React + Vite, CSS Modules, Tailwind CSS v4, or plain HTML/CSS internal school portals.

## Progressive Disclosure Map (Read Only What Your Task Needs)

| File | When to Read |
|---|---|
| **[`DESIGN.md`](./DESIGN.md)** | **Always read first.** Compact core spec (~200 lines): YAML token header, 3-theme WCAG AA color system (Staff / Family / Dark), `Be Vietnam Pro` typography, Lucide iconography, shell geometry, `12px` radius grammar, all modular UI primitives, responsive ladder, and guardrails. |
| **[`tokens.css`](./tokens.css)** | Copy or import directly into plain CSS, React, Vite, or Tailwind v4 (`@layer mni.base` safe tokens for all 3 themes + drop-in CSS primitives + `:focus-visible` + `prefers-reduced-motion` + mobile-first rules). |
| **[`references/shell-and-navigation.md`](./references/shell-and-navigation.md)** | Building the App Shell: desktop sidebar (`248px`/`236px`), collapsible/tablet `72px` icon rail, mobile bottom tab bar + `More` bottom sheet or slide-over drawer, sticky workspace header, school-year switcher, quick search popover, notification bell drawer, `PageBreadcrumb`, `PageInfo`, and `PageNav`. |
| **[`references/tables-forms-and-primitives.md`](./references/tables-forms-and-primitives.md)** | Building operational lists, `ListRow` + `RowMenu` (incl. floating mode), floating `BulkBar`, diacritic-insensitive `FilterCombobox`, Vietnam-timezone `Calendar` & `DatePicker`, native `<dialog>` `FormModal` & `PreviewModal`, `UnsavedToast`, KPI/overview strips, and daily attendance/timekeeping tables. |
| **[`references/responsive-and-mobile-first.md`](./references/responsive-and-mobile-first.md)** | **Required for all multi-device screens:** mobile-first `320px → 1920px+` breakpoint ladder, `44px` touch vs `36px` desktop dual-density shift, iOS `16px` input anti-zoom rule, mobile bottom navigation vs drawer, bottom-sheet modals, safe-area insets, and coarse-pointer comboboxes. |
| **[`references/framework-adapters.md`](./references/framework-adapters.md)** | Wiring `--mni-*` tokens into React + Vite CSS Modules (with `ThemeProvider` & zero-flash boot script), Tailwind CSS v4 (`@theme`), or Plain HTML + CSS. |
| **[`preview.html`](./preview.html)** | Self-contained interactive portal preview (fictional *"Trường Mầm non Hoa Hồng"*) showcasing all 3 themes live, collapsible sidebar + mobile drawer, KPI strip, `FilterCombobox`, multi-select `ListRow` + `BulkBar`, `RowMenu`, `Calendar`/`DatePicker`, `PreviewModal`, and `UnsavedToast`. |
| **[`scripts/audit_mam_non_internal_ui.py`](./scripts/audit_mam_non_internal_ui.py)** | Automated pure-Python compliance linter: run `python3 <skill_dir>/scripts/audit_mam_non_internal_ui.py <file_or_dir>` to verify 3-theme token parity, dark-mode hardcoded color traps, `:focus-visible`, `prefers-reduced-motion`, touch targets, and ARIA hygiene. |

## Activation Workflow

1. **Confirm the Right Sibling System:**
   - Choose **`mam-non-internal-ui`** for daily kindergarten/preschool internal operations (chấm công, điểm danh, chấm cơm, sổ sức khỏe, thực đơn, kho tài liệu, thông báo, hồ sơ trẻ & CBNV) with airy scannable cards/lists, phone-first ergonomics, and Dark Mode.
   - Choose **`vschool-ui`** instead for Excel-dense light-only accounting ledgers, tuition invoices, and 26px spreadsheet grids.
2. **Select the Built-In Theme:**
   - **Default (`staff` / `:root`):** Clean Staff Slate + Rose (`#f8fafc` canvas, `#ffffff` cards, `#1f2937` ink, `#db2777` rose accent).
   - **Warm Variant (`data-theme="family"`):** Warm Family Cream + Rose (`#fffaf7` canvas, `#3a2e48` plum ink, `#f1e6ee` petal border, `#c2306b` rose accent).
   - **Dark Mode (`data-theme="dark"`):** Low-saturation Plum Dark (`#1c1822` canvas, `#262030` cards, `#f3edf5` ink, `#ec79a7` soft rose accent with `#1c1822` `--mni-on-accent` button text).
3. **Load Core Tokens + On-Demand References:** Read [`DESIGN.md`](./DESIGN.md), import [`tokens.css`](./tokens.css), and load only the `references/*.md` files required by your screen.
4. **Run the 5-Point Verification Checklist** and static audit script before finishing.

## Non-Negotiable Invariants

- **Typography:** `'Be Vietnam Pro', system-ui, sans-serif` (`400–700`; clamp `b, strong` to `600` in content so Vietnamese text stays calm and scannable). Apply `font-variant-numeric: tabular-nums` on every counter, time, attendance figure, and pagination status.
- **3-Theme Token Purity:** Bind every surface, ink, border, accent, and semantic tone to `--mni-*` tokens. Never hardcode `#ffffff`, `#000000`, or raw light hex fills directly on cards, buttons, popovers, or tables — doing so breaks Plum Dark Mode.
- **Dark-Mode Accent Ink Rule:** In `[data-theme="dark"]`, `#ec79a7` rose and `#f0929e` danger are lightened for dark surfaces; text on solid accent/danger buttons MUST use `var(--mni-on-accent)` / `var(--mni-on-danger)` (`#1c1822`, `6.53:1` / `7.74:1` AA/AAA), NEVER literal `#ffffff` (`2.67:1` FAIL).
- **Calm `12px` Radius Grammar & Border-First Depth:** `8px` compact inputs/buttons (desktop) · `10px` nav items, popovers, back pills · `12px` canonical cards, controls, list containers, banners · `14px` floating `BulkBar`, `UnsavedToast`, `RowMenu`, `DatePicker` popovers · `18px` `<dialog>` modals (`18px 18px 0 0` bottom sheet on mobile) · `999px` status chips & neutral row tags.
- **Lucide Outlined Icons Only:** Uniform `stroke-width: 2`, `aria-hidden="true"`, inheriting `currentColor`; icons directly inside `<button>`/`<summary>` scale to `1em` (`vertical-align: -0.125em`). Never place raw Unicode emojis in production UI chrome.
- **Native Accessibility & Layout Stability:** Set `html { scrollbar-gutter: stable; }` so `<dialog>` body-scroll locks never shift the viewport. Provide `2px solid var(--mni-accent)` `:focus-visible` outlines on every focusable control, wrap motion in `@media (prefers-reduced-motion: reduce)`, and keep `44px` minimum touch targets + `16px` input font size below `620px`.

## 5-Point Pre-Flight & Post-Build Verification Checklist

1. **3-Theme Parity Sweep:** Toggle `Staff Clean` (`:root`), `Family Warm` (`data-theme="family"`), and `Plum Dark` (`data-theme="dark"`): confirm cards, popovers, `BulkBar`, `PreviewModal`, `Calendar`, and `UnsavedToast` invert seamlessly with zero white flashes and AA-compliant button ink (`--mni-on-accent`).
2. **Primitive Interaction Audit:** Verify `FilterCombobox` handles Vietnamese diacritics (`"mam 1"` matches `"Lớp Mầm 1"`), `ListRow` checkboxes trigger floating `BulkBar` with `SelectAll` indeterminate state, `RowMenu` supports Arrow/Escape keyboard control, and `PreviewModal` locks scroll cleanly without layout jump.
3. **Mobile-First & Multi-Viewport Audit:** Test `375px` (phone), `640px` (phablet), `768px` (tablet portrait), `1024px` (laptop), `1440px` (desktop), and `1920px` (ultrawide): confirm `0px` horizontal page overflow, `44px` phone touch targets, `16px` mobile inputs, bottom-sheet modals / mobile drawer or bottom nav, and `max-width: 1320px` workspace centering.
4. **Feedback & States Coverage:** Confirm empty states, `.mni-is-refreshing` subtle opacity reload state, inline `.mni-field-error` validation (`aria-invalid="true"`), `PageInfo` contextual tooltip, and floating `UnsavedToast` are wired with `aria-live="polite"` / `role="alert"`.
5. **Automated Static Audit:** Run `python3 <skill_dir>/scripts/audit_mam_non_internal_ui.py <path>` and confirm `0` errors before shipping.
