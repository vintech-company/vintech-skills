# SỔ KIỂM KÊ & PHÂN LOẠI DỮ LIỆU CÁ NHÂN (ROPA — DATA MAPPING)

- **Tổ chức / Doanh nghiệp:** `{{organization.nameVi}}` (MST: `{{organization.taxCode}}`)
- **Hệ thống được rà soát:** `{{processing.systemName}}`
- **Ngày rà soát:** `{{documentMeta.documentDate}}`
- **Căn cứ pháp lý:** Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 & Nghị định 356/2025/NĐ-CP

---

## 1. Xác định Vai trò Pháp lý & Nghĩa vụ Nộp Cục A05

| Hạng mục | Kết quả đánh giá | Căn cứ |
|---|---|---|
| Vai trò xử lý DLCN | `{{processing.role}}` | Luật 91/2025/QH15 |
| Quy mô ước tính chủ thể | `{{processing.totalEstimatedSubjects}}` chủ thể | Tự kiểm kê |
| Có xử lý DLCN nhạy cảm / trẻ em? | Có / Không | Điều 4 NĐ 356/2025 |
| Thuộc diện miễn giảm 5 năm (DN nhỏ/khởi nghiệp)? | Có / Không *(ghi rõ lý do loại trừ nếu có)* | Điều 41 NĐ 356/2025 |
| Nghĩa vụ nộp **DPIA (`Mẫu 02a + Mẫu 10`)** | Bắt buộc / Miễn | Hạn **60 ngày** từ ngày xử lý đầu tiên |
| Nghĩa vụ nộp **DTIA (`Mẫu 01a + Mẫu 09`)** | Bắt buộc / Miễn (K6 Điều 20 Luật 91) | Hạn **60 ngày** từ ngày chuyển đầu tiên |

---

## 2. Bảng Phân loại Dữ liệu Cá nhân (Điều 3 & Điều 4 NĐ 356/2025/NĐ-CP)

| STT | Bảng / Nguồn dữ liệu | Trường / Cột | Nhóm chủ thể | Phân loại (Cơ bản / Nhạy cảm) | Căn cứ Điều khoản | Mục đích xử lý | Thời hạn lưu giữ |
|---:|---|---|---|---|---|---|---|
| 1 | `users` | `full_name`, `dob`, `phone` | Khách hàng / Phụ huynh | Cơ bản | Điều 3.1, 3.2, 3.7 | Quản lý tài khoản | Suốt thời gian dùng dịch vụ |
| 2 | `student_health` | `height`, `weight`, `allergy` | Học sinh (< 16 tuổi) | **Nhạy cảm** | Điều 4.4, 4.12 | Theo dõi sức khỏe học đường | Theo năm học |
| 3 | `invoices` | `amount`, `bank_ref`, `qr_code` | Phụ huynh / Học sinh | **Nhạy cảm** | Điều 4.10 | Thu học phí & kế toán | 10 năm (Luật Kế toán) |

---

## 3. Sơ đồ Luồng Dữ liệu (Data Flow Diagram)

```mermaid
flowchart LR
  Subject["Chủ thể dữ liệu (Phụ huynh / Học sinh / Nhân sự)"]
  Consent["Thông báo & Checkbox Đồng ý chủ động"]
  App["Ứng dụng Web / Mobile (HTTPS TLS 1.3)"]
  DB["CSDL chính tại Việt Nam (RBAC + Mã hóa)"]
  Cloud["Dịch vụ Cloud / SaaS nước ngoài (nếu có → DTIA Mẫu 09)"]
  Delete["Xóa / Ẩn danh khi hết hạn hoặc theo yêu cầu"]

  Subject --> Consent --> App --> DB
  App -. "Nếu có chuyển xuyên biên giới" .-> Cloud
  DB --> Delete
```

---

## 4. Điểm cần Khắc phục Ngay Trước khi Lập Hồ sơ A05
- [ ] Bổ sung cơ chế thu thập & lưu vết đồng ý (consent log) cho mọi điểm thu thập DLCN.
- [ ] Rà soát ẩn bớt trường nhạy cảm (ảnh CCCD, sức khỏe, tài chính) và áp dụng phân quyền tối thiểu.
- [ ] Ký Quyết định phân công DPO đủ chuẩn (Cao đẳng+, ≥ 2 năm kinh nghiệm, đào tạo chuyên môn).
- [ ] Chốt danh sách dịch vụ Cloud/SaaS nước ngoài và chuyển sang bước `a05-chuyen-du-lieu-nuoc-ngoai`.
