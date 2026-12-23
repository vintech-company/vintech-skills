# Components & Section Blueprints (`mam-non-cobalt-ui`)

> Load this reference when building buttons, program pillar cards/sliders, core values, circular teacher carousels, weekly menus & daily schedules, enrollment banners, news/notices, gallery cards, or contact forms.

---

## 1. Signature Pill Buttons (`.mnc-btn`)

Every primary and secondary CTA is a `999px` pill with a nested `38×38px` circular icon dot (`.mnc-btn-dot`) that slides `3px` right on hover:

| Variant Class | Surface | Label Ink | Icon Dot Fill / Ink | Hover Behavior | Primary Usage |
|---|---|---|---|---|---|
| `.mnc-btn--solid` | `--mnc-brand` (`#1747c8`) | `#ffffff` | `--mnc-primary-soft` / `--mnc-brand` | Surface -> `--mnc-brand-deep` (`#12358f`) | Form submit, Notices CTA, Map directions |
| `.mnc-btn--outline` | `transparent` (`2px` `--mnc-brand`) | `--mnc-brand` | `--mnc-brand` / `#ffffff` | Fill `--mnc-primary-soft`, dot -> `--mnc-sun` / `--mnc-heading` | Section "Xem thêm", "Xem tất cả" |
| `.mnc-btn--light` | `#ffffff` | `--mnc-brand-deep` | `--mnc-brand` / `#ffffff` | Fill `--mnc-primary-soft`, subtle lift | Hero, Enrollment Banner, Navy Footer |

- Minimum height: `48px` (`padding: 5px 5px 5px 22px`), `Baloo 2` `15.5px / 800`, `white-space: nowrap`, `:active { transform: scale(0.98) }`.

---

## 2. Organic Photo Collage & Intro Checklist

- **Checklist (`.mnc-checklist`):** Stacked vertical items (`gap: 11px`), bold `Quicksand` `700` ink (`--mnc-ink`), paired with a `28×28px` circular royal outline badge (`2px solid var(--mnc-header-bg)`) housing a crisp check vector.
- **Organic Blob Collage (`.mnc-collage`):** `aspect-ratio: 1 / 0.92` relative frame holding 3–4 overlapped classroom images with asymmetric organic radii (e.g., `58% 42% 54% 46% / 52% 56% 44% 48%`), `6px solid var(--mnc-sun)` border, and `--mnc-shadow`. On small phones (`< 640px`), constrain max-width to `380px` centered so blobs never overflow horizontally.

---

## 3. Program Pillar Cards & Interactive Numbered Slider

### 3.1 Four Pastel Program Pillar Cards
Ideal for scannable curriculum overviews (e.g., *Nhà trẻ 12–36 tháng*, *Mẫu giáo Bé*, *Mẫu giáo Nhỡ*, *Mẫu giáo Lớn / Tiền Tiểu học*):
- Grid: `1 col` (`320px`) -> `2 cols` (`>= 640px`) -> `4 cols` (`>= 1024px`), `gap: 20px`.
- Each card uses `border-radius: 16px`, `padding: 24px 20px`, `border: 2px solid transparent`, and rotates across the four soft tints (`--mnc-primary-soft`, `--mnc-sun-soft`, `--mnc-mint-soft`, `--mnc-coral-soft`) with a subtle corner ring watermark (`opacity: 0.24`).
- Top row: `48×48px` circular white icon badge (Card 1 uses `--mnc-sun` badge) + age pill tag (`12–24 tháng`, etc.).
- Body: `Baloo 2` `21px / 800` title (`--mnc-heading`) + concise 2–3 line `Quicksand` description (`--mnc-ink`) + 2 key highlights.

### 3.2 Interactive Numbered Program Slider (`01 / 02 / 03`)
- `5fr / 7fr` split on `>= 900px` (`1fr` stacked on mobile with photo trio ordered first).
- Left text column features an oversized faded step numeral (`01`, `02`, `03`) set in `Baloo 2` `800` at `clamp(120px, 16vw, 220px)`, `color: var(--mnc-header-bg)`, `opacity: 0.11`, `aria-hidden="true"` behind the heading and `.mnc-btn--outline`.
- Right media column displays a 3-card tilted photo collage (`border: 6px solid #ffffff`, `border-radius: 24px`, secondary cards rotated `-4deg` and `+3deg`, nudging outward gently on hover).
- Bottom navigation: pill buttons (`min-width: 44px; height: 44px; border-radius: 999px`) with `aria-current="true"` highlighting the active program in `--mnc-primary-soft` / `--mnc-heading`. Pause auto-rotation on hover/focus and disable entirely under `prefers-reduced-motion`.

---

## 4. Circular Teacher Team Carousel & Group Showcase

- **Circular Portrait Card (`.mnc-teacher`):**
  - `aspect-ratio: 1`, `border-radius: 50%`, `5px solid #ffffff`, `--mnc-shadow`, `object-fit: cover; object-position: center 20%` (keeps faces centered without cropping heads).
  - Outer playful ring: `::after { inset: -8px; border: 2px dashed var(--mnc-header-bg); border-radius: 50%; opacity: 0.45 }` rotating `36deg` and brightening to `opacity: 1` on hover.
  - Caption below: Teacher name in `Baloo 2` `20px / 800` (`--mnc-brand-deep`) + role/class/experience line in `Quicksand` `14.5px / 600` (`--mnc-muted`).
- **Carousel Track (`.mnc-carousel`):**
  - CSS scroll-snap horizontal strip (`scroll-snap-type: x mandatory; gap: 24px; overflow-x: auto; scrollbar-width: none`) showing `78%` width per card on mobile (peeking next card), `2` cards on tablet (`>= 640px`), and `4` cards on desktop (`>= 1024px`).
  - Flanked on `>= 640px` by `44×44px` circular prev/next buttons (`border: 2px solid var(--mnc-header-bg)`).
- **Department / Group Stat Tiles:** 5-column (desktop) / 2-column (mobile) white `16px` bordered cards showing bold `Baloo 2` member counts (`--mnc-header-bg`) and group titles.

---

## 5. Weekly Menu & Daily Schedule (Kindergarten Core Module)

Parents check weekly meals (`Thực đơn tuần`) and daily routines (`Thời gian biểu`) more than any other page. Style them with the exact cobalt-and-pastel clarity:
- **Weekday Filter Tabs:** Horizontal scrollable `.mnc-pills` (`Thứ 2` through `Thứ 6`) with `role="tablist"` and `aria-selected="true"`.
- **Meal Matrix Card (`16px` radius, `2px solid var(--mnc-line)`, `#ffffff`):**
  - Desktop (`>= 640px`): clean 4-column table (`Bữa ăn` | `Khối Nhà trẻ (12–36T)` | `Khối Mẫu giáo (3–6T)` | `Ghi chú dinh dưỡng`), `thead` tinted `--mnc-primary-ultra` (`#f4f7ff`), `Baloo 2` `700` headers in `--mnc-heading`, `Quicksand` `500–600` body cells (`15px`), hairline `1px solid var(--mnc-line)` dividers, and pastel meal-time badges:
    - *Bữa sáng*: `--mnc-sun-soft` / `--mnc-warning`
    - *Bữa trưa*: `--mnc-mint-soft` / `--mnc-success`
    - *Bữa xế*: `--mnc-sky-soft` / `--mnc-brand-deep`
    - *Phụ chiều / Sữa*: `--mnc-coral-soft` / `--mnc-error`
  - Mobile (`< 640px`): switches via CSS `data-label` stacked card rows (zero horizontal clipping!) so parents scan meals effortlessly with one thumb.
- **Daily Routine Timeline:** Compact vertical list of time pills (`07:00 – 08:00`, `tabular-nums` in `--mnc-sun-soft` / `--mnc-heading`) paired with activity titles and brief parent notes.

---

## 6. Enrollment Gradient CTA Banner (`.mnc-enroll-panel`)

- `border-radius: 24px`, `border: 1px solid var(--mnc-line-hover)`, diagonal gradient `linear-gradient(140deg, var(--mnc-enroll-start) 25%, var(--mnc-enroll-end))` (`#bfe3ff -> #a6d6f7` in Cobalt; `#c4f0db -> #9ee2c3` in Emerald).
- Subtle radial polka-dot overlay masked toward the top-right corner (`rgba(var(--mnc-brand-rgb), 0.18)`).
- `5fr / 6fr` split on `>= 900px` (`1fr` stacked on mobile):
  - Visual column: teacher/child illustration resting in front of a large `--mnc-sun-soft` circular sun halo.
  - Copy column: `Birthstone` eyebrow (`color: var(--mnc-header-bg)`), uppercase `Baloo 2` `800` enrollment heading, tilted `-1.5deg` Sun speech bubble (`.mnc-bubble`), 2–3 checklist rows, and a crisp white `.mnc-btn--light` CTA.

---

## 7. News Cards, Notices Date-Rows & Gallery Grid

- **News Card (`.mnc-news-card`):** `16px` radius, `2px solid var(--mnc-line)`, `padding: 16px`, `#ffffff` fill. `4:3` rounded (`12px`) thumbnail with `scale(1.05)` hover zoom, category bold meta + `DD/MM/YYYY` date, `Baloo 2` `20px / 800` title (`--mnc-brand-deep`), and 2–3 line `Quicksand` excerpt (`--mnc-muted`). Fallback logo image sits centered with `object-fit: contain; padding: 14px; background: var(--mnc-sky-soft)`.
- **Notices Bulletin Panel (`.mnc-notices-panel`):** `24px` Sky-wash panel pairing an intro column (`.mnc-btn--solid`) with a high-scan vertical list of `.mnc-notice-row` items. Each row highlights a `58×58px` `--mnc-sun-soft` rounded date cube (`24px` day + `12px` month/year), bold notice title, and right arrow sliding `5px` on hover.
- **Gallery Grid (`.mnc-gallery-grid`):** `1 -> 2 -> 3` columns of `4:3` `16px` tiles with bottom navy gradient overlay (`linear-gradient(transparent, rgba(18, 53, 143, 0.90))`) and white `Baloo 2` `800` caption.
- **Empty State Card (`.mnc-empty-card`):** `2px dashed var(--mnc-header-bg)`, `16px` radius, `--mnc-sky-soft` fill, friendly heading, short explanation, and `.mnc-btn--outline` back action.

---

## 8. Underline Contact Panel, Quotes & Marquee

- **Voices Quote Stage (`.mnc-voice-stage`):** `24px` `--mnc-sky-soft` panel with oversized Sun quote icon (`#ffd66b`), `Baloo 2` `700` quote (`21–29px`), circular `54px` emblem/parent avatar, and accessible circular pagination dots (`44px` hit box via `::before` pseudo-area).
- **Contact Form Panel (`.mnc-contact-panel`):** `24px` `--mnc-mint-wash` split panel (`1.25fr / 1fr` on `>= 900px`). Form uses `3`-column top row (Name, Phone, Email) + full-width textarea with clean `2px` bottom-underline inputs (`.mnc-field`), honeypot spam trap, `.mnc-btn--solid` submit, and `role="status"` feedback line (`--mnc-success` / `--mnc-error`). Visual side showcases a circular photo disc ringed by `10px solid var(--mnc-sun-soft)` plus two gently tilted `±6deg` floating white badges (`2px solid var(--mnc-header-bg)`).
- **Enrollment Marquee (`.mnc-marquee`):** Optional single-use horizontal ticker (`34s linear infinite`) in uppercase `Baloo 2` `800` (`--mnc-brand-deep`) separated by `10px` royal dots. Under `prefers-reduced-motion`, collapses into a centered static banner showing 1–2 items.
