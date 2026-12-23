---
name: a05-soan-ho-so-xu-ly
description: >-
  Soạn thảo trọn bộ Hồ sơ Đánh giá tác động xử lý dữ liệu cá nhân (DPIA) nộp
  Cục A05 (Bộ Công an) theo Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15 (Điều 9, 10,
  14, 17, 19, 21, 22, 23, 25, 38), Nghị định 356/2025/NĐ-CP và Quyết định
  778/QĐ-BCA-A05 (09/02/2026). Hỗ trợ DPIA đơn sản phẩm hoặc gộp nhiều sản phẩm
  cùng pháp nhân; bắt buộc đối chiếu hệ thống & hỏi xác nhận người dùng trước khi
  xuất (cấm ảo giác / cấm khai khống biện pháp chưa triển khai). Xuất trọn bộ
  biểu mẫu HTML chuẩn A4 Nghị định 30/2020/NĐ-CP gồm: Mẫu số 02a, Mẫu số 10
  (đủ 12 mục Phần A + Ma trận Rủi ro + Phần B các bên liên quan + Từ viết tắt),
  Quyết định chỉ định DPO, Bản đồng ý xử lý DLCN đính kèm và Mẫu số 03a cập nhật.
---

# A05 Soạn Hồ sơ Xử lý (DPIA) — Mẫu 02a, Mẫu 10, QĐ DPO & Bản đồng ý (Bước 2/4)

## Tệp tham chiếu, biểu mẫu & công cụ đi kèm
- **[`references/huong-dan-dpia-mau10.md`](./references/huong-dan-dpia-mau10.md)** — Hướng dẫn đầy đủ cấu trúc `Mẫu số 02a`, `Mẫu số 10` (đủ 12 mục Phần A, Phần B các bên liên quan, Ma trận rủi ro, Bản đồng ý đính kèm), tiêu chuẩn DPO theo NĐ 356/2025, hạn 60 ngày và quy tắc cập nhật `Mẫu số 03a`. **Đọc trước khi soạn nội dung.**
- **[`templates/mau-02a-thong-bao-dpia-to-chuc.html`](./templates/mau-02a-thong-bao-dpia-to-chuc.html)** — Mẫu số 02a: Thông báo gửi hồ sơ đánh giá tác động xử lý DLCN (tổ chức) chuẩn A4 NĐ 30/2020.
- **[`templates/mau-10-bao-cao-dpia.html`](./templates/mau-10-bao-cao-dpia.html)** — Mẫu số 10: Báo cáo DPIA đầy đủ **Phần A** (I. Thông tin chung & DPO 8.1–8.3; II. Hoạt động xử lý 12 mục kèm checkbox ☑/☐ & bảng luồng theo từng sản phẩm; III. Đánh giá tác động 2.1/2.2/2.3 + Ma trận Rủi ro; IV. Phụ lục đính kèm), **Phần B** (Bên kiểm soát / Bên xử lý / Bên thứ ba), **Bảng Từ viết tắt** và chữ ký 2 bên (Đại diện pháp luật + DPO).
- **[`templates/quyet-dinh-phan-cong-dpo.html`](./templates/quyet-dinh-phan-cong-dpo.html)** — Quyết định chỉ định Bộ phận / Nhân sự bảo vệ DLCN (DPO) kèm xác nhận 03 điều kiện năng lực theo NĐ 356/2025/NĐ-CP.
- **[`templates/ban-dong-y-xu-ly-dlcn.html`](./templates/ban-dong-y-xu-ly-dlcn.html)** — Biểu mẫu **Bản đồng ý cho phép thu thập và xử lý DLCN** đính kèm Mẫu 10 (tích hợp giao diện opt-in không tích sẵn, đầy đủ 7 mục theo Điều 9, 10, 14, 19 Luật 91/2025/QH15).
- **[`templates/mau-03a-thong-bao-cap-nhat.html`](./templates/mau-03a-thong-bao-cap-nhat.html)** — Mẫu số 03a: Thông báo cập nhật hồ sơ định kỳ 06 tháng hoặc đột xuất 10 ngày (Điều 22 Luật 91 & Điều 20 NĐ 356).
- **[`scripts/render_a05_html.py`](./scripts/render_a05_html.py)** — Script Python (stdlib thuần) tự động điền `a05-profile.json` vào toàn bộ biểu mẫu HTML (hỗ trợ cả DPIA và DTIA).

## Quy trình thực hiện 05 bước

### Bước 1 — Nạp `a05-profile.json` & Cổng Xác nhận Chống Ảo Giác
- Nếu chưa chạy `a05-ra-soat-du-lieu`, **bắt buộc khám phá mã nguồn/hệ thống trước** để nắm chính xác kiến trúc, loại DLCN, luồng dữ liệu, tích hợp đối tác và biện pháp bảo mật thực tế.
- Nếu còn bất kỳ trường nào chưa rõ (thông tin ĐKKD, DPO, số lượng chủ thể dữ liệu, ngày bắt đầu xử lý, danh sách Bên xử lý Phần B, thực trạng MFA/DR/eKYC/pentest), **PHẢI hỏi người dùng xác nhận từng điểm trước khi điền**.
- **Nguyên tắc trung thực tuyệt đối:** Chỉ ghi vào mục biện pháp đang áp dụng những gì thực sự đã triển khai trên hệ thống. Biện pháp nào chưa làm (VD: chưa có MFA, chưa có site DR riêng, chưa pentest) phải ghi minh bạch vào `processing.notImplementedYetOrPlanned` (*"Kế hoạch tăng cường — không kê khai như đã áp dụng"*).
- **Kiểm tra miễn giảm (Điều 38 Luật 91 & Điều 41 NĐ 356):** Nếu DN nhỏ/siêu nhỏ/khởi nghiệp và KHÔNG dính 03 tiêu chí loại trừ (không kinh doanh dịch vụ xử lý DLCN, không xử lý DLCN nhạy cảm, < 100.000 chủ thể), báo rõ quyền miễn giảm 5 năm (2026–2030) để người dùng quyết định có tiếp tục lập tự nguyện hay không.

### Bước 2 — Hoàn thiện đầy đủ nội dung `Mẫu số 10`, `Quyết định DPO` và `Bản đồng ý`
Đối chiếu [`references/huong-dan-dpia-mau10.md`](./references/huong-dan-dpia-mau10.md) để rà đủ mọi thành phần bắt buộc:
1. **DPIA đơn sản phẩm hay gộp nhiều sản phẩm:** Nếu cùng 1 pháp nhân vận hành nhiều sản phẩm chung hạ tầng (VD: Web CMS + Mobile App + Portal thanh toán), khai báo từng sản phẩm trong mảng `processing.systems` để sinh bảng Luồng xử lý dữ liệu rõ ràng cho từng sản phẩm trong cùng 1 bộ `Mẫu số 10`.
2. **Đủ 12 mục Phần A mục II của Mẫu 10:** Vai trò ☑/☐, luồng dữ liệu, DLCN cơ bản (Điều 3) vs nhạy cảm (Điều 4), cơ chế đồng ý opt-in (Điều 9–10), lưu trữ, xóa/hủy (Điều 14 & Điều 25 nếu có nhân sự), chuyển giao trong nước (Điều 17 — có/không thu phí), giao dịch sàn dữ liệu, kinh doanh dịch vụ xử lý DLCN, chuyển xuyên biên giới (Điều 20), biện pháp bảo vệ 11.1–11.3 và tự đánh giá tuân thủ.
3. **Đủ 03 khía cạnh Mục III (2.1, 2.2, 2.3) + Ma trận Rủi ro:** Phân tích 5 điểm (khía cạnh, mục tiêu, biện pháp hiện có, hiệu quả, kiến nghị) và lập bảng Ma trận Rủi ro (`R1..Rn`). Nêu rõ quy mô chủ thể so với ngưỡng **>100.000 DLCN cơ bản hoặc >10.000 DLCN nhạy cảm** ở mục `2.3`.
4. **Đủ Phần B Mẫu 10 (Các bên liên quan):** Liệt kê đầy đủ Bên kiểm soát, Bên xử lý (DC/Cloud/Thanh toán/Hóa đơn/CA...) và Bên thứ ba (Cơ quan nhà nước...).
5. **Bản đồng ý đính kèm (`ban-dong-y-xu-ly-dlcn.html`):** Các checkbox opt-in phải phản ánh đúng danh mục DLCN và đối tác thực tế (không đưa checkbox eKYC nếu hệ thống không eKYC; bắt buộc có checkbox cha/mẹ/người giám hộ nếu có trẻ em dưới 16 tuổi).

### Bước 3 — Sinh trọn bộ biểu mẫu HTML chuẩn A4 (Nghị định 30/2020/NĐ-CP)
```bash
# Xuất bộ DPIA (Mẫu 02a, Mẫu 10, QĐ DPO, Bản đồng ý; tự động thêm Mẫu 03a nếu updateTriggerType != initial)
python3 <skill-dir>/scripts/render_a05_html.py --profile a05-profile.json --out ./ho-so-a05 --suite dpia

# Hoặc xuất đồng bộ cả bộ DPIA + DTIA
python3 <skill-dir>/scripts/render_a05_html.py --profile a05-profile.json --out ./ho-so-a05 --suite all
```

### Bước 4 — Xuất PDF bản in & Đính kèm chứng từ pháp lý
- Mở từng tệp `.html` trong Chrome/Edge → `In (Ctrl+P)` → **Khổ A4**, **Lề: Mặc định (Default)** (đã khóa chuẩn NĐ 30/2020: Trên 20mm, Dưới 20mm, Trái 30mm, Phải 15mm), **Tắt Header/Footer** → Lưu PDF.
- Đính kèm bản sao **GCN đăng ký doanh nghiệp**, bản sao **Hợp đồng xử lý/hạ tầng/DPA** (nếu có) và ảnh chụp giao diện consent thực tế (khi đã triển khai UI).

### Bước 5 — Chuyển tiếp rà soát Cross-Border & Kiểm định chéo
- Nếu hệ thống dùng Cloud/SaaS/API/Push/Email nước ngoài → chạy skill `a05-chuyen-du-lieu-nuoc-ngoai`.
- Trước khi ký số/nộp Cục A05 → **luôn chạy skill `a05-kiem-tra-ho-so`** để kiểm tra chéo thời hạn 60 ngày, đủ giấy tờ QĐ 778/QĐ-BCA-A05, sự nhất quán địa chỉ/MST/DPO giữa mọi tệp và chống sót placeholder.

## Quy tắc chống bịa đặt & an toàn hồ sơ
- Tuyệt đối không bịa số ĐKKD, MST, tên/chứng chỉ DPO, hợp đồng đối tác hay biện pháp bảo mật chưa tồn tại.
- Mọi thông tin chưa được người dùng xác nhận phải giữ nguyên `[CẦN DOANH NGHIỆP ĐIỀN - ...]`.
- Nếu chủ thể nộp là **cá nhân** (không phải tổ chức), đổi mẫu thông báo từ `Mẫu số 02a` sang `Mẫu số 02b` (và `Mẫu số 03a` sang `Mẫu số 03b` khi cập nhật) theo Phụ lục NĐ 356/2025/NĐ-CP.
