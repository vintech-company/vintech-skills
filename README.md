# Vintech Skills

Kho lưu trữ tập trung các **AI Agent Skills** chuẩn hóa của **Vintech**, dùng chung cho các sản phẩm của Vintech (SaaS, phần mềm đặt hàng/gia công, product nội bộ như Vschool & hệ sinh thái trường học) cũng như các skill hỗ trợ kỹ thuật, pháp lý và bảo mật.

Tương thích với **Claude Code**, **Codex CLI**, **Antigravity**, **Cursor**, **OpenCode** và **Gemini CLI** theo chuẩn mở `SKILL.md`.

---

## Chính sách Bảo mật Tiên quyết (NVIDIA SkillSpector — Không thể bỏ qua)

> **Quy tắc bất biến ([`security/SECURITY-POLICY.md`](./security/SECURITY-POLICY.md)):** Mọi skill do Vintech tự xây **hoặc** tham khảo / đồng bộ từ mã nguồn mở bên ngoài **BẮT BUỘC** phải vượt qua cổng kiểm định **NVIDIA SkillSpector** (`./scripts/verify-skills.sh`) và thẩm định ngữ nghĩa (`security/skill-inspector/`) trước khi merge vào `main` hoặc cài đặt cục bộ.
> - **CI tự động chặn PR/Push:** [`.github/workflows/verify-skills.yml`](./.github/workflows/verify-skills.yml)
> - **Chặn ngay tại bước đồng bộ upstream:** [`scripts/sync-upstream.py`](./scripts/sync-upstream.py) + [`.github/workflows/sync-upstream.yml`](./.github/workflows/sync-upstream.yml)

---

## Cấu trúc thư mục

```text
vintech-skills/
├── .github/workflows/
│   ├── verify-skills.yml                  # Cổng CI bắt buộc chạy NVIDIA SkillSpector trên mọi PR/push
│   └── sync-upstream.yml                  # Đồng bộ skill nguồn ngoài hằng ngày (qua cổng SkillSpector, tạo PR duyệt)
├── docs/
│   └── SKILL-ROADMAP-2026.md              # Lộ trình skill cho SaaS / Gia công / Product + danh sách repo OSS uy tín
├── scripts/
│   ├── verify-skills.sh / verify-skills.py # Cổng kiểm định NVIDIA SkillSpector fail-closed cho nội bộ & skill ngoài
│   └── sync-upstream.sh / sync-upstream.py # Đồng bộ upstream (bắt buộc qua SkillSpector trước khi ghi)
├── upstream-skills.json                   # Khai báo các repo skill đồng bộ từ nguồn uy tín
├── security/
│   ├── SECURITY-POLICY.md                 # Chính sách kiểm định 03 cổng bắt buộc
│   ├── baselines/                         # SHA-256 fingerprint baselines đã thẩm định mã nguồn (chỉ cho FP đã xác minh)
│   └── skill-inspector/                   # Skill thẩm định an toàn AI skills chính thức từ NVIDIA/skillspector
├── ui/
│   ├── dashboard/
│   │   ├── vschool-ui/                    # Design System ERP / CMS bảng dày kiểu Excel (Quicksand, Crimson / Sky)
│   │   └── mam-non-internal-ui/           # Design System Cổng Nội bộ Mầm non (Staff Clean / Family Warm / Plum Dark)
│   └── website/
│       ├── tieu-hoc/
│       │   └── tieu-hoc-navy-ui/          # Website Trường Tiểu học trang trọng (Navy/Crimson/Gold, giấy ô kẻ, Be Vietnam Pro)
│       └── mam-non/
│           ├── mam-non-cobalt-ui/         # Website Trường Mầm non xanh Cobalt (Baloo 2 + Quicksand + Birthstone)
│           ├── mam-non-storybook-ui/      # Website Trường Mầm non cổ tích bo tròn 40px (2 chế độ: Cutout 1333px / Compact 1200px)
│           └── mam-non-pastel-ui/         # Website Trường Mầm non pastel hoa lá ấm áp (Rose Pink + Botanical Green)
├── compliance/
│   ├── vn-tmdt-compliance/                # Chuẩn hóa pháp lý Website TMĐT VN (đồng bộ từ vbc-official)
│   └── vn-pdpd-a05/                       # Bộ 04 skill lập & thẩm định hồ sơ BVDLCN nộp Cục A05 (Bộ Công an)
│       ├── a05-ra-soat-du-lieu/           # Bước 1: Khám phá hệ thống, phân loại DLCN (ROPA + a05-profile.json)
│       ├── a05-soan-ho-so-xu-ly/          # Bước 2: Soạn Hồ sơ DPIA (Mẫu 02a, Mẫu 10 Phần A & B, QĐ DPO, Bản đồng ý, Mẫu 03a)
│       ├── a05-chuyen-du-lieu-nuoc-ngoai/ # Bước 3: Quét Cloud/SaaS nước ngoài & soạn DTIA (Mẫu 01a, Mẫu 09, Phụ lục DPA)
│       └── a05-kiem-tra-ho-so/            # Bước 4: Kiểm tra chéo QĐ 778/QĐ-BCA-A05 & NĐ 330/2026 → PASS/FAIL
└── legal/
    └── hop-dong/                          # Họ skill soạn thảo & kiểm định Hợp đồng chuẩn pháp luật Việt Nam 2026
        ├── README.md                      # Kiến trúc chung & lộ trình mở rộng các loại hợp đồng (hd-*)
        └── hd-phat-trien-phan-mem/        # Hợp đồng Phát triển / Gia công Phần mềm (HTML A4 + Word .docx)
```

---

## Danh sách 13 Skill hiện có (Đều đã qua cổng NVIDIA SkillSpector)

| Nhóm | Tên skill | Đường dẫn | Nguồn | Mô tả |
|---|---|---|---|---|
| **Security (Tiên quyết)** | [`skill-inspector`](./security/skill-inspector/SKILL.md) | `security/skill-inspector/` | [NVIDIA/skillspector](https://github.com/NVIDIA/skillspector) *(Apache-2.0)* | Thẩm định an toàn AI Agent Skills & MCP servers kết hợp quét tĩnh **NVIDIA SkillSpector** + rà soát ngữ nghĩa 10 tiêu chí (`APPROVE / CAUTION / REJECT`). |
| **UI / Dashboard** | [`vschool-ui`](./ui/dashboard/vschool-ui/SKILL.md) | `ui/dashboard/vschool-ui/` | Nội bộ Vintech | Design System ERP/CMS bảng dày kiểu Excel (`Quicksand`, School Crimson `#B9392E` + Internal Sky `#009BE5`, Mobile-First `320px → 1920px+`, WCAG AA, `preview.html`, linter). |
| **UI / Dashboard** | [`mam-non-internal-ui`](./ui/dashboard/mam-non-internal-ui/SKILL.md) | `ui/dashboard/mam-non-internal-ui/` | Nội bộ Vintech | Design System Cổng Nội bộ trường Mầm non (03 giao diện `Staff Clean`, `Family Warm`, `Plum Dark`, bộ primitive `Calendar`, `DatePicker`, `FilterCombobox`, `BulkBar`, `PreviewModal`, `RowMenu`, `ListRow`, `UnsavedToast`). |
| **UI / Website Tiểu học** | [`tieu-hoc-navy-ui`](./ui/website/tieu-hoc/tieu-hoc-navy-ui/SKILL.md) | `ui/website/tieu-hoc/tieu-hoc-navy-ui/` | Nội bộ Vintech | Design System Cổng thông tin Trường Tiểu học/THCS trang trọng (Navy `#14306b` + Crimson `#c62828` + Gold `#f2b632` + biến thể Teal, nền giấy ô kẻ, `Be Vietnam Pro`, Mobile-First, `preview.html`, linter). |
| **UI / Website Mầm non** | [`mam-non-cobalt-ui`](./ui/website/mam-non/mam-non-cobalt-ui/SKILL.md) | `ui/website/mam-non/mam-non-cobalt-ui/` | Nội bộ Vintech | Design System Website Mầm non hiện đại xanh Cobalt (`#1747c8`, Header `#3157a4`, Footer `#29477f`, `Baloo 2` + `Quicksand` + `Birthstone`, chân dung tròn, biến thể Emerald, `preview.html`, linter). |
| **UI / Website Mầm non** | [`mam-non-storybook-ui`](./ui/website/mam-non/mam-non-storybook-ui/SKILL.md) | `ui/website/mam-non/mam-non-storybook-ui/` | Nội bộ Vintech | Design System Website Mầm non cổ tích xanh trời & bạc hà (`#326f97`/`#bde9ff`/`#ffd449`/`#e1f0d9`, bo tròn `24px`/`40px`, 02 chế độ bố cục `storybook-cutout 1333px` & `classic-compact 1200px`, `preview.html`, linter). |
| **UI / Website Mầm non** | [`mam-non-pastel-ui`](./ui/website/mam-non/mam-non-pastel-ui/SKILL.md) | `ui/website/mam-non/mam-non-pastel-ui/` | Nội bộ Vintech | Design System Website Mầm non pastel hoa lá ấm áp (`#ec4d8b`/`#c2306b` trên nền kem `#fffaf7`, `Be Vietnam Pro`, sticker vẽ tay + biến thể `[data-theme="botanical"]` xanh lá, `preview.html`, linter). |
| **Compliance / TMĐT** | [`vn-tmdt-compliance`](./compliance/vn-tmdt-compliance/SKILL.md) | `compliance/vn-tmdt-compliance/` | [vbc-official/vn-tmdt-compliance](https://github.com/vbc-official/vn-tmdt-compliance) *(MIT)* | Kiểm tra & chuẩn hóa pháp lý website TMĐT VN theo Luật TMĐT 2025, NĐ 248/2026/NĐ-CP và xuất bộ PDF hồ sơ chuẩn NĐ 30/2020/NĐ-CP (`online.gov.vn`). |
| **Compliance / A05 (1/4)** | [`a05-ra-soat-du-lieu`](./compliance/vn-pdpd-a05/a05-ra-soat-du-lieu/SKILL.md) | `compliance/vn-pdpd-a05/a05-ra-soat-du-lieu/` | Nội bộ Vintech | Khám phá mã nguồn, hỏi xác nhận 02 chế độ (Option 1/2), phân loại DLCN (Đ3–4 NĐ 356/2025), kiểm tra miễn trừ Đ38 Luật 91, xuất ROPA & `a05-profile.json`. |
| **Compliance / A05 (2/4)** | [`a05-soan-ho-so-xu-ly`](./compliance/vn-pdpd-a05/a05-soan-ho-so-xu-ly/SKILL.md) | `compliance/vn-pdpd-a05/a05-soan-ho-so-xu-ly/` | Nội bộ Vintech | Soạn trọn bộ Hồ sơ DPIA nộp Cục A05 chuẩn A4 NĐ 30/2020 (`Mẫu 02a`, `Mẫu 10` Phần A & B, `QĐ DPO`, `Bản đồng ý`, `Mẫu 03a`). |
| **Compliance / A05 (3/4)** | [`a05-chuyen-du-lieu-nuoc-ngoai`](./compliance/vn-pdpd-a05/a05-chuyen-du-lieu-nuoc-ngoai/SKILL.md) | `compliance/vn-pdpd-a05/a05-chuyen-du-lieu-nuoc-ngoai/` | Nội bộ Vintech | Quét Cloud/SaaS/AI nước ngoài (che bí mật), lọc 08 miễn trừ DTIA và xuất `Mẫu 01a`, `Mẫu 09`, `Phụ lục DPA` riêng từng bên nhận. |
| **Compliance / A05 (4/4)** | [`a05-kiem-tra-ho-so`](./compliance/vn-pdpd-a05/a05-kiem-tra-ho-so/SKILL.md) | `compliance/vn-pdpd-a05/a05-kiem-tra-ho-so/` | Nội bộ Vintech | Kiểm tra chéo hồ sơ A05 theo QĐ `778/QĐ-BCA-A05` & NĐ xử phạt `330/2026/NĐ-CP`: đủ giấy tờ, DPO Đ13–16, hạn 60/10 ngày & 6 tháng → PASS/FAIL. |
| **Legal / Hợp đồng** | [`hd-phat-trien-phan-mem`](./legal/hop-dong/hd-phat-trien-phan-mem/SKILL.md) | `legal/hop-dong/hd-phat-trien-phan-mem/` | Nội bộ Vintech | Soạn trọn bộ Hợp đồng Phát triển/Gia công Phần mềm (17 Điều + Phụ lục A/B/C/D) chuẩn pháp luật VN 2026 theo 02 chế độ Option 1/2; xuất đồng thời HTML A4 & Word `.docx` (Python stdlib thuần) kèm kiểm định pháp lý & số học độc lập. |

---

## Cài đặt & Kiểm định nhanh

### 1. Cài công cụ kiểm định tiên quyết (NVIDIA SkillSpector)
```bash
uv tool install --python 3.13 skillspector
skillspector --version
```

### 2. Chạy cổng kiểm định bắt buộc trên toàn kho hoặc trên skill nguồn ngoài
```bash
# Kiểm định toàn bộ 13 skill trong kho vintech-skills
./scripts/verify-skills.sh

# Kiểm định NGHIÊM NGẶT (không dùng baseline) một skill bên ngoài trước khi tham khảo/cài
./scripts/verify-skills.sh --strict-external https://github.com/<org>/<skill-repo>
```

### 3. Cài đặt skill cho các Coding Agent
```bash
# Cài toàn bộ skill trong repo cho tất cả coding agent
npx -y skills add vintech-company/vintech-skills --full-depth -g

# Hoặc cài riêng từng skill
npx -y skills add vintech-company/vintech-skills --skill skill-inspector --full-depth -g
npx -y skills add vintech-company/vintech-skills --skill vschool-ui --full-depth -g
npx -y skills add vintech-company/vintech-skills --skill mam-non-internal-ui --full-depth -g
npx -y skills add vintech-company/vintech-skills --skill tieu-hoc-navy-ui --full-depth -g
npx -y skills add vintech-company/vintech-skills --skill mam-non-cobalt-ui --full-depth -g
npx -y skills add vintech-company/vintech-skills --skill mam-non-storybook-ui --full-depth -g
npx -y skills add vintech-company/vintech-skills --skill mam-non-pastel-ui --full-depth -g
npx -y skills add vintech-company/vintech-skills --skill hd-phat-trien-phan-mem --full-depth -g
```

---

## Cơ chế đồng bộ Skill từ repo ngoài (`upstream-skills.json`)

- Các skill nguồn ngoài uy tín được khai báo trong [`upstream-skills.json`](./upstream-skills.json) và theo dõi commit gốc qua `UPSTREAM.json`.
- **Bảo vệ tự động:** Mọi lệnh `./scripts/sync-upstream.sh` và workflow [`.github/workflows/sync-upstream.yml`](./.github/workflows/sync-upstream.yml) đều **bắt buộc chạy NVIDIA SkillSpector trước khi ghi vào repo hay cài lên máy**. Nếu skill nguồn ngoài có mã độc hoặc phát hiện bất thường, tiến trình lập tức dừng (fail-closed).
- Xem đầy đủ lộ trình skill tương lai & danh mục kho mã nguồn mở uy tín tại **[`docs/SKILL-ROADMAP-2026.md`](./docs/SKILL-ROADMAP-2026.md)**.
