# BÁO CÁO KIỂM TOÁN CÁCH LY DỮ LIỆU ĐA KHÁCH HÀNG & BẢO MẬT SAAS

> **Cảnh báo bảo mật tài liệu:** Báo cáo này có thể mô tả các lỗ hổng kỹ thuật chưa được vá. Chỉ lưu hành nội bộ trong nhóm Kỹ thuật/Bảo mật/Quản lý sản phẩm có thẩm quyền. **Tuyệt đối không** đưa dữ liệu cá nhân thật của khách hàng, token, mật khẩu hoặc chuỗi kết nối DB vào tài liệu này.

---

## Thông tin Hành chính & Kết luận Cổng phát hành

| Trường thông tin | Nội dung |
| :--- | :--- |
| **Tên sản phẩm / Hệ thống** | `[Tên sản phẩm — ví dụ: VSchool 3 / MamNon Internal]` |
| **Kho mã nguồn & Commit/Branch** | `[Tên repo] @ [branch / commit SHA]` |
| **Ngày thực hiện kiểm toán** | `[YYYY-MM-DD]` |
| **Người thực hiện / Nhóm kiểm toán** | `[Họ tên / Bộ phận]` |
| **Mô hình Multi-Tenancy** | `[Shared DB Shared Schema / Schema-per-Tenant / DB-per-Tenant]` |
| **Khóa định danh Tenant** | `[school_id / tenant_id / org_id / ...]` |
| **Ngăn xếp công nghệ** | `[Java Spring Boot / Node TS Prisma / Python SQLAlchemy / PostgreSQL / Redis / S3-MinIO]` |
| **KẾT LUẬN CỔNG PHÁT HÀNH** | `[ ] PASS` / `[ ] CONDITIONAL WARN` / `[ ] FAIL (BLOCKER)` |

---

## 1. Tóm tắt Điều hành (Executive Summary)

### 1.1. Tổng hợp Số lượng Phát hiện (Đã xác minh thủ công trong mã nguồn)

| Mức độ nghiêm trọng | Số lượng xác minh (`VERIFIED_IN_CODE`) | Tác động chính | Trạng thái Cổng phát hành |
| :--- | :---: | :--- | :--- |
| **CRITICAL** | `0` | Đọc/ghi/xóa/xuất toàn bộ dữ liệu chéo tenant không cần điều kiện đặc biệt | `FAIL (Blocker)` nếu > 0 |
| **HIGH** | `0` | IDOR theo ID, spoofing header/param, rò rỉ Redis/S3/Export chéo tenant | `FAIL (Blocker)` nếu > 0 |
| **MEDIUM** | `0` | Thiếu phòng vệ chiều sâu (PostgreSQL RLS, FK tổng hợp, Cron context, CI tests) | `WARN` (SLA 7–14 ngày) |
| **LOW / INFO** | `0` | Rò rỉ trạng thái 403 vs 404, chuẩn hóa logging/audit trail | `WARN` (SLA 30 ngày) |

### 1.2. Đánh giá Rủi ro Nghiệp vụ & Pháp lý Việt Nam
- **Phạm vi dữ liệu nhạy cảm bị ảnh hưởng (nếu xảy ra khai thác):** `[Nêu rõ: hồ sơ học sinh <16 tuổi (Điều 24 Luật 91/2025/QH15), dữ liệu sức khỏe/dinh dưỡng (Điểm d K1 Đ4 NĐ 356), hóa đơn/thanh toán/ngân hàng (Điểm k K1 Đ4 NĐ 356), thông tin phụ huynh/giáo viên...]`
- **Rủi ro tuân thủ:** `[Đánh giá rủi ro kích hoạt nghĩa vụ thông báo sự cố 72 giờ tới Cục A05 theo Điều 23 Luật 91/2025/QH15 và mức phạt theo Nghị định 330/2026/NĐ-CP nếu để rò rỉ dữ liệu chéo khách hàng.]`
- **Tóm tắt khuyến nghị hàng đầu (Top 3 hành động ưu tiên):**
  1. `[Hành động P0 #1]`
  2. `[Hành động P0 #2]`
  3. `[Hành động P1 #3]`

---

## 2. Hiện trạng Kiến trúc Đa khách hàng (`VERIFIED_IN_CODE` vs `UNKNOWN`)

| Thành phần kiến trúc | Trạng thái xác minh | Mô tả thực tế & Tệp bằng chứng (`file:line`) | Nhận xét rủi ro |
| :--- | :---: | :--- | :--- |
| **Nguồn xác định Tenant (Auth/JWT)** | `VERIFIED_IN_CODE` / `UNKNOWN` | `[Ví dụ: JwtAuthFilter.java:45 trích xuất claim schoolId]` | `[Đạt / Nguy cơ]` |
| **Truyền ngữ cảnh (ThreadLocal / ALS)** | `VERIFIED_IN_CODE` / `UNKNOWN` | `[Có/không có TenantContext.clear() trong finally]` | `[Đạt / Nguy cơ]` |
| **Tầng ORM & Repository** | `VERIFIED_IN_CODE` / `UNKNOWN` | `[JPA / Prisma / TypeORM / Raw SQL]` | `[Đạt / Nguy cơ]` |
| **Database RLS (PostgreSQL)** | `VERIFIED_IN_CODE` / `UNKNOWN` | `[Đã bật ENABLE+FORCE RLS? Role app là superuser hay NOBYPASSRLS?]` | `[Đạt / Thiếu]` |
| **Redis / Cache Keys** | `VERIFIED_IN_CODE` / `UNKNOWN` | `[Có prefix t:{tenantId}: hay dùng khóa phẳng?]` | `[Đạt / Nguy cơ]` |
| **S3 / MinIO / Local Uploads** | `VERIFIED_IN_CODE` / `UNKNOWN` | `[Cấu trúc key, kiểm tra prefix & traversal khi download/presign]` | `[Đạt / Nguy cơ]` |
| **Cron / Background Jobs / Queue** | `VERIFIED_IN_CODE` / `UNKNOWN` | `[Lặp từng tenant hay truy vấn toàn cục?]` | `[Đạt / Nguy cơ]` |
| **Luồng Xuất Excel / PDF / CSV** | `VERIFIED_IN_CODE` / `UNKNOWN` | `[Có khóa chặt tenantId từ JWT & audit log không?]` | `[Đạt / Nguy cơ]` |
| **Super-Admin / Impersonation** | `VERIFIED_IN_CODE` / `UNKNOWN` | `[Tách route nội bộ, MFA, audit log bất biến?]` | `[Đạt / Nguy cơ]` |

> **Danh sách mục `UNKNOWN — CẦN ĐỘI NGŨ KỸ THUẬT XÁC NHẬN`:** (ví dụ: cấu hình role PostgreSQL thực tế trên production, chế độ PgBouncer, chính sách bucket S3 trên cloud).
> - `[Mục 1 cần xác nhận hạ tầng]`
> - `[Mục 2 cần xác nhận vận hành]`

---

## 3. Chi tiết Các Phát hiện Bảo mật (Detailed Findings)

> Lặp lại mẫu dưới đây cho từng phát hiện đã xác minh trong mã nguồn. Xếp theo thứ tự giảm dần: `CRITICAL` -> `HIGH` -> `MEDIUM` -> `LOW`.

### [MT-FIND-001] `[Tiêu đề ngắn gọn, nêu rõ lỗi và thành phần bị ảnh hưởng]`

- **Mức độ nghiêm trọng:** `[CRITICAL / HIGH / MEDIUM / LOW]`
- **Vector rò rỉ:** `[Vector 1..10 — ví dụ: Vector 1 — CLIENT_TRUSTED_TENANT]`
- **Ánh xạ chuẩn:** `[OWASP API1:2023 BOLA / Luật 91/2025/QH15 Điều 19, 24]`
- **Ước lượng CVSS v3.1:** `[Ví dụ: 8.6 (High) — AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:N/A:N]`
- **Trạng thái bằng chứng:** `VERIFIED_IN_CODE`
- **Vị trí mã nguồn:** `[relative/path/to/File.java:120-138]`

#### Bằng chứng Mã nguồn (Đã che thông tin nhạy cảm)
```text
// File: relative/path/to/File.java (lines 120-138)
[Trích đoạn mã ngắn chứng minh lỗ hổng — không chứa secret/PII thật]
```

#### Phân tích Rủi ro & Kịch bản Tái hiện An toàn (Staging/Test)
- **Điều kiện tiền đề:** Tài khoản hợp lệ thuộc `Tenant A` (đã đăng nhập, có JWT của `Tenant A`).
- **Kịch bản kiểm chứng trên môi trường Staging/Test:**
  1. Đăng nhập bằng tài khoản test của `Tenant A`.
  2. Gửi yêu cầu `[METHOD /api/...]` kèm tham số/ID của bản ghi test thuộc `Tenant B`.
  3. **Hành vi hiện tại:** Máy chủ trả `200 OK` kèm dữ liệu của `Tenant B` (hoặc thực thi sửa/xóa thành công).
  4. **Hành vi mong đợi:** Máy chủ bỏ qua tenant từ client hoặc trả `404 Not Found` và không thay đổi dữ liệu `Tenant B`.

#### Khuyến nghị Khắc phục (Exact Fix Plan)
1. `[Bước sửa 1 — ví dụ: Xóa @RequestParam schoolId, đọc verifiedSchoolId từ @AuthenticationPrincipal / TenantContext]`
2. `[Bước sửa 2 — ví dụ: Đổi findById(id) thành findByIdAndSchoolId(id, verifiedSchoolId)]`
3. `[Bước sửa 3 — Bổ sung test tích hợp khẳng định Tenant A nhận 404 khi gọi bản ghi Tenant B]`

```text
// Mã nguồn đề xuất sau khi sửa:
[Patch ngắn gọn, đúng phong cách dự án]
```

---

## 4. Kết quả Đánh giá Cổng phát hành Theo 08 Miền (`checklist-kiem-toan-saas.md`)

| Miền kiểm soát | Mã mục | Kết quả (`PASS/WARN/FAIL`) | Ghi chú tóm tắt |
| :--- | :---: | :---: | :--- |
| **A. Định danh Tenant & AuthN/AuthZ** | MT-01..04 | `[PASS/WARN/FAIL]` | `[...]` |
| **B. Tầng ORM & Data Access** | MT-05..08 | `[PASS/WARN/FAIL]` | `[...]` |
| **C. Database & PostgreSQL RLS** | MT-09..12 | `[PASS/WARN/FAIL]` | `[...]` |
| **D. Redis, Cache & Session** | MT-13..15 | `[PASS/WARN/FAIL]` | `[...]` |
| **E. Object Storage (S3/MinIO)** | MT-16..18 | `[PASS/WARN/FAIL]` | `[...]` |
| **F. Cron, Queue & Export Excel/PDF** | MT-19..21 | `[PASS/WARN/FAIL]` | `[...]` |
| **G. Search, Webhook, Log & Super-Admin** | MT-22..25 | `[PASS/WARN/FAIL]` | `[...]` |
| **H. CI Isolation Tests & Ứng phó 72h** | MT-26..28 | `[PASS/WARN/FAIL]` | `[...]` |

---

## 5. Đối chiếu Kết quả Quét Tĩnh Tự động (`audit_multi_tenant.py`)

- **Lệnh đã chạy:** `python3 audit_multi_tenant.py <repo> --tenant-keys ...`
- **Tổng số tệp mã nguồn đã quét:** `[N]`

| Mã bộ dò (Detector) | Số điểm nóng quét được | Đã xác minh True Positive | False Positive (Đã giải trình) | Ghi chú phân loại |
| :--- | :---: | :---: | :---: | :--- |
| `CLIENT_TRUSTED_TENANT` | `0` | `0` | `0` | `[Ví dụ: 3 endpoint Super-Admin đã có @PreAuthorize("hasRole('SUPER_ADMIN')")]` |
| `UNSCOPED_FIND_BY_ID` | `0` | `0` | `0` | `[...]` |
| `RAW_SQL_NO_TENANT` | `0` | `0` | `0` | `[...]` |
| `POSTGRES_MISSING_RLS` | `0` | `0` | `0` | `[...]` |
| `REDIS_UNPREFIXED_KEY` | `0` | `0` | `0` | `[...]` |
| `STORAGE_UNSCOPED_PATH` | `0` | `0` | `0` | `[...]` |
| `SCHEDULED_JOB_CONTEXT` | `0` | `0` | `0` | `[...]` |
| `EXPORT_BULK_ENDPOINT` | `0` | `0` | `0` | `[...]` |

---

## 6. Lộ trình Khắc phục & Nghiệm thu Lại (Remediation Plan & Re-test Sign-off)

### 6.1. Lộ trình Ưu tiên
| Giai đoạn | Hạn mục tiêu | Mã phát hiện liên quan | Người phụ trách | Tiêu chí hoàn thành (Definition of Done) |
| :--- | :--- | :--- | :--- | :--- |
| **P0 — Khẩn cấp (Blocker)** | 24–48 giờ (trước release) | `[MT-FIND-001, ...]` | `[Owner]` | Vá mã + Test tích hợp chéo tenant xanh trên CI |
| **P1 — Ngắn hạn** | 7–14 ngày | `[MT-FIND-..., Redis/S3]` | `[Owner]` | Chuẩn hóa helper + kiểm tra toàn bộ endpoint liên quan |
| **P2 — Phòng vệ chiều sâu** | 30 ngày | `[PostgreSQL RLS, Composite FK, Audit Trail]` | `[Owner]` | Bật `ENABLE+FORCE RLS`, role `NOBYPASSRLS`, test SQL RLS xanh |

### 6.2. Xác nhận Nghiệm thu Lại (Re-test Sign-off)
- [ ] Tất cả phát hiện `CRITICAL` và `HIGH` đã được sửa và xác minh lại bằng đọc mã nguồn.
- [ ] Bộ test tích hợp cách ly chéo tenant (`Tenant A vs Tenant B`) chạy xanh trên pipeline CI.
- [ ] Quét lại bằng `audit_multi_tenant.py` không phát sinh điểm nóng `HIGH` mới chưa giải trình.
- **Người duyệt phát hành:** `[Tên Tech Lead / Security Lead]` — **Ngày:** `[YYYY-MM-DD]`
