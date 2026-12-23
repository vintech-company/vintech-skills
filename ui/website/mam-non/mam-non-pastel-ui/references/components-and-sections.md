# Components, Sections & Botanical Stickers (`mam-non-pastel-ui`)

> Load this reference when building hero sliders, 6-color pastel program/age-group cards, core value circles, daily schedule & weekly nutrition menu tabs, sticker/Polaroid collage cards, news carousels, highlight overlay grids, leadership boards, lightboxes, or decorative botanical SVG stickers.

---

## 1. Morphing-Blob Hero Carousel (`.mnp-hero`)

- **Visual Signature:** 3-stop diagonal pastel gradient (`--mnp-primary-soft → --mnp-sky-soft → --mnp-sun-soft`), `1.05fr / 0.95fr` asymmetric split on `>= 900px`, organic morphing image frame (`border: 8px solid #fff`, `border-radius: 42% 58% 55% 45% / 45% 40% 60% 55%` morphing slowly over `9s`), flanked by floating `.mnp-blob--sun` (`#f8b54d` / `#f7d85c`) and `.mnp-blob--green` (`#3dae6b` / `#2f8a5a`) circles.
- **Accessible Heading Rule:** Keep the page's single `<h1>` either visually rendered in slide 1 or as `.mnp-sr-only` outside the `.mnp-slide` container (using `<h2 class="mnp-hero-title">` inside slides) so hiding inactive slides never removes the document `<h1>`.
- **Accessible Controls:**
  - `44×44px` circular Prev/Next/Pause buttons (`background: #fff; color: var(--mnp-primary); box-shadow: var(--mnp-shadow-sm)`).
  - Dot pagination buttons each keep a full `44×44px` transparent tap area with an inner `::before` pill (`10×10px` inactive white → `28×10px` active `--mnp-primary`).
  - Auto-advance (`6500ms`) MUST pause on mouse hover, keyboard `focusin`, user Pause click, AND completely disable under `prefers-reduced-motion: reduce` (hiding the Pause button when auto-play is disabled).

---

## 2. Six-Color Pastel Program & Age-Group Sticker Cards

Use `.mnp-sticker` paired with the 6 semantic pastel color modifiers to present age groups, learning programs, or admissions tracks inside `.mnp-grid-6` (`1 col` → `2 cols` `>=640px` → `3 cols` `>=900px`):

| Card Slot | Class Modifier | Typical Kindergarten Group | Icon Badge Accent / AA Text |
|---|---|---|---|
| 1 | `.mnp-sticker--rose` | Nhà trẻ 18–24 tháng | `--mnp-rose` / `--mnp-rose-text` (`#c2306b` / `#1f7a45`) |
| 2 | `.mnp-sticker--green` | Nhà trẻ 24–36 tháng | `--mnp-green` / `--mnp-green-text` (`#227947` / `#1f7a45`) |
| 3 | `.mnp-sticker--sun` | Mẫu giáo Bé 3–4 tuổi | `--mnp-sun` / `--mnp-sun-text` (`#945d05` / `#875900`) |
| 4 | `.mnp-sticker--sky` | Mẫu giáo Nhỡ 4–5 tuổi | `--mnp-sky` / `--mnp-sky-text` (`#0e6f87` / `#1f6a5c`) |
| 5 | `.mnp-sticker--coral` | Mẫu giáo Lớn 5–6 tuổi | `--mnp-coral` / `--mnp-coral-text` (`#bf2e23` / `#b0363e`) |
| 6 | `.mnp-sticker--grape` | Năng khiếu & Kỹ năng sống | `--mnp-grape` / `--mnp-grape-text` (`#5847a8` / `#476b16`) |

**Sticker Card Anatomy:**
- Outer `24px` radius pastel surface + `1px solid #fff` rim + `var(--mnp-shadow-sm)`.
- Inner `::before` stitched frame (`inset: 9px; border: 1px dashed var(--sticker-accent); border-radius: 16px; opacity: 0.55; pointer-events: none`).
- Top circular `.mnp-icon-badge` (`64×64px`, `2px solid var(--sticker-accent)`, `5px solid #fff` outer halo, `28px` SVG icon colored `var(--sticker-ink)`).
- Hover lifts `translateY(-5px) rotate(0.6deg)` while the icon badge tilts `-12deg scale(1.1)`.

---

## 3. Core Values Circle Row & Feature Orbit

### 3.1 Four Core Value Medallions (`.mnp-values`)
- `2 cols` on `< 900px` → `4 cols` on `>= 900px`.
- Circular `width: min(200px, 100%); aspect-ratio: 1; border-radius: 50%; border: 8px solid var(--c-soft); box-shadow: var(--mnp-shadow-sm);` with gentle staggered float (`4.5s`, delays `0s / 0.6s / 1.2s / 1.8s`).
- Label below uses AA-safe `--mnp-*-text` (`>= 4.79:1`) paired with inline `1.05em` icon.

### 3.2 Six-Feature School Crest Orbit (`.mnp-feature-orbit`)
- On `>= 800px`, arranges 3 white `.mnp-sticker--paper` cards on column 1, a centered circular school crest logo (`240px` wide spanning rows `1 / 4`, white circular halo + `var(--mnp-shadow)`), and 3 cards on column 3 (`grid-template-columns: minmax(0, 1fr) 240px minmax(0, 1fr)`).
- Collapses cleanly to a single stacked column below `800px` with the crest centered at `max-width: 180px` on top.

---

## 4. Daily Schedule & Weekly Nutrition Menu (ARIA Tabs)

Parents check daily routines and weekly meals more often than almost any other page. Combine accessible pill tabs (`role="tablist"`, `ArrowLeft`/`ArrowRight`/`Home`/`End` keyboard navigation) with two dedicated presentations:

1. **Daily Routine Strip (Chế độ sinh hoạt một ngày):**
   - Vertical or 2-column timeline of pastel time-slot cards (`07:00–08:00 Đón trẻ & Thể dục sáng`, `08:00–09:00 Ăn sáng`, `09:00–10:30 Hoạt động học & Chơi ngoài trời`, `10:45–11:45 Bữa trưa dinh dưỡng`, `12:00–14:00 Ngủ trưa`, `14:15–15:30 Bữa xế & Năng khiếu`, `16:00–17:00 Vệ sinh & Trả trẻ`).
   - Time badge rendered as a rounded pill (`background: var(--mnp-surface); color: var(--mnp-primary); font-variant-numeric: tabular-nums; font-weight: 700`).
2. **Weekly Nutrition Menu (Thực đơn dinh dưỡng tuần):**
   - Wrapped inside `.mnp-table-scroll` (`overflow-x: auto; border: 1px solid var(--mnp-line); border-radius: 14px`) so `Thứ 2 → Thứ 6` columns never squeeze or clip on `320px` phones.
   - `<thead>` tinted `--mnp-primary-soft` with `--mnp-ink` bold labels; alternating subtle hover tint (`--mnp-bg-alt`).
   - Include a clear nutrition note underneath (`"Thực đơn thay đổi theo mùa, đảm bảo định lượng 615–726 kcal/ngày cho trẻ mẫu giáo."`).

---

## 5. Notices Carousel, Highlight Overlay Grid & Pull-Quotes

### 5.1 Scroll-Snap Notices Carousel
- `grid-auto-flow: column; overflow-x: auto; scroll-snap-type: x mandatory; scrollbar-width: none;`.
- Column width: `85%` on `< 640px` (revealing a natural swipe peek of the next card while hiding side arrows), `calc((100% - var(--mnp-gap)) / 2)` on `640–899px`, `calc((100% - 2 * var(--mnp-gap)) / 3)` on `>= 900px`.
- Each `.mnp-post-card` features a `1px dashed var(--mnp-line)` card frame, `4:3` rounded thumbnail (`14px`), floating top-left `.mnp-date-badge` (`<b>18</b>09/2026`), color-coded `.mnp-chip`, title link, and 3-line clamped excerpt.

### 5.2 Square Image-Overlay Highlight Grid + Pull-Quotes
- 12-column CSS grid where photo cards auto-balance with `:has()` (4 items = `span 3`, 3 items = `span 4`, 2 items = `span 6`, 1 item = `span 12` at `aspect-ratio: 2 / 1`) and 2 pastel pull-quotes sit below (`order: 1; grid-column: span 6`).
- **Image Overlay Contrast Scrim (Mandatory):**
  ```css
  background: linear-gradient(to top, rgba(24, 32, 28, 0.88), rgba(24, 32, 28, 0.6) 55%, transparent);
  ```
  Guarantees `> 8:1` contrast for white titles and timestamps over bright outdoor kindergarten photos.

---

## 6. Polaroid Photos, Lightbox, Leadership & Admissions CTA

- **Polaroid Photo Card (`.mnp-polaroid`):** White `24px` card with tilted `116×28px` washi tape `.mnp-polaroid-tape` (`top: -12px; transform: rotate(-4deg); background: var(--mnp-sun-soft); border-inline: 2px dashed var(--mnp-sun)`). Ideal for school history photo, gallery album covers, and embedded campus map wrapper.
- **Native `<dialog>` Lightbox:** Zero-dependency accessible modal (`width: min(1100px, 94vw); max-height: 94dvh; background: var(--mnp-ink); color: #fff; border-radius: 14px`) with `44×44px` close button, backdrop click dismiss, Escape key close, and focus restoration to the triggering thumbnail.
- **Privacy-First Video Facade:** Render a button with thumbnail preview and double-ring circular Play button (`52×52px`, `2px solid #fff` + `2px dashed #fff` outer outline) — inject `youtube-nocookie.com/embed/...` only after explicit click.
- **Leadership Board:** Principal rendered full-width horizontally (`grid-column: 1 / -1; flex-direction: row; background: var(--mnp-primary-soft)`) with `112px` circular monogram badge; vice-principals in 3 pastel columns (Green / Sky / Sun) beneath.
- **Admissions CTA Card (`.mnp-cta-inner`):** `border-radius: 32px; padding: 2.2rem 2.5rem;`. Rose theme uses AA-safe `#c2306b → #715fc0` with white text (`>= 5.12:1`); Botanical theme uses soft pastel `--mnp-sun-soft → --mnp-grape-soft → --mnp-sky-soft` with deep forest `#34443a` text (`> 9:1`).

---

## 7. Hand-Drawn Botanical SVG Stickers (Exact Markup)

Keep all 5 stickers as tiny (`< 1 KB` each), flat-vector inline or CSS-linked SVGs. Always mark `aria-hidden="true"` and `pointer-events: none`:

1. **Songbird (`viewBox="0 0 220 180"` — top-left section margin):**
```html
<svg class="mnp-decor-svg" viewBox="0 0 220 180" fill="none" aria-hidden="true">
  <path d="M84 111L22 158L43 159L28 173C61 169 87 150 105 125" fill="#80b9cb" stroke="#49768b" stroke-width="3" stroke-linejoin="round"/>
  <path d="M139 101C162 87 181 73 194 51C201 78 181 107 157 113" fill="#b7dce2" stroke="#49768b" stroke-width="3" stroke-linejoin="round"/>
  <path d="M76 97C65 67 80 37 109 31L102 21L121 28C151 21 171 42 169 68C180 99 153 138 116 137C94 136 79 122 76 97Z" fill="#a9d7e3" stroke="#49768b" stroke-width="3" stroke-linejoin="round"/>
  <path d="M100 99C125 81 157 96 152 118C136 143 105 137 94 119Z" fill="#edf5ec"/>
  <path d="M110 91C90 87 61 76 40 58C35 76 48 90 60 98L45 96C55 118 85 124 110 103" fill="#c8e5e5" stroke="#49768b" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M137 58Q145 49 151 58" stroke="#49768b" stroke-width="3" stroke-linecap="round"/>
  <path d="M160 66L184 70L161 80" fill="#e8b45f" stroke="#bd9255" stroke-width="2" stroke-linejoin="round"/>
  <ellipse cx="140" cy="76" rx="9" ry="6" fill="#eeb7a5"/>
  <path d="M115 137L114 151L123 155M135 135L140 147L148 147" stroke="#bd9255" stroke-width="3" stroke-linecap="round"/>
  <path d="M47 32C33 16 22 31 47 45C70 26 56 17 47 32Z" fill="#edd4ce"/>
  <path d="M184 23L184 11L195 8L195 20M184 11L195 8" stroke="#80b9cb" stroke-width="2.5" stroke-linecap="round"/>
  <ellipse cx="181" cy="24" rx="4" ry="3" fill="#80b9cb"/>
  <ellipse cx="192" cy="21" rx="4" ry="3" fill="#80b9cb"/>
</svg>
```

2. **Wildflower (`viewBox="0 0 160 240"` — section 1, 5, ... bottom-right):**
```html
<svg class="mnp-decor-svg" viewBox="0 0 160 240" fill="none" aria-hidden="true">
  <path d="M64 226C43 171 99 140 84 65" stroke="#598775" stroke-width="4" stroke-linecap="round"/>
  <path d="M73 171C34 176 15 143 12 119C48 113 76 137 73 171Z" fill="#77a58c"/>
  <path d="M69 185C77 151 111 143 145 151C131 179 103 192 69 185Z" fill="#598775"/>
  <path d="M84 85C49 107 30 85 39 67C13 49 34 24 60 36C54 8 86 2 95 30C119 9 144 33 125 54C154 66 136 98 109 84C112 113 85 117 84 85Z" fill="#f0d7d5"/>
  <path d="M86 67L68 42M88 64L94 38M94 70L117 57M93 77L109 91M82 79L64 93M79 72L54 65" stroke="#d9a08c" stroke-width="4" stroke-linecap="round"/>
  <circle cx="87" cy="72" r="11" fill="#dfa967"/>
</svg>
```

3. **Daisies Trio (`viewBox="0 0 170 240"` — section 2n bottom-right):**
```html
<svg class="mnp-decor-svg" viewBox="0 0 170 240" fill="none" aria-hidden="true">
  <path d="M95 229Q68 157 82 44M86 159L37 111M86 191L133 132" stroke="#6f9d8a" stroke-width="4" stroke-linecap="round"/>
  <path d="M84 199Q36 190 27 148Q65 146 84 199ZM86 133Q89 80 131 67Q132 104 86 133Z" fill="#85b09c"/>
  <g fill="#eddbdf">
    <ellipse cx="82" cy="44" rx="12" ry="35"/><ellipse cx="82" cy="44" rx="12" ry="35" transform="rotate(60 82 44)"/><ellipse cx="82" cy="44" rx="12" ry="35" transform="rotate(120 82 44)"/>
    <ellipse cx="37" cy="104" rx="10" ry="28"/><ellipse cx="37" cy="104" rx="10" ry="28" transform="rotate(60 37 104)"/><ellipse cx="37" cy="104" rx="10" ry="28" transform="rotate(120 37 104)"/>
    <ellipse cx="133" cy="130" rx="10" ry="28"/><ellipse cx="133" cy="130" rx="10" ry="28" transform="rotate(60 133 130)"/><ellipse cx="133" cy="130" rx="10" ry="28" transform="rotate(120 133 130)"/>
  </g>
  <g fill="#dca571"><circle cx="82" cy="44" r="8"/><circle cx="37" cy="104" r="7"/><circle cx="133" cy="130" r="7"/></g>
</svg>
```

4. **Peach Tulip (`viewBox="0 0 150 220"` — section 3n bottom-right):**
```html
<svg class="mnp-decor-svg" viewBox="0 0 150 220" fill="none" aria-hidden="true">
  <path d="M67 207Q92 139 76 86" stroke="#79978b" stroke-width="4" stroke-linecap="round"/>
  <path d="M76 164Q28 162 26 117Q71 120 76 164Z" fill="#a9bbcf"/>
  <path d="M73 184Q89 139 133 147Q119 182 73 184Z" fill="#90a8c5"/>
  <path d="M78 111C36 104 25 46 42 28C57 20 69 37 75 53C82 28 102 13 115 30C137 68 110 106 78 111Z" fill="#e8ad96"/>
  <path d="M78 111C58 94 49 55 65 38C80 24 108 38 104 61C101 84 90 102 78 111Z" fill="#f6d7c6"/>
  <path d="M69 23L64 9M84 21L87 5M101 23L111 13" stroke="#dfba65" stroke-width="4" stroke-linecap="round"/>
</svg>
```

5. **Marigold (`viewBox="0 0 170 230"` — section 4n bottom-right):**
```html
<svg class="mnp-decor-svg" viewBox="0 0 170 230" fill="none" aria-hidden="true">
  <path d="M25 216Q101 202 97 100" stroke="#65957f" stroke-width="4" stroke-linecap="round"/>
  <path d="M88 178Q36 183 18 139Q65 125 88 178ZM78 195Q108 153 153 176Q125 210 78 195Z" fill="#80a995"/>
  <path d="M96 121C63 111 49 90 54 78C60 69 70 82 73 85C53 41 76 35 87 63C77 15 106 17 108 57C126 23 145 41 127 69C161 48 169 72 137 91C169 88 154 112 96 121Z" fill="#d98364"/>
  <path d="M96 115C72 96 72 78 84 82C79 62 94 53 101 81C108 54 124 61 115 87C142 72 140 98 96 115Z" fill="#e9aa89"/>
  <g fill="#eacb69"><ellipse cx="62" cy="16" rx="5" ry="8"/><ellipse cx="123" cy="9" rx="5" ry="8"/><ellipse cx="156" cy="33" rx="5" ry="8"/></g>
</svg>
```
