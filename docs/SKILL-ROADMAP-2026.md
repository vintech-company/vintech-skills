# Lộ trình Hệ sinh thái AI Agent Skills cho Vintech (SaaS · Gia công Đặt hàng · Product Nội bộ)

> **Nguyên tắc tiên quyết không thể phá vỡ:** Mọi skill nội bộ tự xây **hoặc** skill tham khảo từ mã nguồn mở bên ngoài đều **bắt buộc** vượt qua **03 cổng kiểm định** tại [`security/SECURITY-POLICY.md`](../security/SECURITY-POLICY.md) (Sàng lọc nguồn tin cậy → Quét tĩnh **NVIDIA SkillSpector** → Thẩm định ngữ nghĩa **`skill-inspector`**) trước khi đưa vào `vintech-skills` hoặc cài cục bộ.

---

## 1. Bản đồ Nhóm Skill Thiết thực theo 03 Trụ cột Kinh doanh của Vintech

### Trụ cột A — Sản phẩm SaaS (Multi-tenant, Thuê bao, Tăng trưởng)
| Ưu tiên | Tên skill đề xuất | Giải quyết nỗi đau thực tế | Hướng xây dựng |
|---|---|---|---|
| **ĐÃ CÓ** | **`hd-cap-quyen-saas`** | Soạn Hợp đồng cung cấp dịch vụ SaaS / Cấp quyền sử dụng phần mềm (17 Điều + PL A/B/C/D, SLA & Service Credit, Data Export Window, cấm train AI chung, DPA Luật `91/2025` & `NĐ 356/2025`, HTML A4 + `.docx`). | Hoàn thiện (`v2026.1` — `0/100 SAFE`). |
| **ĐÃ CÓ** | **`saas-multi-tenant-audit`** | Kiểm toán rò rỉ dữ liệu chéo giữa các trường/khách hàng theo 10 vector (IDOR/BOLA, SQL/ORM filter, PostgreSQL RLS, Redis prefix, S3 path, Cron/Export) + công cụ quét tĩnh chỉ đọc `audit_multi_tenant.py` + kết hợp **`supabase-postgres-best-practices`**. | Hoàn thiện (`0/100 SAFE`). |
| **P1** | **`vn-billing-einvoice`** | Chuẩn hóa tích hợp thanh toán định kỳ VN (VietQR/SePay/VNPay/MoMo/PayOS) + xuất Hóa đơn điện tử tự động (MISA/Viettel/VNPT/FAST theo `NĐ 70/2025` & `TT 32/2025/TT-BTC`) + bóc tách thuế GTGT phần mềm KCT. | Tự xây theo chuẩn Việt Nam (tham khảo pattern idempotency/webhook từ `stripe/ai`). |
| **P1** | **`saas-onboarding-cro`** | Tối ưu landing page, phễu đăng ký dùng thử, bảng giá SaaS, email kích hoạt & giữ chân khách hàng. | Tham khảo chọn lọc từ `coreyhaines31/marketingskills` (đã qua SkillSpector). |

### Trụ cột B — Phần mềm Đặt hàng / Gia công (Outsourcing / Project Delivery)
| Ưu tiên | Tên skill đề xuất | Giải quyết nỗi đau thực tế | Hướng xây dựng |
|---|---|---|---|
| **ĐÃ CÓ** | **`hd-phat-trien-phan-mem`** | Hợp đồng phát triển / gia công phần mềm 17 Điều + 04 Phụ lục A/B/C/D (HTML A4 + Word `.docx`). | Hoàn thiện (`v2026.1`). |
| **ĐÃ CÓ** | **`bao-gia-va-srs-du-an`** | Phân rã WBS phân hệ, ước lượng 3 điểm PERT `(O+4M+P)/6` & phân bổ 5 vai trò, sinh **Báo giá bóc tách VAT 2026** + **SRS sơ bộ** (HTML A4 + `.docx`) và xuất thẳng `contract-profile.draft.json` (`v2026.1`) liên thông sang `hd-phat-trien-phan-mem` khớp từng VNĐ! | Hoàn thiện (`v2026.1` — `0/100 SAFE`). |
| **ĐÃ CÓ** | **`hd-bao-tri-phan-mem`** | Hợp đồng Bảo trì, Vận hành & Hỗ trợ kỹ thuật 16 Điều + PL A/B/C/D (SLA P1–P4, CR Hour-Bank, RPO/RTO, gia hạn hạ tầng bóc tách VAT, Phụ lục C gọn 01 trang A4, HTML A4 + `.docx`). | Hoàn thiện (`v2026.1` — `0/100 SAFE`). |
| **P1** | **`hd-bao-mat-nda`** | Thỏa thuận Bảo mật thông tin (NDA 1 chiều / 2 chiều) & Không lôi kéo nhân sự — ký ngay từ vòng gửi tài liệu chào thầu/SRS. | Mở rộng từ `legal/hop-dong/`. |
| **P1** | **`hd-lao-dong-shtt`** | Hợp đồng lao động & Phụ lục chuyển giao quyền SHTT (`K1 Điều 39 Luật SHTT` sửa đổi `131/2025`), bảo mật mã nguồn & quyền dữ liệu NLĐ (`Điều 25 Luật 91/2025`) cho kỹ sư/CTV. | Mở rộng từ `legal/hop-dong/`. |
| **P1** | **`ban-giao-du-an-kit`** | Sinh trọn bộ hồ sơ bàn giao khách hàng: Runbook build/deploy, ma trận tài khoản bàn giao (nhắc đổi mật khẩu root), checklist nghiệm thu UAT, hướng dẫn sử dụng theo vai trò. | Tự xây. |

### Trụ cột C — Product Công ty, Giao diện, Chất lượng Kỹ thuật & Pháp lý VN
| Ưu tiên | Tên skill đề xuất | Giải quyết nỗi đau thực tế | Hướng xây dựng |
|---|---|---|---|
| **ĐÃ CÓ** | **Bộ 06 UI Design System (`vschool-ui`, `mam-non-internal-ui`, `tieu-hoc-navy-ui`, `mam-non-cobalt-ui`, `mam-non-storybook-ui`, `mam-non-pastel-ui`)** | Đảm bảo mọi website trường học & hệ thống quản trị của Vintech đồng bộ từng pixel, mobile-first `320px–1920px+`. | Hoàn thiện từ các repo thực tế của Vintech. |
| **ĐÃ CÓ** | **Bộ 05 Compliance VN (`a05-*` ×4 + `vn-tmdt-compliance`)** | Hồ sơ Cục A05 (DPIA/DTIA) & Bộ Công Thương (`online.gov.vn`). | Hoàn thiện & đã kiểm định SkillSpector. |
| **ĐÃ CÓ** | **Bộ 06 Skill OSS Kỹ thuật & QA Đã Thẩm định (`supabase-postgres-best-practices`, `vercel-react-best-practices`, `vercel-composition-patterns`, `systematic-debugging`, `verification-before-completion`, `playwright-cli`)** | Chuẩn hóa tối ưu PostgreSQL/RLS, hiệu năng & kiến trúc React/Next.js, gỡ lỗi có hệ thống, xác minh bằng chứng trước khi báo xong và kiểm thử E2E trình duyệt tiết kiệm token — đều đã qua kiểm định NVIDIA SkillSpector & thẩm định mã nguồn thủ công. | Đồng bộ tự động qua `upstream-skills.json` (MIT / Apache-2.0). |
| **P0** | **`security-code-audit`** | Rà soát lỗ hổng bảo mật trước khi release (OWASP Top 10, SQLi/XSS/IDOR, rò rỉ secret, lỗ hổng thư viện, cấu hình Docker/Nginx/VPS). | Tham khảo `trailofbits/skills` (chọn lọc quy tắc) + Semgrep/OSV. |
| **P1** | **`an-ninh-mang-cap-do`** | Lập Hồ sơ đề xuất Cấp độ an toàn/an ninh hệ thống thông tin theo **Luật An ninh mạng `116/2025/QH15`** & **Nghị định `331/2026/NĐ-CP`** (rất thiết thực khi bán phần mềm cho trường học công lập / cơ quan nhà nước!). | Tự xây theo chuẩn `a05-*`. |
| **P1** | **`dang-ky-ban-quyen-phan-mem`** | Chuẩn bị hồ sơ đăng ký Quyền tác giả Chương trình máy tính nộp **Cục Bản quyền tác giả** (tờ khai, trích xuất 25 trang đầu + 25 trang cuối mã nguồn, giao diện, cam đoan tác giả theo `Luật SHTT` sửa đổi `131/2025`). | Tự xây. |
| **P1** | **`product-prd-spec`** | Chuẩn hóa viết PRD, User Stories, Acceptance Criteria & Release Notes cho các product nội bộ của Vintech. | Tham khảo chọn lọc từ `phuryn/pm-skills` & `obra/superpowers`. |

---

## 2. Danh sách Kho Mã nguồn Mở Uy tín để Tham khảo (Đã Kiểm tra Nguồn, Sao/Fork & Giấy phép)

> **Cảnh báo an toàn chuỗi cung ứng:** Thống kê của NVIDIA Research trên 31.132 skill cộng đồng cho thấy **26,1% có lỗ hổng bảo mật** và **5,2% mang dấu hiệu độc hại**. Tuyệt đối **không cài mù** từ các blog/repo lạ ít sao; ngay cả các repo uy tín dưới đây **vẫn bắt buộc chạy `./scripts/verify-skills.sh --strict-external <url>` + đọc mã nguồn thủ công** và khóa cứng commit SHA trước khi đưa vào `upstream-skills.json`.

| Kho GitHub (Nguồn chính thức / Uy tín) | Quy mô (ước lượng 2026) | Giấy phép | Skill nổi bật phù hợp Vintech | Lưu ý kiểm định & bản quyền |
|---|---:|---|---|---|
| **[`NVIDIA/skillspector`](https://github.com/NVIDIA/skillspector)** *(ĐÃ CÀI)* | Chính thức NVIDIA | **Apache-2.0** | `skill-inspector` + CLI quét 71 mẫu lỗ hổng trên 17 nhóm | **Cổng kiểm định tiên quyết bắt buộc** cho mọi skill. |
| **[`obra/superpowers`](https://github.com/obra/superpowers)** *(ĐÃ ĐỒNG BỘ CHỌN LỌC)* | ~343k ★ · ~30.3k forks | **MIT** | `systematic-debugging` *(đã tích hợp)*, `verification-before-completion` *(đã tích hợp)*, `brainstorming`, `writing-plans` | Đã kiểm định SkillSpector & đọc mã nguồn thủ công 02 skill cốt lõi. |
| **[`anthropics/skills`](https://github.com/anthropics/skills)** | ~211k ★ · ~24.7k forks | **Hỗn hợp** *(nhiều skill Apache-2.0; nhóm `docx`/`pdf`/`xlsx`/`pptx` có điều khoản riêng)* | `skill-creator`, `mcp-builder`, `webapp-testing`, `frontend-design` | **Kiểm tra `LICENSE.txt` riêng từng thư mục** trước khi tái phân phối thương mại. |
| **[`coreyhaines31/marketingskills`](https://github.com/coreyhaines31/marketingskills)** | ~67.7k ★ · ~10.2k forks | **MIT** | CRO landing page, SaaS pricing copy, onboarding, SEO kỹ thuật, analytics | Hữu ích trực tiếp cho mảng **SaaS & Product** của Vintech; chỉ chọn 3–5 skill cốt lõi. |
| **[`microsoft/playwright-cli`](https://github.com/microsoft/playwright-cli)** *(ĐÃ ĐỒNG BỘ)* | Chính thức Microsoft *(hệ sinh thái Playwright ~65k+ ★)* | **Apache-2.0** | `playwright-cli` *(đã tích hợp tại `qa/playwright-cli/`)* — kiểm thử trình duyệt, chụp ảnh, kiểm tra accessibility & form tiết kiệm token | 0 script thực thi, `allowed-tools` chặt chẽ, đã thẩm định thủ công & khóa SHA-256 baseline. |
| **[`vercel-labs/agent-skills`](https://github.com/vercel-labs/agent-skills)** *(ĐÃ ĐỒNG BỘ CHỌN LỌC)* | ~36.3k ★ · ~3.2k forks | **MIT** | `vercel-react-best-practices` & `vercel-composition-patterns` *(đã tích hợp)*, `vercel-react-native-skills` | Rất sát stack React/TypeScript của Vintech (`mamnon195-internal`, `vschool3`); 0 script thực thi, đã thẩm định thủ công. |
| **[`phuryn/pm-skills`](https://github.com/phuryn/pm-skills)** | ~28.9k ★ · ~2.9k forks | **Kiểm tra file LICENSE trong repo** | Discovery, PRD, chiến lược sản phẩm, thiết kế chỉ số SaaS (North Star, Retention) | Chọn lọc 2–3 framework PRD/Discovery phù hợp quy mô đội ngũ Vintech. |
| **[`trailofbits/skills`](https://github.com/trailofbits/skills)** | ~9.1k ★ · ~810 forks | **CC-BY-SA-4.0** *(chú ý ShareAlike!)* | `static-analysis` (Semgrep/CodeQL), `differential-review`, `supply-chain-risk-auditor`, `insecure-defaults`, `k8s-security-policies` | Hãng kiểm toán bảo mật hàng đầu thế giới. **Lưu ý giấy phép CC-BY-SA-4.0:** chỉ đồng bộ giữ nguyên bản quyền/ghi nguồn hoặc dùng tham khảo nội bộ, không trộn mã sửa đổi vào repo đóng nếu không tuân thủ ShareAlike. |
| **[`expo/skills`](https://github.com/expo/skills)** | ~4.4k ★ *(chính thức Expo)* | **MIT** *(xem từng skill)* | React Native / Expo / EAS build & mobile constraints | Hữu ích khi Vintech mở rộng App Mobile (phụ huynh, giáo viên, SaaS mobile). |
| **[`cloudflare/skills`](https://github.com/cloudflare/skills)** | ~3.8k ★ · ~396 forks | Chính thức Cloudflare | Workers, WAF, CDN, R2, Durable Objects | Hữu ích khi triển khai bảo mật biên (WAF/CDN) cho website trường học & SaaS. |
| **[`supabase/agent-skills`](https://github.com/supabase/agent-skills)** *(ĐÃ ĐỒNG BỘ)* | ~3.3k ★ · ~309 forks | **MIT** | `supabase-postgres-best-practices` *(đã tích hợp tại `engineering/` — đạt `0/100 SAFE` không cần baseline!)* | **Rất giá trị cho SaaS Multi-tenant** dùng PostgreSQL & Row Level Security (RLS)! |
| **[`stripe/ai`](https://github.com/stripe/ai)** | ~2.2k ★ · ~411 forks | **MIT** | `stripe-best-practices` (subscription lifecycle, webhook idempotency, billing patterns) | Tham khảo chuẩn thiết kế billing/webhook cho SaaS quốc tế hoặc học kiến trúc để xây cổng thanh toán VN. |
| **[`getsentry/skills`](https://github.com/getsentry/skills)** | Chính thức Sentry | **Apache-2.0** | `code-review`, `find-bugs`, observability & error-tracking | Chuẩn review PR & săn bug thực chiến từ đội ngũ kỹ sư Sentry. |

---

## 3. Quy trình Đưa Một Skill Ngoài vào `vintech-skills` (An toàn Tuyệt đối)

1. **Khóa phiên bản cố định:** Xác định đúng Git tag hoặc commit SHA (cấm lấy nhánh mặc định không kiểm soát).
2. **Chạy quét nghiêm ngặt (không dùng baseline):**
   ```bash
   ./scripts/verify-skills.sh --strict-external <duong-dan-hoac-url-da-khoa-commit>
   ```
3. **Thẩm định ngữ nghĩa 10 tiêu chí (`skill-inspector`):** Đọc trực tiếp `SKILL.md` + toàn bộ script + tệp phụ thuộc → chỉ nhận khi đạt **`APPROVE`** (hoặc `CAUTION` có lý do rõ ràng, giới hạn phạm vi cụ thể).
4. **Khai báo vào `upstream-skills.json`:** Để hệ thống đồng bộ hằng ngày qua PR (`.github/workflows/sync-upstream.yml`), nơi **NVIDIA SkillSpector tự động chặn ngay** nếu kho nguồn ngoài bị chiếm quyền hoặc chèn mã độc ở các bản cập nhật sau!
