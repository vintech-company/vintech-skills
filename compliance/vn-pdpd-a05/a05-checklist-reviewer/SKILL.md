---
name: a05-checklist-reviewer
description: >-
  Kiểm tra chéo và thẩm định độc lập toàn bộ bộ Hồ sơ Bảo vệ Dữ liệu Cá nhân
  (DPIA — Mẫu 02a, Mẫu 10 Phần A & B, QĐ DPO, Bản đồng ý xử lý DLCN; DTIA — Mẫu 01a,
  Mẫu 09, Phụ lục DPA; Cập nhật Mẫu 03a) trước khi nộp Cục A05 (Bộ Công an) theo
  Luật 91/2025/QH15 (Điều 9, 10, 14, 17, 19, 20, 21, 22, 23, 25, 38), Nghị định
  356/2025/NĐ-CP và Quyết định 778/QĐ-BCA-A05 (09/02/2026). Tự động kiểm tra đủ
  giấy tờ, năng lực DPO, hạn 60 ngày / 10 ngày / 6 tháng, nhất quán địa chỉ/MST/DPO
  giữa các tệp, chống sót placeholder và phát hiện khai khống/biểu mẫu cũ NĐ 13/2023.
---

# A05 Checklist Reviewer — Kiểm tra Chéo & Thẩm định Hồ sơ trước khi nộp Cục A05 (Bước 4/4)

## Tệp tham chiếu, biểu mẫu & công cụ đi kèm
- **[`references/checklist-tham-dinh-a05-qd778.md`](./references/checklist-tham-dinh-a05-qd778.md)** — Bảng kiểm đầy đủ theo Quyết định `778/QĐ-BCA-A05`, bảng mốc thời hạn bắt buộc (`60 ngày`, `10 ngày`, `06 tháng`, `72 giờ`, `15 ngày`, `30 ngày`), danh sách lỗi hay bị Cục A05 yêu cầu bổ sung và hướng dẫn kênh nộp chính thức. **Đọc trước khi thẩm định.**
- **[`templates/bao-cao-ra-soat-ho-so-a05.template.md`](./templates/bao-cao-ra-soat-ho-so-a05.template.md)** — Mẫu Báo cáo Thẩm định chéo trước nộp Cục A05 (`PASS / WARN / FAIL`, bảng thời hạn và danh sách việc cần xử lý).
- **[`scripts/validate_a05_dossier.py`](./scripts/validate_a05_dossier.py)** — Script Python (stdlib thuần) tự động kiểm định `a05-profile.json` và toàn bộ thư mục HTML đã xuất (bao gồm kiểm tra nhất quán chéo MST/địa chỉ/DPO giữa các tệp).

## Quy trình thẩm định độc lập 04 bước

### Bước 1 — Chạy kiểm định tự động bằng `validate_a05_dossier.py`
```bash
python3 <skill-dir>/scripts/validate_a05_dossier.py \
  --profile a05-profile.json \
  --dossier ./ho-so-a05 \
  --out bao-cao-ra-soat-a05.md
```
Script trả về mã thoát `0` khi đạt (`0 FAIL`) và `1` nếu còn lỗi chặn (`FAIL`), kiểm tra tự động:
- Căn cứ pháp lý đúng Luật `91/2025/QH15` + NĐ `356/2025/NĐ-CP` (cảnh báo nếu lẫn NĐ `13/2023`);
- Đầy đủ thông tin pháp nhân, Phần B các bên liên quan, và **0 placeholder** `[CẦN DOANH NGHIỆP ĐIỀN...]` / `{{...}}`;
- Năng lực DPO đạt đủ 03 tiêu chuẩn NĐ 356/2025 (Cao đẳng+, ≥ 2 năm kinh nghiệm, đã đào tạo chuyên môn) hoặc có hợp đồng DPO ngoài;
- Chính xác mốc **60 ngày** cho DPIA (Điều 21 Luật 91) và DTIA (Điều 20 Luật 91), cũng như **10 ngày / 06 tháng** cập nhật (Điều 22 Luật 91 & Điều 20 NĐ 356);
- Đủ tệp HTML bắt buộc (`Mẫu 02a`, `Mẫu 10`, `QĐ DPO`, `Bản đồng ý xử lý DLCN`, và `Mẫu 01a`/`Mẫu 09` nếu có chuyển xuyên biên giới, `Mẫu 03a` nếu cập nhật);
- **Kiểm tra nhất quán chéo:** MST, tên công ty, địa chỉ trụ sở và email DPO có xuất hiện nhất quán trên các biểu mẫu đã xuất hay bị lệch (rất hay gặp giữa `Mẫu 02a` và `Bản đồng ý`!).

### Bước 2 — Thẩm định Chống Ảo Giác & Đối chiếu thực tế (Adversarial Review)
Đối chiếu [`references/checklist-tham-dinh-a05-qd778.md`](./references/checklist-tham-dinh-a05-qd778.md) và **hỏi xác nhận lại người dùng** đối với các điểm rủi ro pháp lý nghiêm trọng nhất:
1. **Chống khai khống kỹ thuật (Zero-Hallucination Audit):** Rà từng biện pháp trong `Mẫu 10` mục II.11 (MFA, DR, WAF, SIEM, mã hóa at-rest, pentest, quy trình xóa 30 ngày, trực sự cố 72 giờ). Biện pháp nào thực tế chưa có trên production **phải chuyển sang mục "Kế hoạch tăng cường"**, tuyệt đối không kê khai như đã vận hành!
2. **Nhất quán giữa bộ hồ sơ giấy & bản số:** Đối chiếu tên doanh nghiệp, MST, số ĐKKD, địa chỉ trụ sở/giao dịch, người đại diện pháp luật và DPO giữa bản sao GCNĐKDN và toàn bộ tệp PDF.
3. **Đúng số điều luật 2026:** Kiểm tra không trích nhầm số điều (VD: đồng ý = Điều 9, rút đồng ý = Điều 10, xóa/hủy = Điều 14, chuyển giao = Điều 17, xử lý không cần đồng ý = Điều 19, DTIA = Điều 20, DPIA = Điều 21, cập nhật = Điều 22, sự cố 72 giờ = Điều 23, tuyển dụng/nhân sự = Điều 25, miễn giảm DN nhỏ = Điều 38 Luật 91/2025/QH15 & Điều 41 NĐ 356/2025/NĐ-CP).
4. **Dữ liệu trẻ em & DLCN nhạy cảm:** Nếu có dữ liệu học sinh dưới 16 tuổi hoặc sức khỏe/tài chính/ảnh CCCD, kiểm tra cơ chế đồng ý của cha/mẹ/người giám hộ và mục đánh giá `2.3` (ngưỡng >100.000 DLCN cơ bản hoặc >10.000 DLCN nhạy cảm).
5. **Thể thức Nghị định 30/2020/NĐ-CP & Thẩm quyền ký:** Kiểm tra bản PDF không vỡ bảng, không tách chữ ký sang trang trắng, đúng lề A4 (`20/20/30/15mm`), đúng người đại diện pháp luật ký (hoặc kèm Giấy ủy quyền hợp lệ) và đóng dấu/ký số.

### Bước 3 — Xuất Báo cáo Thẩm định (`PASS / WARN / FAIL`)
Tổng hợp kết quả theo [`templates/bao-cao-ra-soat-ho-so-a05.template.md`](./templates/bao-cao-ra-soat-ho-so-a05.template.md):
- Còn **FAIL** → **CHƯA ĐƯỢC NỘP**, ghi rõ từng lỗi chặn và cách sửa cụ thể.
- Chỉ còn **WARN** → trình DPO/Pháp chế xác nhận trước khi ký.
- **PASS** → chuyển bước đóng gói và nộp hồ sơ.

### Bước 4 — Hướng dẫn nộp hồ sơ & Lưu trữ hậu kiểm
1. Nộp qua **Cổng Dịch vụ công Bộ Công an** (`dichvucong.bocongan.gov.vn`) / **Cổng thông tin quốc gia về BVDLCN** (`baovedlcn.gov.vn`), hoặc nộp trực tiếp / bưu chính tới **Cục A05 — Bộ Công an**.
2. Theo dõi phản hồi thẩm định trong **15 ngày**; nếu có yêu cầu hoàn thiện thì bổ sung trong thời hạn **30 ngày**.
3. Lưu **01 bộ bản gốc** tại trụ sở kèm biên nhận nộp hồ sơ.
4. Đặt lịch rà soát định kỳ **06 tháng/lần**, cập nhật đột xuất **10 ngày** khi có biến động và quy trình thông báo sự cố **72 giờ** (Điều 23 Luật 91/2025/QH15).

## Quy tắc bảo mật trước & sau rà soát
- Tuyệt đối không commit `a05-profile.json`, bản sao ĐKKD, QĐ DPO hay thư mục hồ sơ chứa thông tin thật lên kho Git công khai.
- Kiểm tra cảnh báo chuỗi 12 chữ số dạng CCCD từ script để tránh đính kèm nhầm dữ liệu cá nhân thật không cần thiết.
