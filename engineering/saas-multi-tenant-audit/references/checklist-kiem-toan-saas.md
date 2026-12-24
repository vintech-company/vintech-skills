# Bảng kiểm Cổng phát hành Bảo mật Đa khách hàng (SaaS Release-Gate Audit Checklist)

Tài liệu này định nghĩa chuẩn đánh giá **`PASS / WARN / FAIL`** trước khi đưa sản phẩm SaaS / ERP đa trường học lên môi trường Production hoặc trước các đợt bàn giao khách hàng lớn, đối chiếu trực tiếp với **OWASP API Security Top 10 (2023)** và khung pháp lý Việt Nam về bảo vệ dữ liệu cá nhân (**Luật `91/2025/QH15`**, **Nghị định `356/2025/NĐ-CP`**, **Nghị định xử phạt `330/2026/NĐ-CP`**).

---

## 1. Thang chấm điểm & Quy tắc Cổng phát hành (Release Gate Rubric)

| Trạng thái | Điều kiện áp dụng | Hành động bắt buộc |
| :--- | :--- | :--- |
| **`FAIL` (Blocker)** | Phát hiện tối thiểu **01 lỗ hổng `CRITICAL` hoặc `HIGH`** cho phép đọc, sửa, xóa, xuất file, tải S3 hoặc gửi thông báo chéo tenant; HOẶC tin tưởng `tenantId`/`schoolId` từ client chưa xác minh quyền thành viên; HOẶC rò rỉ dữ liệu trẻ em (<16 tuổi) / tài chính / sức khỏe giữa các khách hàng. | **CHẶN PHÁT HÀNH NGAY.** Phải vá mã nguồn, bổ sung test hồi quy chứng minh đã chặn và kiểm tra lại đạt `PASS` trước khi deploy. |
| **`WARN` (Conditional)** | Không có lỗ hổng khai thác chéo tenant trực tiếp ở tầng ứng dụng, nhưng thiếu lớp phòng vệ chiều sâu (`MEDIUM`/`LOW`): chưa bật PostgreSQL RLS, thiếu `FORCE ROW LEVEL SECURITY`, thiếu test tích hợp cách ly trong CI, khóa Redis chưa chuẩn hóa prefix toàn hệ thống, hoặc trả `403` thay vì `404` gây lộ tồn tại ID. | **Cho phép phát hành có điều kiện** kèm vé khắc phục có người chịu trách nhiệm và cam kết SLA (7–14 ngày với `MEDIUM`, 30 ngày với `LOW`), được Tech Lead / Security ký duyệt rủi ro. |
| **`PASS`** | Toàn bộ 08 miền kiểm soát đạt yêu cầu; các endpoint, truy vấn SQL, cache Redis, lưu trữ S3, job định kỳ và xuất báo cáo đều xác minh `VERIFIED_IN_CODE` cách ly chặt chẽ kèm test tự động xanh trên CI. | **Đủ điều kiện phát hành Production.** |

---

## 2. Khung Đối chiếu Pháp lý & Tiêu chuẩn Bảo mật

| Chuẩn / Văn bản pháp luật | Điều khoản liên quan trực tiếp đến Cách ly Đa khách hàng | Hậu quả nếu vi phạm |
| :--- | :--- | :--- |
| **OWASP API1:2023 (BOLA)** | Broken Object Level Authorization — truy cập bản ghi tenant khác bằng cách đổi ID (`findById`, S3 key, export job ID). | Rò rỉ/xóa dữ liệu trực tiếp hàng loạt. |
| **OWASP API3:2023 (BOPLA)** | Mass Assignment / tiêm `tenant_id` hoặc khóa ngoại `class_id` thuộc tenant khác trong request body. | Ghi đè/nối dữ liệu chéo tenant. |
| **OWASP API5:2023 (BFLA)** | Broken Function Level Authorization — người dùng thường truy cập API liên trường hoặc quyền Super-Admin. | Toàn quyền quản trị chéo mọi khách hàng. |
| **Luật BVDLCN `91/2025/QH15`** | **Điều 19** (bảo vệ DLCN bằng biện pháp kỹ thuật), **Điều 23** (thông báo sự cố lộ/rò rỉ DLCN trong **72 giờ** tới Cục A05 — Bộ Công an), **Điều 24** (bảo vệ đặc biệt trẻ em <16 tuổi / học sinh). | Vi phạm nghĩa vụ pháp lý bắt buộc; kích hoạt nghĩa vụ báo cáo sự cố 72h. |
| **Nghị định `356/2025/NĐ-CP`** | **Khoản 1 Điều 4** — DLCN nhạy cảm: sức khỏe (`điểm d`), định vị GPS (`điểm h`), ảnh CCCD (`điểm i`), tài khoản/giao dịch ngân hàng (`điểm k`), theo dõi hành vi (`điểm l`). | Tăng nặng trách nhiệm bảo vệ & kiểm toán DPIA. |
| **Nghị định `330/2026/NĐ-CP`** *(hiệu lực 19/08/2026)* | Xử phạt vi phạm hành chính về bảo vệ DLCN: để lộ/mất/rò rỉ DLCN, không áp dụng biện pháp bảo vệ tương xứng, chậm/không thông báo sự cố 72h. | Mức phạt tiền nặng (có thể tính theo tỷ lệ phần trăm doanh thu hoặc khung tiền phạt đến hàng tỷ đồng đối với hành vi nghiêm trọng), buộc khắc phục hậu quả và rủi ro chấm dứt hợp đồng B2B. |

---

## 3. Bảng kiểm 08 Miền Kiểm soát (MT-01 đến MT-28)

### Miền A — Định danh Tenant & Kiểm soát Xác thực (AuthN / AuthZ)
| Mã | Hạng mục kiểm toán | Tiêu chí `PASS` | Tiêu chí `FAIL` | Ánh xạ |
| :--- | :--- | :--- | :--- | :--- |
| **MT-01** | Nguồn xác định `tenant_id` / `school_id` | Trích xuất duy nhất từ JWT claim đã verify chữ ký hoặc server session. | Đọc thẳng từ `@RequestParam`, `@RequestHeader`, `@RequestBody`, `req.query`, `req.body` mà không kiểm chứng. | OWASP API1, API5 |
| **MT-02** | Xác minh quyền người dùng đa trường | Khi cho phép chọn trường qua header/param, bắt buộc kiểm tra bảng `user_tenant_memberships` đang active. | Cho phép bất kỳ user nào truyền `X-School-Id` tùy ý. | OWASP API5 |
| **MT-03** | Dọn sạch Ngữ cảnh Tenant (`ThreadLocal` / `ALS`) | Có `TenantContext.clear()` trong khối `finally` của filter/interceptor và `TaskDecorator` cho `@Async`. | Không xóa `ThreadLocal` sau request -> nguy cơ rò rỉ ngữ cảnh giữa các thread tái sử dụng. | Luật 91 Đ19 |
| **MT-04** | Chế độ Fail-Closed khi thiếu ngữ cảnh | Ném lỗi `401/403` hoặc exception ngay khi `TenantContext` rỗng ở API nghiệp vụ. | Rơi về nhánh `if (schoolId != null)` rồi truy vấn toàn bộ bảng không lọc. | OWASP API1 |

### Miền B — Tầng ORM & Truy cập Dữ liệu (Data Access Layer)
| Mã | Hạng mục kiểm toán | Tiêu chí `PASS` | Tiêu chí `FAIL` | Ánh xạ |
| :--- | :--- | :--- | :--- | :--- |
| **MT-05** | Chống IDOR trên `findById` / `deleteById` / `findUnique` | Mọi thao tác đọc/sửa/xóa theo ID đều ràng buộc đồng thời `id` và `tenant_id` (ví dụ `findByIdAndSchoolId`, `updateMany` kèm `count` check). | Gọi `findById(id)` / `deleteById(id)` / `findUnique({ where: { id } })` không kiểm tra quyền sở hữu tenant. | OWASP API1 |
| **MT-06** | Rà soát Raw SQL / Native Query / JPQL | 100% câu `SELECT/UPDATE/DELETE` nghiệp vụ có điều kiện `tenant_id` chuẩn xác, mọi mệnh đề `OR` đều được bọc ngoặc đơn `AND (a OR b)`, `LEFT JOIN` đối chiếu cùng `tenant_id`. | Có bất kỳ native query nào thiếu lọc tenant hoặc bị lỗi ưu tiên toán tử `OR`. | OWASP API1 |
| **MT-07** | Cơ chế Auto-Scoping tại ORM | Dùng Prisma `$extends` / Hibernate `@Filter` + `@PrePersist`/`@PreUpdate` guard / SQLAlchemy `with_loader_criteria` kết hợp repo guard. | Hoàn toàn phụ thuộc trí nhớ lập trình viên tự gõ `WHERE` ở từng hàm (`WARN` nếu mọi endpoint đã verified an toàn). | Phòng vệ chiều sâu |
| **MT-08** | Xác minh Khóa ngoại Chéo Tenant (FK Hijacking) | Mọi tham chiếu cha/con trong payload (`classId`, `parentId`, `feePlanId`) đều được kiểm tra thuộc cùng `currentTenantId` trước khi ghi. | Cho phép gán `classId` của Trường A vào bản ghi của Trường B. | OWASP API3 |

### Miền C — Cơ sở dữ liệu & PostgreSQL Row Level Security (RLS)
| Mã | Hạng mục kiểm toán | Tiêu chí `PASS` | Tiêu chí `FAIL` / `WARN` | Ánh xạ |
| :--- | :--- | :--- | :--- | :--- |
| **MT-09** | Bật `ENABLE` & `FORCE ROW LEVEL SECURITY` | Toàn bộ bảng chứa dữ liệu khách hàng có `ENABLE ROW LEVEL SECURITY` và `FORCE ROW LEVEL SECURITY` kèm policy `USING` + `WITH CHECK`. | `WARN` nếu app đã cách ly đúng nhưng chưa bật RLS; `FAIL` nếu tài liệu kiến trúc cam kết dùng RLS nhưng thiếu `FORCE` hoặc policy bị hở. | Luật 91 Đ19 |
| **MT-10** | Quyền DB Role của Ứng dụng | Ứng dụng kết nối bằng role `NOSUPERUSER NOBYPASSRLS` tách biệt với role chạy migration. | Ứng dụng chạy dưới `postgres` superuser hoặc role `BYPASSRLS` làm vô hiệu hóa RLS. | OWASP API8 |
| **MT-11** | Tương thích PgBouncer (`SET LOCAL`) | Thiết lập GUC tenant bằng `set_config(..., true)` / `SET LOCAL` bên trong transaction. | Dùng `SET` cấp session trên connection pool tái sử dụng (`FAIL`). | Luật 91 Đ19 |
| **MT-12** | Composite Foreign Key & Index | Có Composite Index dẫn đầu bằng `(tenant_id, ...)` và ưu tiên Composite FK `(tenant_id, ref_id)` cho bảng lõi. | Thiếu index tenant gây full scan hoặc thiếu ràng buộc FK chéo (`WARN`). | Hiệu năng & Toàn vẹn |

### Miền D — Redis, Cache & Phiên làm việc
| Mã | Hạng mục kiểm toán | Tiêu chí `PASS` | Tiêu chí `FAIL` | Ánh xạ |
| :--- | :--- | :--- | :--- | :--- |
| **MT-13** | Namespace Prefix cho mọi Khóa Redis | Mọi khóa đều tuân theo quy ước `t:{tenantId}:{domain}:{key}` thông qua helper thống nhất. | Khóa tĩnh hoặc khóa chỉ chứa `id` (`student:123`, `dashboard:stats`) dùng chung mọi trường. | OWASP API1 |
| **MT-14** | Spring `@Cacheable` / Application Cache | Custom `KeyGenerator` hoặc SpEL key luôn bao gồm `TenantContext`. | `@Cacheable` chỉ dựa trên tham số không chứa tenant (`#year`, `#month`). | OWASP API1 |
| **MT-15** | Cô lập Phiên & Thu hồi Token | Token/Session chứa `tenant_id` bất biến; đổi quyền/rời trường thu hồi token ngay. | Giữ phiên cũ vẫn truy cập được dữ liệu trường sau khi bị gỡ quyền. | OWASP API2 |

### Miền E — Object Storage (S3 / MinIO / GCS / Local Uploads)
| Mã | Hạng mục kiểm toán | Tiêu chí `PASS` | Tiêu chí `FAIL` | Ánh xạ |
| :--- | :--- | :--- | :--- | :--- |
| **MT-16** | Cấu trúc Đường dẫn theo Tenant | Mọi tệp tải lên lưu dưới `tenants/{tenantId}/{category}/{uuid}.{ext}` với tên tệp sinh ngẫu nhiên. | Lưu chung vào `uploads/{filename}` hoặc dùng trực tiếp tên tệp người dùng gửi lên. | OWASP API1 |
| **MT-17** | Kiểm tra Prefix & Chống Path Traversal | API tải/xóa/tạo Presigned URL giải mã và chặn `..`, `\`, `/`, bắt buộc khớp prefix `tenants/{verifiedTenantId}/`. | Nhận `objectKey` từ client rồi ký Presigned URL hoặc trả stream không kiểm tra prefix. | OWASP API1, NĐ 356 Đ4 |
| **MT-18** | Thời hạn Presigned URL & Bucket Private | Bucket tắt public read; Presigned URL ngắn hạn (1–5 phút) cho hồ sơ học sinh, ảnh CCCD, phiếu thu. | Bucket mở công khai URL tĩnh chứa DLCN trẻ em hoặc tài chính. | Luật 91 Đ24, NĐ 356 Đ4 |

### Miền F — Background Jobs, Cron, Queue & Xuất Báo cáo (Excel/PDF/CSV)
| Mã | Hạng mục kiểm toán | Tiêu chí `PASS` | Tiêu chí `FAIL` | Ánh xạ |
| :--- | :--- | :--- | :--- | :--- |
| **MT-19** | Tách Vòng lặp Tenant trong `@Scheduled` / Cron | Cron lặp tường minh danh sách tenant active, đặt `TenantContext` cho từng tenant và `clear()` trong `finally`. | Truy vấn toàn bảng trong cron rồi gom thông báo/báo cáo chung dẫn tới gửi chéo trường. | Luật 91 Đ19 |
| **MT-20** | Truyền & Đối chiếu `tenantId` trong Queue/Worker | Mọi message/job mang `tenantId`; worker thiết lập ngữ cảnh và xác minh lại bản ghi khớp `job.tenantId`. | Worker chỉ nhận `entityId` rồi gọi `findById` không kiểm tra tenant. | OWASP API1 |
| **MT-21** | Luồng Xuất Excel / PDF / CSV Đồng bộ & Bất đồng bộ | Truy vấn xuất dữ liệu lọc chặt theo `verifiedTenantId`; endpoint tải tệp xuất theo `jobId` kiểm tra cặp `(jobId, verifiedTenantId)`; có ghi Audit Log. | Xuất báo cáo không kiểm tra tenant hoặc cho phép đoán `jobId` tải file Excel trường khác. | OWASP API1, Luật 91 Đ24 |

### Miền G — Tìm kiếm Toàn văn, Webhook, Log & Super-Admin
| Mã | Hạng mục kiểm toán | Tiêu chí `PASS` | Tiêu chí `FAIL` / `WARN` | Ánh xạ |
| :--- | :--- | :--- | :--- | :--- |
| **MT-22** | Search Index (Elasticsearch / OpenSearch) | Bắt buộc bộ lọc `term: { tenant_id }` được chèn phía server ở mọi truy vấn tìm kiếm & gợi ý. | Truy vấn tìm kiếm trả kết quả học sinh/hóa đơn của trường khác (`FAIL`). | OWASP API1 |
| **MT-23** | Webhook & Đối soát Thanh toán | Xác thực chữ ký webhook (HMAC/mTLS) và ràng buộc mã giao dịch duy nhất theo cặp `(tenant_id, order_code)`. | Cập nhật trạng thái thanh toán chỉ theo `order_code` dễ trùng hoặc không verify nguồn (`FAIL`). | NĐ 356 Đ4.1.k |
| **MT-24** | Chống Lộ Tồn tại (`404` Đồng nhất) & An toàn Log | Trả đồng nhất `404 Not Found` khi bản ghi thuộc tenant khác; không in PII/token vào application logs. | Trả `403` khi ID tồn tại ở trường khác vs `404` khi không tồn tại (`WARN`), hoặc in PII/secret ra log (`FAIL`). | OWASP API1 |
| **MT-25** | Cô lập Super-Admin & Impersonation Audit | Tách route quản trị nội bộ, yêu cầu MFA, phiên giả lập ngắn hạn và ghi Audit Log bất biến (`actor`, `target_tenant`, `reason`). | Nhân viên nội bộ đổi `schoolId` tự do không lưu vết hoặc chung endpoint khách hàng (`FAIL`). | OWASP API5 |

### Miền H — Kiểm thử Tự động (CI Gate) & Sẵn sàng Sự cố 72 Giờ
| Mã | Hạng mục kiểm toán | Tiêu chí `PASS` | Tiêu chí `FAIL` / `WARN` | Ánh xạ |
| :--- | :--- | :--- | :--- | :--- |
| **MT-26** | Test Tích hợp Cách ly Chéo Tenant trên CI | Bộ test tự động tạo Tenant A + Tenant B và khẳng định Tenant A không thể GET/PUT/DELETE/Export/Presign/Spoof dữ liệu Tenant B; chạy bắt buộc trên mọi PR. | Không có test cách ly chéo tenant tự động (`WARN` khi mới kiểm toán lần đầu; `FAIL` sau giai đoạn khắc phục). | Cổng chất lượng CI |
| **MT-27** | Nhật ký Truy cập Nhạy cảm (Audit Trail) | Ghi nhận truy cập/xuất hàng loạt DLCN học sinh, sức khỏe, hóa đơn (ai, lúc nào, trường nào, số lượng bản ghi). | Không thể điều tra phạm vi rò rỉ nếu xảy ra sự cố (`WARN`/`FAIL`). | Luật 91 Đ23 |
| **MT-28** | Quy trình Ứng phó Sự cố Rò rỉ 72 Giờ | Có runbook cô lập nhanh tài khoản/API bị lộ, xác định danh sách tenant & chủ thể dữ liệu bị ảnh hưởng để kịp thông báo Cục A05 trong 72h theo Điều 23 Luật 91. | Chưa có kịch bản ứng phó sự cố (`WARN`). | Luật 91 Đ23, NĐ 330/2026 |
