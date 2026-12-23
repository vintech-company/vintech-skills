# Components & Section Blueprints (`mam-non-storybook-ui`)

> Load this reference when building homepage or inner-page sections across BOTH **`storybook-cutout` (`1333px`)** and **`classic-compact` (`1200px`)** modes. Every component uses `24px` cards, `40px` stage panels, `999px` pills, and soft oceanic elevation `--mns-shadow`.

---

## 1. Storybook Hero (Shared Core + Mode Enhancements)

- **Composition:** Full-width ocean-backed stage (`min-height: clamp(500px, 68dvh, 700px)` desktop; compact stacked visual + copy on `< 900px`).
- **Sky/Ocean Depth Layers:**
  - Background photographic slides or illustrated storybook SVG backdrop with deep oceanic readability gradient (`linear-gradient(180deg, rgba(36, 89, 125, .18) 0%, rgba(36, 89, 125, .68) 100%)`).
  - Bottom multi-layer SVG waves (`1920×500`, translucent `#bfe3ff` layers, automatically frozen to static paths under `prefers-reduced-motion: reduce`).
- **Orbital Circular Photo Dots (`.mns-hero-dots`):**
  - 3 circular thumbnails (`123px`, center elevated `145px` with `margin-bottom: 26px`, `123px`), `5px solid var(--mns-sun)` border, outer `2px dashed var(--mns-sun)` rotating orbital ring (`inset: -11px`, `28s linear infinite`), and corner `deco-rings` mask accents in `storybook-cutout` mode.
  - Gentle staggered floating bob (`mns-bob 5s ease-in-out infinite`) paused when `prefers-reduced-motion: reduce`.
- **Hero Copy (`.mns-hero-copy`):**
  - Optional `Birthstone` `.mns-script-line` in `--mns-sun` (`#ffd449` — allowed here because it sits on dark ocean wash `>= 5.27:1`).
  - Uppercase `Baloo 2 800` `<h1>` with school name highlight span in `--mns-sun`.
  - Edge prev/next circular `52px` translucent ocean controls (`.mns-hero-arrow`, `min-width: 44px; min-height: 44px`) in `storybook-cutout` interactive gallery mode.

---

## 2. Sweeping `200px`-Corner Stats Strip (`.mns-stats-panel`)

- Immediately follows the Hero (`position: relative; z-index: 1`).
- Left-indented sky band (`background: var(--mns-primary)`, subtle masked `56×56px` sky grid overlay) with a sweeping **`border-bottom-left-radius: 200px`** on `>= 900px` (`110px` tablet, `48px` phone).
- **3-Column Desktop Grid (`repeat(3, 1fr)`):** Separated by `1px solid rgba(36, 89, 125, .18)` vertical dividers (horizontal on phones). Each stat pairs a `48–56px` vector icon, `Baloo 2 800` `tabular-nums` counter (`data-count`), and `--mns-brand-deep` caption.
- Optional corner `deco-rings` Sun stamp (`opacity: .50`) tucked bottom-left.

---

## 3. Intro & School Promises (Mode-Specific Signatures)

### 3A. `storybook-cutout` Signature: 3-Col Equal Promises + 4-Step Cutout Learning Journey
1. **Equal 3-Column Promises (`.mns-promises-grid`):**
   - `grid-template-columns: repeat(3, minmax(0, 1fr))` desktop → `2 cols` (`768px`) → `1 col` phone.
   - Each card (`24px` radius, `2px solid var(--mns-line)`, white surface) stacks a `220–250px` cover visual above a `24px`-padded copy block containing a `46×46px` rounded (`14px`) `#eaf7ff` icon badge, `Baloo 2` heading, and `Quicksand` description, plus subtle `deco-rings` corner stamps (Ocean, Sun, Rose).
2. **4-Step Cutout Learning Journey (`.mns-journey`):**
   - Horizontal `4-col` step track (`2-col` on `< 900px`) joined horizontally by a `3px dashed rgba(50, 111, 151, .35)` line behind circular pastel discs (`clamp(136px, 15vw, 195px)` diameter, `box-shadow: inset 0 0 0 8px rgba(255,255,255,.55)`).
   - Four pastel disc tones: Mint (`#e1f0d9` / ring `#25683a`), Sun Soft (`#fff0b8` / ring `#d98a00`), Sky (`#bde9ff` / ring `#326f97`), Rose Tint (`#fde4e6` / ring `#c93842`).
   - Centered die-cut white-bordered `.mns-cutout` illustration overlapping slightly above each disc (`translateY(-6px) scale(1.03)` on hover) + circular `34×34px` numbered badge (`1–4`, `4px solid #ffffff` ring).

### 3B. `classic-compact` Signature: Organic 4-Blob Collage + Checklist
- `2-col` split (`1fr 1.05fr`, stacks `< 900px`):
  - Left: Section title, 2 concise `Quicksand` paragraphs, `.mns-checklist` with `30×30px` circular `2px solid var(--mns-brand)` check icons, and `.mns-btn--outline` CTA.
  - Right: `.mns-collage` (`aspect-ratio: 1 / .92`) housing 4 overlapping sculpted organic blobs (`border: 7px solid var(--mns-sun)`, `box-shadow: var(--mns-shadow)`):
    - `.b1`: `border-radius: 58% 42% 54% 46% / 52% 56% 44% 48%`
    - `.b2`: `border-radius: 46% 54% 44% 56% / 58% 46% 54% 42%`
    - `.b3`: `border-radius: 40% 60% 52% 48% / 56% 44% 56% 44%` (center hero `z-index: 2`)
    - `.b4`: `border-radius: 54% 46% 60% 40% / 44% 58% 42% 56%` (foreground `z-index: 3`)

---

## 4. Programs, Core Values & Activity Mosaic

### 4.1 12-Column Asymmetric Core Values (`7/5` then `5/7`)
Shared across both modes (optionally wrapped in `.mns-section-seam` with `--mns-tint-sun` in `storybook-cutout` mode):
- Desktop (`>= 900px`): 12-column grid where cards `1` & `4` span `7 cols` and cards `2` & `3` span `5 cols` (`4n+1` and `4n` = `span 7`).
- Four signature fills:
  1. Featured Card 1: `--mns-brand-deep` (`#24597d`) fill, `#ffffff` ink, `--mns-sun` circular `54px` icon disc.
  2. Card 2: `--mns-sun-soft` (`#fff0b8`), `--mns-ink`, `#ffffff` icon disc.
  3. Card 3: `--mns-mint` (`#e1f0d9`), `--mns-ink`, `#ffffff` icon disc.
  4. Card 4: `--mns-sky` (`#bde9ff`), `--mns-ink`, `#ffffff` icon disc.
- Corner `deco-rings` mask at `0.14` opacity; gentle `translateY(-4px)` hover lift.

### 4.2 Numbered Program Slider (`classic-compact` Signature)
- `5fr / 7fr` split (`1fr` `< 900px`) fading smoothly between active `.mns-slide.is-active` items:
  - Left: Giant watermark numeral (`01`, `02`, `03` — `Baloo 2 800`, `clamp(7.5rem, 15vw, 13.5rem)`, `--mns-brand`, `opacity: 0.12`), program title, concise summary, and `.mns-btn--outline`.
  - Right: 3 stacked `32px`-radius white-framed (`6px solid #fff`) photos tilted `-4deg` / `+3deg` that gently fan outward on hover.
  - Bottom right: Pill index buttons (`min-width: 44px; height: 44px`; active uses `--mns-primary` fill & `--mns-ink`).

### 4.3 5-Tile Scalloped Activity Bento Mosaic (`storybook-cutout` Signature)
- Wrapped in translucent Mint wave seam (`.mns-section-seam` with `--mns-tint-mint`).
- `4-col × 2-row` desktop grid (`2-col` tablet, `1-col` `< 520px`) with joyful storybook corner silhouettes:
  - Tile 1 (Featured `2×2`): Arched top **`border-radius: 200px 200px 26px 26px`** (steps to `120px 120px 26px 26px` on tablet).
  - Tile 2: `border-radius: 26px 26px 26px 90px` (Sun tag)
  - Tile 3: `border-radius: 90px 26px 26px 26px` (Ocean tag)
  - Tile 4: `border-radius: 26px 90px 26px 26px` (Rose tag)
  - Tile 5: `border-radius: 26px 26px 90px 26px` (Mint tag)
- Bottom ocean scrim (`linear-gradient(180deg, rgba(36, 89, 125, 0) 35%, rgba(36, 89, 125, .86) 100%)`), pill category tag, white `Baloo 2` title, top-right white `deco-rings` stamp, and a floating `42×42px` white circular arrow dot bottom-right.

---

## 5. Leadership, Teachers Carousel & School History

- **Circular Teacher Carousel (`.mns-carousel`):**
  - Horizontal scroll-snap track (`4 visible` desktop `>= 1100px`, `2 visible` tablet, `78%` peek width phone) flanked by `46×46px` circular `.mns-round-btn` prev/next controls (hidden `< 640px` where swipe is natural).
  - Each `.mns-teacher` portrait is a `200–220px` `50%` circle (`5px solid #ffffff`, `--mns-shadow`) encircled by a `2px dashed var(--mns-brand)` orbital halo rotating `40deg` on hover.
- **Leadership & 5-Group Showcase (`classic-compact` About & Home):**
  - 2-col `16:9` leadership frames (`border-radius: 40px`, `--mns-shadow`).
  - 5-col `groups` counter cards (`border: 2px solid var(--mns-line)`, `24px` radius, large `40px Baloo 2` member count + uppercase role label + group name).
  - 3-photo collective team gallery: lead photo spans `1 / -1` (`aspect-ratio: 2 / 1`), followed by two `3 / 2` side-by-side frames (`40px` radius).
- **Merge / Milestone History Timeline:**
  - `3-col` origin school cards → vertical `3px dashed var(--mns-brand)` bridge with centered `#ffd449` pill & circular milestone node → `40px`-radius two-column milestone card + centered `Baloo 2` commemorative quote.

---

## 6. News, Notices, Public Documents & Parent Voices

- **News Cards (`.mns-news-card`):** `24px` white card, `2px solid var(--mns-line)` (hover → `--mns-brand` + `-3px` lift + `--mns-shadow`), `16px`-radius `4:3` thumbnail on `#eaf7ff` fallback background, category + date meta, `Baloo 2` headline, `Quicksand` excerpt. Home uses `3-col` vertical cards (`auto-fit, minmax(280px, 360px)`); Archive uses `2-col` horizontal split (`38% 1fr`).
- **Split Notices Panel (`.mns-notices-panel`):** `40px`-radius `#eaf7ff` stage (`5fr / 7fr` desktop): intro copy + `.mns-btn--solid` on left; clickable `.mns-notice-row` white cards (`22px` radius, `translateX(6px)` hover nudge) with **`66×66px` `18px`-radius `#ffd449` Sun calendar tiles** (`26px` bold day / `12px` month-year) on right.
- **Public Documents Highlight Panel (`.mns-public-panel` — `storybook-cutout`):** `24px` card with `2px solid rgba(50,111,151,.35)` and a bold **`10px solid var(--mns-brand)` left accent strip**, soft sky-to-white gradient, `52×52px` circular Ocean shield icon, and crisp `.mns-doc-list` date + title rows.
- **Parent / School Voices Stage (`.mns-voice-stage`):** `40px` `#eaf7ff` container with oversized `76px` `--mns-sun` opening quotes icon, `Baloo 2 700` quote copy (`--mns-brand-deep`), circular `#ffd449` avatar badge, and accessible `22px` circular dot indicators (with `36px+` expanded hit area via `::before { inset: -7px }`) or `44×44px` prev/next buttons + `aria-live="polite"` index counter.

---

## 7. Enrollment Banner, Mint Contact Panel & Sun Marquee

- **Enrollment Banner (`.mns-enroll-panel`):** `40px` sky gradient panel (`linear-gradient(140deg, var(--mns-primary) 25%, var(--mns-primary-deep))`) with masked sky polka-dot corner texture, left circular `--mns-sun-soft` stage holding a die-cut `.mns-cutout` child illustration, right copy with `Birthstone` `.mns-script-line`, uppercase `Baloo 2` H2, **tilted `-1.5deg` Sun speech bubble** (`border-radius: 22px 22px 22px 4px`, `#ffd449` fill, `#24597d` ink), checklist, and `.mns-btn--light`.
- **Mint Contact Panel (`.mns-contact-panel`):** `40px` `#e1f0d9` (`--mns-mint`) panel (`1.25fr / 1fr` desktop):
  - Left: Underlined `3-col` form (`Name`, `Phone`, `Email` + full-width `Textarea`), honeypot anti-spam field, `.mns-btn--solid` submit button, and WCAG AA `role="status"` note (`#25683a` success / `#a3262d` error).
  - Right: Circular `#bfe3ff` art disc with `10px` `--mns-sun-soft` halo + 2 tilted (`+6deg` / `-6deg`) white credential badges (`border: 2px solid var(--mns-brand)`, `16px` radius).
- **Sunny Marquee Ribbon (`.mns-marquee`):** `#ffd449` band directly above the scalloped Sky footer; continuous `34s` infinite track separated by `11px` Ocean dots; gracefully unrolls into static centered labels under `prefers-reduced-motion: reduce`.
- **Article Prose Media Guards:** Keep WordPress/CMS `.mns-prose` embeds responsive (`iframe`, `video` constrained to `max-width: 100%; border-radius: 18px`), give embedded PDF viewers `min-height: 70vh`, style blockquotes with `5px solid var(--mns-sun)` left rail on `--mns-sky-soft` (`0 24px 24px 0`), and collapse multi-column photo galleries to `2 cols` on `< 720px`.
