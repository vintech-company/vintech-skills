# Layout, Shell & Navigation (`tieu-hoc-navy-ui`)

> Load this reference when building the 2-tier institutional header, overhanging school crest, dropdown/mobile accordion navigation, inner page-hero banners, sidebar rails, external links + live visit counter band, and ceremonial deep-navy footer.

---

## 1. Two-Tier Institutional Header Architecture

Vietnamese primary/secondary school portals expose contact details at the top before the navigation bar so parents can find the school address, phone, and login link immediately.

### Tier 1 — Contact Topbar (`.thn-topbar`)
- **Surface & Hairline:** `background: var(--thn-surface)` (`#ffffff`), `border-bottom: 1px solid var(--thn-line)`, `min-height: 44px` (mobile) → `46px` (`>= 640px`).
- **Left Slot (`.thn-topbar-address`):** Map-pin icon (`var(--thn-brand)`) + primary campus address (`overflow: hidden; text-overflow: ellipsis; white-space: nowrap` on phones).
- **Right Slot (`.thn-topbar-right`):**
  - Email (`mailto:`) and phone (`tel:`) items hidden below `640px` to preserve single-row clarity.
  - Optional Facebook circular badge (`28×28px`, `border-radius: 50%`, `#1877f2` fill, `#fff` icon; hover `var(--thn-brand-deep)`).
  - Compact solid pill `"Đăng nhập"` (`.thn-topbar-login`, `border-radius: 999px`, `padding: 6px 15px`, `var(--thn-brand)` fill, `#fff` bold text).

### Tier 2 — Sticky Brand Navbar (`.thn-header`)
- **Position & Trim:** `position: sticky; top: 0; z-index: 40`, `min-height: 60px` (mobile) → `64px` (`>= 1060px`), `background: var(--thn-brand)`, `box-shadow: inset 0 -3px 0 var(--thn-gold), 0 8px 20px -16px rgba(var(--thn-brand-deep-rgb), 0.45)`.
- **Overhanging Circular School Crest (`.thn-brand` + `.thn-brand-badge`):**
  - Breaks smoothly over the bottom edge of the navbar (`margin-top: 4px; margin-bottom: -24px` on `<1060px`, `-30px` on `>=1060px`) with `z-index: 2` so it overlaps the top edge of the hero banner cleanly.
  - Badge container: `84×84px` (`4px solid #fff`) on mobile/tablet → `112×112px` (`5px solid #fff`) on desktop (`>= 1060px`), `border-radius: 50%`, `background: #ffffff`, crisp soft shadow `0 10px 22px -14px rgba(var(--thn-brand-deep-rgb), 0.45)`.
  - Inside `<img>` or `<svg>`: `width: 96%; height: 96%; object-fit: contain;`.

---

## 2. Primary Navigation, Dropdowns & Mobile Drawer

### Desktop Horizontal Menu (`>= 1060px`)
- Top-level items (`<a>`): `height: 40px`, `padding: 0 11px`, `border-radius: 10px`, `font-size: 15px` (`14.5px` between `1060–1180px`), `font-weight: 600`, `color: #ffffff`, `white-space: nowrap`.
- Active / hover / `:focus-within` background: `rgba(255, 255, 255, 0.12)`.
- Parent items append a subtle `12px` caret-down SVG (`opacity: 0.8`).
- **Dropdown Panel (`.thn-sub-menu`):**
  - `position: absolute; top: 100%; left: 0; min-width: 245px; padding: 8px;`.
  - Surface `#ffffff`, `border: 1px solid var(--thn-line)`, bottom-only card radius `border-radius: 0 0 16px 16px`, `box-shadow: var(--thn-shadow)`.
  - Reveal via hover AND `:focus-within` (`opacity: 0 -> 1`, `translateY(6px) -> none`, `0.2s var(--thn-ease)`).
  - **Right-Edge Collision Prevention:** The last 2 top-level items flip alignment (`left: auto; right: 0`) so dropdowns never clip off the right edge of the viewport.
  - **Long-Menu Auto-Collapse (`> 7` items):** Show the first 6 items plus any currently active item; hide overflow items behind a full-width `"Xem thêm"` / `"Thu gọn"` button (`aria-expanded`, `color: var(--thn-brand)`, `font-weight: 600`) so school activity submenus never cover the full hero height.

### Mobile Accordion Drawer (`< 1060px`)
- Right-aligned `46×46px` hamburger button (`.thn-nav-toggle`) controls `.thn-nav` (`aria-expanded="false|true"`, `aria-controls="site-nav"`, `Escape` closes and returns focus).
- Drawer drops smoothly beneath the sticky header (`position: absolute; top: 100%; left: 0; right: 0; border-top: 3px solid var(--thn-gold); max-height: calc(100dvh - 80px); overflow-y: auto`).
- Each parent item splits into a flexible link (`min-height: 48px`) + an independent `48×48px` `.thn-sub-toggle` caret button (`aria-expanded`) so tapping the label navigates while tapping the caret expands the nested submenu (`background: rgba(255, 255, 255, 0.08); border-radius: 12px`).

---

## 3. Inner Page Hero & Multi-Column Content Shells

### Inner Page Hero (`.thn-page-hero`)
Two modes depending on whether a campus banner image is provided:
1. **Light Paper Mode (Default):** `border-bottom: 1px solid var(--thn-line)`, translucent white left-to-right gradient over the page grid, `padding-block: clamp(1.875rem, 4vw, 3rem)`, `h1` in `var(--thn-brand)` (`max-width: 30ch`, `overflow-wrap: anywhere`), breadcrumb links in `var(--thn-accent)`.
2. **Photo Banner Mode (`.thn-page-hero--photo`):** Deep navy fallback canvas with full-bleed `object-fit: cover; object-position: center 68%` photo + directional navy scrim (`linear-gradient(100deg, rgba(var(--thn-brand-deep-rgb), 0.78) 15%, rgba(var(--thn-brand-deep-rgb), 0.35) 60%, rgba(var(--thn-brand-deep-rgb), 0.12))`), generous `padding-block: clamp(3.25rem, 7vw, 6.25rem)`, crisp `#fff` title with soft text-shadow, and `--thn-gold` breadcrumb links.

### Sidebar Layouts (`>= 900px`)
- **Article / Notices Detail (`.thn-single-grid`):** `grid-template-columns: minmax(0, 1fr) 340px; gap: clamp(24px, 3.5vw, 48px); align-items: start;`. The right rail (`.thn-single-side`) sticks at `position: sticky; top: 80px` and houses Related Posts (`76×76px` square thumbnails, 3-line clamp titles) and a quick Contact Card (`background: var(--thn-brand-ultra)`).
- **Parent-Child Information Pages (`.thn-page-grid`):** `grid-template-columns: 280px minmax(0, 1fr)`. Left `.thn-side-nav` card (`padding: 20px; border-radius: 16px; background: #fff`) highlights the active sibling page with `background: var(--thn-brand); color: #fff`.
- Below `900px`, both collapse cleanly to `minmax(0, 1fr)` and disable `position: sticky` on the sidebar.

---

## 4. Pre-Footer Links + Live Visit Counter Band

Appears immediately above the footer across every page (`.thn-links-section`), giving parents quick access to official Ministry/Department portals alongside real-time visit statistics:
- **Canvas:** `--thn-brand-ultra` with subtle corner radial circles (`gold-soft` top-left, `brand-soft` bottom-right) and `1px solid var(--thn-line)` top rule.
- **Grid:** `1fr` mobile → `1.65fr 1fr` desktop (`>= 1060px`), `gap: 22px`.
- **Left Card (`.thn-links-card`):** `24px` panel card with tilted `-6deg` crimson icon badge (`48×48px`), a 4-column grid of partner/learning platform logo tiles (`2 cols` on phones, `4 cols` on `>= 640px`), and a dashed-top divider above solid brand pill links (`hover` flips to `--thn-gold` fill + `--thn-brand-deep` ink).
- **Right Widget (`.thn-visits`):** Deep navy gradient (`150deg, var(--thn-brand), var(--thn-brand-deep)`) with concentric golden arc top-right and 4 stacked rows:
  1. `Đang truy cập` — pulsing `#3ddc84` `9px` live dot (`@keyframes thn-pulse`, paused under `prefers-reduced-motion`).
  2. `Hôm nay` — clock icon in `--thn-gold`.
  3. `Tháng hiện tại` — calendar icon in `--thn-gold`.
  4. `Tổng lượt truy cập` (`.thn-visits-row--total`) — solid `--thn-gold` pill bar with `--thn-brand-deep` ink (`8.52:1` AAA) and `tabular-nums` figures.

---

## 5. Ceremonial Deep-Navy Footer & Back-to-Top

- **Canvas:** `--thn-brand-deep` (`#0d2150` Navy / `#09333f` Teal) with `border-top: 4px solid var(--thn-gold)`.
- **Ceremonial Trim Layers:**
  - `::after` paints a subtle `6px` repeating dashed gold ribbon (`26px` gold / `14px` transparent, `opacity: 0.55`) along the top edge.
  - `::before` paints large faint concentric radial arcs (`rgba(242,182,50,.55)`) at top-right and bottom-left plus scattered `3–4px` gold star dots.
- **Columns (`.thn-footer-grid`):** `1 col` (`<640px`) → `2 cols` (`640–1059px`) → `1.2fr 1fr 1.1fr 1.3fr` (`>=1060px`):
  1. School Brand Lockup (`64×64px` white circle emblem ringed with `3px` gold glow + small gold kicker + bold white school name + circular social buttons).
  2. `Giới thiệu` quick links.
  3. `Tin tức - Hoạt động` categories.
  4. `Liên hệ` icon list (gold icons + campus addresses + clickable `tel:` / `mailto:`).
- **Heading Underline:** Each `.thn-footer-title` (`uppercase`, `letter-spacing: 0.08em`, `#fff`) appends a `36×3px` `--thn-gold` bar via `::after`.
- **Bottom Copyright Bar:** `border-top: 1px solid rgba(255,255,255,.14)`, centered copyright text + optional government portal compliance badge.
- **Back-to-Top Button (`.thn-to-top`):** Fixed `48×48px` gold circle (`right: 18px; bottom: calc(18px + var(--thn-safe-bottom))`, `--thn-brand-deep` arrow icon), revealed via `IntersectionObserver` after scrolling past `400px` (never attach heavy `scroll` listeners).
