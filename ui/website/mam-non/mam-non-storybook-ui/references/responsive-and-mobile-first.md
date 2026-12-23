# Responsive Architecture & Mobile-First Guide (`mam-non-storybook-ui`)

> Load this reference for every multi-device or mobile-first kindergarten website. `mam-non-storybook-ui` authors CSS **strictly mobile-first (`min-width`) from `320px` up to `1920px+`**, permanently retiring legacy browser-inconsistent CSS `zoom` scaling in favor of fluid `clamp()` typography and clean layout breakpoints.

---

## 1. Replacing Legacy `zoom` Hacks with Fluid `clamp()`

Earlier WordPress prototypes used non-standard `html { zoom: .972 }`, `html { zoom: .86 }`, and `@media (max-width: 640px) { html { zoom: 1.08 } }`. CSS `zoom` causes uneven rendering across engines, distorts `1px` hairlines, breaks `position: sticky` offsets, and complicates `IntersectionObserver` thresholds.

**Canonical Rule (`mam-non-storybook-ui` v2.0):**
- **NEVER** declare `zoom:` in CSS (enforced as a hard `ERROR` by `scripts/audit_mam_non_storybook_ui.py`).
- Keep `html { font-size: 100%; }` (`16px` browser root, respecting user accessibility zoom preferences).
- Scale body, headings, stats, and section rhythm smoothly with `clamp()` tokens (`--mns-text-base`, `--mns-text-h2`, `--mns-text-hero`, `--mns-section-py`) defined in `tokens.css`.

---

## 2. Canonical 7-Tier Mobile-First Breakpoint Ladder

Write base CSS for **`320px–479px` (Mobile Portrait)** first, then layer enhancements upward using `@media (min-width: ...)`:

| Tier | Min-Width | Target Devices | Shell, Typography & Grid Behavior |
|---|---:|---|---|
| **Base (`xs`)** | `0px` (`320px+`) | Small & Standard Phones (`320–479px`) | `1fr` stacking, `16px` gutter (`calc(100% - 32px)`), `60px` Sky header, compact `54px` Sun logo badge (zero overhang), `44×44px` menu toggle → full-width slide-down drawer, `48px` stats corner, `16px` form inputs, single-column cards/bento/footer, `0px` horizontal page overflow. |
| **Phablet (`xs+`)** | `480px` | Large Phones (`480–639px`) | `2-col` quick-topic pills, `2-col` 4-step journey discs, `2-col` mobile gallery option, horizontal button pairs. |
| **Small Tablet (`sm`)** | `640px` | Portrait Small Tablets (`640–767px`) | Gutter widens to `24px` (`calc(100% - 48px)`), topbar reveals email & phone links, Sun logo badge grows to `82px` (`-22px` gentle overhang), `2-col` Values/News/Gallery, `66px` Sun notice date tiles, `110px` stats curve. |
| **Tablet Portrait (`md`)** | `768px` | iPad Portrait (`768–899px`) | `2-col` School Promises, `2-col` Activity Bento (arched hero tile spans full width `120px` arch), `2-col` Expertise & Leadership frames. |
| **Tablet Landscape (`tablet`)** | `900px` | iPad Landscape / Small Laptop (`900–1099px`) | `3-col` Stats strip with vertical dividers & signature **`200px`** sweeping bottom-left curve, `2-col` Intro/Enroll/Notices/Contact/About/Single+Sidebar layouts, `12-col` asymmetric Values (`7/5` · `5/7`), `4-col` horizontal Journey with dashed connecting line, `3-col` underlined Contact form, `2-col` Footer. |
| **Desktop (`lg`)** | `1100px` | Standard Laptops (`1100–1279px`) | Full horizontal uppercase navbar (`64px` height + **`104px`** overhanging `-34px` Sun brand badge), hamburger hidden, hover/focus dropdown submenus active, `4-col` Circular Teacher Carousel with prev/next arrows, `4-col` Activity Bento (`200px` arch), `5-col` Org Groups, `4-col` Footer grid. |
| **Wide Desktop (`xl`)** | `1280px` | Desktop Monitors (`1280–1535px`) | Full `1333px` (`storybook-cutout`) or `1200px` (`classic-compact`) container breathing room; decorative side-margin stickers/doodles fade in safely outside the content wrap in `storybook-cutout` mode. |
| **Ultrawide (`2xl`)** | `1536px+` | 2K / 4K / Ultrawide (`1920px+`) | Content remains comfortably anchored at `--mns-wrap` (`1333px` or `1200px`) while the `84×69px` gridded notebook canvas, hero banner, wave seams, marquee, and footer span `100%` edge-to-edge cleanly. |

---

## 3. Touch Ergonomics & Mobile Usability Rules

| Interactive Control | Phone / Touch (`< 640px` / `pointer: coarse`) | Desktop (`>= 1100px` / `pointer: fine`) |
|---|---|---|
| **Nav Toggle & Drawer Links** | `min-height: 44px; min-width: 44px`, full-width tap row | Horizontal `36px` inline links |
| **Pill CTA Buttons (`.mns-btn`)** | `min-height: 48px`, `40px` circular arrow dot | `min-height: 52px`, `42px` arrow dot |
| **Quick-Topic Pills** | `min-height: 48px`, `2×2` grid on `< 768px` | Single centered pill row |
| **Form Inputs & Textarea** | **`font-size: 16px` (`1rem`)** & `min-height: 44px` *(prevents iOS Safari auto-zoom on focus!)* | `16–17px` clean underlined inputs |
| **Quote / Slider Controls** | `44×44px` tap box (dot indicators expand hit area via `::before { inset: -10px }`) | `44×44px` index pills / `22px` visual dot + expanded hit area |
| **Teacher Carousel** | Touch swipe (`flex-basis: 78%`, peek next card), hide side arrows | `4-col` cards + `46×46px` left/right circular buttons |
| **Teardrop Back-to-Top Pin** | `48px` width, offset above `var(--mns-safe-bottom)` | `54px` width, `22px` corner offset |

---

## 4. Decorative Layer & Overflow Hygiene

1. **Zero Horizontal Page Overflow (`scrollWidth <= innerWidth`):**
   - Set `body { overflow-x: clip; }` (prefer `clip` over `hidden` so `position: sticky` on `.mns-header` and `.mns-single-side` continues working!).
   - Set `min-width: 0` on all CSS Grid children containing images, long Vietnamese headings, or carousels.
   - Apply `overflow-wrap: anywhere` on inner `.mns-page-hero h1` and email/URL contact links so long Vietnamese municipal school titles or email addresses never push past `320px`.
2. **Gating Margin Doodles (`>= 1280px` Only):**
   - Floating side-margin illustrations (e.g. kids waving, paper plane, ruler, storybook path) MUST only render inside `@media (min-width: 1280px)` and only in `storybook-cutout` mode (`:root:not([data-layout="compact"])`). On `< 1280px`, hide them (`display: none`) so they never overlap text or trigger horizontal overflow.
3. **Hero Stacking on `< 900px`:**
   - Below `900px`, move the hero visual stage into natural block flow (`height: clamp(230px, 54vw, 340px)`) above the deep ocean headline band, center the 3 orbital circular photo dots cleanly (`width: clamp(78px, 24vw, 112px)`), and keep the CTA comfortably above the fold.
4. **Safe-Area Insets (Notched Phones):**
   - Header: `padding-top: var(--mns-safe-top)`.
   - Footer & Floating Back-to-Top Pin: `padding-bottom` / `bottom` incorporates `var(--mns-safe-bottom)` for notched bottom safe-area clearance.
5. **Layout Mode Toggle Verification:**
   - Test BOTH `data-layout="storybook"` (`1333px`) and `data-layout="compact"` (`1200px`) at `320px`, `375px`, `640px`, `768px`, `1024px`, `1280px`, `1440px`, and `1920px` before shipping.
