# Layout Architecture & Navigation (`mam-non-storybook-ui`)

> Load this reference when building the top utility bar, sticky sky navbar, overhanging circular crest badge, dropdown submenus, mobile nav drawer, quick-topic pill strip, inner page hero, scalloped footer, or teardrop back-to-top control.

---

## 1. Two-Tier Header Shell (Utility Topbar + Sticky Sky Navbar)

### 1.1 Utility Topbar (`.mns-topbar`)
- **Surface:** `#ffffff` with `1px solid var(--mns-line)` (`#cfe6f2`) bottom hairline.
- **Height:** `min-height: 44px` mobile → `46px` desktop.
- **Content Anatomy:**
  - Left: Primary campus address (`.mns-topbar-address`) with Ocean `map-pin` icon, single-line ellipsis truncation on phones (`min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap`).
  - Right: Email & phone links (hidden on `<640px` to preserve uncluttered header breathing room, shown `>=640px`), optional `30×30px` circular social pills (`#bfe3ff` → `#ffd449` on hover), and the pill **Login CTA** (`.mns-topbar-login`: `--mns-brand` fill, `#ffffff` ink `5.45:1` AA, `Baloo 2` `800 / 13px`).

### 1.2 Sticky Sky Navbar (`.mns-header`)
- **Position:** `position: sticky; top: 0; z-index: 40; background: var(--mns-primary)` (`#bfe3ff`) with subtle oceanic shadow `--mns-shadow-header`.
- **Overhanging Circular Sun Brand Badge (`.mns-brand-badge`):**
  - **Mobile (`< 640px`):** `54×54px`, `3px solid #ffffff` border, `margin-bottom: 0` (stays neatly inside the `60px` header so it never collides with hero headlines on small phones).
  - **Tablet (`640px–1099px`):** `82×82px`, `4px solid #ffffff`, subtle `margin-bottom: -22px` overhang.
  - **Desktop (`>= 1100px`):** Signature **`104×104px`** circle (`5px solid #ffffff`, `--mns-sun` `#ffd449` backdrop or `#ffffff` when official school crest already contains a full-bleed background), `margin-top: 4px; margin-bottom: -34px` so the crest floats joyously across the navbar-to-hero horizon!
- **Desktop Menu Items (`.mns-nav`):**
  - `Baloo 2`, `700`, `14px`, `text-transform: uppercase`, `letter-spacing: 0.04em`.
  - Default ink `--mns-ink` (`#1f3b4d`, `8.74:1` AAA on `#bfe3ff`); hover/active ink **`--mns-brand-deep`** (`#24597d`, `5.59:1` AA — never lighter `#326f97` on `#bfe3ff`) paired with a `3px` rounded bottom bar animating `scaleX(0 → 1)`.

### 1.3 Accessible Desktop Submenu Dropdown
Support nested sections (e.g. *Thư viện → Ảnh hoạt động / Video*) via hover AND keyboard `:focus-within`:
```css
.mns-nav .has-children { position: relative; }
.mns-nav .sub-menu {
  position: absolute; z-index: 50; top: calc(100% + 12px); left: -14px;
  min-width: 220px; padding: 8px; display: grid; gap: 2px;
  border: 2px solid var(--mns-line); border-radius: 16px;
  background: var(--mns-white); box-shadow: var(--mns-shadow);
  visibility: hidden; opacity: 0;
  transition: opacity 0.15s 0.25s, visibility 0s 0.4s;
}
/* Invisible hover bridge prevents accidental menu collapse while crossing the 12px gap */
.mns-nav .sub-menu::before { content: ""; position: absolute; left: 0; right: 0; top: -16px; height: 16px; }
.mns-nav .has-children:hover > .sub-menu,
.mns-nav .has-children:focus-within > .sub-menu {
  visibility: visible; opacity: 1; transition-delay: 0s;
}
.mns-nav .sub-menu a {
  padding: 10px 12px; border-radius: 10px;
  text-transform: none; letter-spacing: 0; white-space: normal;
}
.mns-nav .sub-menu a:hover,
.mns-nav .sub-menu a:focus-visible { background: var(--mns-sky-soft); }
```
On `< 1100px` mobile drawers, render `.sub-menu` statically indented (`padding-left: 16px`, zero shadow/border) so nested pages remain one tap away without hover traps.

### 1.4 Mobile Slide-Down Drawer (`< 1100px`)
- Toggle button `.mns-nav-toggle`: `44×44px` tap target, `aria-expanded="false"`, `aria-controls="site-nav"`, visually hidden `.mns-sr-only` text switching between `"Mở menu"` and `"Đóng menu"`.
- Drawer `.mns-nav.is-open`: full-width `#bfe3ff` drop panel directly under `.mns-header`, `min-height: 44px` vertical links, closes automatically on link click or `Escape` key press.

---

## 2. Quick-Topic Discovery Pill Strip (`storybook-cutout` Signature)

Positioned directly below the Stats strip inside `.mns-wrap` in `storybook-cutout` mode (`1333px`), helping parents jump straight to high-priority public information (*Tin tức*, *Chuyên môn*, *Công khai*, *Hoạt động*):
- Centered uppercase kicker label (`Khám phá nhanh`) flanked by `2px dashed` ocean rules (`clamp(28px, 8vw, 84px)`).
- Four pill anchors (`.mns-quick-pill`), each driven by a single local accent custom property `--pill-color`:
  - News: `var(--mns-ring-ocean)` (`#326f97`)
  - Expertise: `var(--mns-ring-sun)` (`#d98a00`)
  - Public Docs: `var(--mns-ring-rose)` (`#c93842`)
  - Activities: `var(--mns-ring-mint)` (`#25683a`)
- Circular `34–36px` left icon badge + bold `Baloo 2` label + subtle downward-rotated arrow (`transform: rotate(90deg)`) indicating in-page anchor navigation.
- Mobile (`< 768px`): wraps into a clean `2×2` grid (`flex: 1 1 calc(50% - 6px)`).

---

## 3. Inner Page Hero & Breadcrumbs (`.mns-page-hero`)

Used on all secondary pages (*Giới thiệu*, *Tin tức*, *Thông báo*, *Thư viện*, *Văn bản công khai*, *Liên hệ*, *Single Post*):
- Height: `min-height: 220px` phone → `260px` desktop.
- Full-bleed background school photograph + deep ocean diagonal wash:
  `linear-gradient(100deg, rgba(36, 89, 125, .92) 35%, rgba(50, 111, 151, .56))`.
- Decorative corner `deco-rings` stamps: white ring top-right (`opacity: .32`) + `#ffd449` Sun ring bottom-right (`opacity: .80`, rotated `30deg`).
- Headline `<h1>`: `Baloo 2 800`, `clamp(1.85rem, 4vw, 3.35rem)`, uppercase `#ffffff`, `max-width: 22ch`.
- Breadcrumbs `.mns-crumbs`: parent links in `--mns-sun-soft` (`#fff0b8`, `6.57:1` AA on deep ocean wash), current page in `#ffffff / 700`.

---

## 4. Scalloped Wave Footer & Teardrop Back-to-Top Pin

### 4.1 Scalloped Sky Footer (`.mns-footer`)
- **Surface:** `--mns-primary` (`#bfe3ff`) with `padding-top: 68px`.
- **Top Edge Trim (`::after`):** Seamless `160×34px` repeating scalloped SVG wave (`--mns-deco-wave-sun` when placed beneath the Sunny Yellow Marquee; switch to `.mns-footer--paper-seam` using `--mns-deco-wave-paper` when no marquee precedes the footer!).
- **4-Column Desktop Grid (`>= 1100px`):** `1.1fr 0.85fr 1.45fr 1.1fr`
  1. **Brand Column:** Centered `128×128px` `.mns-brand-badge--lg` + short `Birthstone` `.mns-script-line` in `--mns-brand-deep`.
  2. **Navigation Column:** Mirrors primary menu (preserves nested submenus with a `2px` left vertical guide).
  3. **Contact Column:** Campuses, phone, email, and hours with Ocean icons.
  4. **Enrollment / News CTA Column:** Brief copy + `.mns-btn--light` pill CTA + circular white social buttons (hover → `--mns-sun`).
- **Tablet (`900px–1099px`):** `2-col` grid with `.mns-footer-brand` spanning full width (`grid-column: 1 / -1`).
- **Phone (`< 900px`):** Clean single-column vertical stack.

### 4.2 Teardrop Map-Pin Back-to-Top Button (`.mns-to-top`)
- Fixed bottom-right (`clamp(14px, 3vw, 24px)` + `var(--mns-safe-bottom)`), `width: 52px`, `aspect-ratio: 75 / 90`.
- Default background `--mns-pin-sun` (`#ffd449`) with `--mns-brand-deep` upward arrow; hover swaps to `--mns-pin-brand` (`#24597d`) with `#ffffff` arrow.
- **Centroid Precision Rule:** The pin's circular head sits at **`59%`** from the top of the `75×90` SVG path — always position the inner arrow icon at `position: absolute; left: 50%; top: 59%; transform: translate(-50%, -50%)` so it stays optically dead-center at every viewport size.
- Toggle visibility using an `IntersectionObserver` watching a `1px` sentinel `400px` from the top (zero `scroll` event listeners!).
