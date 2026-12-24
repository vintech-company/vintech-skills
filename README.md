# Vintech Skills

Kho lưu trữ tập trung các **AI Agent Skills** chuẩn hóa của **Vintech**, dùng chung cho 03 trụ cột sản phẩm của Vintech (**SaaS đa khách hàng**, **Phần mềm Đặt hàng / Gia công**, và **Product Nội bộ** như Vschool & hệ sinh thái trường học) cũng như các kỹ năng kỹ thuật, kiểm thử QA, pháp lý và bảo mật.

Tương thích với **Claude Code**, **Codex CLI**, **Antigravity**, **Cursor**, **OpenCode** và **Gemini CLI** theo chuẩn mở `SKILL.md`.

---

## Chính sách Bảo mật Tiên quyết (NVIDIA SkillSpector — Không thể bỏ qua)

> **Quy tắc bất biến ([`security/SECURITY-POLICY.md`](./security/SECURITY-POLICY.md)):** Mọi skill do Vintech tự xây **hoặc** tham khảo / đồng bộ từ mã nguồn mở bên ngoài **BẮT BUỘC** phải vượt qua cổng kiểm định **NVIDIA SkillSpector** (`./scripts/verify-skills.sh`) và thẩm định ngữ nghĩa 10 tiêu chí (`security/skill-inspector/`) trước khi merge vào `main` hoặc cài đặt cục bộ.
> - **CI tự động chặn PR/Push:** [`.github/workflows/verify-skills.yml`](./.github/workflows/verify-skills.yml)
> - **Chặn ngay tại bước đồng bộ upstream:** [`scripts/sync-upstream.py`](./scripts/sync-upstream.py) + [`.github/workflows/sync-upstream.yml`](./.github/workflows/sync-upstream.yml)

---

## Cấu trúc thư mục (23 Skill đã Kiểm định)

```text
vintech-skills/
├── .github/workflows/
│   ├── verify-skills.yml                      # Cổng CI bắt buộc chạy NVIDIA SkillSpector trên mọi PR/push
│   └── sync-upstream.yml                      # Đồng bộ skill nguồn ngoài hằng ngày (qua cổng SkillSpector, tạo PR duyệt)
├── docs/
│   └── SKILL-ROADMAP-2026.md                  # Lộ trình skill cho SaaS / Gia công / Product + danh sách repo OSS uy tín
├── scripts/
│   ├── verify-skills.sh / verify-skills.py    # Cổng kiểm định NVIDIA SkillSpector fail-closed cho nội bộ & skill ngoài
│   └── sync-upstream.sh / sync-upstream.py    # Đồng bộ upstream (bắt buộc qua SkillSpector trước khi ghi)
├── upstream-skills.json                       # Khai báo 08 skill đồng bộ từ các nguồn OSS chính thức uy tín
├── security/
│   ├── SECURITY-POLICY.md                     # Chính sách kiểm định 03 cổng bắt buộc
│   ├── baselines/                             # SHA-256 fingerprint baselines đã thẩm định mã nguồn thủ công (chỉ cho FP xác minh)
│   └── skill-inspector/                       # Skill thẩm định an toàn AI skills chính thức từ NVIDIA/skillspector
├── delivery/
│   └── bao-gia-va-srs-du-an/                  # Ước lượng 3 điểm PERT, Báo giá bóc tách VAT 2026, SRS sơ bộ & Handoff Hợp đồng
├── legal/
│   └── hop-dong/                              # Họ skill soạn thảo & kiểm định Hợp đồng chuẩn pháp luật Việt Nam 2026
│       ├── README.md                          # Kiến trúc chung & lộ trình họ skill Hợp đồng (hd-*)
│       ├── hd-phat-trien-phan-mem/            # Hợp đồng Phát triển / Gia công Phần mềm (17 Điều + PL A/B/C/D)
│       ├── hd-cap-quyen-saas/                 # Hợp đồng Cung cấp Dịch vụ SaaS / Software License (17 Điều + PL A/B/C/D)
│       └── hd-bao-tri-phan-mem/               # Hợp đồng Bảo trì, Vận hành & SLA Retainer (16 Điều + PL A/B/C/D)
├── engineering/
│   ├── saas-multi-tenant-audit/               # Kiểm toán rò rỉ dữ liệu chéo Multi-Tenant (10 vector + scanner chỉ đọc)
│   ├── supabase-postgres-best-practices/      # Tối ưu PostgreSQL, Index & Row Level Security (Supabase — MIT)
│   ├── vercel-react-best-practices/           # Hiệu năng React & Next.js (Vercel Engineering — MIT)
│   ├── vercel-composition-patterns/           # Kiến trúc Compound Components & React 19 (Vercel — MIT)
│   ├── systematic-debugging/                  # Gỡ lỗi 04 pha theo nguyên nhân gốc & Defense-in-Depth (obra/superpowers — MIT)
│   └── verification-before-completion/        # Kỷ luật chạy kiểm chứng bằng chứng thực tế trước khi báo xong (MIT)
├── qa/
│   └── playwright-cli/                        # Tự động hóa & kiểm thử trình duyệt E2E tiết kiệm token (Microsoft — Apache-2.0)
├── ui/
│   ├── dashboard/
│   │   ├── vschool-ui/                        # Design System ERP / CMS bảng dày kiểu Excel (Quicksand, Crimson / Sky)
│   │   └── mam-non-internal-ui/               # Design System Cổng Nội bộ Mầm non (Staff Clean / Family Warm / Plum Dark)
│   └── website/
│       ├── tieu-hoc/
│       │   └── tieu-hoc-navy-ui/              # Website Trường Tiểu học trang trọng (Navy/Crimson/Gold, giấy ô kẻ, Be Vietnam Pro)
│       └── mam-non/
│           ├── mam-non-cobalt-ui/             # Website Trường Mầm non xanh Cobalt (Baloo 2 + Quicksand + Birthstone)
│           ├── mam-non-storybook-ui/          # Website Trường Mầm non cổ tích bo tròn 40px (Cutout 1333px / Compact 1200px)
│           └── mam-non-pastel-ui/             # Website Trường Mầm non pastel hoa lá ấm áp (Rose Pink + Botanical Green)
└── compliance/
    ├── vn-tmdt-compliance/                    # Chuẩn hóa pháp lý Website TMĐT VN (đồng bộ từ vbc-official — MIT)
    └── vn-pdpd-a05/                           # Bộ 04 skill lập & thẩm định hồ sơ BVDLCN nộp Cục A05 (Bộ Công an)
        ├── a05-ra-soat-du-lieu/               # Bước 1: Khám phá hệ thống, phân loại DLCN (ROPA + a05-profile.json)
        ├── a05-soan-ho-so-xu-ly/              # Bước 2: Soạn Hồ sơ DPIA (Mẫu 02a, Mẫu 10 Phần A & B, QĐ DPO, Bản đồng ý, Mẫu 03a)
        ├── a05-chuyen-du-lieu-nuoc-ngoai/     # Bước 3: Quét Cloud/SaaS nước ngoài & soạn DTIA (Mẫu 01a, Mẫu 09, Phụ lục DPA)
        └── a05-kiem-tra-ho-so/                # Bước 4: Kiểm tra chéo QĐ 778/QĐ-BCA-A05 & NĐ 330/2026 → PASS/FAIL
```

---

## Danh sách 23 Skill hiện có (100% Đã qua cổng NVIDIA SkillSpector)

| Nhóm | Tên skill | Đường dẫn | Nguồn | Mô tả |
|---|---|---|---|---|
| **Security (Tiên quyết)** | [`skill-inspector`](./security/skill-inspector/SKILL.md) | `security/skill-inspector/` | [NVIDIA/skillspector](https://github.com/NVIDIA/skillspector) *(Apache-2.0)* | Thẩm định an toàn AI Agent Skills & MCP servers kết hợp quét tĩnh **NVIDIA SkillSpector** + rà soát ngữ nghĩa 10 tiêu chí (`APPROVE / CAUTION / REJECT`). |
| **Delivery / Presales** | [`bao-gia-va-srs-du-an`](./delivery/bao-gia-va-srs-du-an/SKILL.md) | `delivery/bao-gia-va-srs-du-an/` | Nội bộ Vintech | Ước lượng công sức 3 điểm PERT theo WBS & 5 vai trò, lập **Báo giá bóc tách thuế GTGT 2026** + **SRS sơ bộ** (HTML A4 + `.docx`), xuất thẳng `contract-profile.draft.json` liên thông sang `hd-phat-trien-phan-mem`. |
| **Legal / Hợp đồng (1/3)** | [`hd-phat-trien-phan-mem`](./legal/hop-dong/hd-phat-trien-phan-mem/SKILL.md) | `legal/hop-dong/hd-phat-trien-phan-mem/` | Nội bộ Vintech | Soạn trọn bộ Hợp đồng Phát triển/Gia công Phần mềm (17 Điều + Phụ lục A/B/C/D) chuẩn pháp luật VN 2026 theo 02 chế độ Option 1/2; xuất HTML A4 & Word `.docx` kèm kiểm định độc lập. |
| **Legal / Hợp đồng (2/3)** | [`hd-cap-quyen-saas`](./legal/hop-dong/hd-cap-quyen-saas/SKILL.md) | `legal/hop-dong/hd-cap-quyen-saas/` | Nội bộ Vintech | Soạn trọn bộ Hợp đồng Cung cấp Dịch vụ SaaS / Cấp quyền sử dụng (17 Điều + PL A Gói cước/Hạn mức/VAT, B SLA Uptime & Service Credit, C Xuất & Xóa dữ liệu 01 trang A4, D DPA 2026) — HTML A4 & `.docx`. |
| **Legal / Hợp đồng (3/3)** | [`hd-bao-tri-phan-mem`](./legal/hop-dong/hd-bao-tri-phan-mem/SKILL.md) | `legal/hop-dong/hd-bao-tri-phan-mem/` | Nội bộ Vintech | Soạn trọn bộ Hợp đồng Bảo trì, Vận hành & SLA Retainer (16 Điều + PL A Hệ thống/Danh mục/VAT, B Ma trận SLA P1–P4 & RPO/RTO, C Nghiệm thu định kỳ & CR Hour-Bank 01 trang A4, D DPA) — HTML A4 & `.docx`. |
| **Engineering / Security** | [`saas-multi-tenant-audit`](./engineering/saas-multi-tenant-audit/SKILL.md) | `engineering/saas-multi-tenant-audit/` | Nội bộ Vintech | Kiểm toán rò rỉ dữ liệu chéo đa khách hàng theo 10 vector (Spring Boot/JPA, Prisma/TypeORM, SQLAlchemy, PostgreSQL RLS, Redis, S3, Cron, Export) kèm công cụ quét tĩnh chỉ đọc `audit_multi_tenant.py` & khung vá lỗi. |
| **Engineering / Database** | [`supabase-postgres-best-practices`](./engineering/supabase-postgres-best-practices/SKILL.md) | `engineering/supabase-postgres-best-practices/` | [supabase/agent-skills](https://github.com/supabase/agent-skills) *(MIT)* | Chuẩn hóa thiết kế lược đồ PostgreSQL, tối ưu chỉ mục/truy vấn, kết nối, khóa giao dịch và **Row Level Security (RLS)** cho hệ thống SaaS đa khách hàng. |
| **Engineering / Frontend** | [`vercel-react-best-practices`](./engineering/vercel-react-best-practices/SKILL.md) | `engineering/vercel-react-best-practices/` | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) *(MIT)* | Bộ quy tắc tối ưu hiệu năng React & Next.js (loại bỏ waterfall, tối ưu bundle, SSR hydration, memoization, rendering) từ đội ngũ Vercel Engineering. |
| **Engineering / Frontend** | [`vercel-composition-patterns`](./engineering/vercel-composition-patterns/SKILL.md) | `engineering/vercel-composition-patterns/` | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) *(MIT)* | Kiến trúc thiết kế component React bền vững (Compound Components, loại bỏ boolean prop proliferation, tách state khỏi UI, React 19 patterns). |
| **Engineering / Quality** | [`systematic-debugging`](./engineering/systematic-debugging/SKILL.md) | `engineering/systematic-debugging/` | [obra/superpowers](https://github.com/obra/superpowers) *(MIT)* | Quy trình gỡ lỗi 04 pha theo nguyên nhân gốc (Root Cause Tracing, Defense-in-Depth Validation, Condition-Based Waiting) thay vì vá ngẫu nhiên. |
| **Engineering / Quality** | [`verification-before-completion`](./engineering/verification-before-completion/SKILL.md) | `engineering/verification-before-completion/` | [obra/superpowers](https://github.com/obra/superpowers) *(MIT)* | Kỷ luật bắt buộc chạy lệnh kiểm thử và đọc kết quả thực tế trước mọi tuyên bố hoàn thành, sửa lỗi hay tạo PR. |
| **QA / E2E Testing** | [`playwright-cli`](./qa/playwright-cli/SKILL.md) | `qa/playwright-cli/` | [microsoft/playwright-cli](https://github.com/microsoft/playwright-cli) *(Apache-2.0)* | Tự động hóa trình duyệt, kiểm thử E2E, chụp ảnh/video bằng chứng PR, giả lập mạng và kiểm tra hồi quy giao diện đa màn hình qua Playwright CLI. |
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

---

## Cài đặt & Kiểm định nhanh

### 1. Cài công cụ kiểm định tiên quyết (NVIDIA SkillSpector)
```bash
uv tool install --python 3.13 skillspector
skillspector --version
```

### 2. Chạy cổng kiểm định bắt buộc trên toàn kho hoặc trên skill nguồn ngoài
```bash
# Kiểm định toàn bộ 23 skill trong kho vintech-skills
./scripts/verify-skills.sh

# Kiểm định NGHIÊM NGẶT (không dùng baseline) một skill bên ngoài trước khi tham khảo/cài
./scripts/verify-skills.sh --strict-external https://github.com/<org>/<skill-repo>
```

### 3. Cài đặt skill cho các Coding Agent
```bash
# Cài toàn bộ 23 skill trong repo cho tất cả coding agent
npx -y skills add vintech-company/vintech-skills --full-depth -g

# Hoặc cài riêng từng nhóm/skill tiêu biểu
npx -y skills add vintech-company/vintech-skills --skill bao-gia-va-srs-du-an --full-depth -g
npx -y skills add vintech-company/vintech-skills --skill hd-phat-trien-phan-mem --full-depth -g
npx -y skills add vintech-company/vintech-skills --skill hd-cap-quyen-saas --full-depth -g
npx -y skills add vintech-company/vintech-skills --skill hd-bao-tri-phan-mem --full-depth -g
npx -y skills add vintech-company/vintech-skills --skill saas-multi-tenant-audit --full-depth -g
npx -y skills add vintech-company/vintech-skills --skill supabase-postgres-best-practices --full-depth -g
npx -y skills add vintech-company/vintech-skills --skill playwright-cli --full-depth -g
```

---

## Cơ chế đồng bộ Skill từ repo ngoài (`upstream-skills.json`)

- 08 skill nguồn ngoài chính thức uy tín được khai báo trong [`upstream-skills.json`](./upstream-skills.json) và theo dõi commit gốc qua `UPSTREAM.json`.
- **Bảo vệ tự động:** Mọi lệnh `./scripts/sync-upstream.sh` và workflow [`.github/workflows/sync-upstream.yml`](./.github/workflows/sync-upstream.yml) đều **bắt buộc chạy NVIDIA SkillSpector trước khi ghi vào repo hay cài lên máy**. Nếu kho nguồn ngoài bị chiếm quyền hoặc chèn mã độc trong bản cập nhật mới, tiến trình lập tức dừng (fail-closed).
- Xem đầy đủ lộ trình skill tương lai & danh mục kho mã nguồn mở uy tín tại **[`docs/SKILL-ROADMAP-2026.md`](./docs/SKILL-ROADMAP-2026.md)**.
