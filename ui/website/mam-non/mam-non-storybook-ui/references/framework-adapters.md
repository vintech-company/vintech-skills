# Framework Adapters (`mam-non-storybook-ui`)

> Load this reference when integrating `mam-non-storybook-ui` into a **WordPress Custom PHP Theme**, a **Plain HTML + CSS + Vanilla JS** site, or a **React + Tailwind CSS v4** frontend.

---

## 1. WordPress Custom PHP Theme Adapter

Matches the clean, dependency-free WordPress architecture powering Vietnamese public kindergarten portals — zero bulky page-builder bloat, instant Core Web Vitals, and semantic HTML.

### 1.1 Enqueue Tokens, Theme CSS & Self-Hosted/Google Fonts (`functions.php`)
```php
<?php
defined( 'ABSPATH' ) || exit;

add_action( 'after_setup_theme', function () {
	add_theme_support( 'title-tag' );
	add_theme_support( 'post-thumbnails' );
	add_theme_support( 'responsive-embeds' );
	register_nav_menus( [
		'primary' => 'Menu chính',
		'footer'  => 'Menu chân trang',
	] );
} );

add_action( 'wp_enqueue_scripts', function () {
	$dir = get_template_directory();
	$uri = get_template_directory_uri();

	wp_enqueue_style(
		'mns-fonts',
		'https://fonts.googleapis.com/css2?family=Baloo+2:wght@600;700;800&family=Birthstone&family=Quicksand:wght@400;500;600;700&display=swap',
		[],
		null
	);
	wp_enqueue_style( 'mns-tokens', $uri . '/assets/css/tokens.css', [ 'mns-fonts' ], filemtime( $dir . '/assets/css/tokens.css' ) );
	wp_enqueue_style( 'mns-site', $uri . '/assets/css/site.css', [ 'mns-tokens' ], filemtime( $dir . '/assets/css/site.css' ) );
	wp_enqueue_script( 'mns-site', $uri . '/assets/js/site.js', [], filemtime( $dir . '/assets/js/site.js' ), true );
} );

/** Choose 'storybook' (1333px) or 'compact' (1200px) per site setting. */
add_filter( 'language_attributes', function ( string $output ): string {
	$mode = apply_filters( 'mns_layout_mode', 'storybook' ); // 'storybook' | 'compact'
	return $output . ' data-layout="' . esc_attr( $mode ) . '"';
} );

/** Pill button helper: $variant = 'light' | 'outline' | 'solid'. */
function mns_btn( string $label, string $url, string $variant = 'outline' ): string {
	$arrow = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="m13 5 7 7-7 7"/></svg>';
	return sprintf(
		'<a class="mns-btn mns-btn--%s" href="%s"><span>%s</span><span class="mns-btn-dot">%s</span></a>',
		esc_attr( $variant ),
		esc_url( $url ),
		esc_html( $label ),
		$arrow
	);
}
```

### 1.2 WordPress Media & Notice Category Hygiene
- Exclude the `thong-bao` (Notices) category from the main News grid via `pre_get_posts` so News cards and the Notices calendar-tile list never duplicate posts.
- Always guard `wp_nav_menu` with a fallback callback and keep `menu-item-has-children` / `.sub-menu` focus-accessible via `:focus-within`.
- Never embed raw WordPress admin/contact URLs without `wp_nonce_field()` + a hidden honeypot field + `sanitize_text_field()`.

---

## 2. Plain HTML + CSS + Vanilla JS Adapter

### 2.1 Document Head Boilerplate
```html
<!doctype html>
<html lang="vi" data-layout="storybook">
<!-- Switch to data-layout="compact" for 1200px Classic Compact Photo-Grid mode -->
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="theme-color" content="#326f97" />
  <title>Trường Mầm non Nắng Mai — Đà Nẵng</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@600;700;800&family=Birthstone&family=Quicksand:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="./tokens.css" />
</head>
```

### 2.2 Progressive Vanilla JS Pattern (Zero Dependencies, Reduced-Motion Safe)
```js
(() => {
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const scrollBehavior = () => (reduced.matches ? 'auto' : 'smooth');

  // 1. Mobile Navigation Drawer (click + Escape)
  const toggle = document.querySelector('.mns-nav-toggle');
  const nav = document.querySelector('.mns-nav');
  const setMenu = (open) => {
    nav?.classList.toggle('is-open', open);
    toggle?.setAttribute('aria-expanded', String(open));
  };
  toggle?.addEventListener('click', () => setMenu(!nav.classList.contains('is-open')));
  nav?.addEventListener('click', (e) => { if (e.target.closest('a')) setMenu(false); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') setMenu(false); });

  // 2. Back-to-Top Teardrop Pin via IntersectionObserver (no scroll listener)
  const toTop = document.querySelector('.mns-to-top');
  if (toTop && 'IntersectionObserver' in window) {
    const sentinel = document.createElement('div');
    sentinel.style.cssText = 'position:absolute;top:400px;left:0;width:1px;height:1px;pointer-events:none';
    document.body.prepend(sentinel);
    new IntersectionObserver(([entry]) => {
      toTop.classList.toggle('is-visible', !entry.isIntersecting);
    }).observe(sentinel);
  }
  toTop?.addEventListener('click', () => window.scrollTo({ top: 0, behavior: scrollBehavior() }));

  // 3. One-Shot Count-Up Stats (skipped cleanly when reduced-motion is enabled)
  if (!reduced.matches && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach(({ target, isIntersecting }) => {
        if (!isIntersecting) return;
        io.unobserve(target);
        const end = Number(target.dataset.count || 0);
        const pad = Number(target.dataset.pad || 0);
        const t0 = performance.now();
        const step = (now) => {
          const p = Math.min((now - t0) / 1000, 1);
          const val = Math.round(end * (1 - Math.pow(1 - p, 3)));
          target.textContent = String(val).padStart(pad, '0');
          if (p < 1) requestAnimationFrame(step);
        };
        requestAnimationFrame(step);
      });
    }, { threshold: 0.6 });
    document.querySelectorAll('[data-count]').forEach((el) => io.observe(el));
  }
})();
```

---

## 3. React + Tailwind CSS v4 Adapter

Because `tokens.css` puts base resets inside `@layer mns.base`, Tailwind CSS v4 utilities retain full cascade priority!

### 3.1 Tailwind v4 `@theme` Token Mapping (`src/index.css`)
```css
@import "tailwindcss";
@import "./tokens.css";

@theme {
  /* Storybook Sky, Ocean, Sun & Mint Palette */
  --color-mns-brand: #326f97;
  --color-mns-brand-deep: #24597d;
  --color-mns-primary: #bfe3ff;
  --color-mns-sky: #bde9ff;
  --color-mns-sky-soft: #eaf7ff;
  --color-mns-sun: #ffd449;
  --color-mns-sun-soft: #fff0b8;
  --color-mns-mint: #e1f0d9;
  --color-mns-paper: #f8fcff;
  --color-mns-ink: #1f3b4d;
  --color-mns-muted: #4a6274;
  --color-mns-line: #cfe6f2;

  /* 3-Font Stack */
  --font-head: 'Baloo 2', 'Segoe UI', sans-serif;
  --font-body: 'Quicksand', 'Segoe UI', sans-serif;
  --font-script: 'Birthstone', cursive;

  /* Ultra-Plush Geometry & Oceanic Elevation */
  --radius-mns-thumb: 16px;
  --radius-mns-card: 24px;
  --radius-mns-panel: 40px;
  --shadow-mns: 0 22px 40px -26px rgba(36, 89, 125, 0.55);
}
```

### 3.2 Typed React Layout Mode Switcher & Pill Button
```tsx
import type { ReactNode } from 'react';
import { useEffect, useState } from 'react';

export type LayoutMode = 'storybook' | 'compact';

export function useStorybookLayout(initial: LayoutMode = 'storybook') {
  const [mode, setMode] = useState<LayoutMode>(initial);
  useEffect(() => {
    document.documentElement.dataset.layout = mode;
  }, [mode]);
  return { mode, setMode };
}

interface StorybookButtonProps {
  href: string;
  variant?: 'light' | 'outline' | 'solid';
  children: ReactNode;
}

export function StorybookButton({ href, variant = 'outline', children }: StorybookButtonProps) {
  return (
    <a href={href} className={`mns-btn mns-btn--${variant}`}>
      <span>{children}</span>
      <span className="mns-btn-dot" aria-hidden="true">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
          <path d="M5 12h14" />
          <path d="m13 5 7 7-7 7" />
        </svg>
      </span>
    </a>
  );
}
```
