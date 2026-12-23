# Vschool Skills

Official repository of reusable AI Agent Skills (`SKILL.md` / `DESIGN.md`) for Vschool projects — compatible with **Claude Code**, **OpenAI Codex CLI**, **Antigravity**, **Cursor**, **OpenCode**, and **Gemini CLI**.

## Repository Structure

```text
vschool-skills/
└── ui/
    └── dashboard/
        └── vschool-ui/        # Vschool ERP / CMS Design System v2.0
```

## Available Skills

| Category | Skill | Path | Summary |
|---|---|---|---|
| **UI / Dashboard** | [`vschool-ui`](./ui/dashboard/vschool-ui/SKILL.md) | `ui/dashboard/vschool-ui/` | Canonical Vschool ERP & institutional CMS design system (`v2.0`): Excel-dense `Quicksand` tables, WCAG AA tokens, School Crimson (`#B9392E`) default + Internal Sky (`#009BE5`) variant, Mobile-First (`320px → 1920px+`), 4 table modes, SVG charts, A4 print sheets, framework adapters (AntD v5, MUI v5, Tailwind v4), and static compliance linter. |

## Quick Install

### Option 1: Install via `skills` CLI (Recommended — syncs across agents)
```bash
# Install vschool-ui globally for installed coding agents
npx -y skills add vintech-company/vschool-skills --skill vschool-ui --full-depth -g
```

Or target the skill directory directly:
```bash
npx -y skills add https://github.com/vintech-company/vschool-skills/tree/main/ui/dashboard/vschool-ui -g
```

### Option 2: Manual Global Install (Single Source of Truth)
```bash
git clone https://github.com/vintech-company/vschool-skills.git /tmp/vschool-skills
mkdir -p ~/.agents/skills ~/.claude/skills
cp -r /tmp/vschool-skills/ui/dashboard/vschool-ui ~/.agents/skills/vschool-ui
ln -sfn ../../.agents/skills/vschool-ui ~/.claude/skills/vschool-ui
rm -rf /tmp/vschool-skills
```
- **Antigravity, Codex CLI, Cursor, OpenCode, Gemini CLI** read `~/.agents/skills/vschool-ui/` natively.
- **Claude Code** reads `~/.claude/skills/vschool-ui/` via the symlink above (edit once, synced everywhere).

### Option 3: Per-Project Usage (No Global Install)
Copy `ui/dashboard/vschool-ui/DESIGN.md` and `ui/dashboard/vschool-ui/tokens.css` into your project root and reference them in `CLAUDE.md` / `AGENTS.md`.

## Preview & Linting (`vschool-ui`)
- **Visual Catalog:** Open [`ui/dashboard/vschool-ui/preview.html`](./ui/dashboard/vschool-ui/preview.html) directly in a browser (includes live Crimson / Sky / Custom Brand switcher).
- **Compliance Linter:**
  ```bash
  python3 ui/dashboard/vschool-ui/scripts/audit_vschool_ui.py <path-to-ui-code>
  ```
