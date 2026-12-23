# Framework Adapters (`tieu-hoc-navy-ui`)

> Load this reference when integrating `tieu-hoc-navy-ui` into a WordPress custom school theme, a Plain HTML + CSS + Vanilla JS site, or a React + Tailwind CSS v4 portal.

---

## 1. WordPress Custom School Theme (Canonical Stack)

### Enqueueing Fonts, Tokens & Theme Script (`functions.php`)
```php
<?php
defined( 'ABSPATH' ) || exit;

add_action( 'after_setup_theme', function () {
    add_theme_support( 'title-tag' );
    add_theme_support( 'post-thumbnails' );
    add_theme_support( 'responsive-embeds' );
    register_nav_menus( [ 'primary' => 'Menu chính' ] );
} );

// Preserve literal Vietnamese hyphens ("Tin tức - Hoạt động") instead of auto en-dashes
add_filter( 'run_wptexturize', '__return_false' );

add_action( 'wp_enqueue_scripts', function () {
    $dir = get_template_directory();
    $uri = get_template_directory_uri();

    // Load Be Vietnam Pro (400/600/700) — self-host Vietnamese WOFF2 subsets for fastest TTFB
    wp_enqueue_style(
        'thn-fonts',
        'https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700&display=swap',
        [],
        null
    );
    wp_enqueue_style(
        'thn-tokens',
        $uri . '/assets/css/tokens.css',
        [ 'thn-fonts' ],
        filemtime( $dir . '/assets/css/tokens.css' )
    );
    wp_enqueue_script(
        'thn-site',
        $uri . '/assets/js/site.js',
        [],
        filemtime( $dir . '/assets/js/site.js' ),
        [ 'in_footer' => true, 'strategy' => 'defer' ]
    );
} );

// Mark active navigation item with aria-current="page"
add_filter( 'nav_menu_link_attributes', function ( array $atts, $item ) {
    if ( in_array( 'current-menu-item', (array) $item->classes, true ) ) {
        $atts['aria-current'] = 'page';
    }
    return $atts;
}, 10, 2 );
```

### Selecting Secondary Institutional Theme in `header.php`
```php
<?php $theme_variant = get_theme_mod( 'school_theme_variant', 'navy' ); ?>
<html <?php language_attributes(); ?><?php echo 'teal' === $theme_variant ? ' data-theme="teal"' : ''; ?>>
<head>
  <meta charset="<?php bloginfo( 'charset' ); ?>">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="<?php echo 'teal' === $theme_variant ? '#0f4c5c' : '#14306b'; ?>">
  <?php wp_head(); ?>
</head>
```

### Missing Thumbnail Crest Fallback Helper
```php
function thn_post_thumbnail( string $size = 'medium_large', $post = null ): string {
    if ( has_post_thumbnail( $post ) ) {
        return get_the_post_thumbnail( $post, $size, [ 'loading' => 'lazy', 'decoding' => 'async' ] );
    }
    $logo = esc_url( get_template_directory_uri() . '/assets/images/school-crest.svg' );
    return '<img class="thn-is-logo" src="' . $logo . '" alt="" loading="lazy" width="120" height="120">';
}
```

---

## 2. Plain HTML + CSS + Vanilla JS

Drop `tokens.css` directly into `<head>` right after Google Fonts `Be Vietnam Pro`:

```html
<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#14306b">
  <title>Trường Tiểu học Minh Khai</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="./tokens.css">
</head>
<body>
  <a class="thn-skip-link thn-sr-only" href="#main">Bỏ qua điều hướng</a>
  <!-- Two-tier header (.thn-topbar + .thn-header), main sections, .thn-footer -->
</body>
</html>
```

### Minimal WAI-ARIA Tabs & Mobile Drawer Script
```js
// Mobile drawer toggle + Escape close
const navToggle = document.querySelector('.thn-nav-toggle');
const navMenu = document.querySelector('.thn-nav');
const setDrawer = (open) => {
  navMenu?.classList.toggle('is-open', open);
  navToggle?.setAttribute('aria-expanded', String(open));
};
navToggle?.addEventListener('click', () => setDrawer(!navMenu.classList.contains('is-open')));
document.addEventListener('keydown', (e) => { if (e.key === 'Escape') setDrawer(false); });

// WAI-ARIA roving-tabindex activity tabs
document.querySelectorAll('[data-thn-tabs]').forEach((root) => {
  const tabs = [...root.querySelectorAll('[role="tab"]')];
  const activate = (tab, moveFocus) => {
    tabs.forEach((t) => {
      const selected = t === tab;
      t.setAttribute('aria-selected', String(selected));
      t.tabIndex = selected ? 0 : -1;
      const panel = document.getElementById(t.getAttribute('aria-controls'));
      if (panel) panel.hidden = !selected;
    });
    if (moveFocus) tab.focus();
  };
  tabs.forEach((tab, idx) => {
    tab.addEventListener('click', () => activate(tab, false));
    tab.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowRight') { e.preventDefault(); activate(tabs[(idx + 1) % tabs.length], true); }
      if (e.key === 'ArrowLeft')  { e.preventDefault(); activate(tabs[(idx - 1 + tabs.length) % tabs.length], true); }
      if (e.key === 'Home')       { e.preventDefault(); activate(tabs[0], true); }
      if (e.key === 'End')        { e.preventDefault(); activate(tabs[tabs.length - 1], true); }
    });
  });
});
```

---

## 3. React + Tailwind CSS v4 (`@theme` Bridge)

`tokens.css` wraps all element resets inside `@layer tieuhoc.base`, so Tailwind CSS v4 utility classes automatically take higher cascade priority without `!important` conflicts.

### `src/index.css`
```css
@import "tailwindcss";
@import "./tokens.css";

@theme {
  --font-sans: var(--thn-font);
  --color-brand: var(--thn-brand);
  --color-brand-deep: var(--thn-brand-deep);
  --color-brand-mid: var(--thn-brand-mid);
  --color-brand-soft: var(--thn-brand-soft);
  --color-brand-ultra: var(--thn-brand-ultra);
  --color-accent: var(--thn-accent);
  --color-accent-soft: var(--thn-accent-soft);
  --color-gold: var(--thn-gold);
  --color-gold-soft: var(--thn-gold-soft);
  --color-paper: var(--thn-paper);
  --color-surface: var(--thn-surface);
  --color-line: var(--thn-line);
  --color-heading: var(--thn-heading);
  --color-ink: var(--thn-ink);
  --color-muted: var(--thn-muted);
  --radius-pill: var(--thn-r-pill);
  --radius-input: var(--thn-r-input);
  --radius-card: var(--thn-r-card);
  --radius-panel: var(--thn-r-panel);
}
```

### Reusable React Components (Zero Hardcoded Brand Hex)
```tsx
type NoticeItem = { id: string; title: string; date: string; href: string; isLatest?: boolean };

export function NoticeBoard({ items }: { items: NoticeItem[] }) {
  return (
    <section className="thn-board" aria-labelledby="notices-heading">
      <header className="thn-board-head">
        <div>
          <h2 id="notices-heading" className="thn-board-title">Thông báo</h2>
          <p>Tin cần biết dành cho phụ huynh và học sinh</p>
        </div>
        <a className="thn-pill-more" href="/thong-bao">Tất cả</a>
      </header>
      <ul className="thn-notice-list">
        {items.map((item) => (
          <li key={item.id}>
            <a className="thn-notice-row" href={item.href}>
              <span className="thn-notice-title">
                {item.isLatest && <span className="thn-board-new">Mới nhất</span>}
                {item.title}
              </span>
              <time className="text-xs text-muted thn-tabular">{item.date}</time>
            </a>
          </li>
        ))}
      </ul>
    </section>
  );
}

export function ThemeSwitcher({
  theme,
  onChange,
}: {
  theme: 'navy' | 'teal';
  onChange: (next: 'navy' | 'teal') => void;
}) {
  const apply = (next: 'navy' | 'teal') => {
    document.documentElement.dataset.theme = next === 'teal' ? 'teal' : '';
    onChange(next);
  };
  return (
    <div className="inline-flex gap-1 rounded-full bg-brand-ultra p-1 border border-line">
      <button
        type="button"
        onClick={() => apply('navy')}
        aria-pressed={theme === 'navy'}
        className={[
          'rounded-full px-3 py-1 text-xs font-semibold',
          theme === 'navy' ? 'bg-brand text-white' : 'text-ink',
        ].join(' ')}
      >
        Navy chuẩn
      </button>
      <button
        type="button"
        onClick={() => apply('teal')}
        aria-pressed={theme === 'teal'}
        className={[
          'rounded-full px-3 py-1 text-xs font-semibold',
          theme === 'teal' ? 'bg-brand text-white' : 'text-ink',
        ].join(' ')}
      >
        Teal sư phạm
      </button>
    </div>
  );
}
```
