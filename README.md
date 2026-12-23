# Vintech Skills

Kho lưu trữ tập trung các **AI Agent Skills** chuẩn hóa của **Vintech**, dùng chung cho các sản phẩm của Vintech (Vschool và các sản phẩm khác) cũng như các skill hỗ trợ công việc nội bộ của đội ngũ phát triển & vận hành.

Tương thích với **Claude Code**, **Codex CLI**, **Antigravity**, **Cursor**, **OpenCode** và **Gemini CLI** theo chuẩn mở `SKILL.md`.

---

## Cấu trúc thư mục

```text
vschool-skills/
├── .github/workflows/
│   └── sync-upstream.yml          # Tự động đồng bộ skill nguồn ngoài hằng ngày (tạo PR duyệt)
├── scripts/
│   ├── sync-upstream.sh           # Lệnh chạy đồng bộ thủ công & cài vào máy local
│   └── sync-upstream.py
├── upstream-skills.json           # Danh sách khai báo các repo skill đồng bộ từ bên ngoài
├── ui/
│   └── dashboard/
│       └── vschool-ui/            # Design System ERP / CMS của Vschool (v2.0)
├── compliance/
│   ├── vn-tmdt-compliance/        # Chuẩn hóa pháp lý Website TMĐT VN (đồng bộ từ vbc-official)
│   └── vn-pdpd-a05/               # Bộ 4 skill lập & thẩm định hồ sơ Bảo vệ DLCN nộp Cục A05 (Bộ Công an)
│       ├── a05-ra-soat-du-lieu/        # Bước 1: Khám phá hệ thống, kiểm kê & phân loại DLCN (ROPA + a05-profile.json)
│       ├── a05-soan-ho-so-xu-ly/       # Bước 2: Soạn Hồ sơ DPIA (Mẫu 02a, Mẫu 10 Phần A & B, QĐ DPO, Bản đồng ý, Mẫu 03a)
│       ├── a05-chuyen-du-lieu-nuoc-ngoai/ # Bước 3: Quét Cloud/SaaS nước ngoài & soạn DTIA (Mẫu 01a, Mẫu 09, Phụ lục DPA)
│       └── a05-kiem-tra-ho-so/         # Bước 4: Kiểm tra chéo QĐ 778/QĐ-BCA-A05, hạn 60/10 ngày & 6 tháng → PASS/FAIL
└── legal/
    └── hop-dong/                  # Họ skill soạn thảo & kiểm định Hợp đồng chuẩn pháp luật Việt Nam 2026
        ├── README.md              # Kiến trúc chung & lộ trình mở rộng nhiều loại hợp đồng (hd-*)
        └── hd-phat-trien-phan-mem/ # Hợp đồng Phát triển / Gia công Phần mềm theo đơn đặt hàng (HTML A4 + Word .docx)
```

> *Lưu ý: Kho đang tiếp tục mở rộng cho các nhóm skill UI khác (landing, mobile, portal...) và các skill hỗ trợ kỹ thuật/vận hành của Vintech.*

---

## Danh sách Skill hiện có

| Nhóm | Tên skill | Đường dẫn | Nguồn | Mô tả |
|---|---|---|---|---|
| **UI / Dashboard** | [`vschool-ui`](./ui/dashboard/vschool-ui/SKILL.md) | `ui/dashboard/vschool-ui/` | Nội bộ Vintech | Design System chuẩn hóa cho giao diện ERP/CMS của Vschool (`Quicksand`, bảng dày chuẩn Excel, School Crimson `#B9392E` + Internal Sky `#009BE5`, Mobile-First `320px → 1920px+`, WCAG AA, kèm [`DESIGN.md`](./ui/dashboard/vschool-ui/DESIGN.md), [`tokens.css`](./ui/dashboard/vschool-ui/tokens.css), [`preview.html`](./ui/dashboard/vschool-ui/preview.html)). |
| **Compliance / Pháp lý** | [`vn-tmdt-compliance`](./compliance/vn-tmdt-compliance/SKILL.md) | `compliance/vn-tmdt-compliance/` | [vbc-official/vn-tmdt-compliance](https://github.com/vbc-official/vn-tmdt-compliance) *(MIT)* | Kiểm tra & chuẩn hóa pháp lý website TMĐT Việt Nam theo Luật TMĐT 2025, NĐ 248/2026/NĐ-CP và xuất trọn bộ PDF hồ sơ chuẩn NĐ 30/2020/NĐ-CP (Tích xanh / Tích đỏ `online.gov.vn`). |
| **Compliance / A05 (1/4)** | [`a05-ra-soat-du-lieu`](./compliance/vn-pdpd-a05/a05-ra-soat-du-lieu/SKILL.md) | `compliance/vn-pdpd-a05/a05-ra-soat-du-lieu/` | Nội bộ Vintech | Khám phá toàn bộ hệ thống & mã nguồn, hỏi xác nhận điểm chưa rõ (chống ảo giác), phân loại DLCN cơ bản/nhạy cảm (Điều 3–4 NĐ 356/2025), kiểm tra miễn giảm Điều 38 Luật 91 / Điều 41 NĐ 356, xuất ROPA & `a05-profile.json`. |
| **Compliance / A05 (2/4)** | [`a05-soan-ho-so-xu-ly`](./compliance/vn-pdpd-a05/a05-soan-ho-so-xu-ly/SKILL.md) | `compliance/vn-pdpd-a05/a05-soan-ho-so-xu-ly/` | Nội bộ Vintech | Soạn trọn bộ Hồ sơ DPIA nộp Cục A05 chuẩn A4 NĐ 30/2020 (`Mẫu 02a`, `Mẫu 10` đủ Phần A & Phần B, `QĐ chỉ định DPO`, `Bản đồng ý xử lý DLCN`, `Mẫu 03a` cập nhật) kèm script `render_a05_html.py`. |
| **Compliance / A05 (3/4)** | [`a05-chuyen-du-lieu-nuoc-ngoai`](./compliance/vn-pdpd-a05/a05-chuyen-du-lieu-nuoc-ngoai/SKILL.md) | `compliance/vn-pdpd-a05/a05-chuyen-du-lieu-nuoc-ngoai/` | Nội bộ Vintech | Quét Cloud/SaaS/API/AI nước ngoài (tự che bí mật), lọc miễn trừ Khoản 6 Điều 20 Luật 91/2025 và xuất Hồ sơ DTIA (`Mẫu 01a`, `Mẫu 09` Phần A & B, `Phụ lục DPA`) chuẩn A4 NĐ 30/2020. |
| **Compliance / A05 (4/4)** | [`a05-kiem-tra-ho-so`](./compliance/vn-pdpd-a05/a05-kiem-tra-ho-so/SKILL.md) | `compliance/vn-pdpd-a05/a05-kiem-tra-ho-so/` | Nội bộ Vintech | Kiểm tra chéo hồ sơ A05 theo QĐ `778/QĐ-BCA-A05`: đủ giấy tờ, năng lực DPO, hạn 60/10 ngày & 6 tháng, nhất quán MST/địa chỉ/DPO giữa các tệp, chống sót placeholder & biểu mẫu cũ NĐ 13/2023. |
| **Legal / Hợp đồng** | [`hd-phat-trien-phan-mem`](./legal/hop-dong/hd-phat-trien-phan-mem/SKILL.md) | `legal/hop-dong/hd-phat-trien-phan-mem/` | Nội bộ Vintech | Khám phá phạm vi kỹ thuật, thu thập thông tin 02 chế độ (Option 1 điền tay offline / Option 2 phỏng vấn ngắn 6 vòng), soạn trọn bộ Hợp đồng Phát triển/Gia công Phần mềm (17 Điều + Phụ lục A SRS & Giá bóc tách VAT, Phụ lục B Tiến độ & Thanh toán, Phụ lục C Biên bản nghiệm thu, Phụ lục D DPA) chuẩn pháp luật VN 2026; xuất đồng thời A4 HTML NĐ 30/2020 & Word `.docx` (Python stdlib thuần) kèm kiểm định pháp lý & số học độc lập. |

---

## Cài đặt nhanh

### Cách 1: Cài qua CLI `skills` (Khuyên dùng)
```bash
# Cài toàn bộ skill trong repo cho tất cả coding agent
npx -y skills add vintech-company/vschool-skills --full-depth -g

# Hoặc cài riêng từng skill
npx -y skills add vintech-company/vschool-skills --skill vschool-ui --full-depth -g
npx -y skills add vintech-company/vschool-skills --skill vn-tmdt-compliance --full-depth -g
npx -y skills add vintech-company/vschool-skills --skill a05-ra-soat-du-lieu --full-depth -g
npx -y skills add vintech-company/vschool-skills --skill a05-soan-ho-so-xu-ly --full-depth -g
npx -y skills add vintech-company/vschool-skills --skill a05-chuyen-du-lieu-nuoc-ngoai --full-depth -g
npx -y skills add vintech-company/vschool-skills --skill a05-kiem-tra-ho-so --full-depth -g
npx -y skills add vintech-company/vschool-skills --skill hd-phat-trien-phan-mem --full-depth -g
```

### Cách 2: Cài thủ công (1 nguồn dùng chung mọi agent)
```bash
git clone git@github.com:vintech-company/vschool-skills.git /tmp/vschool-skills
mkdir -p ~/.agents/skills ~/.claude/skills

cp -r /tmp/vschool-skills/ui/dashboard/vschool-ui ~/.agents/skills/vschool-ui
cp -r /tmp/vschool-skills/compliance/vn-tmdt-compliance ~/.agents/skills/vn-tmdt-compliance
cp -r /tmp/vschool-skills/legal/hop-dong/hd-phat-trien-phan-mem ~/.agents/skills/hd-phat-trien-phan-mem
for s in a05-ra-soat-du-lieu a05-soan-ho-so-xu-ly a05-chuyen-du-lieu-nuoc-ngoai a05-kiem-tra-ho-so; do
  cp -r "/tmp/vschool-skills/compliance/vn-pdpd-a05/$s" "$HOME/.agents/skills/$s"
  ln -sfn "../../.agents/skills/$s" "$HOME/.claude/skills/$s"
done

ln -sfn ../../.agents/skills/vschool-ui ~/.claude/skills/vschool-ui
ln -sfn ../../.agents/skills/vn-tmdt-compliance ~/.claude/skills/vn-tmdt-compliance
ln -sfn ../../.agents/skills/hd-phat-trien-phan-mem ~/.claude/skills/hd-phat-trien-phan-mem

rm -rf /tmp/vschool-skills
```

---

## Cơ chế đồng bộ Skill từ repo ngoài (`upstream-skills.json`)

Các skill mở từ bên ngoài được khai báo tập trung trong [`upstream-skills.json`](./upstream-skills.json) và theo dõi phiên bản commit gốc qua file `UPSTREAM.json` trong từng thư mục skill.

### 1. Đồng bộ tự động qua GitHub Actions
- Workflow [`.github/workflows/sync-upstream.yml`](./.github/workflows/sync-upstream.yml) tự kiểm tra upstream **hằng ngày lúc 09:00 (GMT+7)** và hỗ trợ chạy tay bất cứ lúc nào qua tab **Actions → Sync Upstream Skills → Run workflow**.
- Khi upstream có commit mới, workflow tự tạo/cập nhật **Pull Request** (`chore/sync-upstream-skills` → `main`) để đội ngũ kiểm tra diff (đặc biệt các script trong `tools/`) trước khi merge.
- *(Yêu cầu bật 1 lần trên GitHub: **Settings → Actions → General → Allow GitHub Actions to create and approve pull requests**.)*

### 2. Chạy đồng bộ thủ công trên máy
```bash
# Kiểm tra xem upstream có bản mới không (không sửa file)
./scripts/sync-upstream.sh --check

# Đồng bộ tất cả skill trong upstream-skills.json vào repo
./scripts/sync-upstream.sh

# Đồng bộ và cập nhật luôn vào ~/.agents/skills + symlink ~/.claude/skills trên máy hiện tại
./scripts/sync-upstream.sh --install-local

# Chỉ đồng bộ 1 skill cụ thể
./scripts/sync-upstream.sh --only vn-tmdt-compliance
```

### 3. Thêm repo skill ngoài mới cần đồng bộ
Chỉ cần thêm 1 mục vào mảng `skills` trong [`upstream-skills.json`](./upstream-skills.json) (`name`, `repo`, `branch`, `sourcePath`, `targetPath`, `includeFiles`) rồi chạy `./scripts/sync-upstream.sh`.

---

## Quy ước bổ sung skill nội bộ mới
- Đặt mỗi skill vào đúng thư mục nhóm (VD: `ui/<loại>/<tên-skill>/`, `compliance/<tên-skill>/`, hoặc `<nhóm-hỗ-trợ>/<tên-skill>/`).
- Mỗi thư mục skill bắt buộc có file `SKILL.md` kèm YAML frontmatter (`name`, `description`) trùng với tên thư mục skill.
- Cập nhật thêm 1 dòng vào bảng **Danh sách Skill hiện có** trong file `README.md` này.
