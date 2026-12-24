---
name: saas-multi-tenant-audit
allowed-tools: Read, Write
description: >-
  Kiểm toán Cách ly Dữ liệu Đa khách hàng & Bảo mật SaaS (Multi-Tenant Isolation &
  Security Audit) cho Java/Spring Boot/JPA, Node/TypeScript/Prisma/TypeORM,
  Python/SQLAlchemy, SQL/PostgreSQL/MySQL, Redis, S3/Object Storage, Background
  Jobs và luồng xuất Excel/PDF. Phát hiện sớm lỗ hổng rò rỉ dữ liệu chéo tenant
  (IDOR/BOLA, thiếu điều kiện lọc tenant_id/school_id/org_id, tin tưởng tenant
  header/query/body từ client, khóa Redis không có namespace, đường dẫn S3 dùng
  chung, rò rỉ trong cron/export), thiết kế phòng vệ chiều sâu (PostgreSQL RLS,
  Hibernate Filter, Prisma Client Extensions, Tenant Context từ JWT) và phòng ngừa
  rủi ro sự cố rò rỉ DLCN theo Luật Bảo vệ DLCN 91/2025/QH15 & Nghị định xử phạt
  330/2026/NĐ-CP.
---

# SaaS Multi-Tenant Isolation & Security Audit (Kiểm toán Cách ly Dữ liệu Đa khách hàng)

## Tệp tham chiếu, biểu mẫu & công cụ đi kèm
- **[`references/10-vectors-multi-tenant-leak.md`](./references/10-vectors-multi-tenant-leak.md)** — Danh mục chi tiết **10 vector rò rỉ dữ liệu chéo tenant** phổ biến nhất trên SaaS/ERP đa trường học kèm mã nguồn lỗ hổng (Vulnerable) đối chiếu mã an toàn (Secure) cho Java/Spring Boot/JPA, Node/TypeScript/Prisma, Python/SQLAlchemy, PostgreSQL RLS, Redis, S3/MinIO, Cron/Queue và Excel/PDF Export. **Đọc trước khi thẩm định code.**
- **[`references/remediation-patterns-by-stack.md`](./references/remediation-patterns-by-stack.md)** — Mẫu kiến trúc khắc phục sẵn sàng áp dụng theo từng công nghệ: Tenant Context từ JWT (không bao giờ tin client input), Hibernate `@Filter` + Repository Guard, Prisma Client Extensions, SQLAlchemy `with_loader_criteria`, PostgreSQL Row Level Security (`ENABLE` + `FORCE` + `SET LOCAL`), Redis Key Prefix Helper, S3 Prefix & Path Traversal Guard, và bộ test tích hợp cách ly chéo tenant tự động.
- **[`references/checklist-kiem-toan-saas.md`](./references/checklist-kiem-toan-saas.md)** — Bảng kiểm cổng phát hành (Release Gate Checklist) theo khung đánh giá `PASS / WARN / FAIL` đối chiếu OWASP API Security Top 10 (2023), Luật Bảo vệ DLCN `91/2025/QH15`, Nghị định `356/2025/NĐ-CP` và Nghị định xử phạt `330/2026/NĐ-CP`.
- **[`templates/bao-cao-kiem-toan-multi-tenant.template.md`](./templates/bao-cao-kiem-toan-multi-tenant.template.md)** — Mẫu Báo cáo Kiểm toán Cách ly Đa khách hàng chuẩn điều hành & kỹ thuật (bắt buộc bằng chứng `VERIFIED_IN_CODE` kèm `file:line`, đánh giá tác động CVSS/OWASP và kế hoạch vá lỗi theo mức ưu tiên).
- **[`scripts/audit_multi_tenant.py`](./scripts/audit_multi_tenant.py)** — Công cụ Python 3.10+ (stdlib thuần, **chế độ chỉ đọc tuyệt đối**) quét điểm nóng rủi ro multi-tenant trên mã nguồn Java/Kotlin, TypeScript/JavaScript, Python, SQL và Prisma.

## Tại sao Cách ly Đa khách hàng là Cổng sống còn của SaaS?
1. **Rủi ro thảm họa số 1 của SaaS (OWASP API1:2023 BOLA & API5:2023 BFLA):** Trong hệ thống đa khách hàng (multi-school ERP, SaaS quản trị trường học, y tế, tài chính), chỉ một truy vấn thiếu điều kiện `tenant_id` / `school_id` hoặc một endpoint tin vào `X-Tenant-Id` từ client là đủ để khách hàng A đọc, sửa, xóa hoặc xuất toàn bộ hồ sơ học sinh, phụ huynh, hóa đơn học phí của khách hàng B.
2. **Rủi ro pháp lý trực tiếp tại Việt Nam:**
   - **Luật Bảo vệ dữ liệu cá nhân `91/2025/QH15`:** Bắt buộc áp dụng biện pháp kỹ thuật bảo vệ DLCN (`Điều 19`), bảo vệ đặc biệt dữ liệu trẻ em dưới 16 tuổi (`Điều 24` — học sinh mầm non, tiểu học, THCS), và **thông báo vi phạm trong vòng 72 giờ** tới Cục A05 — Bộ Công an (`Điều 23`).
   - **Nghị định `356/2025/NĐ-CP`:** Dữ liệu sức khỏe/dinh dưỡng (`Điểm d`), vị trí GPS (`Điểm h`), ảnh CCCD (`Điểm i`), tài khoản ngân hàng/thanh toán (`Điểm k`), dữ liệu theo dõi hành vi (`Điểm l` Khoản 1 Điều 4) thuộc nhóm **DLCN nhạy cảm**, yêu cầu mức bảo vệ nghiêm ngặt hơn.
   - **Nghị định xử phạt `330/2026/NĐ-CP` (hiệu lực `19/08/2026`):** Hành vi để lộ, mất, rò rỉ DLCN hoặc không thực hiện biện pháp bảo vệ/thông báo vi phạm đúng hạn đối mặt mức phạt tiền nặng (có thể tính theo tỷ lệ phần trăm doanh thu hoặc lên tới nhiều tỷ đồng tùy mức độ vi phạm nghiêm trọng) kèm buộc khắc phục hậu quả và uy tín hợp đồng B2B.

## Nguyên tắc cốt lõi khi Kiểm toán
1. **Zero-Trust đối với đầu vào Client (`NEVER TRUST CLIENT TENANT`):** Mã định danh tenant (`tenant_id`, `school_id`, `org_id`) **bắt buộc** trích xuất từ ngữ cảnh xác thực đã kiểm chứng phía máy chủ (JWT đã verify chữ ký, session server-side, hoặc bảng thành viên `user_tenants`). Nếu hệ thống cho phép người dùng quản lý nhiều trường chọn trường làm việc qua header/query, máy chủ **bắt buộc** kiểm tra quyền thành viên `(user_id, requested_school_id)` trước khi chấp nhận.
2. **Phòng vệ chiều sâu 3 lớp (Defense in Depth):**
   - *Lớp 1 (AuthN/AuthZ & Context):* Trích xuất tenant từ token, xóa sạch `ThreadLocal`/`AsyncLocalStorage` sau mỗi request.
   - *Lớp 2 (ORM / Query / Cache / Storage):* Tự động gắn bộ lọc tenant, kiểm tra quyền sở hữu khóa ngoại (FK), gắn prefix tenant cho Redis và S3/MinIO.
   - *Lớp 3 (Database Engine):* Bật PostgreSQL Row Level Security (`ENABLE` + `FORCE ROW LEVEL SECURITY`) với role ứng dụng `NOSUPERUSER NOBYPASSRLS` và `SET LOCAL` trong giao dịch.
3. **Chỉ báo cáo theo bằng chứng xác minh (`VERIFIED_IN_CODE`):** Không bao giờ kết luận "an toàn" hoặc "có lỗ hổng" theo cảm tính. Mọi phát hiện phải gắn tệp, số dòng, luồng dữ liệu đã đọc trực tiếp. Kết quả quét tĩnh của script chỉ là **điểm nóng đầu vào (hotspot)** — bắt buộc đọc mã nguồn xung quanh để phân loại True Positive vs False Positive.
4. **Nguyên tắc chỉ đọc & bảo mật dữ liệu:** Kiểm toán tuyệt đối không chỉnh sửa mã nguồn đích khi chưa được yêu cầu, không xuất giá trị bí mật (token, mật khẩu, chuỗi kết nối) hay dữ liệu thật từ production vào báo cáo.

## Quy trình Kiểm toán 06 Bước

### Bước 1 — Xác định Mô hình Đa khách hàng & Khóa Tenant
Đọc kiến trúc hệ thống (schema DB, auth filter/middleware, config hạ tầng) để chốt 4 thông tin nền:
- **Mô hình lưu trữ:** Shared Database + Shared Schema (phổ biến nhất, rủi ro cao nhất), Schema-per-tenant, hay Database-per-tenant?
- **Khóa định danh tenant:** `tenant_id`, `school_id`, `org_id`, `organization_id`, `workspace_id`, `company_id`, hay khóa ghép?
- **Nguồn chân lý của tenant:** Claim nào trong JWT/Session? Có tài khoản liên trường (Super Admin, Phòng GD, phụ huynh có con học 2 trường) không?
- **Các kho dữ liệu ngoài DB chính:** Redis/Memcached, S3/MinIO/GCS/Local uploads, Elasticsearch/OpenSearch, Message Queue/Cron, hệ thống xuất Excel/PDF.

### Bước 2 — Chạy Công cụ Quét Điểm nóng (Chế độ Chỉ đọc)
Chạy script quét tĩnh để khoanh vùng nhanh 08 nhóm rủi ro trên toàn bộ mã nguồn (lưu tệp kết quả ra thư mục báo cáo riêng ngoài kho nguồn sản phẩm):
```bash
python3 <skill-dir>/scripts/audit_multi_tenant.py <path-to-repo> \
  --tenant-keys tenant_id,school_id,org_id,organization_id \
  --out /tmp/mt-audit-scan.md \
  --json /tmp/mt-audit-scan.json
```
Script quét 08 nhóm điểm nóng:
1. `CLIENT_TRUSTED_TENANT` — Đọc `tenantId`/`schoolId`/`orgId` trực tiếp từ request param/header/body/path chưa thấy đối chiếu auth context.
2. `UNSCOPED_FIND_BY_ID` — Gọi `findById()`, `deleteById()`, `findUnique()`, `findFirst()`, hoặc phương thức truy vấn theo khóa chính theo `id` mà thiếu điều kiện tenant ở các dòng lân cận.
3. `RAW_SQL_NO_TENANT` — Truy vấn SQL thuần `SELECT/UPDATE/DELETE` trên bảng nghiệp vụ thiếu điều kiện lọc tenant hoặc dính lỗi ưu tiên toán tử `OR`.
4. `POSTGRES_MISSING_RLS` — Bảng SQL/Prisma có cột tenant nhưng chưa bật `ENABLE ROW LEVEL SECURITY` trong migration.
5. `REDIS_UNPREFIXED_KEY` — Gọi Redis/Cache với khóa tĩnh hoặc khóa chỉ chứa entity ID mà thiếu namespace tenant.
6. `STORAGE_UNSCOPED_PATH` — Thao tác S3/MinIO/GCS (`putObject`, `getObject`, `presign`) chưa gắn hoặc kiểm tra prefix tenant.
7. `SCHEDULED_JOB_CONTEXT` — Job `@Scheduled`/cron/worker truy vấn dữ liệu mà thiếu vòng lặp theo từng tenant hoặc ngữ cảnh tenant rõ ràng.
8. `EXPORT_BULK_ENDPOINT` — Endpoint/hàm xuất Excel/PDF/CSV cần xác minh nghiêm ngặt bộ lọc tenant từ ngữ cảnh xác thực.

### Bước 3 — Thẩm định Mã nguồn Sâu theo 10 Vector Rò rỉ
Đối chiếu từng nhóm điểm nóng và rà soát bổ sung các lỗi logic mà quét tĩnh có thể bỏ sót theo [`references/10-vectors-multi-tenant-leak.md`](./references/10-vectors-multi-tenant-leak.md):
- Kiểm tra đặc biệt **Vector 3** (lỗi ngoặc đơn `AND ... OR ...` trong SQL/JPQL), **Vector 4** (`FORCE ROW LEVEL SECURITY` + `SET LOCAL` với PgBouncer), **Vector 7** (rò rỉ `ThreadLocal` giữa các thread pool), **Vector 9** (tiêm khóa ngoại chéo tenant — tạo bản ghi ở tenant B nhưng truyền `classId`/`parentId` của tenant A), và **Vector 10** (cơ chế giả lập Super-Admin, tìm kiếm toàn văn, rò rỉ qua thông báo lỗi 403 vs 404).

### Bước 4 — Chấm điểm Cổng phát hành (`PASS / WARN / FAIL`)
Đánh giá toàn bộ 08 miền kiểm soát trong [`references/checklist-kiem-toan-saas.md`](./references/checklist-kiem-toan-saas.md):
- **`FAIL` (Chặn phát hành / Release Blocker):** Có bất kỳ lỗ hổng đọc/ghi/xóa/xuất chéo tenant xác minh được trong code, spoofing tenant header/param trên dữ liệu nghiệp vụ, tải tệp S3 chéo tenant, hoặc job cron gửi nhầm dữ liệu giữa các trường.
- **`WARN` (Cảnh báo — phát hành có điều kiện kèm vé theo dõi SLA):** Tầng ứng dụng đã chặn đúng nhưng thiếu lớp phòng vệ chiều sâu (chưa bật PostgreSQL RLS, thiếu test tích hợp chéo tenant trong CI, khóa Redis chưa chuẩn hóa toàn hệ thống).
- **`PASS`:** Đáp ứng đủ cả chặn lỗi trực tiếp lẫn phòng vệ chiều sâu và có bộ test tự động xác nhận.

### Bước 5 — Thiết kế Phương án Vá lỗi & Bộ Test Cách ly Tự động
Tham chiếu [`references/remediation-patterns-by-stack.md`](./references/remediation-patterns-by-stack.md) để đề xuất patch chính xác theo đúng stack của dự án (Java/Spring Boot, Node/TS/Prisma/TypeORM, Python/SQLAlchemy, PostgreSQL, Redis, S3/MinIO) và viết tối thiểu 01 bộ test tích hợp chứng minh Tenant A **không thể** đọc/sửa/xóa/xuất/presign dữ liệu của Tenant B.

### Bước 6 — Xuất Báo cáo Kiểm toán Hoàn chỉnh
Sử dụng mẫu [`templates/bao-cao-kiem-toan-multi-tenant.template.md`](./templates/bao-cao-kiem-toan-multi-tenant.template.md) để bàn giao báo cáo đầy đủ bằng chứng `VERIFIED_IN_CODE`, phân tách rõ True Positive / False Positive từ kết quả quét tĩnh, xếp hạng ưu tiên P0/P1/P2 và danh mục nghiệm thu lại sau khi vá.

## Quy tắc An toàn & Bảo mật Khi Sử dụng Skill
- Không chỉnh sửa kho mã nguồn mục tiêu trong pha kiểm toán nếu người dùng chưa yêu cầu triển khai bản vá.
- Không sao chép khóa bí mật, chuỗi kết nối DB, JWT thật hoặc dữ liệu cá nhân thật của học sinh/phụ huynh/khách hàng vào báo cáo kiểm toán.
- Luôn nhắc nhóm kỹ thuật thêm báo cáo kiểm toán chi tiết chứa lỗ hổng chưa vá vào vùng lưu trữ nội bộ có kiểm soát truy cập (không đưa vào kho công khai).
