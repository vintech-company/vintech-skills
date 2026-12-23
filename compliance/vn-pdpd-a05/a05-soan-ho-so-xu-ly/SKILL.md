---
name: a05-soan-ho-so-xu-ly
description: >-
  Soạn thảo trọn bộ Hồ sơ Đánh giá tác động xử lý dữ liệu cá nhân (DPIA) nộp
  Cục A05 (Bộ Công an) theo Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15 (Điều 4, 8,
  9, 10, 14, 17, 19, 21, 22, 23, 24, 25, 29, 33, 38), Nghị định 356/2025/NĐ-CP
  (Điều 3–6, 13–16, 19–20, 28–29, 41), Quyết định 778/QĐ-BCA-A05 (09/02/2026) và
  Nghị định xử phạt 330/2026/NĐ-CP (19/08/2026). Hỗ trợ DPIA đơn sản phẩm hoặc
  gộp nhiều sản phẩm cùng pháp nhân; bắt buộc đối chiếu hệ thống & hỏi xác nhận
  (cấm ảo giác / cấm khai khống — phạt 50–100tr theo Đ55 NĐ 330/2026). Xuất trọn
  bộ biểu mẫu HTML chuẩn A4 NĐ 30/2020: Mẫu 02a, Mẫu 10 (đủ Phần A & B), QĐ DPO
  (kèm Thỏa thuận bảo mật K5 Đ13), Bản đồng ý tách mục đích và Mẫu 03a cập nhật.
---

# A05 Soạn Hồ sơ Xử lý (DPIA) — Mẫu 02a, Mẫu 10, QĐ DPO & Bản đồng ý (Bước 2/4)

## Tệp tham chiếu, biểu mẫu & công cụ đi kèm
- **[`references/huong-dan-dpia-mau10.md`](./references/huong-dan-dpia-mau10.md)** — Hướng dẫn đầy đủ thành phần hồ sơ QĐ `778/QĐ-BCA-A05`, `Mẫu 02a`, `Mẫu 10` (Phần A + Phần B + AI/Big Data/Cloud + SLA quyền chủ thể Điều 5), chuẩn DPO nội bộ/thuê ngoài (`Điều 13–16 NĐ 356`), `Mẫu 03a`, `Mẫu 08` (sự cố 72h) và mức phạt `NĐ 330/2026/NĐ-CP`. **Đọc trước khi soạn nội dung.**
- **[`templates/mau-02a-thong-bao-dpia-to-chuc.html`](./templates/mau-02a-thong-bao-dpia-to-chuc.html)** — Mẫu số 02a: Thông báo gửi hồ sơ ĐGTĐ xử lý DLCN (tổ chức) chuẩn A4 NĐ 30/2020.
- **[`templates/mau-10-bao-cao-dpia.html`](./templates/mau-10-bao-cao-dpia.html)** — Mẫu số 10: **Báo cáo đánh giá tác động xử lý DLCN** đầy đủ **Phần A** (I. Thông tin chung & DPO nội bộ/thuê ngoài; II. 12 mục hoạt động xử lý + SLA quyền chủ thể Điều 5 + AI/Big Data/Cloud Điều 29 + bảng luồng từng sản phẩm; III. Đánh giá tác động 2.1/2.2/2.3 + Ma trận Rủi ro; IV. Phụ lục), **Phần B** (Các bên liên quan) và **Bảng Từ viết tắt**.
- **[`templates/quyet-dinh-phan-cong-dpo.html`](./templates/quyet-dinh-phan-cong-dpo.html)** — Quyết định chỉ định DPO theo `Điều 33 Luật 91` & `Điều 13–14 NĐ 356` (gồm cam kết ký Thỏa thuận bảo mật K5 Đ13, đào tạo bồi dưỡng K6 Đ13, thông báo sự cố `Mẫu 08` trong 72h).
- **[`templates/ban-dong-y-xu-ly-dlcn.html`](./templates/ban-dong-y-xu-ly-dlcn.html)** — Biểu mẫu Bản đồng ý xử lý DLCN đính kèm (checkbox tách theo từng mục đích độc lập theo `K4 Điều 9 Luật 91` & `Điều 6 NĐ 356`, mốc SLA `Điều 5 NĐ 356`, bảo vệ trẻ em `Điều 24 Luật 91`).
- **[`templates/mau-03a-thong-bao-cap-nhat.html`](./templates/mau-03a-thong-bao-cap-nhat.html)** — Mẫu số 03a: Thông báo cập nhật hồ sơ (có Số/Ngày hồ sơ trước, chọn loại DPIA/DTIA, bảng so sánh Nội dung cũ → Nội dung mới).
- **[`scripts/render_a05_html.py`](./scripts/render_a05_html.py)** — Script Python (stdlib thuần) render toàn bộ biểu mẫu HTML (không tự bịa fallback; tách riêng 01 tệp DPA cho từng bên nhận nước ngoài).

## Quy trình thực hiện 05 bước

### Bước 1 — Nạp `a05-profile.json` & Chọn Chế độ điền thông tin (Option 1 vs Option 2)
- Nếu chưa có `a05-profile.json`, **bắt buộc khởi tạo từ `a05-ra-soat-du-lieu/templates/a05-profile.blank.json`** (tuyệt đối không copy dữ liệu mẫu từ `a05-profile.sample.json` để tránh sót số liệu giả!).
- Khám phá thực tế codebase/hệ thống trước, tự điền trước toàn bộ phần nội dung kỹ thuật, rồi **cho người dùng chọn 01 trong 02 chế độ** (xem `a05-ra-soat-du-lieu/references/kich-ban-phong-van-a05.md`):
  - **Option 1 (Điền nội dung trước, để trống thông tin pháp nhân/cá nhân điền tay):** Giữ nguyên `[CẦN DOANH NGHIỆP ĐIỀN - ...]`, xuất phiếu `phieu-can-tu-dien.md` bằng `interview_a05_profile.py --mode manual-checklist` và xuất sẵn bản HTML dự thảo (tô vàng các ô cần điền tay trên máy).
  - **Option 2 (Phỏng vấn từng vòng 3–5 câu/lượt):** Chạy `interview_a05_profile.py --mode next-round --batch-size 5` để hỏi từng vòng ngắn (Pháp nhân → DPO → Mốc ngày/Quy mô → Hạ tầng thực tế → Đối tác Phần B → Tài liệu đính kèm) và điền trực tiếp vào `a05-profile.json` đến khi sạch `0` chỗ trống.
- **Cảnh báo chế tài (`Điều 55 NĐ 330/2026/NĐ-CP`, hiệu lực `19/08/2026`):** Khai sai / làm giả số liệu trong DPIA bị phạt **50–100 triệu đồng** và **buộc dừng xử lý DLCN**. Mọi biện pháp chưa có thật trên production (VD: MFA, DR, pentest) phải ghi rõ vào `processing.notImplementedYetOrPlanned`.
- **Kiểm tra vai trò & miễn trừ:**
  - Nếu là **Bên xử lý DLCN thuần túy (`K3 Điều 21 Luật 91`)**: lập & lưu giữ hồ sơ theo thỏa thuận hợp đồng với Bên kiểm soát và phối hợp cung cấp thông tin (không bắt buộc tự nộp như Bên kiểm soát).
  - Nếu là **DN nhỏ/khởi nghiệp (`K2 Điều 38` — 5 năm)** hoặc **Hộ kinh doanh / DN siêu nhỏ (`K3 Điều 38` — vô thời hạn)** và KHÔNG dính 03 tiêu chí loại trừ → báo rõ quyền miễn DPIA/DPO (nhưng nhấn mạnh **KHÔNG miễn DTIA Điều 20**).

### Bước 2 — Hoàn thiện đầy đủ nội dung `Mẫu 10`, `QĐ DPO` và `Bản đồng ý`
Đối chiếu [`references/huong-dan-dpia-mau10.md`](./references/huong-dan-dpia-mau10.md) để bảo đảm đủ mọi nội dung bắt buộc:
1. **DPIA đơn sản phẩm hoặc gộp nhiều sản phẩm:** Khai báo mảng `processing.systems` để sinh bảng Luồng dữ liệu riêng cho từng sản phẩm cùng pháp nhân.
2. **Đủ 12 mục Phần A mục II + SLA Điều 5 + AI/Big Data Điều 29:** Đúng viện dẫn `Điều 3` (cơ bản), `Khoản 1 điểm a–m Điều 4` (nhạy cảm), `Điều 24` (trẻ em <16 tuổi; trẻ đủ 7 tuổi trở lên), `Điều 25` (tuyển dụng/NLĐ), mốc thực hiện quyền chủ thể (`02 ngày làm việc phản hồi, 10 ngày xem/sửa, 15/20 ngày hạn chế, 20 ngày tự xóa / 30 ngày nếu có bên xử lý`).
3. **Đủ chuẩn DPO (`Điều 13–16 NĐ 356`):**
   - *Nội bộ:* Cao đẳng+, **≥ 02 năm kinh nghiệm kể từ ngày tốt nghiệp** (8 nhóm ngành, gồm cả quản lý nhân sự/tổ chức cán bộ), đã đào tạo bồi dưỡng, **đã ký Thỏa thuận bảo mật (K5 Đ13 — phạt 10–20tr theo Đ57 NĐ 330/2026 nếu thiếu)**, có bản sao giấy tờ chứng minh năng lực.
   - *Thuê ngoài:* Cá nhân ≥ 03 năm kinh nghiệm từ tốt nghiệp & đào tạo chuyên sâu (`Điều 15`), hoặc tổ chức có tối thiểu 03 nhân sự đạt chuẩn (`Điều 16`).
4. **Đủ 03 khía cạnh Mục III (`2.1`, `2.2`, `2.3` với ngưỡng >100.000 cơ bản / >10.000 nhạy cảm) + Ma trận Rủi ro + Phần B các bên liên quan.**
5. **Bản đồng ý đính kèm (`ban-dong-y-xu-ly-dlcn.html`):** Các ô checkbox opt-in phải tách riêng theo từng mục đích độc lập (`K4 Điều 9 Luật 91` & `Điều 6 NĐ 356`), mặc định không tích sẵn.

### Bước 3 — Sinh trọn bộ biểu mẫu HTML chuẩn A4 (Nghị định 30/2020/NĐ-CP)
```bash
# Xuất bộ DPIA (Mẫu 02a, Mẫu 10, QĐ DPO, Bản đồng ý; tự thêm Mẫu 03a khi updateTriggerType != initial)
python3 <skill-dir>/scripts/render_a05_html.py --profile a05-profile.json --out ./ho-so-a05 --suite dpia

# Hoặc xuất đồng bộ cả bộ DPIA + DTIA
python3 <skill-dir>/scripts/render_a05_html.py --profile a05-profile.json --out ./ho-so-a05 --suite all
```

### Bước 4 — Xuất PDF bản in & Chuẩn bị giấy tờ đính kèm (QĐ `778/QĐ-BCA-A05`)
- Mở từng tệp `.html` trong Chrome/Edge → `In (Ctrl+P)` → **Khổ A4**, **Lề: Mặc định**, **Tắt Header/Footer trình duyệt** → Lưu PDF (đã khóa lề NĐ 30/2020 `20/15/20/30mm` và đánh số trang từ trang 2).
- Kèm theo bản sao **QĐ chỉ định DPO**, **Giấy tờ chứng minh năng lực DPO** (bằng cấp, chứng nhận đào tạo, xác nhận thâm niên), **Thỏa thuận bảo mật DPO**, **Hợp đồng xử lý DLCN (DPA)** nếu có, và bản sao **GCNĐKDN** / chính sách nội bộ.

### Bước 5 — Chuyển tiếp sang DTIA & Kiểm định chéo
- Chạy `a05-chuyen-du-lieu-nuoc-ngoai` để xác minh chắc chắn không bỏ sót Cloud/SaaS/Push/Email/AI nước ngoài.
- Trước khi ký số/nộp Cục A05 → **luôn chạy `a05-kiem-tra-ho-so`** để kiểm định chéo toàn bộ hồ sơ.

## Quy tắc chống bịa đặt & an toàn hồ sơ
- Trường hợp chủ thể nộp là **cá nhân**, đổi `Mẫu 02a` sang `Mẫu 02b` (và `Mẫu 03a` sang `Mẫu 03b` khi cập nhật) theo Phụ lục NĐ 356/2025/NĐ-CP.
- Tuyệt đối không commit `a05-profile.json` thật hay thư mục `./ho-so-a05` lên kho Git công khai.
