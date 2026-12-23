---
name: a05-kiem-tra-ho-so
description: >-
  Kiểm tra chéo và thẩm định độc lập toàn bộ bộ Hồ sơ Bảo vệ Dữ liệu Cá nhân
  (DPIA — Mẫu 02a/02b, Mẫu 10 Phần A & B, QĐ DPO, Bản đồng ý xử lý DLCN; DTIA —
  Mẫu 01a/01b, Mẫu 09, Phụ lục DPA; Cập nhật Mẫu 03a/03b) trước khi nộp Cục A05
  (Bộ Công an) theo Luật 91/2025/QH15, Nghị định 356/2025/NĐ-CP, Quyết định
  778/QĐ-BCA-A05 (09/02/2026) và Nghị định xử phạt 330/2026/NĐ-CP (19/08/2026).
  Tự động kiểm tra đủ giấy tờ QĐ 778 (gồm chứng minh năng lực & Thỏa thuận bảo mật
  DPO K5 Đ13), chuẩn DPO nội bộ/thuê ngoài Đ13–16, SLA quyền chủ thể Đ5, hạn 60/10
  ngày & 6 tháng, nhất quán tên/MST/ĐKKD/địa chỉ/NĐD/DPO, chống sót dữ liệu mẫu.
---

# A05 Kiểm tra Hồ sơ — Thẩm định Chéo trước khi nộp Cục A05 (Bước 4/4)

## Tệp tham chiếu, biểu mẫu & công cụ đi kèm
- **[`references/checklist-tham-dinh-a05-qd778.md`](./references/checklist-tham-dinh-a05-qd778.md)** — Bảng kiểm đầy đủ theo QĐ `778/QĐ-BCA-A05`, bảng mốc thời hạn bắt buộc (`60 ngày`, `10 ngày`, `06 tháng`, `02 ngày LV / 10 / 15 / 20 / 30 ngày Điều 5`, `72 giờ Mẫu 08`, `15 ngày thẩm định không tính lễ/Tết`, `30 ngày bổ sung`), bảng chế tài **`Nghị định 330/2026/NĐ-CP`** và địa chỉ/kênh nộp chính thức. **Đọc trước khi thẩm định.**
- **[`templates/bao-cao-ra-soat-ho-so-a05.template.md`](./templates/bao-cao-ra-soat-ho-so-a05.template.md)** — Mẫu Báo cáo Thẩm định chéo trước nộp Cục A05 (`PASS / WARN / FAIL`).
- **[`scripts/validate_a05_dossier.py`](./scripts/validate_a05_dossier.py)** — Script Python (stdlib thuần) tự động kiểm định `a05-profile.json` và toàn bộ thư mục HTML đã xuất.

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
- Đầy đủ thông tin pháp nhân, Phần B các bên liên quan, **0 placeholder** (`[CẦN DOANH NGHIỆP ĐIỀN]`, `[TODO]`, `[TBD]`, `[...]`, `{{...}}`) và **0 dấu vết dữ liệu ví dụ (`SAMPLE-LEFTOVER`: `example.vn` / `example.com`)**;
- Đủ chuẩn DPO theo **Điều 13–16 NĐ 356**:
  - *Nội bộ:* Cao đẳng+, ≥ 2 năm kể từ tốt nghiệp, đã đào tạo, **đã ký Thỏa thuận bảo mật K5 Điều 13** (phạt 10–20tr theo Đ57 NĐ 330/2026 nếu thiếu!), và có **giấy tờ chứng minh năng lực DPO**;
  - *Thuê ngoài:* Cá nhân ≥ 3 năm chuyên sâu (`Điều 15`) hoặc tổ chức ≥ 3 nhân sự đạt chuẩn (`Điều 16`);
- Chính xác mốc thời hạn: **60 ngày** khi nộp lần đầu (`initial`), **10 ngày** tính từ `changeEventDate` khi cập nhật đột xuất (`urgent_10d`), và chu kỳ **06 tháng** khi cập nhật định kỳ (`periodic_6m`) — không báo lỗi oan hạn 60 ngày khi nộp `Mẫu 03a`!;
- Phân tách đúng miễn trừ `K2 Điều 38` (DN nhỏ/khởi nghiệp — 5 năm) vs `K3 Điều 38` (HKD/DN siêu nhỏ — vô thời hạn) và cảnh báo **KHÔNG miễn DTIA (`Điều 20`)**;
- Kiểm tra nhất quán chéo (`html.unescape`) **6 trường cốt lõi** (`nameVi`, `taxCode`, `businessLicenseNo`, `headquartersAddress`, `legalRepresentative.fullName`, `dpo.email`) trên toàn bộ tệp HTML đã xuất.

### Bước 2 — Thẩm định Chống Ảo Giác & Đối chiếu thực tế (Adversarial Review)
Đối chiếu [`references/checklist-tham-dinh-a05-qd778.md`](./references/checklist-tham-dinh-a05-qd778.md) và **hỏi xác nhận lại người dùng**:
1. **Chống khai khống (`Điều 55 NĐ 330/2026`: phạt 50–100tr + buộc dừng xử lý):** Rà từng biện pháp trong Mục II.11 `Mẫu 10` (MFA, DR, WAF, SIEM, mã hóa, pentest). Hạng mục chưa có thật trên production phải chuyển sang mục *"Kế hoạch tăng cường"*.
2. **Đúng trích dẫn pháp luật 2026:** DLCN nhạy cảm là **`Khoản 1 điểm a–m Điều 4 NĐ 356`** (không ghi `Điều 4.4..4.12`); trẻ em là **`Điều 24 Luật 91`** (công bố đời sống riêng tư trẻ đủ 7 tuổi cần đồng ý của CẢ trẻ VÀ cha/mẹ); xóa/hủy chung là **`Điều 14 Luật 91`** + SLA **`Điều 5 NĐ 356`** (`02 ngày làm việc / 10 ngày / 15–20 ngày / 20–30 ngày xóa`); tuyển dụng/NLĐ là **`Điều 25 Luật 91`**; AI/Big Data/Cloud là **`Điều 29 Luật 91`**.
3. **Đủ bộ hồ sơ giấy & số theo QĐ `778/QĐ-BCA-A05`:** Xác nhận bản sao **giấy tờ chứng minh năng lực DPO**, **Thỏa thuận bảo mật DPO (K5 Đ13)**, **Hợp đồng/DPA đủ 07 điều khoản Điều 17 NĐ 356** (cho từng bên nhận nước ngoài), và thể thức A4 NĐ 30/2020 + đúng thẩm quyền ký.

### Bước 3 — Xuất Báo cáo Thẩm định (`PASS / WARN / FAIL`)
Tổng hợp kết quả theo [`templates/bao-cao-ra-soat-ho-so-a05.template.md`](./templates/bao-cao-ra-soat-ho-so-a05.template.md): còn **FAIL** → **CHƯA ĐƯỢC NỘP**; chỉ còn **WARN** → trình DPO/Pháp chế chốt; **PASS** → đóng gói và nộp hồ sơ.

### Bước 4 — Hướng dẫn nộp hồ sơ & Hậu kiểm
1. Nộp trực tuyến qua **Cổng DVC Bộ Công an** (`dichvucong.bocongan.gov.vn`) / **Cổng thông tin quốc gia về BVDLCN** (`baovedlcn.gov.vn`), hoặc nộp trực tiếp/bưu chính tới **Cục A05 — Bộ Công an**.
2. Theo dõi thẩm định trong **15 ngày (không tính ngày nghỉ lễ, Tết)**; bổ sung trong **30 ngày** nếu có yêu cầu.
3. Lưu **01 bộ bản gốc** tại trụ sở, đặt lịch rà soát định kỳ **06 tháng**, cập nhật đột xuất **10 ngày** và sẵn sàng quy trình sự cố **72 giờ theo `Mẫu số 08`** (`Điều 28–29 NĐ 356`).

## Quy tắc bảo mật
- Tuyệt đối không commit `a05-profile.json`, bản sao ĐKKD, QĐ DPO hay thư mục hồ sơ chứa thông tin thật lên kho Git công khai.
