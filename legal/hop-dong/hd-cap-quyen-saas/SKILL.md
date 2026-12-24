---
name: hd-cap-quyen-saas
description: >-
  Thu thập thông tin chống ảo giác theo 02 chế độ (Option 1 tự điền tay offline /
  Option 2 phỏng vấn từng vòng ngắn có phân nhánh động), soạn thảo trọn bộ Hợp đồng
  Cung cấp Dịch vụ Phần mềm (SaaS) / Cấp quyền Sử dụng Phần mềm (17 Điều chính +
  Phụ lục A Gói cước, Hạn mức & Bảng giá bóc tách VAT, Phụ lục B Cam kết SLA
  Uptime, Tín dụng dịch vụ & Backup RPO/RTO, Phụ lục C Chính sách Xuất dữ liệu &
  Xác nhận Xóa dữ liệu, Phụ lục D Thỏa thuận Xử lý DLCN — DPA) chuẩn pháp luật
  Việt Nam cập nhật 2026 (BLDS 91/2015, LTM 36/2005, LSHTT sửa đổi 131/2025/QH15,
  Luật CNCNS 71/2025 & NĐ 353/2025, Luật CĐS 148/2025, Luật BVDLCN 91/2025, NĐ
  356/2025 & NĐ 330/2026, Luật ANM 116/2025 & NĐ 331/333/2026, Luật Dữ liệu
  60/2024 & NĐ 165/2025, Luật GDĐT 20/2023 & NĐ 137/2024, 23/2025, Luật Thuế GTGT
  48/2024, NĐ 181/2025, NQ 204/2025, NĐ 174/2025, Luật Viễn thông 24/2023, NĐ
  70/2025 & TT 32/2025/TT-BTC, NĐ 30/2020/NĐ-CP). Xuất đồng thời A4 HTML và tệp
  Microsoft Word .docx chỉnh sửa trực tiếp (Python stdlib thuần) kèm kiểm định
  pháp lý, SLA & số học độc lập.
allowed-tools: Read Write
---

# Hợp đồng Cung cấp Dịch vụ Phần mềm (SaaS) / Cấp quyền Sử dụng Phần mềm (Chuẩn Pháp luật VN 2026)

## Tệp tham chiếu, mẫu dữ liệu & công cụ đi kèm
- **[`references/khung-phap-ly-hd-saas-2026.md`](./references/khung-phap-ly-hd-saas-2026.md)** — Hệ thống căn cứ pháp lý Việt Nam hiệu lực năm 2026 áp dụng đặc thù cho mô hình SaaS / Software License (phân biệt bản chất SaaS với Gia công phần mềm, bóc tách VAT 2026 giữa dịch vụ phần mềm KCT vs SMS Brandname / Cloud riêng / đào tạo, quyền sở hữu Dữ liệu Khách hàng theo `Luật Dữ liệu 60/2024`, chính sách AI theo `Luật SHTT 131/2025`, BVDLCN `Luật 91/2025` & `NĐ 356/2025` — vai trò Controller/Processor, DTIA 60 ngày, sự cố `< 72 giờ` và 12 bẫy tranh chấp SaaS thực tế). **Đọc trước khi soạn thảo.**
- **[`references/huong-dan-dam-phan-saas.md`](./references/huong-dan-dam-phan-saas.md)** — Cẩm nang soạn thảo & đàm phán từng điều khoản SaaS theo **03 vị thế** (`balanced` cân bằng / `customer_favorable` ưu tiên Bên A — Khách hàng / `vendor_favorable` ưu tiên Bên B — Nhà cung cấp SaaS), cấu trúc gia hạn, trần tăng giá, SLA Service Credit, trần bồi thường 06–12 tháng và Data Export Window.
- **[`references/kich-ban-phong-van-saas.md`](./references/kich-ban-phong-van-saas.md)** — Hướng dẫn **02 chế độ thu thập dữ liệu** (Option 1: điền sẵn cấu hình kỹ thuật/SLA/pháp lý chuẩn, để trống mục nhạy cảm điền tay offline; Option 2: phỏng vấn từng vòng ngắn 3–5 câu qua 06 vòng logic có phân nhánh động).
- **[`templates/saas-profile.blank.json`](./templates/saas-profile.blank.json)** — **Mẫu khởi tạo TRỐNG chuẩn (phiên bản 2026-1)** — BẮT BUỘC khởi tạo mọi hợp đồng SaaS mới từ tệp này để chống tuyệt đối lỗi sót dữ liệu ví dụ.
- **[`templates/saas-profile.sample.json`](./templates/saas-profile.sample.json)** — Tệp minh họa giả định 100% (tên miền giả định dạng example-vn, địa chỉ 2 cấp chuẩn 2026, không chứa PII thật; chỉ tham khảo định dạng, **tuyệt đối không copy nguyên để ký**).
- **[`scripts/interview_saas_profile.py`](./scripts/interview_saas_profile.py)** — Script Python (stdlib thuần) hỗ trợ cả **Option 1** (`--mode manual-checklist`), **Option 2** (`--mode next-round --batch-size 5`) có phân nhánh động theo chế độ pháp lý/loại chủ thể/tính năng AI/chuyển dữ liệu xuyên biên giới/cơ quan tài phán, và `--mode status`.
- **[`scripts/render_saas_contract.py`](./scripts/render_saas_contract.py)** — Script Python (stdlib thuần) tự động tính tổng phí thuê bao theo chu kỳ & toàn kỳ hạn đầu, bóc tách VAT từng dòng, đổi số tiền sang chữ tiếng Việt chuẩn xác và xuất trọn bộ Hợp đồng SaaS (17 Điều + Phụ lục A/B/C/D) ra **cả A4 HTML lẫn Microsoft Word `.docx` gốc** (`--format html|docx|both`).
- **[`scripts/validate_saas_contract.py`](./scripts/validate_saas_contract.py)** — Script kiểm định độc lập JSON + HTML + `.docx` (kiểm tra luật 2026, trần phạt 8% thương mại, thỏa thuận đồng thời phạt+BTTH dân sự, Uptime hợp lệ, mốc báo sự cố `< 72h`, Data Export Window, nhất quán số học & chéo 3 định dạng; trả về mã thoát `0` khi `PASS`, `1` khi còn `FAIL`).

---

## Nguyên tắc cốt lõi: XÁC MINH PHẠM VI SAAS → HỎI XÁC NHẬN → CẤM TUYỆT ĐỐI ẢO GIÁC
1. **Phân biệt dứt khoát SaaS với Gia công phần mềm:** Hợp đồng SaaS chỉ cấp **quyền sử dụng có thời hạn, không độc quyền, không chuyển nhượng** trên nền tảng đám mây đa khách hàng (hoặc tenant riêng) và **KHÔNG chuyển giao quyền sở hữu mã nguồn**; ngược lại, **100% quyền sở hữu Dữ liệu Khách hàng thuộc về Bên A** (`Luật Dữ liệu 60/2024/QH15` & `NĐ 165/2025/NĐ-CP`). Nếu khách hàng thực chất muốn thuê viết phần mềm độc quyền và nhận bàn giao mã nguồn, hãy chuyển sang kỹ năng anh em `hd-phat-trien-phan-mem`.
2. **Không tự bịa bất kỳ thông tin pháp nhân, thương mại hay cam kết SLA nào:** Tên pháp nhân, MST/CCCD, địa chỉ 2 cấp (Phường/Xã — Tỉnh/Thành phố), tài khoản ngân hàng, Người đại diện ký, Giấy ủy quyền (`authorizationRef`), tên gói cước, hạn mức Users/Storage/API, đơn giá, cam kết Uptime, máy chủ lưu trữ hay chính sách AI đều phải lấy từ tài liệu thật (Order Form, Bảng giá, Spec SLA) hoặc câu trả lời xác nhận của người dùng.
3. **Luôn khởi tạo từ `templates/saas-profile.blank.json`:** Mọi ô chưa có thông tin giữ nguyên `[CẦN ĐIỀN - ...]` để hệ thống tự tô nền vàng nổi bật trên cả HTML và `.docx`.
4. **Cảnh báo rủi ro pháp lý SaaS chủ động (Việt Nam 2026):**
   - **Thương mại vs Dân sự:** Hợp đồng thương mại bị khóa trần phạt vi phạm **≤ 8%** giá trị phần nghĩa vụ vi phạm (`Điều 301 Luật Thương mại 36/2005/QH11`), đương nhiên được vừa phạt vừa bồi thường (`K2 Điều 307 LTM`). Hợp đồng dân sự không có trần 8% nhưng **bắt buộc ghi rõ thỏa thuận áp dụng đồng thời cả phạt và bồi thường** (`K3 Điều 418 BLDS 2015`). Nếu Bên A không nhằm mục đích sinh lợi (cơ quan/đơn vị sự nghiệp/cá nhân) nhưng muốn áp dụng Luật Thương mại, phải ghi rõ quyền lựa chọn theo `K3 Điều 1 LTM 2005`.
   - **Bóc tách Thuế GTGT 2026:** Dịch vụ phần mềm SaaS thuộc diện **không chịu thuế GTGT (KCT)** theo `K21 Điều 5 Luật Thuế GTGT 48/2024/QH15` & `K13 Điều 4 NĐ 181/2025/NĐ-CP`. Các dịch vụ bổ trợ ngoài phần mềm (Add-ons) phải bóc tách từng dòng trên Hợp đồng và Hóa đơn điện tử (`NĐ 70/2025/NĐ-CP` & `TT 32/2025/TT-BTC`): SMS Brandname / viễn thông / thuê Cloud Server/DC riêng chịu **10%** (`Luật Viễn thông 24/2023/QH15` & `Phụ lục I NĐ 174/2025`); dịch vụ cài đặt, cấu hình CNTT, Email marketing, đào tạo tại chỗ áp dụng **8%** đến hết `31/12/2026` (`NQ 204/2025/QH15` & `NĐ 174/2025/NĐ-CP`, trở lại `10%` từ `01/01/2027` nếu không gia hạn).
   - **Bảo vệ Dữ liệu cá nhân & Chuyển xuyên biên giới:** Tuân thủ `Luật 91/2025/QH15`, `NĐ 356/2025/NĐ-CP` và `NĐ 330/2026/NĐ-CP` (hiệu lực `19/08/2026`). Bên A = **Bên kiểm soát (Controller)**, Bên B = **Bên xử lý (Processor)**. Hạn Bên B báo sự cố cho Bên A phải **< 72 giờ** (khuyến nghị `≤ 24 giờ`) để Bên A kịp nộp `Mẫu số 08` tới Cục A05 trong 72 giờ (`Điều 23 Luật 91`, `Điều 28–29 NĐ 356`). Nếu máy chủ SaaS hoặc dịch vụ phụ (Email/Push/AI) đặt ở nước ngoài, Phụ lục D bắt buộc có đủ **07 nội dung bắt buộc** (`K1 Điều 7` & `Điều 17 NĐ 356`) và phân định rõ trách nhiệm nộp **DTIA trong 60 ngày** (`Điều 20 Luật 91`). Nếu hệ thống xử lý dữ liệu trẻ em dưới 16 tuổi, kích hoạt cơ chế đồng ý cha mẹ & trẻ từ đủ 07 tuổi (`Điều 24 Luật 91`).
   - **Cấm giữ dữ liệu làm con tin & Cấm dùng dữ liệu huấn luyện AI chung:** Luôn quy định **Thời gian xuất dữ liệu (`Data Export Window` ≥ 30 ngày)** định dạng mở (`CSV/Excel/JSON/SQL`) khi tạm khóa hoặc chấm dứt hợp đồng, và **cấm Bên B dùng Dữ liệu Khách hàng huấn luyện mô hình AI dùng chung** nếu chưa có đồng ý tách riêng bằng văn bản.
   - **Tuyệt đối không dẫn chiếu luật hết hiệu lực:** Không viện dẫn `NĐ 13/2023/NĐ-CP`, `Luật CNTT 67/2006/QH11`, `Luật ANM 24/2018/QH14`, `Luật ATTT mạng 86/2015/QH13`, `Luật GDĐT 51/2005/QH11`, `Luật Thuế GTGT 13/2008/QH12`, `TT 78/2021/TT-BTC`, `NĐ 130/2018/NĐ-CP`, `TT 13/2020/TT-BTTTT`.

---

## Quy trình thực hiện 05 bước

### Bước 1 — Khởi tạo hồ sơ SaaS từ mẫu TRỐNG & Chọn Chế độ Nhập liệu (Option 1 vs Option 2)
Sao chép [`templates/saas-profile.blank.json`](./templates/saas-profile.blank.json) sang thư mục làm việc của người dùng (đặt tên tệp hồ sơ riêng, VD: hồ sơ JSON ngoài thư mục skill), điền trước **Nhóm A** (thông tin gói cước, SLA, tính năng kỹ thuật từ Order Form/tài liệu người dùng đã cung cấp), rồi **hỏi người dùng chọn 01 trong 02 chế độ** (xem [`references/kich-ban-phong-van-saas.md`](./references/kich-ban-phong-van-saas.md)):

- **Option 1 — Tự điền cấu hình SaaS/SLA/pháp lý chuẩn, để trống thông tin nhạy cảm điền tay offline:**
  - Giữ nguyên thông tin pháp nhân, MST/CCCD, tài khoản ngân hàng, họ tên đại diện, đơn giá nhạy cảm ở dạng `[CẦN ĐIỀN - ...]`.
  - Xuất Phiếu tổng hợp các mục cần tự điền thủ công bằng `scripts/interview_saas_profile.py --profile <duong-dan-ho-so-json> --mode manual-checklist --out <duong-dan-phieu-md>`.
  - Xuất ngay bản dự thảo HTML + `.docx` (các ô cần điền được **tô nền vàng nổi bật**) để người dùng tự hoàn thiện offline trên máy.

- **Option 2 — Phỏng vấn từng vòng ngắn để AI hỏi và điền trọn gói:**
  - Chạy `scripts/interview_saas_profile.py --profile <duong-dan-ho-so-json> --mode next-round --batch-size 5` để lấy **đúng 01 vòng 3–5 câu hỏi ngắn** tiếng Việt (tuyệt đối không đổ 25–30 câu một lúc!).
  - Hỏi lần lượt 06 vòng: **(1)** Khung pháp lý, Vị thế & Tên dịch vụ/Gói cước → **(2)** Thông tin Bên A (Khách hàng) & Bên B (Nhà cung cấp SaaS) kèm Giấy ủy quyền nếu không phải NĐD pháp luật ký → **(3)** Phạm vi SaaS, Hạn mức (Users/Tenants/Storage/API), Onboarding & Tích hợp bên thứ ba → **(4)** Thời hạn thuê bao, Gia hạn, Bảng giá bóc tách VAT 2026 & Trần tăng giá → **(5)** SHTT, Chính sách AI, Cam kết SLA Uptime/Service Credit/Backup RPO–RTO, Bảo mật & Dữ liệu cá nhân (VN-only vs Xuyên biên giới) → **(6)** Xuất dữ liệu (Data Export Window), Chế tài/Trần bồi thường 6–12 tháng, Chấm dứt & Giải quyết Tranh chấp (Tòa án vs VIAC).
  - Sau mỗi lượt trả lời, cập nhật ngay vào tệp JSON rồi gọi lại `--mode next-round` cho đến khi còn `0` trường trống (người dùng luôn có quyền nói `"để trống"` với mọi ô nhạy cảm).

### Bước 2 — Hiệu chỉnh Vị thế Đàm phán & Điều khoản Đặc thù SaaS
Áp dụng [`references/huong-dan-dam-phan-saas.md`](./references/huong-dan-dam-phan-saas.md) theo đúng vị thế đàm phán (`balanced` / `customer_favorable` / `vendor_favorable`), rà soát 06 điểm dễ tranh chấp nhất của SaaS:
- Cơ chế gia hạn (`manual_renew` vs `auto_renew`), thời hạn báo không gia hạn và trần tăng giá kỳ gia hạn (`maxRenewalPriceIncreasePercent`).
- Tạm khóa dịch vụ khi quá hạn thanh toán nhưng **bắt buộc lưu giữ dữ liệu tối thiểu `dataRetentionBeforeDeletionDays` ngày** và mở quyền xuất dữ liệu trước khi xóa.
- Bảng Tín dụng dịch vụ (`Service Credit`) và quyền chấm dứt không phạt khi vi phạm SLA mãn tính (`slaChronicBreachMonths` tháng liên tiếp).
- Ranh giới sở hữu trí tuệ (Bên B giữ nền tảng SaaS; Bên A giữ 100% Dữ liệu Khách hàng; cấm huấn luyện AI chung từ dữ liệu Bên A).
- Mốc báo sự cố `< 72 giờ` (`≤ 24 giờ`), cách ly dữ liệu đa khách hàng (`Multi-tenant Isolation`), `RPO/RTO` và cơ chế chuyển dữ liệu xuyên biên giới đủ 07 điều khoản DPA + DTIA 60 ngày.
- Thứ tự ưu tiên áp dụng giữa Hợp đồng ký kết và Điều khoản trực tuyến (Clickwrap/Terms of Service).

### Bước 3 — Xuất trọn bộ Hợp đồng SaaS ra A4 HTML và Microsoft Word `.docx`
Chạy `scripts/render_saas_contract.py --profile <duong-dan-ho-so-json> --out <thu-muc-xuat> --format both`.
Sản phẩm đầu ra trong thư mục xuất gồm 02 tệp đồng bộ 100% nội dung (dùng chung IR):
- Tệp A4 HTML chuẩn Nghị định `30/2020/NĐ-CP` (Ctrl+P → Lưu PDF, lề `20/15/20/30mm`, ngắt trang tự động trước mỗi Phụ lục A/B/C/D).
- Tệp Microsoft Word `.docx` gốc chỉnh sửa trực tiếp (OOXML thuần chuẩn A4 NĐ 30/2020, `Times New Roman 13pt`, bảng tự lặp dòng tiêu đề, chân trang `Trang X / Y`, tô vàng mọi ô `[CẦN ĐIỀN - ...]`).

### Bước 4 — Chạy Kiểm định Pháp lý, SLA, Số học & Nhất quán chéo độc lập
Chạy `scripts/validate_saas_contract.py --profile <duong-dan-ho-so-json> --output-dir <thu-muc-xuat> --out <duong-dan-bao-cao-md>`.
Chỉ bàn giao bản chính thức để ký khi đạt **`PASS (0 FAIL)`** (hoặc báo rõ từng mục `FAIL`/`WARN` nếu đang ở bản dự thảo Option 1 có ô để trống chủ đích).

### Bước 5 — Hướng dẫn Ký kết, Ký số & Liên thông Tuân thủ A05
- Kiểm tra thẩm quyền ký (`GCNĐKDN` & `Giấy ủy quyền` bản gốc nếu người ký không phải Người đại diện theo pháp luật), đóng dấu giáp lai toàn bộ Hợp đồng và 04 Phụ lục A/B/C/D (hoặc ký số hợp lệ theo `Luật 20/2023/QH15` & `NĐ 23/2025/NĐ-CP`).
- Nếu dịch vụ SaaS xử lý dữ liệu cá nhân thuộc diện lập DPIA hoặc đặt hạ tầng/dịch vụ phụ ở nước ngoài thuộc diện lập DTIA, liên thông sang bộ kỹ năng `a05-ra-soat-du-lieu` → `a05-soan-ho-so-xu-ly` → `a05-chuyen-du-lieu-nuoc-ngoai` → `a05-kiem-tra-ho-so` để nộp Cục A05 trong hạn **60 ngày**.
- Nhắc người dùng **không commit** tệp hồ sơ JSON thật, phiếu điền tay hay thư mục xuất hợp đồng chứa thông tin khách hàng/đơn giá thật lên kho Git công khai.
