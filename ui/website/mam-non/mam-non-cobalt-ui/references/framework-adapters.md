# Framework Adapters (`mam-non-cobalt-ui`)

> Load this reference when wiring `mam-non-cobalt-ui` into WordPress custom themes, Plain HTML + CSS websites, or React / Next.js + Tailwind CSS v4 projects.

---

## 1. Plain HTML + CSS (Zero-Build Drop-In)

Load Google Fonts (Vietnamese subset with exact valid weights: `Baloo 2` 600–800, `Quicksand` 400–700, `Birthstone` 400) and link `tokens.css`:

```html
<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Trường Mầm non Hướng Dương</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link
    href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@600;700;800&family=Birthstone&family=Quicksand:wght@400;500;600;700&display=swap"
    rel="stylesheet"
  />
  <link rel="stylesheet" href="./tokens.css" />
</head>
<body>
  <a class="mnc-skip-link mnc-sr-only" href="#main">Bỏ qua điều hướng</a>
  <!-- Switch to Emerald anytime via <html lang="vi" data-theme="emerald"> -->
</body>
</html>
```

### Custom School Brand Override
To match a different kindergarten crest while preserving all pastel washes and WCAG inks, override only the brand/chrome tokens in a small stylesheet loaded after `tokens.css`:
```css
:root {
  --mnc-brand: #1d4ed8;
  --mnc-brand-rgb: 29, 78, 216;
  --mnc-brand-deep: #1e3a8a;
  --mnc-header-bg: #2952a3;
  --mnc-footer-bg: #1e3a6d;
  --mnc-enroll-start: #c3e4ff;
  --mnc-enroll-end: #a4d4f7;
}
```

---

## 2. WordPress Custom Theme Adapter

### 2.1 Enqueue Tokens & Site Script (`functions.php`)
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
		'mnc-fonts',
		'https://fonts.googleapis.com/css2?family=Baloo+2:wght@600;700;800&family=Birthstone&family=Quicksand:wght@400;500;600;700&display=swap',
		[],
		null
	);
	wp_enqueue_style(
		'mnc-tokens',
		$uri . '/assets/css/tokens.css',
		[ 'mnc-fonts' ],
		filemtime( $dir . '/assets/css/tokens.css' )
	);
	wp_enqueue_style(
		'mnc-site',
		$uri . '/assets/css/site.css',
		[ 'mnc-tokens' ],
		filemtime( $dir . '/assets/css/site.css' )
	);
	wp_enqueue_script(
		'mnc-site',
		$uri . '/assets/js/site.js',
		[],
		filemtime( $dir . '/assets/js/site.js' ),
		true
	);
} );
```

### 2.2 Reusable Pill Button & Accessible SVG Helper
```php
function mnc_btn( string $label, string $url, string $variant = 'light' ): string {
	$arrow = '<svg width="18" height="18" viewBox="0 0 256 256" fill="currentColor" aria-hidden="true">'
		. '<path d="M224.49,136.49l-72,72a12,12,0,0,1-17-17L187,140H40a12,12,0,0,1,0-24H187L135.51,64.48a12,12,0,0,1,17-17l72,72A12,12,0,0,1,224.49,136.49Z"/>'
		. '</svg>';
	return sprintf(
		'<a class="mnc-btn mnc-btn--%s" href="%s"><span>%s</span><span class="mnc-btn-dot">%s</span></a>',
		esc_attr( $variant ),
		esc_url( $url ),
		esc_html( $label ),
		$arrow
	);
}
```

### 2.3 WordPress Content & Gutenberg Prose Notes
- Wrap `the_content()` inside `.mnc-wrap--narrow .mnc-prose` with `max-width: 100%; height: auto; border-radius: 16px` on embedded images/videos.
- Exclude the `thong-bao` (Notices) category from the main News loop via `pre_get_posts` so Homepage News Cards and Notice Date-Rows never duplicate the same announcement.
- Use WordPress native `wp_get_attachment_image()` (`srcset` + `sizes` + `loading="lazy"`) and keep `fetchpriority="high"` exclusively on the first Hero slide image.

---

## 3. React / Next.js + Tailwind CSS v4 Adapter

### 3.1 `@theme` Bridge (`src/app/globals.css`)
Because `tokens.css` isolates its resets inside `@layer mnc.base`, Tailwind CSS v4 utilities always retain cascade priority:

```css
@import "tailwindcss";
@import "./tokens.css";

@theme {
  --font-head: var(--mnc-font-head);
  --font-body: var(--mnc-font-body);
  --font-script: var(--mnc-font-script);

  --color-brand: var(--mnc-brand);
  --color-brand-deep: var(--mnc-brand-deep);
  --color-primary-soft: var(--mnc-primary-soft);
  --color-header: var(--mnc-header-bg);
  --color-footer: var(--mnc-footer-bg);

  --color-paper: var(--mnc-paper);
  --color-line: var(--mnc-line);
  --color-line-hover: var(--mnc-line-hover);
  --color-heading: var(--mnc-heading);
  --color-ink: var(--mnc-ink);
  --color-muted: var(--mnc-muted);

  --color-sun: var(--mnc-sun);
  --color-sun-soft: var(--mnc-sun-soft);
  --color-coral: var(--mnc-coral);
  --color-coral-soft: var(--mnc-coral-soft);
  --color-mint: var(--mnc-mint);
  --color-mint-soft: var(--mnc-mint-soft);
  --color-sky: var(--mnc-sky);
  --color-sky-soft: var(--mnc-sky-soft);

  --color-success: var(--mnc-success);
  --color-warning: var(--mnc-warning);
  --color-error: var(--mnc-error);

  --radius-card: 16px;
  --radius-panel: 24px;
  --radius-pill: 999px;
}
```

### 3.2 React Pill CTA Component (`MncButton.tsx`)
```tsx
import type { AnchorHTMLAttributes, ReactNode } from 'react';

type Variant = 'light' | 'outline' | 'solid';

interface MncButtonProps extends AnchorHTMLAttributes<HTMLAnchorElement> {
  variant?: Variant;
  icon?: ReactNode;
  children: ReactNode;
}

export function MncButton({
  variant = 'light',
  icon,
  children,
  className = '',
  ...props
}: MncButtonProps) {
  return (
    <a className={`mnc-btn mnc-btn--${variant} ${className}`.trim()} {...props}>
      <span>{children}</span>
      <span className="mnc-btn-dot" aria-hidden="true">
        {icon ?? (
          <svg width="18" height="18" viewBox="0 0 256 256" fill="currentColor">
            <path d="M224.49,136.49l-72,72a12,12,0,0,1-17-17L187,140H40a12,12,0,0,1,0-24H187L135.51,64.48a12,12,0,0,1,17-17l72,72A12,12,0,0,1,224.49,136.49Z" />
          </svg>
        )}
      </span>
    </a>
  );
}
```

### 3.3 React Theme Switcher Hook
```tsx
export function setMncTheme(theme: 'cobalt' | 'emerald') {
  if (theme === 'emerald') {
    document.documentElement.setAttribute('data-theme', 'emerald');
  } else {
    document.documentElement.removeAttribute('data-theme');
  }
}
```

### 3.4 Next.js `next/font/google` Setup
```ts
import { Baloo_2, Quicksand, Birthstone } from 'next/font/google';

export const baloo2 = Baloo_2({
  subsets: ['vietnamese', 'latin'],
  weight: ['600', '700', '800'],
  variable: '--mnc-font-head',
  display: 'swap',
});

export const quicksand = Quicksand({
  subsets: ['vietnamese', 'latin'],
  weight: ['400', '500', '600', '700'],
  variable: '--mnc-font-body',
  display: 'swap',
});

export const birthstone = Birthstone({
  subsets: ['vietnamese', 'latin'],
  weight: ['400'],
  variable: '--mnc-font-script',
  display: 'swap',
});
```
