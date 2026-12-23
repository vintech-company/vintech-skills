---
name: a05-ra-soat-du-lieu
description: >-
  Khám phá toàn diện kho mã nguồn, kiến trúc hệ thống, database schema (SQL, JPA,
  Prisma, TypeORM, DTO), frontend forms, mobile app, hạ tầng và quy trình nghiệp vụ
  để kiểm kê & phân loại dữ liệu cá nhân (Data Mapping / ROPA) theo Luật Bảo vệ
  dữ liệu cá nhân 91/2025/QH15 và Nghị định 356/2025/NĐ-CP (thay thế NĐ 13/2023).
  Bắt buộc đối chiếu bằng chứng trong code và hỏi xác nhận người dùng mọi thông tin
  chưa rõ (chống tuyệt đối ảo giác/suy diễn), xác định DLCN cơ bản (Điều 3) vs nhạy
  cảm (Điều 4), vai trò xử lý, miễn giảm DN nhỏ/khởi nghiệp (Điều 38 Luật 91 & Điều 41
  NĐ 356), và xuất ROPA + a05-profile.json cho a05-soan-ho-so-xu-ly và a05-chuyen-du-lieu-nuoc-ngoai.
---

# A05 Rà soát Dữ liệu — Khám phá Hệ thống & Phân loại Dữ liệu Cá nhân (Bước 1/4)

## Tệp tham chiếu & công cụ đi kèm
- **[`references/phan-loai-dlcn-nd356.md`](./references/phan-loai-dlcn-nd356.md)** — Bảng chuẩn 11 nhóm DLCN cơ bản (Điều 3), 12 nhóm DLCN nhạy cảm (Điều 4), quy tắc dữ liệu trẻ em, ma trận xác định vai trò và điều kiện miễn giảm 5 năm (Điều 38 Luật 91/2025/QH15 & Điều 41 NĐ 356/2025/NĐ-CP). **Đọc trước khi phân loại.**
- **[`templates/a05-profile.sample.json`](./templates/a05-profile.sample.json)** — Schema chuẩn dùng chung (`v2026.2`) cho cả chuỗi 4 skill A05 (hỗ trợ cả DPIA 1 sản phẩm và DPIA gộp nhiều sản phẩm cùng pháp nhân, kèm Phần B các bên liên quan).
- **[`templates/ropa-data-mapping.template.md`](./templates/ropa-data-mapping.template.md)** — Mẫu Sổ nhật ký hoạt động xử lý dữ liệu (ROPA) kèm sơ đồ luồng dữ liệu (Data Flow Mermaid).
- **[`scripts/scan_pdpd_schema.py`](./scripts/scan_pdpd_schema.py)** — Script Python quét tự động mã nguồn/SQL/Entity/DTO để phát hiện trường DLCN cơ bản & nhạy cảm.

## Nguyên tắc cốt lõi: KHÁM PHÁ THẬT → HỎI XÁC NHẬN → CẤM TUYỆT ĐỐI ẢO GIÁC
1. **Không chỉ nhìn tên bảng:** Phải khám phá toàn bộ hệ thống hiện có trong repo — Backend (Entities, Migrations, SQL, Controllers, DTOs, Auth/MFA, Audit Log, Export Excel/PDF, Cron xóa dữ liệu), Frontend (form nhập liệu, upload ảnh CCCD/avatar, cookie/analytics, checkbox đồng ý), Mobile app (GPS, push notification, quyền camera/thiết bị) và Hạ tầng (Docker, Nginx, DB config, backup, tích hợp ngân hàng/T-VAN/CA/Cloud/Email).
2. **Tách bạch 02 cột bằng chứng:** Mọi phát hiện phải gắn rõ nguồn tệp thực tế (`VERIFIED_IN_CODE`). Mọi thông tin không thấy trong repo phải đưa vào danh sách **`CHƯA RÕ — CẦN NGƯỜI DÙNG XÁC NHẬN`** (`UNKNOWN`).
3. **Cổng Hỏi & Xác nhận bắt buộc (Mandatory Clarification Gate):** Trước khi chốt `a05-profile.json`, **BẮT BUỘC hỏi người dùng xác nhận từng nhóm thông tin chưa rõ**. Tuyệt đối không tự bịa số ĐKKD, MST, tên DPO, chứng chỉ, quy mô người dùng, nhà cung cấp DC, hay khai khống MFA/DR/eKYC/ISO 27001 khi chưa xác minh thực tế!

## Quy trình thực hiện 06 bước

### Bước 1 — Khám phá toàn diện hệ thống & Quét tự động (Chế độ chỉ đọc)
1. Chạy script quét trường DLCN (không sửa code dự án):
   ```bash
   python3 <skill-dir>/scripts/scan_pdpd_schema.py <path-to-repo-or-sql> --out ropa-scan-report.md --json ropa-scan-report.json
   ```
2. Chủ động đọc thêm các điểm trọng yếu trong repo để hiểu toàn bộ luồng dữ liệu:
   - Cấu trúc module/repo (1 sản phẩm hay nhiều sản phẩm cùng hệ sinh thái? Web + Mobile + Admin?).
   - Cơ chế xác thực & bảo mật thực tế (JWT/Session/Keycloak? Đã bật MFA chưa? Có RBAC/multi-tenant isolation không? Có audit log & chức năng xuất Excel/PDF không?).
   - Cơ chế đồng ý (có màn hình/checkbox opt-in chưa? Có lưu timestamp/version không?).
   - Cơ chế xóa/ẩn danh (hard-delete, soft-delete, hay giữ chứng từ theo Luật Kế toán/Thuế?).
   - Tích hợp bên ngoài (ngân hàng, cổng thanh toán, hóa đơn điện tử/T-VAN, CA ký số, SMS, email, FCM/Firebase, Cloud S3/GCP, analytics).

### Bước 2 — Phân loại DLCN Cơ bản vs DLCN Nhạy cảm (Điều 3 & Điều 4 NĐ 356/2025)
Đối chiếu từng trường/luồng với [`references/phan-loai-dlcn-nd356.md`](./references/phan-loai-dlcn-nd356.md) và kiểm tra kỹ **06 bẫy phân loại** trên hệ thống Việt Nam:
1. **Ảnh thẻ CCCD/CMND / eKYC / sinh trắc học** là **DLCN nhạy cảm** (Khoản 5 & 9 Điều 4) — phân biệt rõ với chỉ lưu chuỗi số CCCD dạng text khi nghiệp vụ yêu cầu (Khoản 7 Điều 3 — cơ bản). Nếu hệ thống **không triển khai eKYC**, ghi rõ *"Không triển khai eKYC / không thu thập ảnh CCCD"*.
2. **Hồ sơ sức khỏe** (chiều cao, cân nặng, BMI, dị ứng, bệnh án) là **DLCN nhạy cảm** (Khoản 4 Điều 4).
3. **Dữ liệu trẻ em (< 16 tuổi / học sinh)** thuộc chế độ bảo vệ đặc thù (Khoản 12 Điều 4) — bắt buộc cơ chế đồng ý của cha/mẹ/người giám hộ (và trẻ từ đủ 7 tuổi trở lên).
4. **Thông tin tài chính, giao dịch ngân hàng, lịch sử thanh toán/biên lai, thu nhập/khấu trừ thuế** thuộc **DLCN nhạy cảm** (Khoản 10 Điều 4).
5. **Nhật ký theo dõi hành vi trực tuyến / thiết bị / IP / FCM token / analytics định danh** và **vị trí GPS** thuộc **DLCN nhạy cảm** (Khoản 8 & 11 Điều 4).
6. **Thông tin đăng nhập / mật khẩu / phiên** cần kiểm soát chặt cơ chế băm (bcrypt/Argon2) và bảo vệ phiên.

### Bước 3 — Xác định Vai trò Pháp lý & Các bên liên quan (Phần B Mẫu 10)
Xác định rõ vai trò cho từng luồng nghiệp vụ (một doanh nghiệp có thể đồng thời giữ hơn 1 vai trò):
- **Bên kiểm soát / Bên kiểm soát và xử lý DLCN** (tài khoản người dùng, nhân sự, dữ liệu trực tiếp do doanh nghiệp quyết định mục đích).
- **Bên xử lý DLCN (Processor)** (khi vận hành nền tảng SaaS xử lý dữ liệu thay mặt khách hàng/nhà trường/người nộp thuế theo hợp đồng dịch vụ).
- **Lập danh sách Bên xử lý phụ & Bên thứ ba** cho **Phần B Mẫu 10**: nhà cung cấp DC/Cloud, T-VAN, CA, cổng thanh toán, ngân hàng, cơ quan nhà nước (CQT, Cục A05...), và xác nhận rõ việc chuyển giao trong nước (Điều 17 Luật 91) là **không thu phí** hay **có thu phí**, có **tham gia sàn dữ liệu** không.

### Bước 4 — Cổng Hỏi & Xác nhận Bắt buộc với Người dùng (Trước khi điền hồ sơ)
Trình bày ngắn gọn những gì đã khám phá được trong code, sau đó **hỏi người dùng xác nhận** mọi mục chưa có bằng chứng rõ trong repo (chia nhóm gọn, hỏi tuần tự hoặc dùng danh mục rõ ràng):
1. **Phạm vi hồ sơ:** Làm DPIA riêng cho 1 hệ thống hay **gộp nhiều sản phẩm/nền tảng** của cùng 1 doanh nghiệp?
2. **Thông tin pháp nhân (theo ĐKKD mới nhất):** Tên tiếng Việt/Anh/viết tắt, loại hình DN, MST/số GCN ĐKDN, ngày/nơi cấp, địa chỉ trụ sở chính & địa chỉ giao dịch, người đại diện pháp luật, quy mô DN (`siêu nhỏ/nhỏ/vừa/lớn`, có phải DN khởi nghiệp không).
3. **Bộ phận / Nhân sự DPO:** Nội bộ hay thuê ngoài? Họ tên, chức vụ, SĐT, email, số & ngày Quyết định phân công; xác nhận đủ 03 tiêu chuẩn NĐ 356/2025 (Cao đẳng+, ≥ 2 năm kinh nghiệm, đã đào tạo chuyên môn BVDLCN).
4. **Thực tế hạ tầng & bảo mật (tránh khai khống):** Máy chủ production đặt tại DC nào ở Việt Nam (FPT, Viettel, VNPT, CMC...) hay Cloud nước ngoài? Có site DR riêng không? MFA đã bật thật trên production chưa? Có pentest định kỳ hay chứng nhận ATTT/TCVN nào chưa?
5. **Mốc thời gian & Quy mô thực tế:** Ngày đầu tiên bắt đầu xử lý DLCN (tính hạn **60 ngày** theo Điều 21 Luật 91), ngày bắt đầu chuyển xuyên biên giới (nếu có — Điều 20 Luật 91), tổng số chủ thể dữ liệu ước tính hiện tại (cơ bản vs nhạy cảm — đối chiếu ngưỡng `100.000` cơ bản / `10.000` nhạy cảm và điều kiện miễn giảm Điều 38 Luật 91 / Điều 41 NĐ 356).
6. **Chuyển giao & Đối tác (Phần B):** Tên pháp nhân, MST, số hợp đồng của các đối tác hạ tầng/thanh toán/T-VAN/CA/Cloud (hoặc đánh dấu `[CẦN DOANH NGHIỆP ĐIỀN]` nếu chưa sẵn sàng).

### Bước 5 — Kiểm tra Miễn giảm 5 năm (Điều 38 Luật 91/2025 & Điều 41 NĐ 356/2025)
Đánh giá minh bạch 03 điều kiện loại trừ miễn giảm của DN nhỏ / siêu nhỏ / khởi nghiệp / hộ kinh doanh (chỉ cần dính **1 trong 3** → **KHÔNG được miễn**, bắt buộc lập DPIA & chỉ định DPO):
1. Kinh doanh dịch vụ xử lý dữ liệu cá nhân cho bên thứ ba;
2. Trực tiếp xử lý **DLCN nhạy cảm** (gồm dữ liệu trẻ em, sức khỏe, tài chính/ngân hàng, ảnh CCCD...);
3. Quy mô xử lý tích lũy **từ 100.000 chủ thể dữ liệu trở lên**.

### Bước 6 — Xuất 02 sản phẩm bàn giao cho các bước tiếp theo
1. **`ropa-data-mapping.md`** (theo mẫu [`templates/ropa-data-mapping.template.md`](./templates/ropa-data-mapping.template.md)) — gồm bảng ánh xạ trường dữ liệu, luồng xử lý từng sản phẩm, đối tác liên quan và sơ đồ Mermaid Data Flow.
2. **`a05-profile.json`** (dựa trên [`templates/a05-profile.sample.json`](./templates/a05-profile.sample.json)) — chỉ điền thông tin đã xác minh trong code hoặc được người dùng xác nhận; mọi mục còn thiếu giữ nguyên `[CẦN DOANH NGHIỆP ĐIỀN - ...]`.

## Quy tắc an toàn bắt buộc
- Không bao giờ tự bịa thông tin pháp nhân, số ĐKKD, ngày cấp, nhân sự DPO hay biện pháp bảo mật chưa tồn tại.
- Không đưa dữ liệu thật từ database production (danh sách khách hàng, học sinh, CCCD thật) vào báo cáo mẫu hoặc kho Git công khai; chỉ ghi **tên bảng, tên cột, kiểu dữ liệu, ví dụ ẩn danh**.
- Nhắc người dùng thêm `a05-profile.json` và thư mục hồ sơ xuất ra vào `.gitignore`.
