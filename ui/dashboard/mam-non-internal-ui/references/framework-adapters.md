# Framework Adapters (`mam-non-internal-ui`)

> Load this reference when integrating `mam-non-internal-ui` into React + Vite (CSS Modules or plain modular CSS), Tailwind CSS v4, or Plain HTML + CSS applications.

---

## 1. Zero-Flash 3-Theme Bootstrap (All Frameworks)

Place this minimal synchronous inline `<script>` inside `<head>` *before* your stylesheet renders so users never see a light-mode flash when Plum Dark or Warm Family is active:

```html
<script>
  (function () {
    try {
      var saved = localStorage.getItem('mni_theme');
      if (saved === 'family' || saved === 'dark') {
        document.documentElement.dataset.theme = saved;
      } else if (saved !== 'staff') {
        var hour = Number(
          new Intl.DateTimeFormat('en-GB', {
            timeZone: 'Asia/Ho_Chi_Minh',
            hour: '2-digit',
            hour12: false,
          }).format(new Date())
        );
        if (hour >= 18 || hour < 6) {
          document.documentElement.dataset.theme = 'dark';
        }
      }
    } catch (_) {}
  })();
</script>
```

- `data-theme` omitted (or `"staff"`) → **Clean Staff** (`:root`, `#f8fafc` / `#db2777`)
- `data-theme="family"` → **Warm Family** (`#fffaf7` / `#c2306b`)
- `data-theme="dark"` → **Plum Dark Mode** (`#1c1822` / `#ec79a7`, `color-scheme: dark`)

---

## 2. React + Vite + Modular CSS / CSS Modules

### 2.1 Import Order (`src/main.tsx`)
Import `tokens.css` and self-hosted `Be Vietnam Pro` font faces **before** component CSS so component overrides win cleanly at equal specificity:

```tsx
import './fonts.css';
import './tokens.css';
import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { ThemeProvider } from './theme/ThemeContext';
import { App } from './App';

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <ThemeProvider>
      <App />
    </ThemeProvider>
  </StrictMode>
);
```

### 2.2 `ThemeContext.tsx` (3-Theme Provider + PWA `theme-color` Sync)
```tsx
import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from 'react';

export type MniTheme = 'staff' | 'family' | 'dark';
const STORAGE_KEY = 'mni_theme';

const ThemeContext = createContext<{
  theme: MniTheme;
  setTheme: (next: MniTheme) => void;
} | null>(null);

export function ThemeProvider({ children }: { children: ReactNode }) {
  const [theme, setThemeState] = useState<MniTheme>(() => {
    const attr = document.documentElement.dataset.theme;
    return attr === 'family' || attr === 'dark' ? attr : 'staff';
  });

  useEffect(() => {
    const root = document.documentElement;
    if (theme === 'staff') delete root.dataset.theme;
    else root.dataset.theme = theme;
    root.style.colorScheme = theme === 'dark' ? 'dark' : 'light';
    const bg = getComputedStyle(document.body).backgroundColor;
    document.querySelector('meta[name="theme-color"]')?.setAttribute('content', bg);
  }, [theme]);

  const value = useMemo(
    () => ({
      theme,
      setTheme: (next: MniTheme) => {
        setThemeState(next);
        try { localStorage.setItem(STORAGE_KEY, next); } catch {}
      },
    }),
    [theme]
  );

  return <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>;
}

export function useMniTheme() {
  const ctx = useContext(ThemeContext);
  if (!ctx) throw new Error('useMniTheme must be used inside ThemeProvider');
  return ctx;
}
```

### 2.3 CSS Module Pattern (`*.module.css`)
Consume `--mni-*` tokens directly inside CSS Modules — never duplicate hex literals:
```css
/* AttendanceCard.module.css */
.card {
  display: grid;
  gap: var(--mni-space-3);
  padding: var(--mni-space-4);
  border: 1px solid var(--mni-line);
  border-radius: var(--mni-radius);
  background: var(--mni-surface);
  color: var(--mni-ink);
}
.primaryCta {
  min-height: var(--mni-control-height);
  border-radius: var(--mni-radius);
  background: var(--mni-accent);
  color: var(--mni-on-accent);
}
```

### 2.4 Unified `AppIcon` Wrapper (`lucide-react`)
```tsx
import type { LucideIcon } from 'lucide-react';

export function AppIcon({ icon: Icon, size = 20, className = '' }: {
  icon: LucideIcon;
  size?: number;
  className?: string;
}) {
  return (
    <Icon
      className={`mni-icon ${className}`.trim()}
      size={size}
      strokeWidth={2}
      aria-hidden="true"
      focusable="false"
    />
  );
}
```

---

## 3. Tailwind CSS v4 (`@theme` Mapping)

Because `tokens.css` isolates base resets inside `@layer mni.base`, Tailwind v4 utilities work alongside `--mni-*` without specificity collisions:

```css
/* app.css */
@import "tailwindcss";
@import "./tokens.css";

@theme inline {
  --font-sans: var(--mni-font-sans);
  --font-mono: var(--mni-font-mono);

  --color-mni-bg: var(--mni-bg);
  --color-mni-surface: var(--mni-surface);
  --color-mni-surface-hover: var(--mni-surface-hover);
  --color-mni-surface-muted: var(--mni-surface-muted);
  --color-mni-ink: var(--mni-ink);
  --color-mni-muted: var(--mni-muted);
  --color-mni-line: var(--mni-line);
  --color-mni-line-strong: var(--mni-line-strong);
  --color-mni-accent: var(--mni-accent);
  --color-mni-accent-dark: var(--mni-accent-dark);
  --color-mni-accent-soft: var(--mni-accent-soft);
  --color-mni-accent-tint: var(--mni-accent-tint);
  --color-mni-on-accent: var(--mni-on-accent);
  --color-mni-danger: var(--mni-danger);
  --color-mni-danger-soft: var(--mni-danger-soft);
  --color-mni-on-danger: var(--mni-on-danger);
  --color-mni-green: var(--mni-green-ink);
  --color-mni-green-soft: var(--mni-green-soft);
  --color-mni-sun: var(--mni-sun-ink);
  --color-mni-sun-soft: var(--mni-sun-soft);
  --color-mni-sky: var(--mni-sky-ink);
  --color-mni-sky-soft: var(--mni-sky-soft);

  --radius-mni: var(--mni-radius);
  --radius-mni-lg: var(--mni-radius-lg);
  --radius-mni-modal: var(--mni-radius-modal);
}
```

Example Tailwind v4 component that automatically adapts to Staff, Family, and Plum Dark:
```html
<button class="inline-flex items-center gap-2 min-h-[var(--mni-control-height)] px-4 rounded-mni bg-mni-accent text-mni-on-accent font-medium hover:bg-mni-accent-dark focus-visible:outline-2 focus-visible:outline-mni-accent focus-visible:outline-offset-2">
  Lưu chấm cơm
</button>
```

---

## 4. Plain HTML + CSS (Zero Build Step)

1. Load `Be Vietnam Pro` (`400;500;600;700`) via Google Fonts or local `@font-face` WOFF2.
2. Link `./tokens.css` in `<head>`.
3. Toggle themes anywhere with a single attribute:
   ```js
   function setMniTheme(theme) {
     if (theme === 'staff') document.documentElement.removeAttribute('data-theme');
     else document.documentElement.setAttribute('data-theme', theme);
   }
   ```
4. Use native `<dialog class="mni-modal">` with `.showModal()` / `.close()` and crisp inline `<svg class="mni-icon" aria-hidden="true">` icons — see [`../preview.html`](../preview.html) for a complete, dependency-free working reference.
