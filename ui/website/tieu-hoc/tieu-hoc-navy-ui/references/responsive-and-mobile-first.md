# Responsive & Mobile-First Architecture (`tieu-hoc-navy-ui`)

> Load this reference for every multi-device school portal. `tieu-hoc-navy-ui` is authored strictly **mobile-first (`min-width`)** from `320px` upward to `1920px+`, completely eliminating legacy desktop CSS `zoom` hacks.

---

## 1. Replacing Legacy `html { zoom: .8 }` with Fluid `rem` + `clamp()`

Older school themes sometimes used `html { zoom: .8 }` on desktop (`> 1060px`) and reset `zoom: 1` on mobile. Never carry that pattern into modern builds:

| Defect in Legacy `html { zoom: .8 }` | Modern `tieu-hoc-navy-ui` Fix (`tokens.css`) |
|---|---|
| Cross-browser coordinate drift in Firefox (`getBoundingClientRect`, sticky offset, `IntersectionObserver`) | Native `1rem = 16px` coordinate space everywhere; identical geometry in Chrome, Firefox, and Safari |
| Blurry `0.8px` subpixel borders & aliased SVG dashed grid tiles | True `1px` crisp `--thn-line` hairlines and sharp `84×69px` SVG dashes at 1:1 device pixel alignment |
| Sudden `+25%` visual scale pop when crossing `1060px` | Smooth fluid `clamp()` typography & spacing ramps (`--thn-text-hero`, `--thn-text-section`, `--thn-section-pad`) |
| Distorted `vh` units inside hero (`92vh`) and lightbox (`100vh`) | Clean `min(82vh, 660px)` hero & `100dvh` mobile drawer height without zoom multiplication |

### Exact Visual Equivalence Calibration
| Element | Legacy Value (`@ zoom: .8`) | Effective Visual px | Canonical Native Token (`zoom: 1`) |
|---|---|---|---|
| Body text | `17px` | `13.6px` | `1rem` (`16px`) phone · `0.96875rem` (`15.5px`) desktop |
| Hero H1 | `clamp(34px, 5.2vw, 56px)` | `27–45px` | `clamp(1.875rem, 4.2vw, 3.125rem)` (`30–50px`) |
| Section H2 | `clamp(26px, 3vw, 36px)` | `21–29px` | `clamp(1.4375rem, 2.5vw, 2rem)` (`23–32px`) |
| Container wrap | `1240px` | `992px` | `max-width: 1240px` (`calc(100% - 32px)` → `- 48px`) |
| Crest badge (desktop) | `125px` | `100px` | `112px` desktop / `84px` mobile |
| Navbar height | `64px` | `51.2px` | `64px` desktop / `60px` mobile |

---

## 2. Canonical 7-Tier Mobile-First Breakpoint Ladder

Write base CSS for **`320px–479px` (Small Phone)** first, then scale upward using `@media (min-width: ...)`:

| Tier | Min-Width | Target Devices | Key Layout & Navigation Behavior |
|---|---:|---|---|
| **Base** | `0px` (`320px+`) | Standard & Compact Phones | `calc(100% - 32px)` wrap, single-column (`1fr`) grids, `84px` overhanging crest, mobile accordion drawer, static active hero slide (vertical scrim, arrows hidden), `118px 1fr` compact secondary news & activity rows, full-bleed horizontal-scroll tabs/chips, 1-col document rows (`.thn-doc-th` hidden), `44px+` touch targets, `16px` inputs. |
| **XS+** | `480px` | Large Phones / Landscape | 2-col partner link logos, comfortable horizontal button pairs in hero & forms. |
| **SM** | `640px` | Phablets & Small Tablets | `calc(100% - 48px)` wrap, body steps to `15.5px`, hero enters cross-fade carousel with left/right arrows & directional scrims, 2-col facts/news/cards/footer/albums, vertical news cards restore `16/10` top thumbs, centered pill tab capsule replaces edge-to-edge swipe bar, 2-col `minmax(0, 1fr) 120px` document table with header row visible. |
| **MD** | `768px` | Tablet Portrait (iPad) | Photo-gallery masonry expands to 3 columns; contact info cards breathe cleanly. |
| **LG** | `900px` | Tablet Landscape | 2-col `single-grid` (`minmax(0, 1fr) 340px` sticky sidebar), `page-grid` (`280px 1fr`), `contact-panel` (`1.4fr 1fr`), `media-grid` (`1.6fr 1fr`), `meal-grid` (`2fr 1fr`), 3-col contact form, 3-col album/video grids, 2-col news archive cards. |
| **NAV** | `1060px` | Laptop & Standard Desktop | Horizontal desktop navbar replaces mobile drawer, crest grows to `112px` (`margin-bottom: -30px`), 4-col facts/activities/facilities/awards, `1.25fr 1fr 1fr` asymmetric lead news grid, 4-col ceremonial footer, `1.65fr 1fr` links+visits, 12-col core values + center photo art, horizontal org-chart & timeline. |
| **XL / Wide** | `1280px` / `1536px+` | Full Desktop, 2K & 4K | Full breathing room around slider arrows (`>= 1180px` removes extra `64px` horizontal slide inset); optional subtle hand-drawn margin doodles appear at `>= 1360px`; `1240px` wrapper caps line lengths cleanly so notebook grid paper frames both sides on ultrawide displays. |

---

## 3. Touch Ergonomics & Anti-Overflow Rules

### Touch Targets & iOS Anti-Zoom
- **Minimum Touch Hit Box:** Every interactive phone control (`.thn-nav-toggle` `46×46px`, `.thn-sub-toggle` `48×48px`, `.thn-btn` `min-height: 44px`, `.thn-to-top` `48×48px`, pagination buttons `44×44px`) meets or exceeds WCAG 2.2 / Apple HIG `44×44px`.
- **iOS Auto-Zoom Prevention:** `.thn-input` and `.thn-textarea` keep `font-size: 1rem` (`16px`) on mobile so Safari never zooms unexpectedly when parents fill out the contact form.
- **Safe-Area Insets:** Apply `padding-top: var(--thn-safe-top)` on `.thn-topbar` and `padding-bottom: calc(20px + var(--thn-safe-bottom))` on `.thn-footer-bottom` plus `bottom: calc(18px + var(--thn-safe-bottom))` on `.thn-to-top` for notched mobile devices.

### Zero Horizontal Page Overflow Guarantees (`scrollWidth <= innerWidth`)
1. Set `overflow-x: clip` (preferred over `hidden` so `position: sticky` inside `.thn-header` and `.thn-single-side` keeps working!) on `body`.
2. Apply `min-width: 0` on every flex/grid column holding Vietnamese text, filenames, or email addresses (`thn-topbar-address`, `thn-doc-tr > a`, `thn-file-card > div`).
3. Apply `overflow-wrap: anywhere` on document titles, attachment names, long emails, and inner page `<h1>` titles.
4. Confine horizontal scrolling strictly inside `.thn-tab-list` and `.thn-chips` on `< 640px` (`margin-inline: -16px; padding-inline: 16px; overflow-x: auto; scrollbar-width: none`) — never let the document root scroll sideways.
5. Make embedded PDF viewers, YouTube iframes, and WordPress galleries responsive (`max-width: 100%`, `aspect-ratio: 16 / 9`, and max 2 columns on `< 720px` for galleries).
