# SỔ KIỂM KÊ & PHÂN LOẠI DỮ LIỆU CÁ NHÂN (ROPA — DATA MAPPING)

- **Tổ chức / Doanh nghiệp:** `{{organization.nameVi}}` (MST: `{{organization.taxCode}}`)
- **Hệ thống được rà soát:** `{{processing.systemName}}`
- **Ngày rà soát:** `{{documentMeta.documentDate}}`
- **Căn cứ pháp lý:** Luật Bảo vệ dữ liệu cá nhân số `91/2025/QH15`, Nghị định `356/2025/NĐ-CP` và Nghị định xử phạt `330/2026/NĐ-CP`

---

## 1. Xác định Vai trò Pháp lý & Nghĩa vụ Nộp Cục A05

| Hạng mục | Kết quả đánh giá | Căn cứ |
|---|---|---|
| Vai trò xử lý DLCN | `{{processing.role}}` | Điều 21 Luật 91/2025 (`K1` kiểm soát / `K3` bên xử lý) |
| Quy mô ước tính chủ thể | `{{processing.totalEstimatedSubjects}}` tổng / `{{processing.totalEstimatedSensitiveSubjects}}` nhạy cảm | Tự kiểm kê |
| Có xử lý DLCN nhạy cảm / trẻ em? | Có / Không | Khoản 1 Điều 4 NĐ 356 & Điều 24 Luật 91 |
| Miễn trừ DN nhỏ/khởi nghiệp (5 năm) hoặc HKD/siêu nhỏ (vô thời hạn)? | Có / Không *(ghi rõ lý do loại trừ nếu có)* | K2 & K3 Điều 38 Luật 91; Điều 41 NĐ 356 |
| Nghĩa vụ nộp **DPIA (`Mẫu 02a/02b + Mẫu 10`)** | Bắt buộc / Miễn | Hạn **60 ngày** từ ngày xử lý đầu tiên (`Điều 21`) |
| Nghĩa vụ nộp **DTIA (`Mẫu 01a/01b + Mẫu 09`)** | Bắt buộc / Miễn *(lưu ý SME/HKD KHÔNG miễn Điều 20)* | Hạn **60 ngày** (`Điều 20 Luật 91` & `K3 Điều 17 NĐ 356`) |

---

## 2. Bảng Phân loại Dữ liệu Cá nhân (`Điều 3`, `Khoản 1 Điều 4 NĐ 356` & `Điều 24 Luật 91`)

| STT | Bảng / Nguồn dữ liệu | Trường / Cột | Nhóm chủ thể | Phân loại | Căn cứ Điều khoản | Mục đích xử lý | Thời hạn lưu giữ |
|---:|---|---|---|---|---|---|---|
| 1 | `users` | `full_name`, `dob`, `phone` | Khách hàng / Phụ huynh | Cơ bản | Khoản 1, 2, 7 Điều 3 NĐ 356 | Quản lý tài khoản | Suốt thời gian dùng dịch vụ |
| 2 | `student_health` | `height`, `weight`, `allergy` | Học sinh (< 16 tuổi) | **Nhạy cảm + Trẻ em** | Điểm d Khoản 1 Điều 4 NĐ 356 & Điều 24 Luật 91 | Theo dõi sức khỏe học đường | Theo năm học |
| 3 | `payment_transactions` | `bank_ref`, `card_mask` | Phụ huynh / Khách hàng | **Nhạy cảm (kiểm tra phạm vi điểm k)** | Điểm k Khoản 1 Điều 4 NĐ 356 | Đối soát thanh toán & kế toán | 10 năm (Luật Kế toán) |

---

## 3. Sơ đồ Luồng Dữ liệu (Data Flow Diagram)

```mermaid
flowchart LR
  Subject["Chủ thể dữ liệu (Khách hàng / Phụ huynh / Học sinh / Nhân sự)"]
  Consent["Thông báo & Checkbox Đồng ý tách từng mục đích (Đ9 Luật 91, Đ6 NĐ 356)"]
  App["Ứng dụng Web / Mobile (HTTPS TLS 1.2+)"]
  DB["CSDL chính tại Việt Nam (RBAC + Mã hóa)"]
  Cloud["Dịch vụ Cloud / SaaS nước ngoài (nếu có → DTIA Mẫu 09)"]
  Delete["Xóa / Khử nhận dạng trong 20 ngày (30 ngày nếu có bên xử lý — Đ5 NĐ 356)"]

  Subject --> Consent --> App --> DB
  App -. "Nếu có chuyển xuyên biên giới" .-> Cloud
  DB --> Delete
```

---

## 4. Điểm cần Khắc phục Ngay Trước khi Lập Hồ sơ A05
- [ ] Tách checkbox đồng ý opt-in theo từng mục đích độc lập, không tích sẵn và lưu log xác nhận (`Điều 9 Luật 91` & `Điều 6 NĐ 356`).
- [ ] Thiết lập quy trình đáp ứng quyền chủ thể đúng mốc **02 ngày làm việc phản hồi, 10 ngày xem/sửa, 15/20 ngày hạn chế, 20/30 ngày xóa** (`Điều 5 NĐ 356`).
- [ ] Ban hành Quyết định chỉ định DPO đủ chuẩn (`Điều 13 NĐ 356`) **kèm Thỏa thuận trách nhiệm bảo mật DPO (`Khoản 5 Điều 13`)** và lưu hồ sơ chứng minh năng lực DPO.
- [ ] Chốt danh sách dịch vụ Cloud/SaaS nước ngoài và chuyển sang bước `a05-chuyen-du-lieu-nuoc-ngoai`.
