---
name: a05-chuyen-du-lieu-nuoc-ngoai
description: >-
  Khám phá toàn bộ kho mã nguồn, cấu hình, hạ tầng và hỏi xác nhận doanh nghiệp về
  các dịch vụ Cloud, SaaS, API, AI, Push, Email, Analytics đặt máy chủ ở nước ngoài
  (AWS, GCP, Firebase, APNs, Azure, Cloudflare, OpenAI, DeepSeek, Sentry, SendGrid,
  Stripe, Auth0, HubSpot...) để lập Hồ sơ Đánh giá tác động chuyển dữ liệu cá nhân
  xuyên biên giới (DTIA) nộp Cục A05 (Bộ Công an) theo Điều 20 Luật 91/2025/QH15,
  Điều 17–18 Nghị định 356/2025/NĐ-CP, QĐ 778/QĐ-BCA-A05 và NĐ xử phạt 330/2026/NĐ-CP
  (Điều 56: phạt 30–100tr đến 5% doanh thu / 3 tỷ). Lọc đủ 08 trường hợp miễn trừ
  (K6 Điều 20 Luật 91 & K3 Điều 17 NĐ 356), lưu ý SME/HKD KHÔNG được miễn DTIA, và
  xuất biểu mẫu HTML chuẩn A4 gồm Mẫu 01a, Mẫu 09 và Phụ lục DPA riêng từng bên nhận.
---

# A05 Chuyển Dữ liệu Nước ngoài (DTIA) — Quét Cloud/SaaS, Mẫu 01a, Mẫu 09 & DPA (Bước 3/4)

## Tệp tham chiếu, biểu mẫu & công cụ đi kèm
- **[`references/huong-dan-dtia-mau09.md`](./references/huong-dan-dtia-mau09.md)** — Phân tích 03 tình huống chuyển DLCN xuyên biên giới (`Điều 17 NĐ 356`), **đủ 08 trường hợp miễn trừ** (`K6 Điều 20 Luật 91` & `K3 Điều 17 NĐ 356`), **07 điều khoản bắt buộc của Thỏa thuận chuyển giao DPA**, chế tài `Điều 56 NĐ 330/2026/NĐ-CP` và hướng dẫn điền `Mẫu 01a` + `Mẫu 09`. **Đọc trước khi rà soát.**
- **[`templates/mau-01a-thong-bao-dtia-to-chuc.html`](./templates/mau-01a-thong-bao-dtia-to-chuc.html)** — Mẫu số 01a: Thông báo gửi Hồ sơ ĐGTĐ chuyển DLCN xuyên biên giới (tổ chức) chuẩn A4 NĐ 30/2020.
- **[`templates/mau-09-bao-cao-dtia.html`](./templates/mau-09-bao-cao-dtia.html)** — Mẫu số 09: Báo cáo ĐGTĐ chuyển DLCN xuyên biên giới (Phần A Bên chuyển & DPO; Phần B từng Bên nhận, đánh giá mức độ bảo vệ tương đương của pháp luật nước nhận, cơ chế khiếu nại/bồi thường, đánh giá rủi ro và ý kiến DPO; tách riêng ghi chú luồng miễn trừ).
- **[`templates/phu-luc-thoa-thuan-dpa.html`](./templates/phu-luc-thoa-thuan-dpa.html)** — Phụ lục Thỏa thuận chuyển giao & xử lý DLCN (DPA) đủ 07 điều khoản bắt buộc (`Điều 17 NĐ 356`), tự động xuất **01 tệp riêng cho mỗi Bên nhận** (không trộn lẫn các nhà cung cấp vào 1 hợp đồng!), khóa thời hạn Bên B xóa dữ liệu **≤ 10 ngày** để Bên A đảm bảo mốc 20–30 ngày (`Điều 5 NĐ 356`).
- **[`scripts/scan_cross_border_services.py`](./scripts/scan_cross_border_services.py)** — Script Python (stdlib thuần) quét tự động mã nguồn, dependencies, Docker, file cấu hình cho 24 nhóm dịch vụ Cloud/SaaS/AI/Push/Analytics nước ngoài (giữ nguyên tên biến môi trường hợp lệ, tự động che bí mật YAML/ENV/URI/JSON).

## Quy trình thực hiện 06 bước

### Bước 1 — Khám phá toàn bộ hệ thống & Quét tự động (Chế độ chỉ đọc)
```bash
python3 <skill-dir>/scripts/scan_cross_border_services.py <path-to-repo> --out dtia-cloud-scan.md --json dtia-cloud-scan.json
```
Sau khi quét, đọc trực tiếp mã nguồn tích hợp để xác minh dịch vụ có chạy trên production thật không và **payload gửi đi có chứa DLCN thật không** (VD: FCM/APNs push có kèm tên/học phí không, Sentry có bật PII scrubbing chưa?).

### Bước 2 — Chọn Chế độ điền thông tin (Option 1 để trống điền tay vs Option 2 phỏng vấn từng vòng)
Trình bày danh sách dịch vụ nước ngoài phát hiện từ code, sau đó hỗ trợ đúng chế độ người dùng chọn (`a05-ra-soat-du-lieu/references/kich-ban-phong-van-a05.md`):
- **Option 1 (Điền trước phần kỹ thuật, để trống thông tin nhạy cảm điền tay):** AI tự lập danh sách dịch vụ, loại DLCN quét được & dự thảo rủi ro/DPA, để trống số hợp đồng, đại diện Bên B, ngày bắt đầu chuyển và xuất phiếu bổ sung bằng `interview_a05_profile.py --mode manual-checklist`.
- **Option 2 (Phỏng vấn từng vòng ngắn 3–5 câu):** Hỏi lần lượt từng dịch vụ (chạy `interview_a05_profile.py --mode next-round --round 5`) để chốt 04 nội dung cốt lõi:
  1. Dịch vụ nào đang bật thật trên Production và đặt ở **region/quốc gia nào**?
  2. Ngoài code, có dùng thêm SaaS nước ngoài chứa dữ liệu khách hàng/học sinh/nhân sự không (Google Workspace, M365, HubSpot, Zendesk, CRM, Email Marketing, công cụ AI, sao lưu)?
  3. Có tổ chức/cá nhân ở nước ngoài (công ty mẹ, kỹ sư thuê ngoài) truy cập từ xa vào CSDL tại Việt Nam không?
  4. Doanh nghiệp đã có **Hợp đồng/Thỏa thuận chuyển giao (DPA)** đủ 07 điều khoản Điều 17 NĐ 356 chưa (thiếu bị phạt 50–100 triệu theo **Điều 56 NĐ 330/2026/NĐ-CP**), và **ngày đầu tiên chuyển DLCN ra nước ngoài** là ngày nào (tính hạn **60 ngày**)?
- **Cảnh báo bắt buộc cho SME / Khởi nghiệp / Siêu nhỏ / HKD:** Điều 38 Luật 91 **KHÔNG miễn Điều 20 (DTIA)**! Ngay cả khi được miễn DPIA, nếu chuyển DLCN khách hàng ra nước ngoài không thuộc diện miễn trừ vẫn **bắt buộc nộp DTIA (`Mẫu 01a/01b + Mẫu 09`)**.

### Bước 3 — Lọc đủ 08 Trường hợp Miễn trừ (`K6 Điều 20 Luật 91` & `K3 Điều 17 NĐ 356/2025`)
Gán trường `exemptionBasis` chính xác cho từng luồng theo [`references/huong-dan-dtia-mau09.md`](./references/huong-dan-dtia-mau09.md):
- **03 nhóm tại K6 Điều 20 Luật 91:** (`state_agency`) Cơ quan nhà nước công vụ; (`employee_cloud`) Tổ chức chỉ lưu DLCN của **chính nhân viên mình** trên cloud; (`self_transfer`) Chủ thể tự chuyển dữ liệu của mình.
- **05 nhóm bổ sung tại K3 Điều 17 NĐ 356:** (`journalism_media`) Báo chí, truyền thông hợp pháp; (`public_data`) DLCN đã công khai theo PL; (`emergency`) Tình huống khẩn cấp bảo vệ tính mạng/sức khỏe/tài sản hoặc nghĩa vụ PL; (`hr_cross_border`) Quản lý nhân sự xuyên biên giới theo quy chế lao động/TƯLĐTT; (`travel_logistics_payment_visa`) Ký kết HĐ/thủ tục vận chuyển xuyên biên giới, logistics, chuyển tiền, thanh toán, khách sạn, xin visa, xin học bổng.
- Các luồng không thuộc 08 nhóm trên đặt `"exemptionBasis": "none"` → **bắt buộc lập DTIA**.

### Bước 4 — Cập nhật khối `crossBorder` trong `a05-profile.json`
Điền đầy đủ cho từng bên nhận thuộc diện DTIA: tên pháp nhân, quốc gia, địa chỉ trụ sở, quan hệ pháp lý, dịch vụ & region, mục đích, danh mục DLCN (trích đúng `Điều 3` / `Khoản 1 điểm a–m Điều 4 NĐ 356`), số lượng chủ thể, phương thức truyền, thời hạn lưu/xóa, tham chiếu Hợp đồng/DPA, **đánh giá mức độ bảo vệ tương đương của pháp luật nước nhận (`recipientLawAdequacy`)**, biện pháp bảo vệ của Bên nhận, **cơ chế khiếu nại/tranh chấp/bồi thường (`disputeResolution`)**, đánh giá rủi ro và **ý kiến thẩm định của DPO**.

### Bước 5 — Xuất biểu mẫu HTML chuẩn A4 (Nghị định 30/2020/NĐ-CP)
Dùng script render chung từ `a05-soan-ho-so-xu-ly`:
```bash
python3 <a05-soan-ho-so-xu-ly-dir>/scripts/render_a05_html.py --profile a05-profile.json --out ./ho-so-a05 --suite dtia
```
Khi có từ 2 bên nhận nước ngoài trở lên, script tự xuất **01 tệp `phu-luc-thoa-thuan-dpa-01-<tên>.html` riêng cho từng bên nhận**.

### Bước 6 — Chuyển bước Kiểm tra chéo (`a05-kiem-tra-ho-so`)
- Kiểm tra hạn nộp **60 ngày** từ ngày đầu tiên chuyển DLCN ra nước ngoài (nếu chủ thể là cá nhân, đổi `Mẫu 01a` sang `Mẫu 01b`).
- Chạy `a05-kiem-tra-ho-so` để thẩm định nhất quán chéo trước khi ký số nộp Cục A05.

## Quy tắc an toàn & chống lộ bí mật
- Script quét tự động che bí mật ENV/YAML/URI/JSON credential nhưng vẫn giữ nguyên tên biến môi trường để đối chiếu kỹ thuật.
- Không bịa địa chỉ trụ sở, region, số hợp đồng hay chứng nhận ISO/SOC của nhà cung cấp nước ngoài.
