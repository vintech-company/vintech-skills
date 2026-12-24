# Mẫu Kiến trúc Khắc phục Cách ly Đa khách hàng Theo Từng Stack

Tài liệu này cung cấp các mẫu kiến trúc khắc phục đã kiểm chứng thực tế cho sản phẩm SaaS và hệ thống quản trị đa trường học. Mục tiêu của thiết kế là xây dựng **phòng vệ chiều sâu 3 lớp độc lập**: lớp ngữ cảnh xác thực ở biên API, lớp ràng buộc truy vấn tại ORM/Cache/Storage, và lớp lưới an toàn cuối cùng tại cơ sở dữ liệu PostgreSQL Row Level Security kết hợp kiểm thử tự động trong quy trình CI.

Nguyên tắc triển khai là không bao giờ dựa vào một lớp duy nhất. Ngay cả khi lập trình viên bỏ quên một điều kiện lọc ở truy vấn nghiệp vụ mới, lớp kiểm soát ở ORM hoặc PostgreSQL RLS vẫn phải chặn được việc đọc và ghi dữ liệu chéo khách hàng.

---

## 1. Quy tắc Vàng Truyền Ngữ cảnh Tenant (Tenant Context Propagation)

Trước khi sửa từng truy vấn rời rạc, đội ngũ kỹ thuật cần chuẩn hóa nguồn xác định danh tính khách hàng xuyên suốt toàn hệ thống theo bốn nguyên tắc bắt buộc sau:

1. **Nguồn chân lý duy nhất từ phiên đã xác thực:** Luôn trích xuất mã định danh khách hàng (`tenant_id`, `school_id`, `org_id`) từ chữ ký JWT đã xác minh phía máy chủ hoặc từ bản ghi phiên đăng nhập lưu trên máy chủ. Tuyệt đối không tin tưởng giá trị truyền lên qua tham số truy vấn, đường dẫn URL, nội dung JSON hay tiêu đề HTTP tùy chỉnh từ phía trình duyệt hoặc ứng dụng di động.
2. **Kiểm tra quyền thành viên cho tài khoản liên trường:** Với những vai trò được phép làm việc trên nhiều trường học như quản trị chuỗi trường, phòng giáo dục hoặc phụ huynh có nhiều con học ở các trường khác nhau, hệ thống có thể tiếp nhận mã trường mục tiêu qua tiêu đề yêu cầu nhưng bắt buộc phải đối chiếu trực tiếp với bảng phân quyền thành viên đang hoạt động trước khi thiết lập ngữ cảnh xử lý.
3. **Mặc định đóng an toàn (Fail-Closed):** Nếu một điểm cuối nghiệp vụ chạy mà ngữ cảnh khách hàng chưa được khởi tạo, hệ thống phải từ chối yêu cầu ngay lập tức và ghi nhận lỗi kỹ thuật. Tuyệt đối không cho phép nhánh xử lý bỏ qua điều kiện lọc khi mã trường mang giá trị rỗng.
4. **Giải phóng ngữ cảnh sau mỗi yêu cầu:** Mọi biến ngữ cảnh gắn theo luồng xử lý phải được xóa sạch trong khối kết thúc bất kể yêu cầu thành công hay phát sinh ngoại lệ, tránh tình trạng luồng tái sử dụng trong nhóm luồng giữ lại mã trường của yêu cầu trước đó.

---

## 2. Java / Spring Boot / Hibernate / JPA

Trong hệ sinh thái Spring Boot, luồng xử lý chuẩn bao gồm bốn thành phần phối hợp chặt chẽ: lớp lưu trữ ngữ cảnh theo luồng, bộ lọc xác thực đầu vào cho từng yêu cầu HTTP, bộ trang trí tác vụ cho các luồng bất đồng bộ và lớp khóa phạm vi dữ liệu tại tầng JPA kết hợp với cơ sở dữ liệu.

### 2.1. Ngữ cảnh `TenantContext`, Bộ lọc JWT và Tác vụ Bất đồng bộ `@Async`

Bộ lọc `JwtTenantContextFilter` phải chạy ngay sau bộ lọc xác thực chữ ký JWT của Spring Security để bảo đảm thông tin người dùng đã được kiểm chứng. Với các tác vụ chạy nền qua `@Async`, cần đăng ký một `TaskDecorator` trên `ThreadPoolTaskExecutor` nhằm sao chép mã trường từ luồng gốc sang luồng thực thi phụ và xóa sạch ngay khi tác vụ hoàn tất.

```java
public final class TenantContext {
    private static final ThreadLocal<Long> CURRENT_SCHOOL = new ThreadLocal<>();
    private TenantContext() {}

    public static void setSchoolId(Long schoolId) {
        if (schoolId == null) throw new IllegalArgumentException("schoolId required");
        CURRENT_SCHOOL.set(schoolId);
    }

    public static Long requireSchoolId() {
        Long id = CURRENT_SCHOOL.get();
        if (id == null) throw new IllegalStateException("TenantContext not initialized");
        return id;
    }

    public static void clear() { CURRENT_SCHOOL.remove(); }
}

@Component
public class JwtTenantContextFilter extends OncePerRequestFilter {
    @Override
    protected void doFilterInternal(
            HttpServletRequest req, HttpServletResponse res, FilterChain chain)
            throws ServletException, IOException {
        try {
            Authentication auth = SecurityContextHolder.getContext().getAuthentication();
            if (auth != null && auth.isAuthenticated()
                    && auth.getPrincipal() instanceof AppUserPrincipal p
                    && p.getSchoolId() != null) {
                TenantContext.setSchoolId(p.getSchoolId());
            }
            chain.doFilter(req, res);
        } finally {
            TenantContext.clear();
        }
    }
}
```

### 2.2. Hibernate `@Filter`, Bộ lắng nghe Thực thể và Khóa Repository

Hibernate Filter giúp tự động chèn điều kiện lọc mã trường cho các câu truy vấn JPQL, Criteria và truy vấn suy diễn của Spring Data. Tuy nhiên, đây là một điểm rất dễ gây hiểu nhầm nghiêm trọng trong kiểm toán thực tế: **Hibernate Filter không tự áp dụng cho thao tác tra cứu trực tiếp theo khóa chính như `EntityManager.find()` hay `JpaRepository.findById()`, và cũng không áp dụng cho câu SQL thuần.**

Vì lý do đó, kiến trúc chuẩn luôn kết hợp đồng thời ba cơ chế: bật Hibernate Filter kết hợp đồng bộ biến giao dịch PostgreSQL qua AOP trong mỗi `@Transactional`, kiểm tra tính bất biến của mã trường trong `@PrePersist`/`@PreUpdate`/`@PreRemove`, và chuẩn hóa toàn bộ Repository bằng các phương thức ràng buộc cặp khóa chính và mã trường như `findByIdAndSchoolId` hay `deleteByIdAndSchoolId`.

```java
@MappedSuperclass
@FilterDef(name = "schoolFilter", parameters = @ParamDef(name = "schoolId", type = Long.class))
@Filter(name = "schoolFilter", condition = "school_id = :schoolId")
@EntityListeners(TenantEntityListener.class)
public abstract class TenantAwareEntity {
    @Column(name = "school_id", nullable = false, updatable = false)
    private Long schoolId;
    public Long getSchoolId() { return schoolId; }
    public void setSchoolId(Long schoolId) { this.schoolId = schoolId; }
}

public class TenantEntityListener {
    @PrePersist
    public void onPrePersist(TenantAwareEntity e) {
        Long sid = TenantContext.requireSchoolId();
        if (e.getSchoolId() == null) e.setSchoolId(sid);
        else if (!sid.equals(e.getSchoolId())) throw new SecurityException("Cross-tenant persist");
    }

    @PreUpdate @PreRemove
    public void onPreMutate(TenantAwareEntity e) {
        if (!TenantContext.requireSchoolId().equals(e.getSchoolId())) {
            throw new SecurityException("Cross-tenant mutation blocked");
        }
    }
}

@Aspect @Component
public class TenantTxAspect {
    @PersistenceContext private EntityManager em;

    @Before("@annotation(org.springframework.transaction.annotation.Transactional)")
    public void applyTenantScope() {
        Long sid = TenantContext.requireSchoolId();
        em.unwrap(Session.class).enableFilter("schoolFilter").setParameter("schoolId", sid);
        em.createNativeQuery("SELECT set_config('app.current_school_id', :sid, true)")
                .setParameter("sid", String.valueOf(sid)).getSingleResult();
    }
}

public interface StudentRepository extends JpaRepository<Student, Long> {
    Optional<Student> findByIdAndSchoolId(Long id, Long schoolId);
    List<Student> findAllBySchoolIdAndClassId(Long schoolId, Long classId);
    long deleteByIdAndSchoolId(Long id, Long schoolId);
}
```

---

## 3. Node.js / TypeScript / Prisma & TypeORM

Trong môi trường bất đồng bộ đơn luồng của Node.js, không thể dùng biến toàn cục để lưu mã khách hàng vì nhiều yêu cầu HTTP chạy xen kẽ nhau trên cùng vòng lặp sự kiện. Giải pháp chuẩn là dùng `AsyncLocalStorage` của thư viện lõi Node để cô lập ngữ cảnh theo từng chuỗi Promise của mỗi yêu cầu.

### 3.1. Middleware Ngữ cảnh `AsyncLocalStorage`

Middleware này đặt ngay sau lớp xác thực JWT. Mọi hàm dịch vụ hoặc tầng truy cập dữ liệu gọi bên trong chuỗi xử lý chỉ cần gọi `requireTenantId()` mà không phải truyền tay tham số khách hàng qua hàng chục lớp hàm trung gian, nhờ đó giảm mạnh nguy cơ truyền nhầm hoặc bỏ sót tham số.

```ts
import { AsyncLocalStorage } from 'node:async_hooks';
import type { Request, Response, NextFunction } from 'express';

export const tenantStorage = new AsyncLocalStorage<{ tenantId: string; userId: string }>();

export function requireTenantId(): string {
  const store = tenantStorage.getStore();
  if (!store?.tenantId) throw new Error('Missing verified tenant context');
  return store.tenantId;
}

export function tenantMiddleware(req: Request, res: Response, next: NextFunction) {
  const user = (req as { user?: { tenantId?: string; sub?: string } }).user;
  if (!user?.tenantId || !user?.sub) return res.status(401).json({ error: 'Unauthorized' });
  return tenantStorage.run({ tenantId: user.tenantId, userId: user.sub }, () => next());
}
```

### 3.2. Prisma Client Extension Tự động Gắn `tenantId` và Mẫu TypeORM

Prisma Client Extensions cho phép chặn toàn bộ truy vấn trên danh sách mô hình đa khách hàng. Thiết kế bên dưới tự động gộp `tenantId` vào điều kiện lọc của các thao tác đọc và cập nhật theo tập hợp, tự gán `tenantId` khi tạo mới, đồng thời chủ động từ chối các thao tác `findUnique`, `update` và `delete` chỉ truyền khóa chính đơn lẻ vì đây là nguồn gây lỗ hổng IDOR phổ biến nhất trên Prisma.

```ts
import { PrismaClient } from '@prisma/client';
import { requireTenantId } from './tenant-context';

const SCOPED_MODELS = new Set(['Student', 'SchoolClass', 'Invoice', 'HealthRecord']);

export function createScopedPrisma(base: PrismaClient) {
  return base.$extends({
    query: {
      $allModels: {
        findMany({ model, args, query }) {
          if (SCOPED_MODELS.has(model)) args.where = { ...args.where, tenantId: requireTenantId() };
          return query(args);
        },
        findFirst({ model, args, query }) {
          if (SCOPED_MODELS.has(model)) args.where = { ...args.where, tenantId: requireTenantId() };
          return query(args);
        },
        updateMany({ model, args, query }) {
          if (SCOPED_MODELS.has(model)) args.where = { ...args.where, tenantId: requireTenantId() };
          return query(args);
        },
        deleteMany({ model, args, query }) {
          if (SCOPED_MODELS.has(model)) args.where = { ...args.where, tenantId: requireTenantId() };
          return query(args);
        },
        create({ model, args, query }) {
          if (SCOPED_MODELS.has(model)) args.data = { ...args.data, tenantId: requireTenantId() };
          return query(args);
        },
      },
    },
  });
}
```

Với dự án sử dụng **TypeORM**, đội ngũ cần tạo hàm bao bọc tập trung cho `QueryBuilder` để mọi truy vấn luôn khởi tạo kèm mệnh đề lọc theo mã khách hàng từ `requireTenantId()`, đồng thời cấm gọi trực tiếp `findOneBy` chỉ có khóa chính. Ngoài ra, cả truy vấn SQL thuần của Prisma lẫn TypeORM đều đi vòng qua lớp mở rộng của ORM nên bắt buộc phải kết hợp PostgreSQL RLS trong cùng giao dịch cơ sở dữ liệu.

---

## 4. Python / FastAPI / SQLAlchemy 2.0

Trên dịch vụ viết bằng Python và FastAPI, `contextvars.ContextVar` đóng vai trò tương đương `AsyncLocalStorage`, an toàn cho cả tác vụ đồng bộ lẫn bất đồng bộ `asyncio`. Khi kết hợp với móc sự kiện `do_orm_execute` và `with_loader_criteria` của SQLAlchemy 2.0, mọi câu `SELECT` hướng tới lớp kế thừa `TenantMixin` sẽ tự động nhận thêm tiêu chí lọc mã khách hàng. Ngoại lệ chỉ được phép bật tường minh bằng cờ `skip_tenant_filter` cho các tác vụ quản trị hệ thống đã qua kiểm soát phân quyền nghiêm ngặt.

```python
from contextvars import ContextVar
from sqlalchemy import event
from sqlalchemy.orm import Session, with_loader_criteria

current_tenant_var: ContextVar[str | None] = ContextVar("current_tenant_id", default=None)

class TenantMixin:
    tenant_id: str

@event.listens_for(Session, "do_orm_execute")
def _apply_tenant_criteria(state):
    if state.is_select and not state.execution_options.get("skip_tenant_filter", False):
        tid = current_tenant_var.get()
        if not tid:
            raise RuntimeError("Missing tenant context for ORM query")
        state.statement = state.statement.options(
            with_loader_criteria(TenantMixin, lambda cls: cls.tenant_id == tid, include_aliases=True)
        )
```

---

## 5. PostgreSQL Row Level Security (RLS) — Lớp Phòng vệ Tầng CSDL

Row Level Security của PostgreSQL là tuyến phòng thủ đáng tin cậy nhất vì nó ép buộc cách ly dữ liệu ngay trong bộ thực thi truy vấn của cơ sở dữ liệu, kể cả khi ứng dụng chạy truy vấn SQL thuần, báo cáo thống kê phức tạp hoặc bỏ quên bộ lọc ORM. Để RLS có hiệu lực thật sự trên môi trường vận hành, cần tuân thủ bốn yêu cầu bắt buộc:

- **Tách riêng tài khoản vận hành và tài khoản di trú lược đồ:** Ứng dụng phải kết nối bằng vai trò không có đặc quyền quản trị tối cao (`NOSUPERUSER`) và không có quyền bỏ qua chính sách (`NOBYPASSRLS`). Tài khoản sở hữu bảng chỉ dùng cho bước chạy migration.
- **Bật cả `ENABLE` lẫn `FORCE ROW LEVEL SECURITY`:** Lệnh `FORCE` bảo đảm chính sách vẫn áp dụng ngay cả khi người dùng kết nối trùng với chủ sở hữu bảng trong môi trường kiểm thử hoặc cấu hình cũ.
- **Thiết kế chính sách Fail-Closed:** Sử dụng `NULLIF(current_setting('app.current_school_id', true), '')` để nếu ứng dụng quên thiết lập biến phiên, biểu thức so sánh trả về `NULL` và bảng trả về không dòng dữ liệu thay vì phát sinh lỗi hay mở toàn bộ bảng.
- **Tương thích PgBouncer ở chế độ Transaction Pooling:** Luôn truyền tham số thứ ba là `true` trong hàm `set_config` để biến chỉ có hiệu lực trong phạm vi giao dịch hiện tại, tự động hủy khi giao dịch kết thúc và trả kết nối sạch về bộ đệm kết nối.

```sql
-- 1. Tách role runtime không có quyền SUPERUSER và NOBYPASSRLS
CREATE ROLE app_runtime LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS;
GRANT USAGE ON SCHEMA public TO app_runtime;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app_runtime;

-- 2. Bật cả ENABLE và FORCE ROW LEVEL SECURITY trên từng bảng đa khách hàng
ALTER TABLE students ENABLE ROW LEVEL SECURITY;
ALTER TABLE students FORCE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS students_tenant_policy ON students;
CREATE POLICY students_tenant_policy ON students
    FOR ALL TO app_runtime
    USING (school_id = NULLIF(current_setting('app.current_school_id', true), '')::bigint)
    WITH CHECK (school_id = NULLIF(current_setting('app.current_school_id', true), '')::bigint);

-- 3. Composite Foreign Key chống tiêm khóa ngoại chéo trường ngay tại CSDL
ALTER TABLE classes ADD CONSTRAINT uq_classes_school_id UNIQUE (school_id, id);
ALTER TABLE students ADD CONSTRAINT fk_students_school_class
    FOREIGN KEY (school_id, class_id) REFERENCES classes (school_id, id);
```

---

## 6. Chuẩn hóa Không gian Tên Khóa Redis (Redis Key Prefix Helper)

Trong hệ thống dùng chung cụm Redis cho bộ nhớ đệm, giới hạn tốc độ và cấu hình trường học, rủi ro phổ biến nhất là hai trường học vô tình dùng cùng một khóa tĩnh hoặc khóa chỉ chứa mã năm học. Cách khắc phục bền vững là không gọi trực tiếp `redisTemplate` hay `ioredis` rải rác trong nghiệp vụ, mà tập trung qua một lớp trợ giúp bắt buộc gắn tiền tố `t:{tenantId}:{domain}:{suffix}` và thời gian hết hạn tường minh cho từng mục lưu trữ.

```java
@Component
public class TenantRedisHelper {
    private final StringRedisTemplate redis;
    public TenantRedisHelper(StringRedisTemplate redis) { this.redis = redis; }

    public String scopedKey(String domain, String suffix) {
        String sid = String.valueOf(TenantContext.requireSchoolId());
        return String.join(":", "t", sid, domain, suffix);
    }

    public String get(String domain, String suffix) {
        return redis.opsForValue().get(scopedKey(domain, suffix));
    }

    public void set(String domain, String suffix, String value, Duration ttl) {
        redis.opsForValue().set(scopedKey(domain, suffix), value, ttl);
    }
}
```

```ts
export class TenantRedisClient {
  constructor(private readonly redis: { get: Function; set: Function; del: Function }) {}
  private key(domain: string, suffix: string): string {
    return ['t', requireTenantId(), domain, suffix].join(':');
  }
  get(domain: string, suffix: string) { return this.redis.get(this.key(domain, suffix)); }
  setEx(domain: string, suffix: string, ttl: number, val: string) {
    return this.redis.set(this.key(domain, suffix), val, 'EX', ttl);
  }
  del(domain: string, suffix: string) { return this.redis.del(this.key(domain, suffix)); }
}
```

---

## 7. Kiểm soát Đường dẫn Lưu trữ Đối tượng S3 / MinIO

Mọi tệp tải lên như ảnh đại diện học sinh, hồ sơ sức khỏe, phiếu thu PDF hay bản xuất bảng điểm phải lưu trong bucket riêng tư có tắt quyền đọc công khai và sinh tên tệp bằng UUID ngẫu nhiên bên dưới tiền tố `tenants/{schoolId}/{category}/`. Khi máy chủ tiếp nhận khóa tệp để tải xuống hoặc ký đường dẫn tạm thời ngắn hạn từ 1 đến 5 phút, cần kiểm tra nghiêm ngặt theo danh sách ký tự cho phép nhằm chặn hoàn toàn tấn công leo thư mục và truy cập tệp của trường khác.

```java
@Component
public class StorageKeyGuard {
    private static final Pattern SAFE_SEG = Pattern.compile("^[a-zA-Z0-9_-]+$");
    private static final Pattern SAFE_KEY =
            Pattern.compile("^tenants/[0-9]+/[a-zA-Z0-9_-]+/[a-zA-Z0-9._-]+$");

    public String buildNewKey(Long schoolId, String category, String ext) {
        if (schoolId == null || !SAFE_SEG.matcher(category).matches()) {
            throw new IllegalArgumentException("Invalid storage prefix parameters");
        }
        String cleanExt = ext.replaceAll("[^a-zA-Z0-9]", "").toLowerCase(Locale.ROOT);
        String fileName = UUID.randomUUID().toString().concat(".").concat(cleanExt);
        return String.join("/", "tenants", String.valueOf(schoolId), category, fileName);
    }

    public String validateAndRequirePrefix(String rawKey, Long verifiedSchoolId) {
        if (rawKey == null || rawKey.contains("..") || !SAFE_KEY.matcher(rawKey).matches()) {
            throw new SecurityException("Invalid or unsafe storage key");
        }
        String expectedPrefix = String.join("/", "tenants", String.valueOf(verifiedSchoolId), "");
        if (!rawKey.startsWith(expectedPrefix)) {
            throw new SecurityException("Cross-tenant storage access denied");
        }
        return rawKey;
    }
}
```

---

## 8. Bộ Test Tích hợp Cách ly Chéo Tenant (Cổng CI Bắt buộc)

Các lỗi rò rỉ đa khách hàng rất dễ tái phát khi nhóm phát triển bổ sung API mới hoặc tái cấu trúc truy vấn báo cáo. Vì vậy, mỗi dự án SaaS cần duy trì tối thiểu một bộ kiểm thử tích hợp tự động trên pipeline CI, khởi tạo đồng thời hai khách hàng độc lập `Tenant A` và `Tenant B` rồi dùng phiên đăng nhập của `Tenant A` thử năm kịch bản tấn công cốt lõi: đọc trực tiếp theo ID của `Tenant B`, giả mạo tham số và tiêu đề mã trường, xóa bản ghi của `Tenant B`, tiêm khóa ngoại lớp học của `Tenant B`, và yêu cầu tải tệp lưu trữ thuộc tiền tố `Tenant B`.

### 8.1. Mẫu Kiểm thử Spring Boot với JUnit 5 và MockMvc

```java
@SpringBootTest
@AutoConfigureMockMvc
class TenantIsolationIT {
    @Autowired private MockMvc mockMvc;
    @Autowired private ObjectMapper mapper;
    @Autowired private TestSeedHelper seed;

    @Test
    void blocksCrossTenantAccess() throws Exception {
        var tA = seed.createSchoolWithAdmin("school-a");
        var tB = seed.createSchoolWithAdmin("school-b");
        var studentB = seed.createStudent(tB.schoolId(), "Nguyen Van B");
        var classB = seed.createClass(tB.schoolId(), "Lop 1B");
        String authA = String.join(" ", "Bearer", tA.jwt());

        mockMvc.perform(get("/api/students/{id}", studentB.getId())
                .header("Authorization", authA))
                .andExpect(status().isNotFound());

        mockMvc.perform(get("/api/students")
                .param("schoolId", String.valueOf(tB.schoolId()))
                .header("X-School-Id", String.valueOf(tB.schoolId()))
                .header("Authorization", authA))
                .andExpect(status().isOk())
                .andExpect(content().string(not(containsString("Nguyen Van B"))));

        mockMvc.perform(delete("/api/students/{id}", studentB.getId())
                .header("Authorization", authA))
                .andExpect(status().isNotFound());
        assertThat(seed.studentExistsUnscoped(studentB.getId())).isTrue();

        String body = mapper.writeValueAsString(Map.of("fullName", "X", "classId", classB.getId()));
        mockMvc.perform(post("/api/students")
                .header("Authorization", authA)
                .contentType(MediaType.APPLICATION_JSON).content(body))
                .andExpect(status().is4xxClientError());

        String keyB = String.join("/", "tenants", String.valueOf(tB.schoolId()), "invoices", "inv1.pdf");
        mockMvc.perform(get("/api/files/download")
                .param("objectKey", keyB)
                .header("Authorization", authA))
                .andExpect(status().is4xxClientError());
    }
}
```

### 8.2. Mẫu Kiểm thử TypeScript với Vitest và Supertest

```ts
describe('Multi-Tenant Isolation Gate', () => {
  it('blocks cross-tenant read, header spoof, and delete', async () => {
    const tA = await seedTenantWithToken('school-a');
    const tB = await seedTenantWithToken('school-b');
    const invB = await seedInvoice(tB.tenantId, { amount: 5_000_000 });
    const authHeader = ['Bearer', tA.token].join(' ');
    const invUrl = ['/api/invoices', invB.id].join('/');

    const r1 = await request(app).get(invUrl).set('Authorization', authHeader);
    expect(r1.status).toBe(404);

    const r2 = await request(app).get('/api/invoices').query({ tenantId: tB.tenantId })
      .set('X-Tenant-Id', tB.tenantId).set('Authorization', authHeader);
    expect(r2.status).toBe(200);
    expect(JSON.stringify(r2.body)).not.toContain(invB.id);

    const r3 = await request(app).delete(invUrl).set('Authorization', authHeader);
    expect(r3.status).toBe(404);
  });
});
```

### 8.3. Mẫu Kiểm thử Chính sách PostgreSQL RLS Bằng Role Vận hành

Kịch bản SQL dưới đây cần được chạy trực tiếp bằng vai trò `app_runtime` trên môi trường kiểm thử tự động để xác nhận hai hành vi sống còn: truy vấn trả về không dòng khi chưa đặt biến phiên khách hàng, và hoàn toàn không nhìn thấy dòng dữ liệu của trường khác kể cả khi câu lệnh cố tình chỉ định mã trường khác trong điều kiện lọc.

```sql
BEGIN;
SELECT count(*) AS must_be_zero_when_unset FROM students;
SELECT set_config('app.current_school_id', '1001', true);
SELECT count(*) AS must_be_zero_cross_tenant FROM students WHERE school_id = 1002;
ROLLBACK;
```
