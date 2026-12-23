---
name: a05-ra-soat-du-lieu
description: >-
  Khám phá toàn diện kho mã nguồn, kiến trúc hệ thống, database schema (SQL, JPA,
  Prisma, TypeORM, DTO), frontend forms, mobile app, hạ tầng và quy trình nghiệp vụ
  để kiểm kê & phân loại dữ liệu cá nhân (Data Mapping / ROPA) theo Luật Bảo vệ
  dữ liệu cá nhân 91/2025/QH15, Nghị định 356/2025/NĐ-CP và Nghị định xử phạt
  330/2026/NĐ-CP (19/08/2026). Bắt buộc đối chiếu bằng chứng trong code và hỏi xác
  nhận người dùng mọi thông tin chưa rõ (chống tuyệt đối ảo giác/khai khống), phân
  loại DLCN cơ bản (Điều 3) vs nhạy cảm (Khoản 1 điểm a–m Điều 4), dữ liệu trẻ em
  (Điều 24), vai trò xử lý (K1/K3 Điều 21), miễn trừ DN nhỏ/siêu nhỏ/HKD (K2/K3
  Điều 38 Luật 91 & Điều 41 NĐ 356), và xuất ROPA + a05-profile.json.
---

# A05 Rà soát Dữ liệu — Khám phá Hệ thống & Phân loại Dữ liệu Cá nhân (Bước 1/4)

## Tệp tham chiếu & công cụ đi kèm
- **[`references/phan-loai-dlcn-nd356.md`](./references/phan-loai-dlcn-nd356.md)** — Bảng chuẩn 11 khoản DLCN cơ bản (`Điều 3`), 12 điểm `a–m` DLCN nhạy cảm (`Khoản 1 Điều 4` NĐ `356/2025/NĐ-CP`), bảo vệ dữ liệu trẻ em (`Điều 24`), nhân sự/tuyển dụng (`Điều 25`), AI/Big Data/Cloud (`Điều 29`), ma trận vai trò (`Điều 21`), và miễn trừ DN nhỏ/khởi nghiệp/siêu nhỏ/hộ kinh doanh (`Điều 38 Luật 91` & `Điều 41 NĐ 356`). **Đọc trước khi phân loại.**
- **[`references/kich-ban-phong-van-a05.md`](./references/kich-ban-phong-van-a05.md)** — Hướng dẫn **02 chế độ thu thập thông tin** (Option 1: tự điền nội dung kỹ thuật, để trống pháp nhân/cá nhân điền tay; Option 2: phỏng vấn từng vòng ngắn 3–5 câu/lượt) và danh mục đầy đủ 06 vòng thông tin cần điền.
- **[`templates/a05-profile.blank.json`](./templates/a05-profile.blank.json)** — **Mẫu khởi tạo TRỐNG chuẩn (`v2026.3`)** — dùng làm điểm xuất phát khi tạo hồ sơ mới để chống tuyệt đối lỗi sót dữ liệu ví dụ.
- **[`templates/a05-profile.sample.json`](./templates/a05-profile.sample.json)** — File ví dụ minh họa cấu trúc đã điền đầy đủ (chỉ dùng để tham khảo cách viết, **không copy nguyên để nộp**).
- **[`templates/ropa-data-mapping.template.md`](./templates/ropa-data-mapping.template.md)** — Mẫu Sổ nhật ký hoạt động xử lý dữ liệu (ROPA) kèm sơ đồ luồng dữ liệu (Data Flow Mermaid).
- **[`scripts/scan_pdpd_schema.py`](./scripts/scan_pdpd_schema.py)** — Script Python quét tự động mã nguồn Backend/SQL/DTO, Frontend forms và Mobile app (`AndroidManifest.xml`, `Info.plist`, `.dart`, `.swift`, `.tsx`, `.vue`...).
- **[`scripts/interview_a05_profile.py`](./scripts/interview_a05_profile.py)** — Script hỗ trợ cả **Option 1** (`--mode manual-checklist` xuất Phiếu tổng hợp các ô cần tự điền thủ công) và **Option 2** (`--mode next-round` sinh từng vòng 3–5 câu hỏi tiếng Việt đến khi đạt `0` trường trống).

## Nguyên tắc cốt lõi: KHÁM PHÁ THẬT → HỎI XÁC NHẬN → CẤM TUYỆT ĐỐI ẢO GIÁC
1. **Rủi ro pháp lý khi khai sai (Nghị định `330/2026/NĐ-CP`, hiệu lực `19/08/2026`):** Theo **Điều 55 NĐ 330/2026**, hành vi làm giả số liệu hoặc cung cấp thông tin sai lệch trong hồ sơ DPIA bị phạt **50–100 triệu đồng** và **buộc dừng hoạt động xử lý DLCN**. Do đó **TUYỆT ĐỐI không tự suy diễn hay khai khống** bất kỳ dữ liệu, số lượng chủ thể hay biện pháp bảo mật nào.
2. **Khám phá toàn bộ hệ thống:** Đọc toàn diện Backend (Entities, Migrations, SQL, Controllers, DTOs, Auth/MFA, Audit Log, Export Excel/PDF, Cron xóa dữ liệu), Frontend (form đăng ký/nhập liệu, upload ảnh CCCD/avatar, cookie/analytics, checkbox đồng ý), Mobile app (GPS, camera, push notification) và Hạ tầng (Docker, Nginx, DB config, backup, tích hợp ngân hàng/T-VAN/CA/Cloud/Email/AI).
3. **Tách bạch 02 cột bằng chứng:** Mọi phát hiện phải gắn rõ nguồn tệp thực tế (`VERIFIED_IN_CODE`). Mọi thông tin không thấy trong repo phải đưa vào danh sách **`CHƯA RÕ — CẦN NGƯỜI DÙNG XÁC NHẬN`** (`UNKNOWN`).
4. **Khởi tạo từ `a05-profile.blank.json`:** Luôn tạo hồ sơ mới từ file trống `a05-profile.blank.json`, chỉ điền các trường đã xác minh trong code hoặc được người dùng xác nhận.

## Quy trình thực hiện 06 bước

### Bước 1 — Khám phá toàn diện hệ thống & Quét tự động (Chế độ chỉ đọc)
1. Chạy script quét trường DLCN (không sửa code dự án; thêm `--all-files` nếu muốn quét rộng cả mọi controller/component):
   ```bash
   python3 <skill-dir>/scripts/scan_pdpd_schema.py <path-to-repo-or-sql> --out ropa-scan-report.md --json ropa-scan-report.json
   ```
2. Chủ động đọc các điểm trọng yếu trong repo để hiểu toàn bộ luồng dữ liệu:
   - Phạm vi sản phẩm (1 hệ thống hay nhiều sản phẩm cùng pháp nhân? Web + Mobile + Admin?).
   - Cơ chế xác thực & bảo mật thực tế (JWT/Session/Keycloak? MFA đã bật thật trên production chưa? Có RBAC/multi-tenant isolation, audit log, xuất Excel/PDF không?).
   - Cơ chế đồng ý (có màn hình/checkbox opt-in tách từng mục đích theo K4 Điều 9 Luật 91 & Điều 6 NĐ 356 chưa? Có lưu timestamp/version/IP không?).
   - Cơ chế thực hiện quyền chủ thể & xóa dữ liệu (có đáp ứng mốc **02 ngày làm việc phản hồi, 10 ngày xem/sửa, 15/20 ngày hạn chế, 20 ngày tự xóa / 30 ngày nếu có bên xử lý** theo Điều 5 NĐ 356 chưa?).
   - Có dùng **Big Data, AI, Blockchain, Metaverse, Cloud** (`Điều 29 Luật 91`, `Điều 8–11 NĐ 356`) không?

### Bước 2 — Phân loại DLCN Cơ bản (`Điều 3`), DLCN Nhạy cảm (`Khoản 1 điểm a–m Điều 4`) & Trẻ em (`Điều 24`)
Đối chiếu từng trường/luồng với [`references/phan-loai-dlcn-nd356.md`](./references/phan-loai-dlcn-nd356.md) và tránh **06 bẫy phân loại** hay gặp:
1. **Ảnh thẻ CCCD/CMND & tài khoản định danh điện tử (VNeID):** Thuộc **DLCN nhạy cảm — `Điểm i Khoản 1 Điều 4 NĐ 356`**, khác với chỉ lưu chuỗi số CCCD dạng text khi nghiệp vụ yêu cầu (`Khoản 7 Điều 3` — cơ bản). Nếu không eKYC, ghi rõ *"Không triển khai eKYC / không thu thập ảnh CCCD"*.
2. **Tình trạng sức khỏe** (chiều cao, cân nặng, BMI, dị ứng, bệnh án) → **`Điểm d Khoản 1 Điều 4 NĐ 356`**; **Sinh trắc học/di truyền** (vân tay, FaceID) → **`Điểm đ Khoản 1 Điều 4 NĐ 356`**; **Vị trí định vị GPS** → **`Điểm h Khoản 1 Điều 4 NĐ 356`**.
3. **Phân biệt chuẩn `Điểm k Khoản 1 Điều 4 NĐ 356` (Tài chính/Ngân hàng):** Chỉ bao gồm tên đăng nhập/mật khẩu tài khoản ngân hàng, thông tin thẻ ngân hàng, lịch sử giao dịch tài khoản ngân hàng và thông tin tài chính/tín dụng/chứng khoán/bảo hiểm **tại TCTD, chi nhánh NH nước ngoài, trung gian thanh toán, chứng khoán, bảo hiểm, tổ chức được phép khác**. Hóa đơn/biên lai thương mại thông thường của doanh nghiệp KHÔNG chứa số thẻ/STK ngân hàng hay sao kê ngân hàng cần đánh giá cẩn trọng, tránh gắn nhầm thành nhạy cảm làm sai kết luận miễn giảm SME!
4. **Dữ liệu theo dõi hành vi trên không gian mạng** (log hành vi, thiết bị, cookie tracking, FCM token) → **`Điểm l Khoản 1 Điều 4 NĐ 356`**.
5. **Dữ liệu trẻ em (< 16 tuổi / học sinh):** Không phải "Điều 4.12" — được điều chỉnh riêng tại **`Điều 24 Luật 91/2025/QH15`** (bắt buộc xác minh độ tuổi; cần đồng ý của cha/mẹ/người đại diện theo pháp luật; khi công bố thông tin đời sống riêng tư của trẻ từ **đủ 07 tuổi trở lên** phải có đồng ý của **CẢ trẻ em VÀ cha/mẹ/người đại diện theo pháp luật**).
6. **Dữ liệu tuyển dụng & người lao động (`Điều 25 Luật 91`):** Phải xóa/hủy hồ sơ ứng viên không trúng tuyển (trừ khi có thỏa thuận khác), thông báo rõ khi giám sát hình ảnh/âm thanh/định vị nơi làm việc, và xóa/hủy theo quy định khi chấm dứt HĐLĐ.

### Bước 3 — Xác định Vai trò Pháp lý (`Điều 21 Luật 91`) & Các bên liên quan (`Phần B Mẫu 10`)
Phân định rõ vai trò cho từng luồng nghiệp vụ:
- **Bên kiểm soát DLCN / Bên kiểm soát và xử lý DLCN (`Khoản 1 Điều 21 Luật 91`):** Quyết định mục đích & phương tiện xử lý → **bắt buộc lập, lưu giữ và nộp 01 bản chính DPIA trong 60 ngày**.
- **Bên xử lý DLCN (`Khoản 3 Điều 21 Luật 91` & `Điều 19 NĐ 356`):** Xử lý thay mặt Bên kiểm soát theo hợp đồng → **lập và lưu giữ hồ sơ theo thỏa thuận hợp đồng với Bên kiểm soát** và phối hợp cung cấp thông tin/hoàn thiện hồ sơ (khác NĐ 13/2023 cũ!).
- Lập danh sách **Bên xử lý (Processor)** và **Bên thứ ba** cho **Phần B Mẫu 10**, xác nhận chuyển giao trong nước (`Điều 17 Luật 91`) có thu phí hay không thu phí, có tham gia sàn dữ liệu không.

### Bước 4 — Đề xuất 02 Chế độ hoàn thiện thông tin còn thiếu (Option 1 vs Option 2)
Trình bày ngắn gọn toàn bộ bằng chứng kỹ thuật đã khám phá được trong code, khởi tạo `a05-profile.json` từ `a05-profile.blank.json` và điền sẵn **Nhóm A** (phân loại DLCN, luồng dữ liệu, mục đích, biện pháp kỹ thuật thấy trong code, rủi ro sơ bộ). Sau đó **hỏi người dùng chọn 01 trong 02 chế độ** (xem chi tiết tại [`references/kich-ban-phong-van-a05.md`](./references/kich-ban-phong-van-a05.md)):

- **Option 1 — Tự điền phần nội dung kỹ thuật, để trống thông tin pháp nhân/cá nhân để điền thủ công (Bảo mật tối đa — không cần nhập MST/Họ tên/SĐT vào chat AI):**
  - Giữ nguyên các trường định danh pháp nhân, cá nhân DPO, số hợp đồng ở dạng `[CẦN DOANH NGHIỆP ĐIỀN - ...]`.
  - Chạy lệnh xuất **Phiếu tổng hợp các mục cần tự điền thủ công** (`phieu-can-tu-dien.md`):
    ```bash
    python3 <skill-dir>/scripts/interview_a05_profile.py --profile a05-profile.json --mode manual-checklist --out phieu-can-tu-dien.md
    ```
  - Xuất luôn bản dự thảo HTML (các ô cần điền được tô vàng nổi bật) để người dùng tự điền trên máy vào `a05-profile.json` rồi chạy lại `render_a05_html.py`.

- **Option 2 — Phỏng vấn từng vòng ngắn để AI hỏi và điền trọn gói (Interactive Interview Wizard):**
  - Chạy lệnh lấy đúng **01 vòng 3–5 câu hỏi ngắn gọn bằng tiếng Việt** (không bao giờ đổ 20–30 câu cùng lúc!):
    ```bash
    python3 <skill-dir>/scripts/interview_a05_profile.py --profile a05-profile.json --mode next-round --batch-size 5
    ```
  - Hỏi lần lượt 06 vòng (1. Pháp nhân & ĐKKD → 2. DPO & bảo mật K5 Đ13 → 3. Mốc ngày & Quy mô → 4. Hạ tầng & Bảo mật thực tế → 5. Đối tác Phần B & Cloud nước ngoài → 6. Tài liệu đính kèm QĐ 778).
  - Sau mỗi lượt trả lời, ghi ngay vào `a05-profile.json` rồi gọi lại `--mode next-round` cho đến khi còn `0` trường trống (người dùng vẫn có thể nói `"để trống"` với bất kỳ mục nhạy cảm nào để tự điền sau).

### Bước 5 — Kiểm tra Miễn trừ (`Điều 38 Luật 91/2025` & `Điều 41 NĐ 356/2025`)
Phân biệt **CHÍNH XÁC 02 nhóm miễn trừ** (cả 02 nhóm đều **MẤT QUYỀN MIỄN** nếu dính 1 trong 3 tiêu chí loại trừ: *(i) kinh doanh dịch vụ xử lý DLCN, (ii) trực tiếp xử lý DLCN nhạy cảm, hoặc (iii) xử lý quy mô lớn từ 100.000 chủ thể trở lên*):
1. **Doanh nghiệp nhỏ & Doanh nghiệp khởi nghiệp (`Khoản 2 Điều 38 Luật 91`):** Được lựa chọn thực hiện hoặc không thực hiện `Điều 21` (DPIA), `Điều 22` (cập nhật) và `K2 Điều 33` (DPO) trong thời hạn **05 năm** (`01/01/2026–31/12/2030`).
2. **Hộ kinh doanh (`household`) & Doanh nghiệp siêu nhỏ (`micro`) (`Khoản 3 Điều 38 Luật 91`):** **Không phải thực hiện** `Điều 21`, `Điều 22` và `K2 Điều 33` (**không bị giới hạn 5 năm**).
- **CẢNH BÁO BẮT BUỘC:** Cả Khoản 2 và Khoản 3 Điều 38 **KHÔNG MIỄN `Điều 20` (Chuyển DLCN xuyên biên giới — DTIA)**, KHÔNG miễn nghĩa vụ xin đồng ý (`Điều 9`), bảo đảm quyền chủ thể (`Điều 4–5 NĐ 356`) và thông báo sự cố 72 giờ (`Điều 23 Luật 91`)!

### Bước 6 — Xuất 02 sản phẩm bàn giao cho các bước tiếp theo
1. **`ropa-data-mapping.md`** (theo mẫu [`templates/ropa-data-mapping.template.md`](./templates/ropa-data-mapping.template.md)).
2. **`a05-profile.json`** (khởi tạo từ [`templates/a05-profile.blank.json`](./templates/a05-profile.blank.json)) — chỉ điền thông tin đã xác minh; mọi mục còn thiếu giữ nguyên `[CẦN DOANH NGHIỆP ĐIỀN - ...]`.

## Quy tắc an toàn bắt buộc
- Không bao giờ tự bịa thông tin pháp nhân, số ĐKKD, nhân sự DPO hay biện pháp bảo mật chưa tồn tại.
- Không đưa dữ liệu thật từ database production vào báo cáo mẫu hoặc kho Git công khai; nhắc người dùng thêm `a05-profile.json` và thư mục hồ sơ xuất ra vào `.gitignore`.
