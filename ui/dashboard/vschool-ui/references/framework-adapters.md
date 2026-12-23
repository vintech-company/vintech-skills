# Framework Adapters (`vschool-ui`)

> Load this reference when wiring `vschool-ui` into Ant Design v5, MUI v5, Tailwind CSS v4/v3, or plain CSS projects.

---

## 1. Plain CSS / React / Vue / Any Web Stack
Import `tokens.css` once at your app entrypoint. Base rules live inside `@layer vschool.base` so they will not override Tailwind utilities or component styles.
- Default School Crimson: `<html lang="vi">`
- Internal Sky variant: `<html lang="vi" data-theme="sky">` (alias `data-theme="internal"`)
- Custom Brand: set `--vs-brand`, `--vs-brand-rgb`, `--vs-brand-hover`, `--vs-brand-dark`, `--vs-brand-text` on `:root`; all 8 tint/rail/border tokens recompute automatically.

---

## 2. Ant Design v5 (`ConfigProvider` + Guarded Overrides)

> **Dual-Accent vs Unified-Accent Note:** In the original `vschoolcms` (Crimson), AntD keeps `colorPrimary` at Action Blue (`#1677FF`) for checkboxes, switches, and focus borders while overriding `.ant-btn-primary` to Crimson (`#B9392E`), whereas `vschoolcmsinternal` sets `colorPrimary: '#009BE5'` uniformly. For new projects, choose whichever matches your UX—if you override `.ant-btn-primary` in CSS, **always** guard against danger and disabled states!

```tsx
import { ConfigProvider } from 'antd';
import viVN from 'antd/locale/vi_VN';

const isSky = themeMode === 'sky';

<ConfigProvider
  locale={viVN}
  theme={{
    token: {
      fontFamily: "'Quicksand', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
      colorPrimary: isSky ? '#009BE5' : '#1677FF', // Keeps checkboxes/focus blue in Crimson mode
      borderRadius: 6,
      colorBorder: '#D9D9D9',
      colorTextBase: '#000000',
      colorText: '#000000',
      colorTextHeading: '#141D49',
      colorTextLabel: '#000000',
      colorTextSecondary: '#475569',   // Preserves muted <Text type="secondary">
      colorTextTertiary: '#64748B',
      colorTextDescription: '#64748B',
    },
    components: {
      Table: {
        cellPaddingBlock: 4,
        cellPaddingInline: 8,
        cellFontSize: 13,
        headerBg: '#F4F5F7',
        headerColor: '#000000',
        borderColor: '#D9D9D9',
      },
      Pagination: { itemSize: 26, margin: 6 },
      Card: { bodyPadding: 8, borderRadiusLG: 8 },
      Modal: { borderRadiusLG: 15 },
      Button: { fontWeight: 500, primaryShadow: 'none', defaultShadow: 'none' },
    },
  }}
/>
```

Required guarded CSS override when keeping AntD inputs blue while styling primary buttons with `--vs-brand`:
```css
.ant-btn-primary:not(.ant-btn-dangerous):not(:disabled) {
  background-color: var(--vs-brand);
  border-color: var(--vs-brand);
}
.ant-btn-primary:not(.ant-btn-dangerous):not(:disabled):hover,
.ant-btn-primary:not(.ant-btn-dangerous):not(:disabled):focus-visible {
  background-color: var(--vs-brand-hover);
  border-color: var(--vs-brand-hover);
}
/* Collapse AntD hidden measure row so fixed tables have zero stray top gap */
tr.ant-table-measure-row,
tr.ant-table-measure-row > td,
tr.ant-table-measure-row > td > div {
  height: 0 !important; padding: 0 !important; border: 0 !important;
  line-height: 0 !important; font-size: 0 !important; visibility: collapse !important;
}
```

---

## 3. MUI v5 (`createTheme`)
```ts
import { createTheme } from '@mui/material/styles';

export const createVschoolMuiTheme = (mode: 'crimson' | 'sky' = 'crimson') => {
  const isSky = mode === 'sky';
  const brand = isSky ? '#009BE5' : '#B9392E';
  const brandText = isSky ? '#006DB3' : '#B9392E';
  const tint = isSky ? 'rgba(0, 155, 229, 0.08)' : 'rgba(185, 57, 46, 0.08)';

  return createTheme({
    palette: {
      primary: isSky
        ? { light: '#63CCFF', main: '#009BE5', dark: '#006DB3' }
        : { main: '#B9392E', dark: '#A02A20' },
      text: { primary: '#000000', secondary: '#475569' },
    },
    typography: {
      fontFamily: `'Quicksand', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif`,
      h5: { fontWeight: 500, fontSize: 26, letterSpacing: 0.5 },
    },
    shape: { borderRadius: 8 },
    zIndex: { drawer: 900 },
    mixins: { toolbar: { minHeight: 46 } },
    components: {
      MuiDrawer: {
        styleOverrides: {
          paper: { backgroundColor: '#FFFFFF', borderRight: '1px solid rgba(0, 0, 0, 0.12)' },
        },
      },
      MuiButton: {
        styleOverrides: {
          root: { textTransform: 'none', fontWeight: 500 },
          contained: { boxShadow: 'none', '&:active': { boxShadow: 'none' } },
        },
      },
      MuiTab: {
        defaultProps: { disableRipple: true },
        styleOverrides: {
          root: {
            textTransform: 'none', margin: '0 8px', minWidth: 0, padding: '10px 16px', color: '#000000',
            '&.Mui-selected': { color: brandText, fontWeight: 600 },
          },
        },
      },
      MuiListItemButton: {
        styleOverrides: {
          root: { '&.Mui-selected': { color: brandText, backgroundColor: tint } },
        },
      },
    },
  });
};
```

---

## 4. Tailwind CSS (v4 `@theme` & v3 `tailwind.config`)
```css
/* Tailwind v4 — tokens.css uses @layer vschool.base so utilities keep priority */
@import "tailwindcss";
@import "./tokens.css";

@theme {
  --font-sans: var(--vs-font-sans);
  --font-mono: var(--vs-font-mono);
  --color-brand: var(--vs-brand);
  --color-brand-hover: var(--vs-brand-hover);
  --color-brand-text: var(--vs-brand-text);
  --color-navy: var(--vs-navy);
  --color-canvas: var(--vs-bg-body);
  --color-hub: var(--vs-bg-hub);
  --color-table-head: var(--vs-bg-table-head);
  --color-grid: var(--vs-border-grid);
  --color-card-border: var(--vs-border-card);
  --color-ink: var(--vs-ink-primary);
  --color-ink-muted: var(--vs-ink-muted);
  --color-paid: var(--vs-success-text);
  --color-debt: var(--vs-danger);
  --color-warn: var(--vs-warning-text);
  --radius-tag: 4px;
  --radius-control: 6px;
  --radius-card: 8px;
  --radius-kpi: 10px;
  --radius-modal: 15px;
}
```
- **Mode A Data Cell Utility Recipe:** `min-h-[26px] px-2 py-1 text-[13px] leading-[1.3] text-black border-r border-b border-[#D9D9D9] whitespace-nowrap truncate`
- **Numeric / VND Cell:** append `text-right tabular-nums`
- **Action / Badge Cell:** replace `truncate` with `overflow-visible` so badges and inline action links never clip.
