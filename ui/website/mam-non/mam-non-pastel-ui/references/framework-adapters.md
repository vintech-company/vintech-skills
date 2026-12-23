# Framework Adapters (`mam-non-pastel-ui`)

> Load this reference when integrating `mam-non-pastel-ui` into a WordPress custom theme, a zero-build Plain HTML + CSS + JS portal, or a React / Next.js + Tailwind CSS v4 project.

---

## 1. Plain HTML + CSS + Vanilla JS (Zero-Build)

Import [`tokens.css`](../tokens.css) directly and load `Be Vietnam Pro` (`400;500;600;700`):

```html
<!DOCTYPE html>
<html lang="vi">
<!-- Switch theme by adding data-theme="botanical" on <html> -->
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Trường Mầm non Hoa Hồng</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&display=swap">
  <link rel="stylesheet" href="./tokens.css">
</head>
<body>
  ...
</body>
</html>
```

**Runtime Theme Toggle (Rose ↔ Botanical):**
```js
function setKindergartenTheme(theme) {
  if (theme === 'botanical') {
    document.documentElement.dataset.theme = 'botanical';
  } else {
    delete document.documentElement.dataset.theme;
  }
}
```

**Progressive Scroll Reveal & Reduced Motion Helper:**
```js
document.documentElement.classList.add('js');
const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
const scrollBehavior = () => (reduceMotion.matches ? 'auto' : 'smooth');

const revealNodes = [...document.querySelectorAll('.mnp-reveal')];
if ('IntersectionObserver' in window && !reduceMotion.matches) {
  let seen = false;
  const io = new IntersectionObserver((entries) => {
    seen = true;
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      entry.target.classList.add('is-visible');
      io.unobserve(entry.target);
    });
  }, { threshold: 0.12 });
  revealNodes.forEach((el) => io.observe(el));
  setTimeout(() => { if (!seen) revealNodes.forEach((el) => el.classList.add('is-visible')); }, 1500);
} else {
  revealNodes.forEach((el) => el.classList.add('is-visible'));
}
```

---

## 2. WordPress Custom Theme Adapter

Follow the lightweight zero-bloat WordPress architecture proven across Vietnamese public kindergarten portals:

### 2.1 Clean Enqueue & Self-Hosted `Be Vietnam Pro`
- Host `Be Vietnam Pro` OFL WOFF2 files locally (`assets/fonts/`) with Vietnamese (`U+0102-0103, U+1EA0-1EF9...`), Latin-Ext, and Latin `unicode-range` subsets so schools behind slow networks achieve instant paint with zero third-party font dependency.
- Disable unused WordPress emoji scripts, oEmbed discovery, global styles, and non-singular block CSS:

```php
add_action( 'after_setup_theme', function () {
	add_theme_support( 'title-tag' );
	add_theme_support( 'post-thumbnails' );
	add_theme_support( 'html5', [ 'search-form', 'gallery', 'caption', 'style', 'script' ] );
	add_theme_support( 'responsive-embeds' );
	add_theme_support( 'disable-layout-styles' );
	add_image_size( 'mnp-card', 640, 480, true );
	register_nav_menus( [ 'primary' => __( 'Menu chính', 'mnp' ) ] );
} );

add_action( 'wp_enqueue_scripts', function () {
	wp_enqueue_style( 'mnp-tokens', get_template_directory_uri() . '/assets/css/tokens.css', [], MNP_VERSION );
	wp_enqueue_style( 'mnp-theme', get_stylesheet_uri(), [ 'mnp-tokens' ], MNP_VERSION );
	wp_enqueue_script( 'mnp-site', get_template_directory_uri() . '/assets/js/site.js', [], MNP_VERSION, [
		'in_footer' => true,
		'strategy'  => 'defer',
	] );
	wp_dequeue_style( 'classic-theme-styles' );
	if ( ! is_singular() ) {
		wp_dequeue_style( 'wp-block-library' );
	}
}, 100 );
```

### 2.2 Theme Variant Switch via `<html data-theme>`
Bind a Customizer or `settings.php` option (`'rose'` vs `'botanical'`) to `language_attributes`:
```php
add_filter( 'language_attributes', function ( string $output ): string {
	$variant = mnp_setting( 'theme_variant', 'rose' );
	if ( 'botanical' === $variant ) {
		$output .= ' data-theme="botanical"';
	}
	return $output;
} );
```

### 2.3 SVG Line Icon Helper (`mnp_icon`)
Keep UI chrome 100% free of platform-dependent emojis by printing consistent `stroke-width="1.8"` inline SVGs:
```php
function mnp_icon( string $name, string $class = 'mnp-icon' ): void {
	$paths = [
		'pin'   => '<path d="M19 10c0 5-7 11-7 11S5 15 5 10a7 7 0 1 1 14 0Z"/><circle cx="12" cy="10" r="2.5"/>',
		'phone' => '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.12.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.58 2.81.7A2 2 0 0 1 22 16.92z"/>',
		'mail'  => '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
		'leaf'  => '<path d="M20 3C6 1 1 9 6 16s16 0 14-13ZM4 21 16 7"/>',
		'star'  => '<path d="m12 2 3 6 7 1-5 5 1 7-6-3-6 3 1-7-5-5 7-1Z"/>',
	];
	if ( isset( $paths[ $name ] ) ) {
		echo '<svg class="' . esc_attr( $class ) . '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">' . $paths[ $name ] . '</svg>';
	}
}
```

### 2.4 WordPress `.prose` Enhancements
- Style PDF attachment links automatically with `.prose a[href$=".pdf" i]::before { content: "PDF"; background: var(--mnp-coral-text); color: #fff; }` so uploaded circulars stand out clearly.
- Keep `.prose .wp-block-gallery` responsive from 2 columns on mobile to 3–4 columns on desktop with `aspect-ratio: 1; object-fit: cover` when `.is-cropped` is set.

---

## 3. React / Next.js + Tailwind CSS v4 Adapter

Because `tokens.css` puts its base resets inside `@layer mnp.base`, it integrates cleanly with Tailwind CSS v4 without overriding utility classes.

### 3.1 `app/globals.css` (`@theme` Token Bridge)
```css
@import "tailwindcss";
@import "./tokens.css";

@theme inline {
  --font-sans: var(--mnp-font);

  --color-mnp-primary: var(--mnp-primary);
  --color-mnp-accent: var(--mnp-accent);
  --color-mnp-primary-soft: var(--mnp-primary-soft);
  --color-mnp-ink: var(--mnp-ink);
  --color-mnp-muted: var(--mnp-muted);
  --color-mnp-line: var(--mnp-line);
  --color-mnp-bg: var(--mnp-bg);
  --color-mnp-bg-alt: var(--mnp-bg-alt);
  --color-mnp-footer: var(--mnp-footer-bg);

  --color-mnp-green: var(--mnp-green);
  --color-mnp-green-soft: var(--mnp-green-soft);
  --color-mnp-green-text: var(--mnp-green-text);
  --color-mnp-sun: var(--mnp-sun);
  --color-mnp-sun-soft: var(--mnp-sun-soft);
  --color-mnp-sun-text: var(--mnp-sun-text);
  --color-mnp-sky: var(--mnp-sky);
  --color-mnp-sky-soft: var(--mnp-sky-soft);
  --color-mnp-sky-text: var(--mnp-sky-text);
  --color-mnp-coral: var(--mnp-coral);
  --color-mnp-coral-soft: var(--mnp-coral-soft);
  --color-mnp-coral-text: var(--mnp-coral-text);
  --color-mnp-grape: var(--mnp-grape);
  --color-mnp-grape-soft: var(--mnp-grape-soft);
  --color-mnp-grape-text: var(--mnp-grape-text);

  --radius-mnp: var(--mnp-radius);
  --radius-mnp-sm: var(--mnp-radius-sm);
  --radius-mnp-lg: var(--mnp-radius-lg);
}
```

### 3.2 Next.js Font & Theme Toggle Component
```tsx
// app/layout.tsx
import { Be_Vietnam_Pro } from 'next/font/google';

const beVietnamPro = Be_Vietnam_Pro({
  subsets: ['vietnamese', 'latin'],
  weight: ['400', '500', '600', '700'],
  variable: '--mnp-font',
  display: 'swap',
});

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="vi" className={beVietnamPro.variable}>
      <body className="bg-mnp-bg text-mnp-ink antialiased">{children}</body>
    </html>
  );
}
```

```tsx
// components/ThemeSwitcher.tsx
'use client';
import { useEffect, useState } from 'react';

export function ThemeSwitcher() {
  const [theme, setTheme] = useState<'rose' | 'botanical'>('rose');

  useEffect(() => {
    if (theme === 'botanical') {
      document.documentElement.dataset.theme = 'botanical';
    } else {
      delete document.documentElement.dataset.theme;
    }
  }, [theme]);

  return (
    <div role="group" aria-label="Chọn bảng màu giao diện" className="inline-flex rounded-full bg-white p-1 border border-mnp-line">
      <button
        type="button"
        aria-pressed={theme === 'rose'}
        onClick={() => setTheme('rose')}
        className="min-h-9 rounded-full px-3 text-xs font-semibold aria-pressed:bg-mnp-primary aria-pressed:text-white"
      >
        Rose Pastel
      </button>
      <button
        type="button"
        aria-pressed={theme === 'botanical'}
        onClick={() => setTheme('botanical')}
        className="min-h-9 rounded-full px-3 text-xs font-semibold aria-pressed:bg-mnp-primary aria-pressed:text-white"
      >
        Botanical Green
      </button>
    </div>
  );
}
```
