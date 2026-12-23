---
name: a05-chuyen-du-lieu-nuoc-ngoai
description: >-
  Khám phá toàn bộ kho mã nguồn, cấu hình, hạ tầng và hỏi xác nhận doanh nghiệp về
  các dịch vụ Cloud, SaaS, API, AI, Push, Email, Analytics đặt máy chủ ở nước ngoài
  (AWS, Google Cloud, Firebase, Azure, Cloudflare, OpenAI, Sentry, SendGrid, Stripe...)
  để lập Hồ sơ Đánh giá tác động chuyển dữ liệu cá nhân xuyên biên giới (DTIA) nộp
  Cục A05 (Bộ Công an) theo Điều 20 Luật 91/2025/QH15, Nghị định 356/2025/NĐ-CP và
  Quyết định 778/QĐ-BCA-A05 (09/02/2026). Lọc 04 trường hợp miễn trừ (Khoản 6 Điều 20),
  cấm tự suy diễn/ảo giác về region hay chứng nhận nhà cung cấp, và xuất biểu mẫu HTML
  chuẩn A4 Nghị định 30/2020 gồm Mẫu số 01a, Mẫu số 09 (Phần A & B) và Phụ lục DPA.
---

# A05 Chuyển Dữ liệu Nước ngoài (DTIA) — Quét Cloud/SaaS, Mẫu 01a, Mẫu 09 & DPA (Bước 3/4)

## Tệp tham chiếu, biểu mẫu & công cụ đi kèm
- **[`references/huong-dan-dtia-mau09.md`](./references/huong-dan-dtia-mau09.md)** — Phân tích 03 tình huống cấu thành chuyển DLCN xuyên biên giới, 04 trường hợp **miễn trừ bắt buộc** theo Khoản 6 Điều 20 Luật 91/2025/QH15, bảng tham chiếu Cloud/SaaS/AI phổ biến và hướng dẫn điền `Mẫu số 01a` + `Mẫu số 09`. **Đọc trước khi rà soát.**
- **[`templates/mau-01a-thong-bao-dtia-to-chuc.html`](./templates/mau-01a-thong-bao-dtia-to-chuc.html)** — Mẫu số 01a: Thông báo gửi Hồ sơ đánh giá tác động chuyển DLCN xuyên biên giới (tổ chức) chuẩn A4 NĐ 30/2020.
- **[`templates/mau-09-bao-cao-dtia.html`](./templates/mau-09-bao-cao-dtia.html)** — Mẫu số 09: Báo cáo Đánh giá tác động chuyển DLCN xuyên biên giới đầy đủ Phần A (Bên chuyển & DPO) và Phần B (từng Bên nhận ở nước ngoài, mục đích, loại DLCN, rủi ro, biện pháp bảo vệ và ý kiến DPO).
- **[`templates/phu-luc-thoa-thuan-dpa.html`](./templates/phu-luc-thoa-thuan-dpa.html)** — Phụ lục Thỏa thuận xử lý và chuyển giao dữ liệu cá nhân (DPA) dùng để ký bổ sung ràng buộc trách nhiệm với bên nhận nước ngoài / bên xử lý dữ liệu.
- **[`scripts/scan_cross_border_services.py`](./scripts/scan_cross_border_services.py)** — Script Python (stdlib thuần) quét tự động mã nguồn, dependencies, Docker, file cấu hình để phát hiện các dịch vụ Cloud/SaaS/API/AI nước ngoài (đã tự động ẩn secret, API key và service account email).

## Quy trình thực hiện 06 bước

### Bước 1 — Khám phá toàn bộ hệ thống & Quét tự động (Chế độ chỉ đọc)
Chạy script trên toàn bộ kho mã nguồn (backend, frontend, mobile, infra):
```bash
python3 <skill-dir>/scripts/scan_cross_border_services.py <path-to-repo> --out dtia-cloud-scan.md --json dtia-cloud-scan.json
```
Sau khi quét, đọc trực tiếp các file tích hợp phát hiện được để kiểm chứng: dịch vụ đó **thực sự có chạy trên production không** hay chỉ là thư viện tồn dư/môi trường test, và **payload gửi đi thực tế có chứa DLCN không** (VD: FCM push có gửi tên học sinh/số tiền học phí không, hay chỉ gửi ID?).

### Bước 2 — Cổng Hỏi & Xác nhận Bắt buộc với Người dùng (Chống Ảo Giác)
Trước khi quyết định doanh nghiệp có phải nộp DTIA hay không, **PHẢI trình bày danh sách phát hiện từ code và hỏi xác nhận**:
1. Dịch vụ nào phát hiện trong code thực tế đang bật trên môi trường Production, dùng ở **region/quốc gia nào**?
2. Ngoài code, doanh nghiệp có dùng thêm phần mềm SaaS nước ngoài nào chứa dữ liệu khách hàng/học sinh/nhân sự không (Google Workspace, Microsoft 365, CRM, Email Marketing, Helpdesk, công cụ AI, công cụ sao lưu)?
3. Có tổ chức/cá nhân nào đặt trụ sở ở nước ngoài (công ty mẹ, đối tác kỹ thuật thuê ngoài) truy cập từ xa vào cơ sở dữ liệu đặt tại Việt Nam không?
4. Doanh nghiệp đã chấp thuận/ký DPA điện tử hoặc hợp đồng với từng nhà cung cấp chưa, và **ngày đầu tiên bắt đầu chuyển DLCN ra nước ngoài** là ngày nào (để tính hạn **60 ngày** theo Điều 20 Luật 91/2025/QH15)?
*(Tuyệt đối không tự đoán region, địa chỉ pháp nhân, chứng nhận ISO/SOC hay tình trạng ký DPA nếu chưa kiểm chứng từ tài liệu chính thức/người dùng!)*

### Bước 3 — Lọc Miễn trừ (Khoản 6 Điều 20 Luật 91/2025/QH15)
Đối chiếu từng dịch vụ đã xác nhận với [`references/huong-dan-dtia-mau09.md`](./references/huong-dan-dtia-mau09.md):
- **04 trường hợp MIỄN lập DTIA:** (1) Cơ quan nhà nước thực hiện công vụ; (2) Tổ chức **chỉ lưu trữ DLCN của chính nhân viên mình trên dịch vụ cloud** (`"isEmployeeCloudOnlyExemption": true`); (3) Chủ thể dữ liệu tự chuyển dữ liệu của mình ra nước ngoài; (4) Trường hợp khác do Chính phủ quy định.
- **Lưu ý quan trọng:** Nếu toàn bộ production lưu tại Trung tâm dữ liệu trong nước Việt Nam (FPT/Viettel/VNPT/CMC...) và KHÔNG phát sinh bất kỳ luồng chuyển DLCN ra nước ngoài nào (hoặc chỉ có lưu trữ cloud nhân viên nội bộ được miễn), đặt `"hasCrossBorderTransfer": false` trong `a05-profile.json`, ghi rõ tại Mục II.10 của `Mẫu số 10` và **không cần nộp `Mẫu 01a/09`**!

### Bước 4 — Cập nhật khối `crossBorder` trong `a05-profile.json`
Với mỗi bên nhận thuộc diện bắt buộc lập DTIA, điền đầy đủ thông tin đã xác nhận: tên pháp nhân, quốc gia, địa chỉ trụ sở, quan hệ pháp lý, dịch vụ & region, mục đích chuyển, danh mục DLCN chuyển đi, số lượng chủ thể ước tính, phương thức truyền mã hóa, thời hạn lưu trữ tại bên nhận, tham chiếu Hợp đồng/DPA, biện pháp bảo vệ, đánh giá rủi ro và **ý kiến thẩm định của DPO**.

### Bước 5 — Xuất biểu mẫu HTML chuẩn A4 (Nghị định 30/2020/NĐ-CP)
Dùng script render chung từ `a05-soan-ho-so-xu-ly`:
```bash
python3 <a05-soan-ho-so-xu-ly-dir>/scripts/render_a05_html.py --profile a05-profile.json --out ./ho-so-a05 --suite dtia
```

### Bước 6 — Chuyển bước Kiểm tra chéo (`a05-kiem-tra-ho-so`)
- Kiểm tra hạn nộp **60 ngày** kể từ ngày đầu tiên chuyển DLCN xuyên biên giới.
- Trường hợp chủ thể nộp là **cá nhân**, đổi `Mẫu số 01a` sang `Mẫu số 01b` theo Phụ lục NĐ 356/2025/NĐ-CP.
- Chạy `a05-kiem-tra-ho-so` để thẩm định nhất quán chéo giữa DPIA, DTIA, DPO và Phụ lục DPA trước khi ký số nộp Cục A05.

## Quy tắc an toàn & chống lộ bí mật
- Script quét chỉ đọc tên thư viện, tên miền, tên biến môi trường và **tự động che toàn bộ giá trị secret/token/service-account email**.
- Không bịa địa chỉ trụ sở, số hợp đồng hay chứng nhận bảo mật của nhà cung cấp nước ngoài.
