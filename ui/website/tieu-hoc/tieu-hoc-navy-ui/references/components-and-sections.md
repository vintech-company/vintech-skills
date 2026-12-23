# Components & Portal Sections (`tieu-hoc-navy-ui`)

> Load this reference when building individual school portal sections: Hero Carousel, Quick Facts, Notice Boards, Public Disclosures & Document Tables, News Grids, Boarding Meal Menus, Tabbed Activities, About & Core Values, Gallery Lightbox, Org Chart, Timeline, Facilities, and Contact Forms.

---

## 1. Hero Carousel & 4-Card Quick Facts Overlap

### Hero Carousel (`.thn-hero`)
- **Canvas Fallback:** When a slide has no photo, the hero still looks finished thanks to `--thn-bg-grid-light` (`84×69px` white dashed grid at `10%` opacity) layered over `linear-gradient(160deg, var(--thn-brand-deep), var(--thn-brand) 70%)`.
- **Directional Scrims:**
  - Left-aligned slide (default): `90deg` dark-navy fade (`82%` → `48%` → `8%`) keeps white headlines crisp over bright schoolyard photos.
  - Right-aligned slide (`.thn-slide--right`): mirrors gradient to `270deg`, aligns copy & actions right.
  - Mobile (`< 640px`): switches to vertical `180deg` scrim (`42%` → `72%`), disables arrows, and renders the active slide in normal flow so tall headlines never clip.
- **Controls:** `44×44px` translucent arrows (hover → gold fill + deep navy ink) and bottom pill-morphing dots (`24px` circle → `41px` gold capsule when `.is-active`). Auto-advance (`6000ms`) MUST pause when `prefers-reduced-motion: reduce` is active.

### Quick Facts Strip (`.thn-facts`)
- Pulls upward into the hero bottom margin (`margin-top: clamp(-56px, -4.5vw, -36px); z-index: 2`).
- Four equal cards (`1 col` phone → `2 cols` tablet → `4 cols` desktop `>= 1060px`) rotating top-border & corner-seal accents:
  1. Card 1: `--thn-gold` / `--thn-gold-soft` (icon ink MUST be `--thn-brand-deep` `#0d2150`!).
  2. Card 2: `--thn-brand` / `--thn-brand-soft` (`#fff` icon).
  3. Card 3: `--thn-accent` / `--thn-accent-soft` (`#fff` icon).
  4. Card 4: `--thn-brand-mid` / `--thn-brand-ultra` (`#fff` icon).
- Each card contains a `48×48px` `14px`-radius icon square rotated `-6deg` (straightens to `0deg` + `scale(1.05)` on card hover).

---

## 2. Notice Board (`Thông báo`) & Public Disclosures (`Văn bản công khai`)

### Home Notice Board (`.thn-board`)
- `24px`-radius white panel with `5px` top accent (`--thn-accent` crimson for notices, or `--thn-brand` navy for documents), soft corner seal radial, `2px dashed var(--thn-line)` header divider, `-6deg` rotated `48px` header badge, and `.thn-pill-more` link on the right.
- Notice rows highlight softly on hover (`--thn-accent-soft`) and reveal a right arrow icon. Prefix the newest notice with `.thn-board-new` (`Mới nhất`: `--thn-gold` fill, `--thn-brand-deep` bold `12px` text).

### Dedicated Notices Page — Featured Dark Notice Card
- Top announcement sits inside a `24px`-radius deep-navy card (`linear-gradient(140deg, var(--thn-brand), var(--thn-brand-deep))`) decorated with a concentric gold arc top-right, gold `Mới nhất` badge, white headline, `40`-word excerpt in `#dbe6f7`, and `.thn-btn--light` CTA.
- Older notices follow beneath a horizontal dashed sub-heading (`flex: 1; border-top: 2px dashed var(--thn-line)`), with a `4px` crimson left accent bar sliding into view on hover.

### Public Documents Table (`.thn-doc-table`) & File Rows (`.thn-file-row`)
- **Structured Disclosure Table (`.thn-doc-table`):** Semantic `role="table"` CSS grid (`1fr` mobile → `minmax(0, 1fr) 120px` at `>= 640px`), `16px` rounded outer border, `#f2f6fd` header row (`.thn-doc-th`, hidden on mobile). Document titles use `min-width: 0; overflow-wrap: anywhere` so long decree codes (`QĐ-128/THMK-2026`) never break layout.
- **Resource Attachment Row (`.thn-file-row`):** 3-column card (`auto 1fr auto`, collapses cleanly on `< 640px` with download button aligned under column 2) featuring the folded-corner extension badge (`.thn-file-type`, `border-radius: 6px 14px 6px 6px` or `8px 18px 8px 8px` on large file cards):
  - `PDF`: `#fdecec` / `#c62828`
  - `DOC` / `DOCX`: `#e3edff` / `#1f57c3`
  - `PPT` / `PPTX`: `#fff0e0` / `#a84a0b` *(WCAG AA `5.15:1`)*
  - `XLS` / `XLSX`: `#e2f5ea` / `#216b45`

---

## 3. News Grids, Boarding Meal Menu & Tabbed Activities

### Asymmetric Home News Grid (`.thn-news-home`)
- **Desktop (`>= 1060px`):** `grid-template-columns: 1.25fr 1fr 1fr; grid-template-rows: auto auto; gap: 22px`.
  - Lead card (`.thn-news-tile--lead`) spans 2 rows with `border-top: 5px solid var(--thn-accent)`, `Mới nhất` gold corner flag (`left: 12px; top: 12px`), `20px` headline, and 2-line excerpt.
  - Four secondary tiles fill the remaining 2×2 slots with `16/10` thumbnails and category crimson soft pills (`.thn-news-meta b`).
- **Tablet (`640–1059px`):** 2 columns with full-width lead card on top.
- **Phone (`< 640px`):** 1 column; secondary tiles switch to compact `118px 1fr` horizontal media rows (`4/3` left thumb + right title) to halve vertical scroll length.

### Archive News Cards (`.thn-news-archive`)
- 2-column grid on `>= 900px` (`1 col` below); each card splits `40% 1fr` (`4/3` thumb left, category pill + 3-line clamped H3 + excerpt right) and stacks vertically on `< 640px`.

### Boarding Meal Menu (`Thực đơn bán trú`)
- `2fr 1fr` split (`>= 900px`): Left features `.thn-meal-today` (`border-top: 5px solid var(--thn-gold)`, `4/3` meal photo + title + excerpt + `.thn-btn--solid`); Right stacks 3 previous days in compact `72px 1fr` square-thumb link rows (`hover` highlights border in `--thn-gold`).

### WAI-ARIA Tabbed Activities (`.thn-activities` + `.thn-tabs`)
- Full-width `--thn-brand-ultra` section bounded by `1px solid var(--thn-line)` top/bottom borders and subtle corner circles.
- Centered white pill capsule (`.thn-tab-list`, `border-radius: 20px`) on `>= 640px`; full-bleed horizontal-scroll strip on `< 640px`.
- Active tab (`[aria-selected="true"]`): `--thn-brand` fill, `#fff` ink, `inset 0 -3px 0 var(--thn-gold)` ceremonial bottom accent.
- Keyboard contract: `ArrowLeft` / `ArrowRight` / `Home` / `End` move focus & selection simultaneously (roving `tabindex="0"` vs `-1`).

---

## 4. Institutional Story, Values, Gallery & Lightbox

- **About Collage & Stamp Badge:** `1fr 1.15fr` grid pairing a checkmark feature list (`22px` crimson check icons) with a 1-large + 3-small photo collage (`grid-template-columns: repeat(3, 1fr)`), gold dotted backing (`radial-gradient(var(--thn-gold) 2px, transparent 2.5px) 0 0 / 16px 16px`), and a tilted `-8deg` circular crimson stamp badge (`104×104px`, `5px solid #fff`, gold bold highlight number/word).
- **6 Core Values + Centered Photo Ring:** On `>= 1060px`, a 12-column grid places 3 tinted value cards on cols `1/5`, 3 on cols `9/13` (cycling soft gold → soft navy → soft crimson), flanking a central dashed navy circle ring with angled white-bordered album snapshots.
- **Album Mosaic + Video List (`.thn-media-grid`):** `1.6fr 1fr` split (`>= 900px`). Left 3-col mosaic gives tile 1 `grid-column: span 2; grid-row: span 2` plus a dashed `"Tất cả album"` tile; Right lists 16:9 video thumbnails overlaid with centered `44px` crimson circular play buttons (`rgba(198, 40, 40, 0.92)`).
- **Native `<dialog>` Lightbox:** Full-viewport `rgba(8, 18, 42, 0.94)` backdrop, `48×48px` prev/next/close circular buttons, `ArrowLeft`/`ArrowRight`/`Escape` support, and centered `1 / N` counter.

---

## 5. School Governance, Facilities, Prose & Contact

- **Org Chart Tree (`.thn-org-chart`):** Vertical stacked tiers linked by `3px dashed var(--thn-line-hover)` lines: Top crimson-tinted Party Cell (`Chi bộ Đảng`), Center deep-navy Board of Directors (`Ban Giám hiệu` with gold bold names), and a split 2-group dashed container (`Chuyên môn` & `Đoàn thể`). Collapses into vertical dashed connectors on `< 1060px`.
- **Milestones Timeline (`.thn-timeline`):** 3-column horizontal dashed track on desktop (`>= 1060px`) with ringed `20px` milestone dots (`crimson → gold → navy`); flips to a left-rail vertical timeline (`padding-left: 34px`) on `< 1060px`.
- **Leadership Cards (`.thn-leaders`):** 3-column centered cards with `4px` gold top bar (crimson on Principal's card) and `84×84px` deep-navy monogram avatars (`4px solid #fff`, gold initial).
- **Facilities Grid (`.thn-facilities`):** 4-column card grid rotating the 4 accent colors (`brand → accent → gold → brand-mid`) with `-6deg` rotated `54×54px` icon tiles.
- **Contact Panel & Form (`.thn-contact-panel` + `.thn-form`):** `1.4fr 1fr` white `24px` panel pairing a 3-column form (`16px` inputs on `--thn-brand-ultra`, crisp white focus state + `3px` gold `:focus-visible`, hidden honeypot field, inline `.is-ok` green / `.is-error` red status message) beside a deep-navy school info card.
- **Editorial Prose & Logo Fallback:** `.thn-prose` sets `1.0625rem` (`17px`) reading comfort, `border-left: 4px solid var(--thn-gold)` blockquotes on `--thn-brand-ultra`, bordered tables, responsive `16:9` media embeds, and `img.thn-is-logo` (`object-fit: contain; padding: 16%; background: var(--thn-brand-ultra)`) so broken or absent thumbnails gracefully display the school emblem.
