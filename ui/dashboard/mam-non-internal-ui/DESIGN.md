---
name: mam-non-internal-ui
version: "1.0"
theme_default: staff
theme_variants: [staff, family, dark]
staff_bg: "#f8fafc"
staff_surface: "#ffffff"
staff_ink: "#1f2937"
staff_muted: "#6b7280"
staff_accent: "#db2777"
staff_accent_dark: "#be185d"
family_bg: "#fffaf7"
family_surface: "#ffffff"
family_ink: "#3a2e48"
family_muted: "#76698a"
family_accent: "#c2306b"
family_accent_dark: "#9f2456"
dark_bg: "#1c1822"
dark_surface: "#262030"
dark_ink: "#f3edf5"
dark_muted: "#b5a9c2"
dark_accent: "#ec79a7"
dark_accent_dark: "#f59bbf"
dark_on_accent: "#1c1822"
font_sans: "Be Vietnam Pro"
font_mono: "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
density: dual-density
control_height_mobile: "44px"
control_height_desktop: "36px"
shell_header_height_mobile: "64px"
shell_header_height_desktop: "56px"
shell_sidebar_expanded: "248px"
shell_sidebar_desktop_compact: "236px"
shell_sidebar_rail: "72px"
workspace_max_width: "1320px"
responsive_strategy: "mobile-first"
breakpoints: { xs: "0px", phablet: "480px", mobile_nav: "620px", sm: "640px", md: "768px", desktop_density: "769px", lg: "1024px", xl: "1280px", ultrawide: "1536px" }
radii: { sm: "8px", md: "10px", card: "12px", popover: "14px", modal: "18px", pill: "999px" }
---

# Design System Core Spec: Mam Non Internal UI (`mam-non-internal-ui`)

> **Version:** 1.0 (3-Theme Internal Kindergarten Portal — Progressive Disclosure)  
> **References:** [`shell-and-navigation.md`](./references/shell-and-navigation.md) · [`tables-forms-and-primitives.md`](./references/tables-forms-and-primitives.md) · [`responsive-and-mobile-first.md`](./references/responsive-and-mobile-first.md) · [`framework-adapters.md`](./references/framework-adapters.md)  
> **Assets:** [`tokens.css`](./tokens.css) · [`preview.html`](./preview.html) · [`scripts/audit_mam_non_internal_ui.py`](./scripts/audit_mam_non_internal_ui.py)

---

## 1. Visual Theme, Atmosphere & Positioning

**Mam Non Internal UI** is a **calm, three-theme, mobile-first internal school operations system** for principals, homeroom teachers, kitchen staff, and office coordinators managing attendance, meal counts, timekeeping, health records, menus, folders, and internal notices.

- **Calm Operations vs. `vschool-ui`:** Sibling `vschool-ui` is a light-only, Excel-dense accounting ERP (`26px` gridlines, `#000000` ink, `Quicksand`). `mam-non-internal-ui` pairs **Be Vietnam Pro**, airy `12px` bordered cards, soft rose/plum/botanical accents, Dark Mode, and `44px` phone touch targets that step smoothly to `36px` on desktop (`>= 769px`).
- **Three Built-In Themes Under One Token Contract:**
  1. **Clean Staff (`:root` default):** `#f8fafc` slate canvas, `#ffffff` cards, `#1f2937` ink, `#db2777` rose accent.
  2. **Warm Family (`[data-theme="family"]`):** `#fffaf7` cream canvas, `#f1e6ee` petal border, `#3a2e48` plum ink, `#c2306b` rose accent.
  3. **Plum Dark (`[data-theme="dark"]`):** Low-saturation `#1c1822` plum canvas (never pure black), `#262030` cards, `#f3edf5` ink, `#ec79a7` soft rose accent with dark `#1c1822` `--mni-on-accent` button ink.

---

## 2. Three-Theme Color System & WCAG AA Audit

### 2.1 Core Surfaces, Ink, Borders & Brand Accents

| Token | Staff (`:root`) | Family (`family`) | Plum Dark (`dark`) | Role & Verified Contrast |
|---|---|---|---|---|
| `--mni-bg` | `#f8fafc` | `#fffaf7` | `#1c1822` | Viewport & workspace canvas |
| `--mni-surface` | `#ffffff` | `#ffffff` | `#262030` | Cards, sidebar, header, modals, popovers |
| `--mni-surface-hover` | `#f1f5f9` | `#fffafc` | `#2d2637` | Table row hover & subtle surface lift |
| `--mni-surface-muted` | `#f1f5f9` | `#f0f1f3` | `#302838` | Table `<thead>`, neutral tags, chips |
| `--mni-ink` | `#1f2937` | `#3a2e48` | `#f3edf5` | Primary ink — `14.68:1` / `12.62:1` / `13.70:1` (**AAA**) |
| `--mni-muted` | `#6b7280` | `#76698a` | `#b5a9c2` | Secondary labels — `4.83:1` / `5.05:1` / `7.07:1` (**AA+**) |
| `--mni-line` | `#e5e7eb` | `#f1e6ee` | `#3a3244` | Card/shell borders, row hairlines |
| `--mni-line-strong` | `#cbd5e1` | `#d8cbd5` | `#4d4358` | Inputs, toggles, floating bar borders |
| `--mni-accent` | `#db2777` | `#c2306b` | `#ec79a7` | Primary CTAs, checkboxes, focus ring |
| `--mni-accent-dark` | `#be185d` | `#9f2456` | `#f59bbf` | Hover fill & ink on soft tints (`5.14:1` / `6.23:1` / `6.65:1` **AA**) |
| `--mni-accent-soft` | `#fce7f3` | `#ffe6ef` | `#43243a` | Active nav pill, selected chips, badges |
| `--mni-accent-tint` | `#fdf2f8` | `#fff3f7` | `#33242f` | Secondary button fill, menu hover wash |
| `--mni-on-accent` | `#ffffff` *(4.60:1)* | `#ffffff` *(5.34:1)* | `#1c1822` *(6.53:1)* | **Mandatory** foreground on `--mni-accent` buttons |
| `--mni-backdrop` | `rgb(15 23 42 / 42%)` | `rgb(58 46 72 / 38%)` | `rgb(10 7 14 / 68%)` | `<dialog>::backdrop` & drawer scrim |

> **Dark-Mode Accent Guardrail:** White `#ffffff` on Dark Mode `#ec79a7` is **`2.67:1` (FAIL)**. Always bind solid accent buttons to `var(--mni-on-accent)` (`#1c1822`, `6.53:1` AA) and danger buttons to `var(--mni-on-danger)` (`#1c1822`, `7.74:1` AAA on `#f0929e`).

### 2.2 Semantic Status & Operational Tones

| Role | Staff (`ink` / `soft`) | Family (`ink` / `soft`) | Dark (`ink` / `soft`) | Verified Ratio (ink on soft) |
|---|---|---|---|---|
| **Success (`green`)** | `#166534` / `#dcfce7` | `#287e4b` / `#e3f6ea`* | `#7fd3a0` / `#1f3a2b` | `6.49:1` · `4.46:1`* · `6.91:1` |
| **Warning (`sun`)** | `#92400e` / `#fef3c7` | `#956019` / `#fff2da` | `#e8b565` / `#3e3120` | `6.37:1` · `4.78:1` · `6.74:1` |
| **Info (`sky`)** | `#0369a1` / `#e0f2fe` | `#177a92` / `#dcf2f9`* | `#7ccbe0` / `#1c3440` | `5.17:1` · `4.28:1`* · `7.11:1` |
| **Danger (`danger`)** | `#b91c1c` / `#fee2e2` | `#b4233c` / `#fee2e2` | `#f0929e` / `#4a2229` | `6.47:1` (surface) · `6.47:1` · `6.00:1` |
| **Folder (`purple`)** | `#5b21b6` / `#ede9fe` | `#5b21b6` / `#ede9fe` | `#c4b5fd` / `#2e2250` | `8.32:1` · `8.32:1` · `7.19:1` |
| **Toast Solid** | `#15803d` (`#fff`) | `#258551` (`#fff`) | `#258551` (`#fff`) | `5.13:1` · `4.61:1` · `4.61:1` (**AA**) |

*\*Family strict-AA small-text companions in `tokens.css`: `--mni-green-ink-aa: #237444` (`5.05:1`) and `--mni-sky-ink-aa: #136b80` (`5.04:1`).*

---

## 3. Typography & Iconography

### 3.1 Font Loading & Type Scale
- **Primary Sans:** `'Be Vietnam Pro', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif` (`400;500;600;700`, `font-display: swap`). Self-host WOFF2 (`vietnamese`, `latin-ext`, `latin` subsets) for school LAN/PWA speed or load via Google Fonts.
- **Weight & Numeric Discipline:** Clamp `b, strong { font-weight: 600; }`; never use `800`/`900`. Apply `font-variant-numeric: tabular-nums;` on every KPI figure, meal count, clock, badge counter, and pagination status.

| Role | Token | Size | Weight | Line Height |
|---|---|---:|---:|---:|
| KPI Hero Value | `--mni-text-hero` | `1.75rem` (`28px`) | `700` | `1.15` |
| Page Title `<h1>` | `--mni-text-2xl` | `1.5rem` (`1.375rem` desktop) | `600` | `1.25` |
| Section `<h2>` / Modal Title | `--mni-text-xl` | `1.125rem` (`18px`) | `600` | `1.35` |
| Card Heading `<h3>` | `--mni-text-lg` | `1rem` (`16px`) | `600` | `1.4` |
| **Canonical Body / Mobile Inputs** | `--mni-text-base` | **`0.875rem` (`14px`)** | `400–500` | `1.5` |
| Compact Desktop Controls / Nav / Table | `--mni-text-sm` | `0.8125rem` (`13px`) | `400–600` | `1.4` |
| Table `<th>` / Labels / Timestamps | `--mni-text-xs` | `0.75rem` (`12px`) | `500–600` | `1.35` |
| Micro Tags / Mobile Tab Labels | `--mni-text-2xs` | `0.6875rem` (`11px`) | `500–600` | `1.35` |

### 3.2 Iconography (`AppIcon`)
- **Lucide Outlined Icons** (`stroke-width: 2`, `aria-hidden="true"`, inheriting `currentColor`).
- Inline button/summary icons inherit label size via `:where(button, summary) > :where(.mni-icon) { width: 1em; height: 1em; vertical-align: -0.125em; }`. Icon-only buttons use `17px`; nav items `20px`; KPI tiles `20px` inside `38×38px` tinted boxes.
- **Hard Rule:** Zero raw Unicode emojis in production UI chrome.

---

## 4. App Shell Geometry & `12px` Radius Grammar

- **3-State Adaptive Shell:**
  - **Desktop (`>= 1024px`):** Persistent `236–248px` left sidebar (collapsible to `72px` rail) + workspace centered at `--mni-workspace-max: 1320px`. Pinned sidebar footer houses `AccountMenu`.
  - **Tablet (`620–1023px`):** Persistent `72px` icon-only rail; `AccountMenu` flies out to the right (`left: calc(100% + 8px)`).
  - **Mobile (`< 620px`):** Full-width workspace (`padding-bottom: calc(80px + env(safe-area-inset-bottom))`) with either the canonical **5-slot Fixed Bottom Tab Bar** (`4` daily tabs + `Thêm` native `<dialog>` bottom sheet) OR a **Slide-Over Drawer** (`width: min(280px, 84vw); z-index: 60`).
- **Sticky Workspace Header:** `56px` desktop (`64px` mobile + safe-area top), `background: var(--mni-surface)`, `border-bottom: 1px solid var(--mni-line)`, hosting School Year selector, Notification Bell badge, Quick Search launcher, and 3-way Theme Switcher.
- **Unified Radius Scale:** `8px` desktop controls/calendar cells · `10px` nav items/popovers/tiles · **`12px` canonical cards, controls, list frames, banners** · `14px` floating `BulkBar`/`UnsavedToast`/`RowMenu`/`DatePicker` · `18px` `<dialog>` modals (`18px 18px 0 0` bottom sheet on mobile) · `999px` badges & tags.

---

## 5. Modular UI Primitives (Core Spec)

Detailed markup & interaction patterns live in [`references/tables-forms-and-primitives.md`](./references/tables-forms-and-primitives.md):

1. **`PageBreadcrumb`:** `<nav aria-label="Đường dẫn trang">` with muted `/` separators, `36–44px` link targets, current `aria-current="page"` in `--mni-ink` `600`.
2. **`PageInfo`:** `26×26px` `ⓘ` trigger beside `<h1>`, hidden automatically via `:has(.mni-page-info-tip:empty)`; opens on hover/focus/tap (`fixed` full-width below `620px`).
3. **`ListRow` & `ListRows`:** Card-hosted CSS grid (`select | lead | title + tags | actions`); below `620px` tags span full width under title; at `>= 769px` lead tightens `36px → 32px` and title to `13px`.
4. **`RowMenu`:** `role="menu"` `⋮` popover (`min-width: 188px`, `14px` radius), ArrowUp/ArrowDown cycle, `Escape` returns focus to trigger, `.is-danger` red item, and `floating` fixed positioning inside scrolling tables.
5. **`BulkBar`:** Fixed centered bottom bar (`z-index: 40`, `bottom: 24px` desktop / `calc(80px + safe-area)` mobile) with `aria-live="polite"` count, batch actions, `×` clear button, and 3-state `indeterminate` `SelectAllCheckbox`.
6. **`FilterCombobox`:** Vietnamese diacritic-insensitive searchable combobox (`NFD` + `đ → d`); top 5 matches + autoFocus on desktop; scrollable full list with `44px` rows and **no autoFocus** on `pointer: coarse` touch screens.
7. **`Calendar` & `DatePicker`:** Monday-first (`T2–CN`) Vietnam timezone (`Asia/Ho_Chi_Minh`) grid supporting single & range picks (`.is-today`, `.is-endpoint` using `--mni-on-accent`, `.is-in-range`), Month+Year jump selects, and `.is-upward` flip.
8. **`FormModal` & `PreviewModal`:** Native `<dialog>` (`showModal()`) paired with `html { scrollbar-gutter: stable; }` to avoid layout shift, focus return on close, `560px` (`1040px` A4 preview) desktop, bottom sheet on `< 620px`.
9. **`UnsavedToast`:** Floating dirty-form bar anchored identically to `BulkBar` with `--mni-sun-ink` alert message + `Hủy` / `Lưu thay đổi` buttons.
10. **`ViewToggle` & `Pagination`:** Segmented `aria-pressed` toggles (`grid`/`list`/`table`) and `tabular-nums` pagination with upward-opening page-size selector.

---

## 6. Layout, Elevation, Motion & Responsive Breakpoints

- **Spacing (`4px` grid):** `--mni-space-1..6` (`4px` to `24px`); workspace horizontal gutter `16px → 24px (620px+) → 32px (1280px+)`.
- **Elevation (RGB-Tokenized):** `L0` Flat (sidebar, header, buttons) · `L1` Card `0 4px 16px rgb(var(--mni-shadow-rgb)/5%)` · `L2` Popover `0 12px 28px /14%` · `L3` Floating Bar `0 12px 32px /18%` · `L4` Modal `0 20px 60px /22%`.
- **Z-Index:** Sticky cell `3` · Table head `5` · Popovers `25` · RowMenu `30` · BulkBar/UnsavedToast/BottomNav `40` · Drawer `60` · Toast `100` · `<dialog>` Top Layer.
- **Motion:** `150–180ms` transitions + `mni-float-in` bar slide; mandatory `@media (prefers-reduced-motion: reduce)` reset.
- **Mobile-First Breakpoints (`320px → 1920px+`):**
  - `0–619px`: Single-column, `44px` touch controls, `16px` input font (anti-zoom), 2-col KPI, bottom nav + bottom-sheet modals.
  - `>= 620px`: `72px` persistent rail replaces bottom nav, centered `<dialog>` modals, inline `ListRow` tags.
  - `>= 769px`: Dual-density shift (`44px → 36px` controls, `64px → 56px` header, compact table & `ListRow`).
  - `>= 1024px`: Full `236–248px` collapsible sidebar, 4-col KPI strip, 2-col overview splits.
  - `>= 1280–1920px+`: `.mni-container` caps standard pages at `1320px`; `.mni-container-fluid` keeps monthly matrices fluid.

---

## 7. Do's & Don'ts (Anti-Patterns & Dark-Mode Guardrails)

- **DO** use `--mni-*` tokens everywhere and `var(--mni-on-accent)` / `var(--mni-on-danger)` on solid accent/danger buttons for 3-theme WCAG AA compliance.
- **DO** include `html { scrollbar-gutter: stable; }`, `:focus-visible` (`2px solid var(--mni-accent)`), `prefers-reduced-motion`, and `44px` mobile touch targets + `16px` mobile input font.
- **DON'T** hardcode `#ffffff`, `#fff`, `#000000`, or `#000` on component surfaces/text (breaks Plum Dark Mode) or place white text on Dark Mode `#ec79a7` (`2.67:1` FAIL).
- **DON'T** use `outline: none` without `:focus-visible`, raw Unicode emojis in UI chrome, `font-weight: 800/900`, or autoFocus inside mobile `pointer: coarse` combobox popovers.

---

## 8. Implementation Recipes

- **Staff Operations Hub (`:root`):** `236px/72px` collapsible sidebar, `56px` header, `PageBreadcrumb` + `PageInfo`, 4-col KPI strip, diacritic-insensitive `FilterCombobox`, selectable `ListRow` + floating `BulkBar` + `RowMenu`, and `<dialog>` `PreviewModal`.
- **Teacher Daily Attendance (`data-theme="family"`):** `#fffaf7` cream canvas, `#c2306b` accent, mobile bottom tab bar (`< 620px`), `44px` attendance toggles triggering floating `UnsavedToast`, and `DatePicker`.
- **Evening Timekeeping Review (`data-theme="dark"`):** `#1c1822` plum canvas, `#262030` cards, `#ec79a7` accent with `#1c1822` `--mni-on-accent` buttons, sticky name/total matrix columns, and floating `RowMenu`.
