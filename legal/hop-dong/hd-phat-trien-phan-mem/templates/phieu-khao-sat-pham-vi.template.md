# Phiếu Khảo sát Phạm vi Kỹ thuật & Bằng chứng Dự án (Phục vụ Soạn thảo Hợp đồng Phần mềm)

- **Dự án / Nguồn quét:** `<đường dẫn kho mã nguồn / thư mục tài liệu>`
- **Ngày khảo sát:** `<YYYY-MM-DD>`
- **Nguyên tắc chống ảo giác:** Chỉ ghi nhận vào cột **`VERIFIED_IN_PROJECT`** những gì có bằng chứng trực tiếp trong tệp mã nguồn / schema / tài liệu; mọi hạng mục chưa có bằng chứng bắt buộc chuyển sang **`UNKNOWN — CẦN NGƯỜI DÙNG XÁC NHẬN`**.

---

## 1. Bằng chứng Kỹ thuật Đã Xác minh (`VERIFIED_IN_PROJECT`)

### 1.1. Nền tảng & Ngăn xếp Công nghệ (Tech Stack)
| Thành phần | Công nghệ / Framework phát hiện | Tệp bằng chứng |
|---|---|---|
| Frontend / Mobile | `<VD: React 18, Next.js, Flutter...>` | `<package.json / pubspec.yaml>` |
| Backend / API | `<VD: Spring Boot, Node.js, FastAPI...>` | `<pom.xml / pyproject.toml>` |
| Cơ sở dữ liệu & Cache | `<VD: PostgreSQL, MySQL, Redis...>` | `<docker-compose.yml / schema.sql>` |
| Hạ tầng & Đóng gói | `<VD: Docker, Nginx, GitHub Actions...>` | `<Dockerfile / nginx.conf>` |

### 1.2. Phân hệ / Thực thể Nghiệp vụ Phát hiện (Gợi ý cho Phụ lục A — SRS)
| STT | Phân hệ / Thực thể | Mô tả tóm tắt theo code/schema | Tệp bằng chứng |
|---:|---|---|---|
| 1 | `<Module / Domain>` | `<Tính năng / bảng CSDL phát hiện>` | `<đường dẫn tệp>` |

### 1.3. Tích hợp API / Dịch vụ Bên thứ ba & Phụ thuộc Hạ tầng
| Dịch vụ / Nhà cung cấp | Vai trò | Vị trí máy chủ (VN / Nước ngoài) | Tác động hợp đồng (Loại trừ / DPA / DTIA) |
|---|---|---|---|
| `<VD: AWS / Firebase / VietQR / Cổng HĐĐT...>` | `<Lưu trữ / Push / Thanh toán / Hóa đơn...>` | `<Cần xác minh region thực tế>` | `<Phụ thuộc bên thứ ba / DTIA Điều 20 Luật 91>` |

### 1.4. Tín hiệu Dữ liệu Cá nhân & Yêu cầu Bảo mật (Luật 91/2025 & NĐ 356/2025)
- **DLCN cơ bản (`Điều 3 NĐ 356`):** `<Họ tên, SĐT, email, địa chỉ...>`
- **DLCN nhạy cảm (`Khoản 1 điểm a–m Điều 4 NĐ 356`):** `<Ảnh CCCD, sức khỏe, sinh trắc học, GPS, ngân hàng, tracking...>`
- **Dấu hiệu dữ liệu trẻ em (`Điều 24 Luật 91`):** `<Có / Không phát hiện>`
- **Tín hiệu hóa đơn điện tử / giao dịch điện tử (`Luật 20/2023`, `NĐ 70/2025`):** `<Có / Không phát hiện>`

---

## 2. Danh mục Chưa rõ — Bắt buộc Hỏi Xác nhận Người dùng (`UNKNOWN`)

1. **Chế độ pháp lý & Vị thế:** Hợp đồng Thương mại (`commercial`), Dân sự (`civil`) hay Vốn NSNN (`public_budget`)? Vị thế đàm phán (`balanced` / `client_favorable` / `vendor_favorable`)? Hình thức giá (`fixed_price` / `tm_with_cap`)?
2. **Thông tin định danh Hai Bên:** Tên đầy đủ, MST/CCCD, ĐKKD, địa chỉ, người đại diện ký, **Giấy ủy quyền (`authorizationRef`)** nếu có, số tài khoản ngân hàng, đầu mối dự án.
3. **Giá trị & Bóc tách Thuế GTGT:** Giá từng phân hệ phần mềm (`KCT GTGT`), có kèm hạ tầng VN hay khách tự chuẩn bị, thuế suất hạ tầng (`8%` hay `10%`), lịch thanh toán từng đợt (tổng = `100%`).
4. **Tiến độ, Nghiệm thu & Bảo hành:** Tổng thời gian, bảng chặng tiến độ (tổng = `100%`), hạn Demo/UAT, có áp dụng Nghiệm thu mặc nhiên không, thời hạn bảo hành (6/12 tháng) & SLA.
5. **SHTT, AI, Lưu trữ dữ liệu & Tranh chấp:** Thời điểm chuyển giao SHTT, lưu trữ 100% tại Việt Nam hay cho phép chuyển xuyên biên giới (kèm DPA 07 điều khoản + DTIA), thời hạn Không lôi kéo nhân sự, cơ quan giải quyết tranh chấp (**Tòa án** hay **VIAC**).
