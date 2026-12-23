---
name: mam-non-pastel-ui
allowed-tools: Read
description: >-
  Canonical UI/UX Design System for Warm Pastel Rose & Botanical Collage Vietnamese
  Kindergarten websites and parent portals (cổng thông tin trường mầm non pastel,
  hồng cánh sen #ec4d8b/#c2306b trên nền kem ấm #fffaf7, đa sắc pastel xanh lá
  #3dae6b / vàng nắng #f8b54d / xanh trời #19a4c6 / san hô #fc5b4e / tím nho
  #8373ce, font Be Vietnam Pro, sticker hoa lá và chim vẽ tay, bố cục thiệp dán
  collage + polaroid, kèm biến thể mặc định thứ 2 [data-theme="botanical"] xanh
  lá mầm non #2a8450/#1f7a45 + vàng bơ #f7d85c). Activate whenever the user
  mentions "mam-non-pastel-ui", asks to design or rebuild a warm pastel Vietnamese
  kindergarten/preschool portal, childcare school homepage, admissions showcase,
  nutrition menu/daily routine showcase, or wants the storybook pastel rose or
  botanical green kindergarten aesthetic. Not for high-density ERP accounting
  spreadsheets (use vschool-ui), dark-mode developer tools, or austere corporate portals.
---

# Mầm Non Pastel UI (`mam-non-pastel-ui`) Design System Skill

Apply the canonical **Warm Pastel Rose & Botanical Collage** kindergarten design language consistently across any frontend stack (WordPress custom theme, plain HTML/CSS/JS, React/Next.js, Vue, or Tailwind CSS v4).

## Progressive Disclosure Map (Read Only What Your Task Needs)

| File | When to Read |
|---|---|
| **[`DESIGN.md`](./DESIGN.md)** | **Always read first.** Core spec (~230 lines): YAML token header, storybook pastel philosophy, dual Rose + Botanical WCAG AA palette, `Be Vietnam Pro` typography, 5 hand-drawn botanical sticker rules, core section blueprints, mobile-first ladder, and guardrails. |
| **[`tokens.css`](./tokens.css)** | Copy/import directly into plain CSS, WordPress, React, Vue, or Tailwind v4 (`@layer mnp.base`-safe `--mnp-*` tokens + default Rose Pastel + `[data-theme="botanical"]` + primitives + `:focus-visible` + `prefers-reduced-motion`). |
| **[`references/layout-and-navigation.md`](./references/layout-and-navigation.md)** | Building topbars (with VI/EN switch), sticky translucent headers (`78px`), 2–4 level desktop dropdowns (right-edge collision guard), `46px` mobile drawers, wave page-heroes, multi-row category filters, article+sidebar layouts, or wave footers. |
| **[`references/components-and-sections.md`](./references/components-and-sections.md)** | Building morphing-blob hero sliders, 4-value circles, 6-color pastel program/age-group sticker cards, Polaroid photo frames with washi tape, daily routine & weekly nutrition menu ARIA tabs, notice carousels, highlight overlay grids, feature orbits, native `<dialog>` lightboxes, or inline SVG botanical stickers. |
| **[`references/responsive-and-mobile-first.md`](./references/responsive-and-mobile-first.md)** | **Required for all multi-device screens:** 7-tier `min-width` mobile-first ladder (`320px` to `1920px+`), `44×44px` touch target checklist, `85%` mobile carousel peek, sticker margin scaling (`38px` → `100px`), responsive nutrition tables, and zero horizontal overflow guarantees. |
| **[`references/framework-adapters.md`](./references/framework-adapters.md)** | Wiring `mam-non-pastel-ui` into WordPress (self-hosted `Be Vietnam Pro`, `mnp_icon()` helper, clean enqueue), plain HTML/CSS/JS, or React/Next.js + Tailwind CSS v4 (`@theme` token bridge). |
| **[`preview.html`](./preview.html)** | Interactive visual catalog for fictional *"Trường Mầm non Hoa Hồng — Đà Nẵng"* with live **Rose Pastel ↔ Botanical Green** switcher, mobile drawer, tabs, stickers, and specimen strip. |
| **[`scripts/audit_mam_non_pastel_ui.py`](./scripts/audit_mam_non_pastel_ui.py)** | Automated pure-stdlib static linter verifying WCAG AA text color (`#c2306b` vs decorative `#ec4d8b`), tokens, `:focus-visible`, `prefers-reduced-motion`, and responsive guards. |

## Activation Workflow

1. **Choose the Theme Variant:**
   - **Default (`rose`):** `:root` — Warm Rose Pastel (`#c2306b` AA text / `#ec4d8b` decor on `#fffaf7` cream + `#fff3f7` blush + `#3a2e48` plum ink).
   - **Built-in Variant (`botanical` / `green`):** `data-theme="botanical"` (alias `data-theme="green"`) — Botanical Leaf Green (`#1f7a45` AA text / `#2a8450` decor + `#f7d85c` Butter Yellow on `#fbfdf6` ivory / `#fff9e0` butter / `#e9f6e2` mint + `#34443a` forest ink).
   - **Custom School Palette:** Override `--mnp-primary`, `--mnp-primary-rgb`, `--mnp-primary-hover`, `--mnp-accent`, and `--mnp-primary-soft` while preserving AA contrast (`>= 4.5:1`) for `--mnp-primary` on both `#ffffff` and `--mnp-primary-soft`.
2. **Load Core Tokens + On-Demand References:** Always read [`DESIGN.md`](./DESIGN.md), import [`tokens.css`](./tokens.css), then open only the `references/*.md` files matching the screens you are building.
3. **Preserve Storybook Warmth & Accessibility:** Pair playful pastel collage elements (sticker cards, Polaroid washi tape, organic wave dividers, hand-drawn botanical stickers) with strict WCAG AA ink contrast and `prefers-reduced-motion` safety.
4. **Run the 5-Point Verification Checklist** (and optionally `audit_mam_non_pastel_ui.py`) before delivering.

## Non-Negotiable Invariants

- **Typography:** `Be Vietnam Pro` (`400;500;600;700`, max weight `700` — avoid ultra-heavy `900` poster weights) with native Vietnamese diacritic legibility and `clamp()` fluid headings.
- **WCAG AA Text vs Decorative Separation:** NEVER use decorative Rose `#ec4d8b` (`3.50:1`), Sun `#f8b54d` (`1.79:1`), or Butter `#f7d85c` as readable normal text or white-text button fills. Always use `--mnp-primary` (`#c2306b` `5.34:1` Rose / `#1f7a45` `5.35:1` Botanical) and companion `--mnp-*-text` tokens (`>= 4.79:1` even on pastel tints).
- **Warm Ink & Cream Canvas:** Use plum `#3a2e48` / muted `#76698a` (Rose) or forest `#34443a` / moss `#62725f` (Botanical) on warm cream `#fffaf7` / `#fbfdf6` — NEVER harsh pure black `#000000` or sterile cold slate `#F8FAFC`.
- **Collage Geometry & Botanical Stickers:** Soft `24px` cards, `14px` inner frames, `999px` pill buttons/chips, `32px` CTA banners, `9px` inset dashed borders on `.mnp-sticker`, and wave SVG section transitions. Botanical floral/songbird stickers ALWAYS live in decorative background layers (`z-index: -1; pointer-events: none; isolation: isolate`) and never block text or clicks.
- **Outlined Vector Icons Only:** Custom `stroke-width: 1.8` round-cap SVG icons inheriting `currentColor` (`1.05em` inline, `28px` inside `64–68px` circular `.mnp-icon-badge`). Never use raw Unicode emojis in production UI chrome.
- **Accessible Motion & Focus:** Use playful spring easing `--mnp-spring: cubic-bezier(0.34, 1.56, 0.64, 1)` for subtle lifts/bounces, provide visible `3px` `:focus-visible` outlines (`var(--mnp-focus)` or `var(--mnp-ink)` on pastel cards), and cancel ALL animations/transforms under `@media (prefers-reduced-motion: reduce)`.
- **Mobile-First `320px → 1920px+`:** Author base styles for `320px` phones and scale upward with `@media (min-width: ...)`. Enforce `>= 44×44px` touch targets (burger `46px`, hero dots `44px`, tabs/filters/pagination `44px`), `0px` horizontal page overflow, and `1180px` content / `1320px` desktop header caps.

## 5-Point Pre-Flight & Post-Build Verification Checklist

1. **Dual-Theme Switch Verification:** Toggle `:root` (Rose Pastel) and `data-theme="botanical"` (Botanical Green + Butter Yellow): topbar, header, buttons (including Botanical butter-yellow hover with `#34443a` ink), 6-color pastel stickers, CTA gradient, and dark wave footer switch seamlessly with `>= 4.5:1` contrast everywhere.
2. **WCAG AA Contrast Audit:** Confirm zero `#ec4d8b` or `#f8b54d` body text/button fills, dark gradient scrim on image-overlay highlight cards, and readable muted text (`#76698a` / `#62725f`) on alternating section tints.
3. **Botanical Sticker & Media Safety:** Verify all decorative SVG stickers use `aria-hidden="true"`, `pointer-events: none`, and `z-index: -1` inside `isolation: isolate` sections; verify hero/news/gallery images use `aspect-ratio` + `object-fit: cover`.
4. **All-Screen Mobile-First Audit:** Verify `0px` horizontal overflow across `320px`, `375px`, `640px`, `900px`, `1100px`, `1440px`, and `1920px`; confirm `46px` burger drawer, `44px` tap targets, swipeable nutrition tables, and unclipped dropdown menus.
5. **Keyboard, Motion & Static Lint:** Tab through skip-link, nav, ARIA tabs, and carousel controls to confirm `:focus-visible` outlines; test `prefers-reduced-motion: reduce`; run `python3 scripts/audit_mam_non_pastel_ui.py <path>` and confirm `0` errors.
