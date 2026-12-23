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
- **[`templates/a05-profile.blank.json`](./templates/a05-profile.blank.json)** — **Mẫu khởi tạo TRỐNG chuẩn (`v2026.3`)** — dùng làm điểm xuất phát khi tạo hồ sơ mới để chống tuyệt đối lỗi sót dữ liệu ví dụ.
- **[`templates/a05-profile.sample.json`](./templates/a05-profile.sample.json)** — File ví dụ minh họa cấu trúc đã điền đầy đủ (chỉ dùng để tham khảo cách viết, **không copy nguyên để nộp**).
- **[`templates/ropa-data-mapping.template.md`](./templates/ropa-data-mapping.template.md)** — Mẫu Sổ nhật ký hoạt động xử lý dữ liệu (ROPA) kèm sơ đồ luồng dữ liệu (Data Flow Mermaid).
- **[`scripts/scan_pdpd_schema.py`](./scripts/scan_pdpd_schema.py)** — Script Python quét tự động mã nguồn Backend/SQL/DTO, Frontend forms và Mobile app (`AndroidManifest.xml`, `Info.plist`, `.dart`, `.swift`, `.tsx`, `.vue`...).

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

### Bước 4 — Cổng Hỏi & Xác nhận Bắt buộc với Người dùng (Trước khi điền `a05-profile.json`)
Trình bày ngắn gọn bằng chứng đã quét trong code, sau đó **hỏi người dùng xác nhận** mọi mục chưa có bằng chứng rõ:
1. **Phạm vi & Chủ thể nộp:** Làm DPIA cho 1 sản phẩm hay **gộp nhiều sản phẩm** cùng pháp nhân? Chủ thể nộp là **tổ chức** (`Mẫu 01a/02a/03a`) hay **cá nhân** (`Mẫu 01b/02b/03b`)?
2. **Thông tin pháp nhân & Quy mô:** Tên ĐKKD, MST, số/ngày/nơi cấp GCNĐKDN, trụ sở chính & địa chỉ giao dịch, người đại diện pháp luật; phân loại quy mô (`hộ kinh doanh` / `siêu nhỏ` / `nhỏ` / `vừa` / `lớn` / `khởi nghiệp`).
3. **Bộ phận / Nhân sự DPO (`Điều 13–16 NĐ 356`):** Nội bộ (Cao đẳng+, **≥ 02 năm kinh nghiệm kể từ ngày tốt nghiệp**, đã đào tạo bồi dưỡng, **đã ký Thỏa thuận trách nhiệm bảo mật theo K5 Điều 13 chưa** — phạt 10–20tr theo Đ57 NĐ 330/2026 nếu thiếu!) hay thuê ngoài (cá nhân ≥ 03 năm chuyên sâu theo Điều 15, tổ chức ≥ 03 nhân sự đạt chuẩn theo Điều 16)?
4. **Thực tế hạ tầng, AI/Big Data/Cloud & bảo mật:** Server đặt tại DC nào ở VN hay Cloud nước ngoài? Có site DR riêng không? MFA đã bật thật trên production chưa? Có dùng AI/Big Data/Blockchain/eKYC/GPS thực tế không?
5. **Mốc thời gian & Quy mô thực tế:** Ngày đầu tiên xử lý DLCN (tính hạn **60 ngày**), ngày đầu tiên chuyển xuyên biên giới (nếu có), tổng số chủ thể cơ bản & nhạy cảm hiện tại (đối chiếu ngưỡng `100.000` cơ bản / `10.000` nhạy cảm).
6. **Chuyển giao & Đối tác (Phần B):** Tên pháp nhân, MST, số hợp đồng các Bên xử lý / Bên thứ ba.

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
