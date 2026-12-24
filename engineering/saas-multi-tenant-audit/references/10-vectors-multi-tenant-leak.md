# 10 Vector Rò rỉ Dữ liệu Chéo Tenant trên SaaS (Catalog Lỗ hổng & Cách sửa)

Tài liệu này tổng hợp **10 vector rò rỉ dữ liệu đa khách hàng (Cross-Tenant Data Leak)** nghiêm trọng nhất trong thực tế triển khai SaaS/ERP đa trường học và hệ thống B2B. Mỗi vector bao gồm cơ chế khai thác, mã nguồn dễ tổn thương (Vulnerable) và mã nguồn an toàn (Secure) theo các stack phổ biến.

---

## Vector 1 — Tin tưởng Mã Tenant từ Client (`CLIENT_TRUSTED_TENANT` / Tenant Spoofing)

- **Bản chất lỗi:** API nhận `schoolId`, `tenantId`, hoặc `orgId` trực tiếp từ `@RequestParam`, `@RequestHeader("X-Tenant-Id")`, `@PathVariable`, `@RequestBody` (Java) hay `req.query`, `req.body`, `req.headers` (Node/Python) rồi truyền thẳng vào lớp service/repository mà không đối chiếu với ngữ cảnh xác thực (JWT/Session) hoặc bảng phân quyền thành viên.
- **Tác động:** Người dùng hợp lệ của Trường A chỉ cần đổi tham số `?schoolId=2` hoặc header `X-School-Id: 2` là đọc/sửa được toàn bộ dữ liệu của Trường B (OWASP API1:2023 / API5:2023).

### Java / Spring Boot — Vulnerable vs Secure

```java
// VULNERABLE: Tin tưởng schoolId truyền từ client query/header
@GetMapping("/api/students")
public List<StudentDto> listStudents(
        @RequestParam Long schoolId,
        @RequestHeader(value = "X-Tenant-Id", required = false) Long headerTenantId) {
    return studentService.findBySchoolId(schoolId);
}
```

```java
// SECURE: Lấy schoolId từ JWT/SecurityContext đã xác thực phía server
@GetMapping("/api/students")
public List<StudentDto> listStudents(@AuthenticationPrincipal AppUserPrincipal principal) {
    Long verifiedSchoolId = principal.getSchoolId();
    return studentService.findBySchoolId(verifiedSchoolId);
}

// SECURE (trường hợp user đa trường được phép chọn schoolId qua header):
@GetMapping("/api/multi-school/students")
public List<StudentDto> listMultiSchoolStudents(
        @AuthenticationPrincipal AppUserPrincipal principal,
        @RequestHeader("X-School-Id") Long requestedSchoolId) {
    tenantAccessGuard.assertUserMemberOfSchool(principal.getUserId(), requestedSchoolId);
    return studentService.findBySchoolId(requestedSchoolId);
}
```

### Node.js / TypeScript (Express/NestJS) — Vulnerable vs Secure

```ts
// VULNERABLE: Lấy tenantId từ req.query hoặc req.body
app.get('/api/invoices', authMiddleware, async (req, res) => {
  const tenantId = String(req.query.tenantId);
  const invoices = await prisma.invoice.findMany({ where: { tenantId } });
  return res.json(invoices);
});
```

```ts
// SECURE: Luôn đọc tenantId từ req.user (đã xác thực chữ ký JWT)
app.get('/api/invoices', authMiddleware, async (req, res) => {
  const tenantId = req.user.tenantId; // Từ verified JWT claim, bỏ qua req.query.tenantId
  const invoices = await prisma.invoice.findMany({ where: { tenantId } });
  return res.json(invoices);
});
```

---

## Vector 2 — Truy vấn/Xóa Trực tiếp Theo ID Không Lọc Tenant (`UNSCOPED_FIND_BY_ID` / IDOR-BOLA)

- **Bản chất lỗi:** Dùng `findById(id)`, `deleteById(id)`, `findUnique({ where: { id } })` hoặc `session.get(Model, id)` mà không ràng buộc thêm `tenant_id` / `school_id`. Kể cả khi dùng UUID v4, việc tin vào "ID khó đoán" vẫn vi phạm nguyên tắc kiểm soát truy cập đối tượng (UUID dễ rò rỉ qua log, URL, báo cáo, trình duyệt hoặc phân quyền cũ).
- **Cạm bẫy Hibernate:** `@Filter` của Hibernate **KHÔNG** tự động áp dụng cho `EntityManager.find()` và `JpaRepository.findById()` trên bản ghi truy vấn bằng khóa chính!

### Java / Spring Data JPA — Vulnerable vs Secure

```java
// VULNERABLE: findById & deleteById chỉ kiểm tra khóa chính
@GetMapping("/api/students/{id}")
public StudentDto getStudent(@PathVariable Long id) {
    Student s = studentRepository.findById(id)
            .orElseThrow(() -> new NotFoundException("Student not found"));
    return StudentDto.from(s);
}

@DeleteMapping("/api/students/{id}")
public void deleteStudent(@PathVariable Long id) {
    studentRepository.deleteById(id); // Xóa được học sinh của trường khác!
}
```

```java
// SECURE: Luôn ràng buộc cặp (id, schoolId) từ TenantContext đã xác thực
@GetMapping("/api/students/{id}")
public StudentDto getStudent(@PathVariable Long id) {
    Long schoolId = TenantContext.requireSchoolId();
    Student s = studentRepository.findByIdAndSchoolId(id, schoolId)
            .orElseThrow(() -> new NotFoundException("Student not found"));
    return StudentDto.from(s);
}

@DeleteMapping("/api/students/{id}")
public void deleteStudent(@PathVariable Long id) {
    Long schoolId = TenantContext.requireSchoolId();
    long deleted = studentRepository.deleteByIdAndSchoolId(id, schoolId);
    if (deleted == 0) {
        throw new NotFoundException("Student not found"); // Trả 404, tránh lộ tồn tại bản ghi
    }
}
```

### Node.js / Prisma — Vulnerable vs Secure

```ts
// VULNERABLE: findUnique / update chỉ truyền id
const student = await prisma.student.findUnique({ where: { id: req.params.id } });
await prisma.student.update({ where: { id: req.params.id }, data: { fullName } });
```

```ts
// SECURE: Dùng findFirst với cặp (id, tenantId) hoặc composite unique (tenantId_id)
const tenantId = req.user.tenantId;
const student = await prisma.student.findFirst({
  where: { id: req.params.id, tenantId },
});
if (!student) return res.status(404).json({ error: 'Not found' });

// Hoặc updateMany kèm kiểm tra count để đảm bảo atomic tenant check
const updated = await prisma.student.updateMany({
  where: { id: req.params.id, tenantId },
  data: { fullName },
});
if (updated.count === 0) return res.status(404).json({ error: 'Not found' });
```

### Python / SQLAlchemy — Vulnerable vs Secure

```python
# VULNERABLE: session.get bỏ qua điều kiện tenant_id
student = db.session.get(Student, student_id)
```

```python
# SECURE: Truy vấn ràng buộc rõ tenant_id từ current_user
stmt = select(Student).where(
    Student.id == student_id,
    Student.tenant_id == current_user.tenant_id,
)
student = db.session.execute(stmt).scalar_one_or_none()
```

---

## Vector 3 — Raw SQL / Native Query Thiếu Lọc Tenant & Bẫy Ưu tiên Toán tử `OR` (`RAW_SQL_NO_TENANT`)

- **Bản chất lỗi:**
  1. Truy vấn SQL thuần (`@Query(nativeQuery = true)`, `jdbcTemplate`, `$queryRaw`, `text()`) bỏ qua mọi filter/middleware của ORM nên quên `WHERE tenant_id = :tenantId`.
  2. **Bẫy ưu tiên toán tử `AND`/`OR`:** Trong SQL, `AND` có độ ưu tiên cao hơn `OR`. Câu lệnh `WHERE school_id = :schoolId AND full_name LIKE :kw OR student_code LIKE :kw` được hiểu là `(school_id = :schoolId AND full_name LIKE :kw) OR (student_code LIKE :kw)` -> trả về toàn bộ học sinh khớp mã ở **mọi trường**!
  3. **Bẫy `LEFT JOIN`:** Nối bảng phụ không ràng buộc `AND b.school_id = a.school_id`.

### Java / Spring JPA Native Query — Vulnerable vs Secure

```java
// VULNERABLE 1: Thiếu school_id trong native query
@Query(value = "SELECT * FROM tuition_invoices WHERE status = :status", nativeQuery = true)
List<TuitionInvoice> findPending(@Param("status") String status);

// VULNERABLE 2: Bẫy ưu tiên toán tử OR phá vỡ cách ly school_id!
@Query(value = "SELECT * FROM students WHERE school_id = :schoolId "
        + "AND full_name ILIKE :kw OR phone ILIKE :kw", nativeQuery = true)
List<Student> searchBroken(@Param("schoolId") Long schoolId, @Param("kw") String kw);
```

```java
// SECURE: Bắt buộc lọc school_id cho mọi bảng và bọc ngoặc đơn quanh điều kiện OR
@Query(value = "SELECT s.* FROM students s "
        + "LEFT JOIN classes c ON c.id = s.class_id AND c.school_id = s.school_id "
        + "WHERE s.school_id = :schoolId "
        + "AND (s.full_name ILIKE :kw OR s.phone ILIKE :kw)", nativeQuery = true)
List<Student> searchSafe(@Param("schoolId") Long schoolId, @Param("kw") String kw);
```

---

## Vector 4 — Thiếu PostgreSQL Row Level Security (`POSTGRES_MISSING_RLS`) & Rò rỉ Connection Pool

- **Bản chất lỗi:**
  1. Chỉ dựa vào điều kiện `WHERE` ở tầng ứng dụng: chỉ cần 1 developer quên lọc ở 1 báo cáo mới là rò rỉ toàn bộ DB.
  2. Bật `ENABLE ROW LEVEL SECURITY` nhưng **quên `FORCE ROW LEVEL SECURITY`**, trong khi ứng dụng lại kết nối bằng chính DB user sở hữu bảng (table owner) hoặc role có quyền `SUPERUSER`/`BYPASSRLS` -> RLS bị vô hiệu hóa hoàn toàn!
  3. Dùng `SET app.current_tenant_id = ...` (session scope) thay vì `SET LOCAL` (transaction scope) khi chạy qua **PgBouncer transaction pooling** hoặc connection pool tái sử dụng -> kết nối trả về pool vẫn dính `tenant_id` của khách hàng trước đó!

### PostgreSQL — Vulnerable vs Secure

```sql
-- VULNERABLE: Không bật RLS, hoặc bật nhưng dùng SET (session-level) và app dùng superuser
CREATE TABLE student_health_records (
    id UUID PRIMARY KEY,
    school_id UUID NOT NULL,
    student_id UUID NOT NULL,
    allergy_notes TEXT
);
-- Không có ENABLE/FORCE ROW LEVEL SECURITY!
```

```sql
-- SECURE: Role ứng dụng NOSUPERUSER NOBYPASSRLS + ENABLE & FORCE RLS + Fail-Closed policy
CREATE TABLE student_health_records (
    id UUID PRIMARY KEY,
    school_id UUID NOT NULL,
    student_id UUID NOT NULL,
    allergy_notes TEXT
);

ALTER TABLE student_health_records ENABLE ROW LEVEL SECURITY;
ALTER TABLE student_health_records FORCE ROW LEVEL SECURITY;

CREATE POLICY school_isolation_policy ON student_health_records
    FOR ALL
    TO app_runtime_role
    USING (
        school_id = NULLIF(current_setting('app.current_school_id', true), '')::uuid
    )
    WITH CHECK (
        school_id = NULLIF(current_setting('app.current_school_id', true), '')::uuid
    );

-- Trong mỗi transaction của ứng dụng (AN TOÀN với PgBouncer):
-- BEGIN;
-- SELECT set_config('app.current_school_id', :verifiedSchoolId, true); -- true = SET LOCAL
-- ... truy vấn ...
-- COMMIT;
```

---

## Vector 5 — Khóa Redis / Cache Không Có Namespace Tenant (`REDIS_UNPREFIXED_KEY`)

- **Bản chất lỗi:** Lưu kết quả thống kê, danh sách lớp, cấu hình học phí, quyền hạn hoặc hồ sơ theo khóa chung (`dashboard:summary`, `student:1024`, `@Cacheable(value="feeConfig", key="#year")`) trên cùng cụm Redis. Trường B đọc trúng cache của Trường A (rò rỉ dữ liệu) hoặc ghi đè/xóa cache của Trường A (Cache Poisoning / DoS chéo tenant).

### Java Spring Redis & `@Cacheable` — Vulnerable vs Secure

```java
// VULNERABLE: Khóa Redis và @Cacheable thiếu schoolId
String stats = stringRedisTemplate.opsForValue().get("dashboard:monthly_revenue");

@Cacheable(value = "tuitionConfig", key = "#academicYear")
public TuitionConfig getConfig(String academicYear) {
    return repo.findByAcademicYearAndSchoolId(academicYear, TenantContext.requireSchoolId());
}
```

```java
// SECURE: Bắt buộc gắn namespace tenant ở mọi khóa Redis và Cache key
Long schoolId = TenantContext.requireSchoolId();
String scopedKey = String.format("t:%d:dashboard:monthly_revenue", schoolId);
String stats = stringRedisTemplate.opsForValue().get(scopedKey);

@Cacheable(
    value = "tuitionConfig",
    key = "T(com.vintech.tenant.TenantContext).requireSchoolId() + ':' + #academicYear"
)
public TuitionConfig getConfig(String academicYear) {
    return repo.findByAcademicYearAndSchoolId(academicYear, TenantContext.requireSchoolId());
}
```

### Node.js / ioredis — Vulnerable vs Secure

```ts
// VULNERABLE
const cached = await redis.get('student:' + studentId);
```

```ts
// SECURE
const tenantId = req.user.tenantId;
const cached = await redis.get('t:' + tenantId + ':student:' + studentId);
```

---

## Vector 6 — Đường dẫn Object Storage (S3/MinIO/Local) Dùng Chung & Presigned URL Thiếu Kiểm tra (`STORAGE_UNSCOPED_PATH`)

- **Bản chất lỗi:**
  1. Lưu tệp ảnh học sinh, phiếu thu PDF, hồ sơ sức khỏe tại đường dẫn phẳng `uploads/{fileName}` hoặc `invoices/{invoiceId}.pdf` không gắn prefix `tenants/{tenantId}/`.
  2. API tạo Presigned URL hoặc tải tệp nhận `objectKey` trực tiếp từ client mà không xác minh `objectKey` thuộc prefix `tenants/{currentTenantId}/` và không chặn ký tự leo thư mục (`..`, `%2e%2e`, `\`).

### Java (AWS S3 / MinIO) — Vulnerable vs Secure

```java
// VULNERABLE: Nhận thẳng key từ client và lưu không có prefix trường
@GetMapping("/api/files/download")
public String getDownloadUrl(@RequestParam String objectKey) {
    return minioClient.getPresignedObjectUrl(
        GetPresignedObjectUrlArgs.builder()
            .bucket("vschool-files")
            .object(objectKey) // Client truyền "school-99/invoices/2026.pdf" -> Tải được!
            .method(Method.GET)
            .build());
}
```

```java
// SECURE: Chuẩn hóa đường dẫn, chặn traversal, bắt buộc đúng prefix tenant của người dùng
@GetMapping("/api/files/download")
public String getDownloadUrl(@RequestParam String objectKey) {
    Long schoolId = TenantContext.requireSchoolId();
    String safeKey = storageKeyGuard.validateAndRequirePrefix(objectKey, schoolId);
    // Chỉ chấp nhận key chuẩn hóa bắt đầu bằng "tenants/" + schoolId + "/"
    return minioClient.getPresignedObjectUrl(
        GetPresignedObjectUrlArgs.builder()
            .bucket("vschool-files")
            .object(safeKey)
            .expiry(300) // Presigned URL ngắn hạn 5 phút
            .method(Method.GET)
            .build());
}
```

### Node.js / AWS SDK v3 — Vulnerable vs Secure

```ts
// VULNERABLE
await s3.send(new PutObjectCommand({ Bucket: bucket, Key: 'avatars/' + file.originalname, Body: buf }));
```

```ts
// SECURE: Sinh UUID ngẫu nhiên dưới prefix tenants/{tenantId}/
const safeKey = 'tenants/' + req.user.tenantId + '/avatars/' + crypto.randomUUID() + '.jpg';
await s3.send(new PutObjectCommand({ Bucket: bucket, Key: safeKey, Body: buf }));
```

---

## Vector 7 — Mất hoặc Rò rỉ Ngữ cảnh Tenant Trong Cron Job, Queue & Async Thread Pool (`SCHEDULED_JOB_CONTEXT`)

- **Bản chất lỗi:**
  1. Tác vụ định kỳ (`@Scheduled`, `cron.schedule`, Celery periodic task) chạy ngoài HTTP request nên `TenantContext` bằng `null`; truy vấn lấy tất cả bản ghi rồi gửi gộp email/thông báo hoặc xuất báo cáo chung cho sai người nhận.
  2. Pool luồng (`@Async`, `ExecutorService`) tái sử dụng luồng cũ chưa gọi `TenantContext.clear()` trong khối `finally` -> tác vụ tiếp theo của Trường B âm thầm chạy dưới `schoolId` của Trường A!
  3. Message queue (BullMQ, RabbitMQ, Kafka) không kèm `tenantId` xác thực hoặc consumer không đối chiếu lại `tenantId` của bản ghi với `job.data.tenantId`.

### Java Spring `@Scheduled` — Vulnerable vs Secure

```java
// VULNERABLE: Quét toàn bộ hóa đơn quá hạn của mọi trường trong một mẻ chung không tách ngữ cảnh
@Scheduled(cron = "0 0 8 * * *")
public void sendOverdueReminders() {
    List<Invoice> overdue = invoiceRepository.findAllOverdue();
    notificationService.sendBatch(overdue); // Rủi ro gửi nhầm mẫu/tên trường hoặc gom báo cáo chéo!
}
```

```java
// SECURE: Lặp tường minh từng tenant, thiết lập TenantContext và luôn clear() trong finally
@Scheduled(cron = "0 0 8 * * *")
public void sendOverdueReminders() {
    List<Long> activeSchoolIds = schoolRepository.findAllActiveSchoolIds();
    for (Long schoolId : activeSchoolIds) {
        try {
            TenantContext.setSchoolId(schoolId);
            List<Invoice> overdue = invoiceRepository.findOverdueBySchoolId(schoolId);
            notificationService.sendForSchool(schoolId, overdue);
        } finally {
            TenantContext.clear(); // Bắt buộc xóa sạch để chống rò rỉ ThreadLocal
        }
    }
}
```

---

## Vector 8 — Lỗ hổng Luồng Xuất Excel / PDF / CSV & Tệp Báo cáo Bất đồng bộ (`EXPORT_BULK_ENDPOINT`)

- **Bản chất lỗi:**
  1. Hàm xuất Excel/PDF/CSV thường dùng `JdbcTemplate`, `StreamingResultSet`, hoặc native SQL riêng để tối ưu hiệu năng -> vô tình bỏ qua bộ lọc tenant chuẩn của ORM.
  2. Chức năng xuất bất đồng bộ trả về `jobId` (hoặc số thứ tự tăng dần `/api/exports/458/download`) nhưng endpoint tải kết quả chỉ tra `exportJobRepository.findById(jobId)` mà không kiểm tra `school_id` -> Trường A tải trọn file Excel học phí của Trường B!

### Java Spring Export — Vulnerable vs Secure

```java
// VULNERABLE: Endpoint xuất Excel lấy schoolId từ param và endpoint tải file không kiểm tra schoolId
@GetMapping("/api/exports/students.xlsx")
public void exportStudents(@RequestParam(required = false) Long schoolId, HttpServletResponse resp) {
    // Nếu schoolId == null -> câu SQL động bỏ qua WHERE school_id, xuất toàn bộ DB!
    excelExportService.writeStudents(schoolId, resp.getOutputStream());
}
```

```java
// SECURE: Bắt buộc lấy schoolId từ ngữ cảnh xác thực, kiểm tra không null, ghi audit log xuất dữ liệu
@GetMapping("/api/exports/students.xlsx")
public void exportStudents(
        @AuthenticationPrincipal AppUserPrincipal principal,
        HttpServletResponse resp) {
    Long schoolId = Objects.requireNonNull(principal.getSchoolId(), "Missing verified schoolId");
    auditLogService.recordBulkExport(principal.getUserId(), schoolId, "STUDENTS_XLSX");
    excelExportService.writeStudentsForSchool(schoolId, resp.getOutputStream());
}
```

---

## Vector 9 — Tiêm Khóa Ngoại Chéo Tenant (Cross-Tenant Foreign Key Hijacking / Mass Assignment)

- **Bản chất lỗi:** Khi tạo mới hoặc cập nhật bản ghi (ví dụ: thêm Học sinh hoặc tạo Hóa đơn ở Trường B), máy chủ gán đúng `student.setSchoolId(schoolB)` từ JWT, nhưng lại nhận thẳng `classId` hoặc `feePlanId` do client gửi lên mà **không kiểm tra `classId` đó có thuộc Trường B hay không**! Kết quả: bản ghi thuộc Trường B bị nối khóa ngoại sang lớp học/biểu phí của Trường A, gây rò rỉ dữ liệu khi `JOIN` hoặc làm sai lệch báo cáo tài chính của Trường A.

### Java / Node + PostgreSQL — Vulnerable vs Secure

```java
// VULNERABLE: Gán đúng schoolId cho student nhưng không kiểm tra classId thuộc cùng trường
Student s = new Student();
s.setSchoolId(currentSchoolId);
s.setClassId(dto.getClassId()); // Kẻ tấn công gửi classId của Trường A!
studentRepository.save(s);
```

```java
// SECURE (Tầng ứng dụng): Xác minh mọi khóa ngoại tham chiếu thuộc đúng currentSchoolId
SchoolClass targetClass = classRepository
        .findByIdAndSchoolId(dto.getClassId(), currentSchoolId)
        .orElseThrow(() -> new BadRequestException("Invalid class reference"));

Student s = new Student();
s.setSchoolId(currentSchoolId);
s.setClassId(targetClass.getId());
studentRepository.save(s);
```

```sql
-- SECURE (Tầng PostgreSQL — Chặn triệt để bằng Composite Foreign Key):
ALTER TABLE classes ADD CONSTRAINT uq_classes_school_id UNIQUE (school_id, id);
ALTER TABLE students
    ADD CONSTRAINT fk_students_class_same_school
    FOREIGN KEY (school_id, class_id)
    REFERENCES classes (school_id, id);
```

---

## Vector 10 — Tìm kiếm Toàn văn, Webhook, Log/Lỗi Lộ Tồn tại & Quyền Super-Admin Impersonation

- **Các điểm rò rỉ gián tiếp thường bị bỏ sót:**
  1. **Search Engine (Elasticsearch / OpenSearch / Meilisearch):** Chỉ mục dùng chung nhưng truy vấn quên `filter: [{ term: { tenant_id: verifiedTenantId } }]` hoặc cho phép gợi ý autocomplete toàn hệ thống.
  2. **Webhook / Callback Thanh toán (VietQR, Ngân hàng, Cổng thanh toán):** Xử lý callback theo `orderCode` ngắn hoặc trùng lặp mà không ràng buộc mã định danh trường/merchant hoặc xác thực chữ ký HMAC -> cộng nhầm học phí sang hóa đơn của trường khác.
  3. **Rò rỉ trạng thái tồn tại (Oracle Enumeration):** Trả về `403 Forbidden` khi ID tồn tại ở tenant khác nhưng `404 Not Found` khi ID không tồn tại -> kẻ tấn công dò được toàn bộ ID hợp lệ của tenant khác. **Chuẩn an toàn:** Luôn trả về **`404 Not Found`** đồng nhất khi truy cập đối tượng ngoài phạm vi tenant.
  4. **Tài khoản Super-Admin / Hỗ trợ kỹ thuật (Support Impersonation):** Cho phép nhân viên nội bộ chuyển ngang qua mọi trường bằng một cờ không giới hạn thời gian và không lưu vết. **Chuẩn an toàn:** Yêu cầu phiên giả lập có thời hạn ngắn (15–30 phút), ghi rõ `actor_user_id` + `impersonated_tenant_id` + lý do phiếu hỗ trợ vào Audit Log bất biến (append-only), và tách biệt hoàn toàn route nội bộ (`/internal-admin/**`) khỏi API khách hàng.

### Elasticsearch Query — Secure Pattern

```ts
// SECURE: Bắt buộc đưa tenant_id vào bộ lọc filter (không dùng query text dễ bị thao túng)
const result = await esClient.search({
  index: 'students-v1',
  body: {
    query: {
      bool: {
        must: [{ multi_match: { query: keyword, fields: ['full_name', 'student_code'] } }],
        filter: [{ term: { tenant_id: req.user.tenantId } }],
      },
    },
  },
});
```
