# Phương pháp Ước lượng Công sức PERT, Cơ cấu Báo giá & Quy tắc Bóc tách Thuế GTGT 2026

> **Phạm vi áp dụng:** Lập ước lượng công sức (Effort Estimation), cấu trúc phân rã công việc (WBS), bảng báo giá thương mại và đặc tả yêu cầu sơ bộ (Preliminary SRS) cho các dự án phát triển / gia công phần mềm tại Việt Nam năm 2026. Mọi căn cứ thuế và pháp lý đã được đối chiếu đồng bộ với kỹ năng `hd-phat-trien-phan-mem`.

---

## 1. Phương pháp Ước lượng 3 Điểm PERT (Program Evaluation and Review Technique)

Thay vì đoán một con số duy nhất dễ rơi vào thiên kiến lạc quan (*Optimism Bias*), mỗi tính năng (`feature`) trong từng phân hệ (`module`) được ước lượng theo **03 kịch bản ngày công (man-day, mặc định 08 giờ/ngày)**:

- **O (Optimistic — Lạc quan):** Số ngày công ít nhất khi yêu cầu rõ ràng, không phát sinh vướng mắc kỹ thuật hay phụ thuộc bên thứ ba.
- **M (Most Likely — Khả dĩ nhất):** Số ngày công thực tế nhất dựa trên kinh nghiệm triển khai tương tự trong điều kiện làm việc bình thường.
- **P (Pessimistic — Bi quan):** Số ngày công trong kịch bản phát sinh trở ngại hợp lý (thay đổi luồng nghiệp vụ nhỏ, lỗi tích hợp API, dữ liệu biên phức tạp).

### Công thức chuẩn
1. **Công sức kỳ vọng của từng tính năng (E_i):**
   - `E_i = (O_i + 4 * M_i + P_i) / 6`
2. **Độ lệch chuẩn của từng tính năng (SD_i) và Phương sai (V_i):**
   - `SD_i = (P_i - O_i) / 6`
   - `V_i = SD_i * SD_i`
3. **Tổng công sức kỳ vọng cơ sở toàn dự án (E_base):**
   - `E_base = Tong(E_i)` với mọi tính năng `i = 1..n`
4. **Độ lệch chuẩn tổng hợp toàn dự án (SD_total)** *(giả định các hạng mục độc lập tương đối)*:
   - `SD_total = sqrt(Tong(V_i))`
5. **Ngưỡng công sức tin cậy 95% một phía (E_95):**
   - `E_95 = E_base + 1,645 * SD_total`

### Kiểm soát tính hợp lý (Sanity Rules)
- **Bắt buộc:** `0 < O_i <= M_i <= P_i` với mọi tính năng.
- **Cảnh báo ước lượng giả (`O == M == P`):** Nếu cả 3 giá trị bằng nhau cho toàn bộ dự án, đây là ước lượng điểm đơn ngụy trang PERT — cần rà soát lại biên độ rủi ro.
- **Cảnh báo độ bất định cực cao (`P > 3 * O`):** Tính năng có độ mơ hồ nghiệp vụ hoặc công nghệ quá lớn; khuyến nghị tách riêng giai đoạn **Khảo sát & POC/Spike** trước khi chốt báo giá trọn gói (`fixed_price`).

---

## 2. Phân bổ Tỷ trọng Vai trò Chuẩn & Quy đổi Đơn giá

Một lỗi phổ biến của đội kỹ thuật là chỉ ước lượng công sức lập trình (FE + BE) mà quên mất 40%–45% khối lượng công việc bắt buộc để đưa phần mềm ra vận hành thật. Tỷ trọng tham chiếu cho dự án phần mềm tùy chỉnh Web/API tại Việt Nam:

| Mã vai trò | Vai trò chuyên môn | Tỷ trọng tham chiếu | Mặc định đề xuất | Phạm vi công việc chính |
|---|---|---:|---:|---|
| `BA_UI` | Phân tích nghiệp vụ (BA) & Thiết kế UI/UX | 15% – 20% | **15%** | Khảo sát, viết SRS chi tiết, luồng màn hình, wireframe/UI, làm rõ tiêu chí nghiệm thu |
| `FE` | Lập trình Giao diện (Frontend / Mobile) | 25% – 30% | **25%** | Dựng giao diện đáp ứng, quản lý trạng thái, kiểm tra hợp lệ biểu mẫu, tích hợp API |
| `BE` | Lập trình Hệ thống, API & CSDL (Backend) | 30% – 35% | **35%** | Thiết kế CSDL/ERD, nghiệp vụ lõi, API, phân quyền RBAC, bảo mật OWASP, Audit Log, tích hợp bên thứ ba |
| `QA` | Kiểm thử chất lượng (QA/Tester & UAT) | 15% – 20% | **15%** | Viết Test Case, kiểm thử chức năng/tích hợp/hiệu năng, hỗ trợ chạy thử UAT & đối soát sửa lỗi |
| `PM_DEVOPS` | Quản lý dự án (PM), DevOps & Triển khai | 10% – 15% | **10%** | Quản trị tiến độ/rủi ro/CR, thiết lập CI/CD, cấu hình máy chủ/SSL/backup, đào tạo & bàn giao |
| **Tổng cộng** | | **100%** | **100%** | **Bắt buộc tổng tỷ trọng bằng đúng 100%** |

> *Lưu ý hiệu chỉnh:* Với ứng dụng thiên về cổng hiển thị/Mobile (iOS + Android + Web Admin), có thể tăng tỷ trọng `FE` lên 30%–35% và điều chỉnh `BE` còn 25%–30%. Với hệ thống lõi xử lý dữ liệu lớn, kế toán/kho phức tạp hoặc nhiều API tích hợp, tăng `BE` lên 35%–40%.

### Hai cơ chế quy đổi công sức sang chi phí phần mềm
1. **Theo Rate Card từng vai trò (`pricingBasis = "role_rates"`):** Tính đơn giá bình quân gia quyền `R_eff = Tong(w_r / 100 * dayRateVnd_r)`, sau đó tính chi phí cơ sở từng phân hệ theo `E_m * R_eff` (làm tròn theo `roundingUnitVnd`, mặc định `100.000` VNĐ).
2. **Theo Đơn giá ngày công tổng hợp (`pricingBasis = "blended"`):** Áp dụng một mức `blendedDayRateVnd` thống nhất cho toàn đội dự án (thường dùng khi khách hàng thích cấu trúc giá đơn giản).

---

## 3. Khung Dự phòng Rủi ro (Contingency Buffer: `10% – 25%`)

| Mức dự phòng | Bối cảnh áp dụng |
|---:|---|
| **10%** | Phạm vi rất rõ ràng, đã có SRS chi tiết/mockup chốt sẵn, công nghệ quen thuộc, ít hoặc không tích hợp hệ thống bên thứ ba. |
| **15%** | **Mức chuẩn khuyến nghị** cho dự án phần mềm B2B thông thường (Web + API + CSDL), có 1–2 tích hợp bên thứ ba đã có tài liệu API rõ ràng. |
| **20%** | Nghiệp vụ đặc thù có nhiều ngoại lệ (kế toán, công nợ, kho theo lô/hạn dùng, đa chi nhánh), tích hợp hệ thống kế thừa (ERP/HĐĐT/Thanh toán) hoặc SRS mới ở mức sơ bộ. |
| **25%** | Công nghệ mới (AI/LLM, xử lý thời gian thực, tải cao), yêu cầu tuân thủ pháp lý/bảo mật nghiêm ngặt (DLCN nhạy cảm, chuyển dữ liệu xuyên biên giới, ANM cấp độ 2+) hoặc quy trình phê duyệt nhiều cấp. |

> **Nguyên tắc đối chiếu:** Nên kiểm tra sao cho công sức dự phòng `E_contingency = E_base * contingencyPercent%` tối thiểu tiệm cận biên độ `1,645 * SD_total` khi chào giá trọn gói (`fixed_price`). Nếu mức dự phòng `> 25%`, cần trao đổi lại với khách hàng để làm rõ yêu cầu hoặc chuyển sang mô hình `tm_with_cap` (Time & Material có trần ngân sách).

---

## 4. Quy tắc Bóc tách Thuế GTGT Phần mềm & Hạ tầng tại Việt Nam (2026)

Để bảo vệ cả nhà cung cấp lẫn khách hàng khi quyết toán thuế và lập hóa đơn điện tử, **tuyệt đối không gộp chung phần mềm và hạ tầng vào một dòng giá duy nhất**. Bảng phân loại áp dụng năm 2026:

| Nhóm hạng mục | Thuế suất GTGT 2026 | Ghi trên Hóa đơn ĐT | Căn cứ pháp lý đang có hiệu lực |
|---|---:|---|---|
| **Sản phẩm phần mềm & Dịch vụ phát triển / gia công phần mềm** | **Không chịu thuế (0 VNĐ)** | **KCT** *(tuyệt đối không ghi 0%!)* | **Khoản 21 Điều 5 Luật Thuế GTGT số `48/2024/QH15`** (hiệu lực `01/07/2025`) & **Khoản 13 Điều 4 Nghị định số `181/2025/NĐ-CP`** (hiệu lực `01/07/2025`). *(Thuế suất 0% chỉ áp dụng cho phần mềm xuất khẩu đáp ứng đủ điều kiện luật định.)* |
| **Dịch vụ cài đặt, cấu hình CNTT, vận hành kỹ thuật & Phí dịch vụ quản trị tên miền** *(không thuộc nhóm viễn thông)* | **8%** *(đến hết `31/12/2026`)* | **8%** | **Nghị quyết số `204/2025/QH15`** (ngày `17/06/2025`) & **Nghị định số `174/2025/NĐ-CP`** (ngày `30/06/2025`, hiệu lực `01/07/2025 – 31/12/2026`, đã bãi bỏ loại trừ nhóm CNTT chung). Trở lại **10%** từ `01/01/2027` nếu không gia hạn. |
| **Lệ phí đăng ký & Phí duy trì nhà nước đối với tên miền quốc gia `.vn`** | **Không chịu thuế (0 VNĐ)** | **KCT** | Khoản thu phí, lệ phí thuộc ngân sách nhà nước khi thu hộ/chi hộ đúng quy định; chỉ phần phí dịch vụ của nhà đăng ký mới chịu thuế GTGT (`8%` hoặc `10%`). |
| **Dịch vụ thuê Cloud Server / VPS / Hosting / Trung tâm dữ liệu (DC)** | **10%** | **10%** | **Luật Viễn thông số `24/2023/QH15`** (quy định về trung tâm dữ liệu & điện toán đám mây hiệu lực từ `01/01/2025`) phân loại vào nhóm dịch vụ viễn thông — vẫn thuộc **Phụ lục I (không được giảm thuế) của Nghị định `174/2025/NĐ-CP`**. |

- **Quy định xuất hóa đơn điện tử:** Thực hiện bóc tách riêng từng dòng theo đúng thuế suất thực tế phù hợp **Nghị định `123/2020/NĐ-CP`** (được sửa đổi, bổ sung bởi **Nghị định `70/2025/NĐ-CP`**) và **Thông tư `32/2025/TT-BTC`** (hiệu lực từ `01/06/2025`).
- **Cảnh báo rủi ro gộp dòng:** Nếu chào giá và xuất hóa đơn gộp chung phát triển phần mềm + thuê Cloud VPS thành 01 dòng trọn gói mà không tách giá trị, cơ quan thuế có quyền ấn định mức thuế suất cao nhất (**10%**) cho toàn bộ giá trị hợp đồng.

---

## 5. 08 Bẫy Ước lượng & Phạm vi Kinh điển cần Tránh

1. **Bẫy ước lượng điểm đơn lạc quan (*Single-Point / Optimism Bias*):** Chỉ hỏi lập trình viên *"mất mấy ngày?"* và lấy luôn con số trong điều kiện lý tưởng làm báo giá Fixed-Price → trễ hạn 30%–50% ngay từ Sprint 2. *Giải pháp:* Bắt buộc dùng PERT `(O, M, P)` và dự phòng rủi ro `10%–25%`.
2. **Bẫy "Code là toàn bộ dự án":** Chỉ tính ngày công lập trình FE/BE mà quên 40%–45% công sức của BA/SRS, thiết kế UI/UX, QA/UAT, sửa lỗi, DevOps/SSL/Backup, tài liệu và đào tạo chuyển giao. *Giải pháp:* Luôn hiển thị Bảng phân bổ 05 vai trò tổng `100%`.
3. **Bẫy "Màn hình CRUD đơn giản" & Báo cáo/Xuất Excel phức tạp:** Bảng kê công nợ nhiều kỳ hạn, xuất nhập kho theo lô/hạn dùng, phân quyền dữ liệu theo chi nhánh hoặc mẫu in/Excel chuẩn kế toán thường tốn gấp 2–3 lần màn hình CRUD thông thường. *Giải pháp:* Mô tả rõ luồng tính toán và mẫu báo cáo ngay trong Đặc tả SRS sơ bộ.
4. **Bẫy tích hợp bên thứ ba không kiểm soát (*Third-Party API Black Hole*):** Ước lượng 2 ngày cho tích hợp Cổng thanh toán, Hóa đơn điện tử, phần mềm kế toán hoặc SMS Brandname nhưng thực tế mất 2 tuần do đối tác thiếu môi trường Sandbox, tài liệu lệch phiên bản hoặc chờ duyệt IP whitelist. *Giải pháp:* Đưa mức `P` thực tế trong PERT và ghi rõ vào mục `thirdPartyDependencies` + `assumptions`.
5. **Bẫy gộp chung Thuế GTGT Phần mềm và Hạ tầng:** Làm mất diện KCT của phần mềm hoặc áp sai thuế suất 8% cho dịch vụ Cloud Server/VPS (vốn chịu 10% theo Luật Viễn thông 24/2023 & Phụ lục I NĐ 174/2025). *Giải pháp:* Luôn tách Phần I (Phần mềm KCT) và Phần II (từng hạng mục hạ tầng mang đúng thuế suất `10%` / `8%` / `KCT`).
6. **Bẫy bỏ trống Phạm vi Loại trừ (`Exclusions`) và Giả định (`Assumptions`):** Khách hàng mặc nhiên hiểu báo giá đã bao gồm chuyển đổi dữ liệu cũ (*Data Migration*), thiết kế nhận diện thương hiệu, App Mobile, phí SMS/SMTP hay gia hạn máy chủ từ năm thứ 2. *Giải pháp:* Liệt kê minh bạch mục Loại trừ và Giả định ngay trong đề xuất báo giá.
7. **Bẫy bỏ sót Yêu cầu Phi chức năng (NFR), Bảo mật & Tuân thủ Luật 2026:** Quên tính công sức triển khai RBAC, Audit Log, vùng lưu trữ riêng tư, sao lưu RPO/RTO, cơ chế thực hiện quyền xóa/trích xuất dữ liệu theo `Điều 5 NĐ 356/2025`, xác minh đồng ý trẻ em theo `Điều 24 Luật 91/2025` hoặc lưu trữ tại Việt Nam theo `Luật ANM 116/2025` & `NĐ 331/2026`. *Giải pháp:* Khai báo đầy đủ trong mục `srs.nonFunctionalRequirements` và `srs.dataAndCompliance`.
8. **Bẫy hiệu lực báo giá vô thời hạn & Đứt gãy số liệu khi sang Hợp đồng:** Báo giá không ghi hạn hiệu lực (nên khóa `15–30 ngày`), không ghi điều kiện kích hoạt ngày `T0`, hoặc copy tay lại sang Hợp đồng gây lệch số tiền/mốc thanh toán. *Giải pháp:* Khóa `validDays`, `startTriggerCondition` và dùng trực tiếp `--export-contract-draft` để xuất sang `hd-phat-trien-phan-mem`.
