# Vintech Skills

Kho lưu trữ tập trung các **AI Agent Skills** chuẩn hóa của **Vintech**, dùng chung cho các sản phẩm của Vintech (Vschool và các sản phẩm khác) cũng như các skill hỗ trợ công việc nội bộ của đội ngũ phát triển & vận hành.

Tương thích với **Claude Code**, **Codex CLI**, **Antigravity**, **Cursor**, **OpenCode** và **Gemini CLI** theo chuẩn mở `SKILL.md`.

---

## Cấu trúc thư mục

```text
vschool-skills/
└── ui/
    └── dashboard/
        └── vschool-ui/        # Design System ERP / CMS của Vschool (v2.0)
```

> *Lưu ý: Kho đang trong giai đoạn khởi tạo, các nhóm skill UI khác (landing, mobile, portal...) và các skill hỗ trợ kỹ thuật/vận hành của Vintech sẽ tiếp tục được bổ sung.*

---

## Danh sách Skill hiện có

| Nhóm | Tên skill | Đường dẫn | Mô tả |
|---|---|---|---|
| **UI / Dashboard** | [`vschool-ui`](./ui/dashboard/vschool-ui/SKILL.md) | `ui/dashboard/vschool-ui/` | Bộ Design System chuẩn hóa cho giao diện ERP/CMS của Vschool (`Quicksand`, bảng dày chuẩn Excel, theme mặc định School Crimson `#B9392E` + biến thể Internal Sky `#009BE5`, Mobile-First `320px → 1920px+`, WCAG AA, kèm [`DESIGN.md`](./ui/dashboard/vschool-ui/DESIGN.md), [`tokens.css`](./ui/dashboard/vschool-ui/tokens.css) và [`preview.html`](./ui/dashboard/vschool-ui/preview.html)). |

---

## Cài đặt nhanh

### Cách 1: Cài qua CLI `skills` (Khuyên dùng)
```bash
# Cài riêng skill vschool-ui
npx -y skills add vintech-company/vschool-skills --skill vschool-ui --full-depth -g

# Hoặc cài toàn bộ skill trong repo
npx -y skills add vintech-company/vschool-skills --full-depth -g
```

### Cách 2: Cài thủ công (1 nguồn dùng chung mọi agent)
```bash
git clone git@github.com:vintech-company/vschool-skills.git /tmp/vschool-skills
mkdir -p ~/.agents/skills ~/.claude/skills

# Copy skill vào thư mục chuẩn chung (~/.agents/skills)
cp -r /tmp/vschool-skills/ui/dashboard/vschool-ui ~/.agents/skills/vschool-ui

# Symlink sang Claude Code
ln -sfn ../../.agents/skills/vschool-ui ~/.claude/skills/vschool-ui

rm -rf /tmp/vschool-skills
```

---

## Quy ước bổ sung skill mới
- Đặt mỗi skill vào đúng thư mục nhóm (VD: `ui/<loại>/<tên-skill>/`, hoặc `<nhóm-hỗ-trợ>/<tên-skill>/`).
- Mỗi thư mục skill bắt buộc có file `SKILL.md` kèm YAML frontmatter (`name`, `description`) trùng với tên thư mục skill.
- Cập nhật thêm 1 dòng vào bảng **Danh sách Skill hiện có** trong file `README.md` này.
