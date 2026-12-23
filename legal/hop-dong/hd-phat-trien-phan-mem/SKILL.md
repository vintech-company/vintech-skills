---
name: hd-phat-trien-phan-mem
description: >-
  Khám phá phạm vi kỹ thuật dự án, thu thập thông tin hợp đồng chống ảo giác theo
  02 chế độ (Option 1 tự điền tay offline / Option 2 phỏng vấn từng vòng ngắn),
  soạn thảo trọn bộ Hợp đồng Phát triển / Gia công Phần mềm theo đơn đặt hàng
  (17 Điều chính + Phụ lục A SRS & Bảng giá, Phụ lục B Tiến độ & Thanh toán,
  Phụ lục C Mẫu Biên bản bàn giao nghiệm thu, Phụ lục D Thỏa thuận xử lý DLCN —
  DPA) chuẩn pháp luật Việt Nam cập nhật 2026 (BLDS 91/2015, LTM 36/2005, LSHTT
  sửa đổi 131/2025/QH15, Luật CNCNS 71/2025 & NĐ 353/2025, Luật CĐS 148/2025,
  Luật BVDLCN 91/2025 & NĐ 356/2025, Luật ANM 116/2025 & NĐ 331/333/2026, Luật
  Dữ liệu 60/2024 & NĐ 165/2025, Luật GDĐT 20/2023 & NĐ 137/2024, 23/2025, Luật
  Thuế GTGT 48/2024 & NĐ 181/2025, 174/2025, NĐ 30/2020/NĐ-CP). Xuất đồng thời
  HTML in chuẩn A4 và tệp Microsoft Word .docx chỉnh sửa trực tiếp (Python stdlib
  thuần) kèm kiểm định pháp lý & số học độc lập.
---

# Hợp đồng Phát triển / Gia công Phần mềm theo Đơn đặt hàng (Chuẩn Pháp luật VN 2026)

## Tệp tham chiếu, mẫu dữ liệu & công cụ đi kèm
- **[`references/khung-phap-ly-hd-phan-mem-2026.md`](./references/khung-phap-ly-hd-phan-mem-2026.md)** — Hệ thống căn cứ pháp lý Việt Nam hiệu lực năm 2026 (đã kiểm chứng ngày hiệu lực), phân biệt Hợp đồng Thương mại vs Dân sự vs Vốn NSNN, quy tắc bóc tách VAT phần mềm/hạ tầng, SHTT/AI/OSS, BVDLCN/ANM, Trọng tài VIAC vs Tòa án và 12 bẫy tranh chấp thực tế. **Đọc trước khi soạn thảo.**
- **[`references/huong-dan-dieu-khoan-va-dam-phan.md`](./references/huong-dan-dieu-khoan-va-dam-phan.md)** — Cẩm nang soạn thảo & đàm phán từng điều khoản theo **03 vị thế** (`balanced` cân bằng / `client_favorable` ưu tiên Bên A / `vendor_favorable` ưu tiên Bên B), mô hình giá `fixed_price` vs `tm_with_cap` và bảng rà soát thực tiễn đối chiếu các mẫu hợp đồng uy tín tại Việt Nam.
- **[`references/kich-ban-phong-van-hop-dong.md`](./references/kich-ban-phong-van-hop-dong.md)** — Hướng dẫn **02 chế độ thu thập dữ liệu** (Option 1: điền sẵn kỹ thuật/pháp lý, để trống mục nhạy cảm điền tay; Option 2: phỏng vấn từng vòng ngắn 3–5 câu qua 06 vòng logic).
- **[`templates/contract-profile.blank.json`](./templates/contract-profile.blank.json)** — **Mẫu khởi tạo TRỐNG chuẩn (`v2026.1`)** — BẮT BUỘC khởi tạo hợp đồng mới từ tệp này để chống tuyệt đối lỗi sót dữ liệu ví dụ.
- **[`templates/contract-profile.sample.json`](./templates/contract-profile.sample.json)** — Tệp minh họa giả định đầy đủ cấu trúc (chỉ tham khảo định dạng, **tuyệt đối không copy nguyên để ký**).
- **[`templates/phieu-khao-sat-pham-vi.template.md`](./templates/phieu-khao-sat-pham-vi.template.md)** — Mẫu Phiếu khảo sát phạm vi kỹ thuật tách bạch 02 cột `VERIFIED_IN_PROJECT` và `UNKNOWN — CẦN XÁC NHẬN`.
- **[`scripts/scan_project_scope.py`](./scripts/scan_project_scope.py)** — Script Python (stdlib thuần, chỉ đọc) quét mã nguồn / SRS / báo giá / SQL / manifest để trích xuất tech stack, phân hệ, tích hợp API bên thứ ba, tín hiệu dữ liệu cá nhân và hạ tầng cloud (tự động che bí mật).
- **[`scripts/interview_contract_profile.py`](./scripts/interview_contract_profile.py)** — Script hỗ trợ cả **Option 1** (`--mode manual-checklist`), **Option 2** (`--mode next-round --batch-size 5`) có phân nhánh động theo chế độ pháp lý/loại chủ thể/chuyển dữ liệu xuyên biên giới/cơ quan tài phán, và `--mode status`.
- **[`scripts/render_contract.py`](./scripts/render_contract.py)** — Script Python (stdlib thuần) tự động tính/đối chiếu tổng tiền, đổi số tiền thành chữ tiếng Việt chuẩn xác và xuất trọn bộ Hợp đồng (17 Điều + Phụ lục A/B/C/D) ra **cả A4 HTML lẫn Microsoft Word `.docx` gốc** (`--format html|docx|both`).
- **[`scripts/validate_contract.py`](./scripts/validate_contract.py)** — Script kiểm định độc lập JSON + HTML + `.docx` (trả về mã thoát `0` khi `PASS`, `1` khi còn `FAIL`) và xuất Báo cáo thẩm định Markdown.

---

## Nguyên tắc cốt lõi: KHÁM PHÁ THẬT → HỎI XÁC NHẬN → CẤM TUYỆT ĐỐI ẢO GIÁC
1. **Không tự bịa bất kỳ thông tin pháp nhân, thương mại hay cam kết kỹ thuật nào:** Tên pháp nhân, MST/CCCD, địa chỉ, số tài khoản, Người đại diện theo pháp luật, Giấy ủy quyền (`authorizationRef`), giá trị hợp đồng, tỷ lệ tạm ứng, thời hạn bảo hành, máy chủ lưu trữ hay bên thứ ba tích hợp đều phải lấy từ bằng chứng thật hoặc câu trả lời xác nhận của người dùng.
2. **Luôn khởi tạo từ `contract-profile.blank.json`:** Mọi ô chưa có thông tin giữ nguyên `[CẦN ĐIỀN - ...]` để hệ thống tự tô nền vàng nổi bật trên cả HTML và `.docx`.
3. **Chọn đúng khung pháp lý động:** Không trích dẫn tràn lan luật không liên quan (VD: không trích `Luật Đấu thầu` cho dự án tư nhân B2B; không trích `Luật Trọng tài thương mại` nếu chọn Tòa án; không trích luật đã hết hiệu lực như `NĐ 13/2023/NĐ-CP`, `Luật CNTT 67/2006/QH11`, `Luật Thuế GTGT 13/2008/QH12`, `Luật GDĐT 51/2005/QH11`, `TT 78/2021/TT-BTC`).
4. **Cảnh báo rủi ro pháp lý chủ động:**
   - **Thương mại vs Dân sự:** Hợp đồng thương mại bị khóa trần phạt vi phạm **≤ 8%** phần nghĩa vụ vi phạm (`Điều 301 Luật Thương mại 2005`) nhưng đương nhiên được vừa phạt vừa bồi thường (`K2 Điều 307 LTM`). Hợp đồng dân sự không có trần 8% nhưng **bắt buộc ghi rõ thỏa thuận áp dụng đồng thời cả phạt và bồi thường** (`K3 Điều 418 BLDS 2015`), nếu im lặng sẽ mất quyền đòi bồi thường! Khi Bên A không nhằm mục đích sinh lợi (cơ quan/đơn vị sự nghiệp/cá nhân) giao dịch với thương nhân, cần nêu rõ việc chọn áp dụng Luật Thương mại theo `Khoản 3 Điều 1 LTM 2005` nếu muốn hưởng cơ chế thương mại.
   - **Bóc tách thuế GTGT:** Phần mềm/dịch vụ phần mềm thuộc đối tượng **không chịu thuế GTGT (KCT)** (`K21 Điều 5 Luật Thuế GTGT 48/2024/QH15` & `K13 Điều 4 NĐ 181/2025/NĐ-CP`). Với hạ tầng tách riêng: dịch vụ cài đặt, cấu hình CNTT & phí dịch vụ tên miền áp dụng **8%** đến hết `31/12/2026` (`NQ 204/2025/QH15` & `NĐ 174/2025/NĐ-CP`), còn dịch vụ thuê Cloud Server/VPS/DC phân loại là dịch vụ viễn thông theo `Luật Viễn thông 24/2023/QH15` (thuộc **Phụ lục I NĐ 174/2025**) vẫn chịu **10%** (phí, lệ phí nhà nước tên miền `.vn` thuộc diện KCT) — luôn cấu hình đúng `vatRatePercent` cho từng mục hạ tầng.
   - **Dữ liệu cá nhân & Chuyển xuyên biên giới:** Tuân thủ `Luật 91/2025/QH15`, `NĐ 356/2025/NĐ-CP`, `NĐ 330/2026/NĐ-CP` (hiệu lực `19/08/2026`). Thời hạn Bên B báo sự cố cho Bên A phải **< 72 giờ** (khuyến nghị `≤ 24 giờ`) để Bên A kịp nộp `Mẫu số 08` tới Cục A05 trong 72 giờ (`Điều 23 Luật 91`, `Điều 28–29 NĐ 356`). Nếu có chuyển dữ liệu ra nước ngoài, Phụ lục D phải đủ **07 nội dung bắt buộc** (`K1 Điều 7` & `Điều 17–18 NĐ 356`) và phân định rõ trách nhiệm nộp DTIA trong 60 ngày.

---

## Quy trình thực hiện 06 bước

### Bước 1 — Khám phá phạm vi kỹ thuật (nếu có mã nguồn / báo giá / SRS)
Nếu người dùng cung cấp thư mục mã nguồn, tài liệu SRS, sơ đồ CSDL hoặc báo giá, chạy script quét ở chế độ **chỉ đọc** (không sửa dự án):
```bash
python3 <skill-dir>/scripts/scan_project_scope.py <path-to-project-or-docs> \
  --out phieu-khao-sat-pham-vi.md --json phieu-khao-sat-pham-vi.json
```
Đối chiếu trực tiếp tệp thật để phân tách 02 nhóm: **`VERIFIED_IN_PROJECT`** (tech stack, phân hệ, tích hợp bên thứ ba, dấu hiệu dữ liệu cá nhân/nhạy cảm/trẻ em, hạ tầng VN hay nước ngoài) và **`UNKNOWN — CẦN NGƯỜI DÙNG XÁC NHẬN`**.

### Bước 2 — Khởi tạo `contract-profile.json` & Đề xuất 02 Chế độ nhập liệu
Khởi tạo từ [`templates/contract-profile.blank.json`](./templates/contract-profile.blank.json), điền trước **Nhóm A** (thông tin kỹ thuật/phạm vi đã xác minh từ Bước 1 hoặc mô tả người dùng cung cấp), rồi **hỏi người dùng chọn 01 trong 02 chế độ** (chi tiết tại [`references/kich-ban-phong-van-hop-dong.md`](./references/kich-ban-phong-van-hop-dong.md)):

- **Option 1 — Tự điền phần kỹ thuật & điều khoản chuẩn, để trống thông tin nhạy cảm điền tay offline:**
  - Giữ nguyên thông tin pháp nhân, MST/CCCD, tài khoản ngân hàng, họ tên đại diện, đơn giá nhạy cảm ở dạng `[CẦN ĐIỀN - ...]`.
  - Xuất **Phiếu tổng hợp các mục cần tự điền thủ công** (`phieu-can-tu-dien.md`):
    ```bash
    python3 <skill-dir>/scripts/interview_contract_profile.py \
      --profile contract-profile.json --mode manual-checklist --out phieu-can-tu-dien.md
    ```
  - Xuất ngay bản dự thảo HTML + `.docx` (các ô cần điền được **tô nền vàng** nổi bật) để người dùng tự hoàn thiện trên máy.

- **Option 2 — Phỏng vấn từng vòng ngắn để AI hỏi và điền trọn gói:**
  - Chạy lệnh lấy **đúng 01 vòng 3–5 câu hỏi ngắn** tiếng Việt (tuyệt đối không đổ 25–30 câu cùng lúc!):
    ```bash
    python3 <skill-dir>/scripts/interview_contract_profile.py \
      --profile contract-profile.json --mode next-round --batch-size 5
    ```
  - Hỏi lần lượt 06 vòng: **(1)** Khung pháp lý, Vị thế & Hình thức giá → **(2)** Thông tin Bên A & Bên B (kèm Giấy ủy quyền nếu không phải NĐD pháp luật ký) → **(3)** Phạm vi, Phân hệ, Hạ tầng & Bảng giá bóc tách VAT → **(4)** Tiến độ, Nghiệm thu (UAT/Deemed Acceptance) & Đợt thanh toán → **(5)** SHTT, OSS/AI, Bảo mật, Dữ liệu cá nhân (VN-only vs Xuyên biên giới) & An ninh mạng → **(6)** Bảo hành/SLA, CR, Phạt/Giới hạn trách nhiệm, Không lôi kéo nhân sự, Chấm dứt & Tranh chấp (Tòa án vs VIAC).
  - Sau mỗi lượt trả lời, cập nhật ngay vào `contract-profile.json` rồi gọi lại `--mode next-round` đến khi còn `0` trường trống (người dùng luôn có quyền nói `"để trống"` với bất kỳ ô nhạy cảm nào).

### Bước 3 — Hiệu chỉnh Vị thế đàm phán & Điều khoản đặc thù
Áp dụng [`references/huong-dan-dieu-khoan-va-dam-phan.md`](./references/huong-dan-dieu-khoan-va-dam-phan.md) theo đúng `contractMeta.perspective` (`balanced` / `client_favorable` / `vendor_favorable`) và `contractMeta.pricingModel` (`fixed_price` / `tm_with_cap`), chú ý các điểm hay tranh chấp:
- Thỏa thuận bằng văn bản cho phép Bên A tự sửa chữa, nâng cấp chương trình máy tính (`K1 Điều 22 Luật SHTT` sửa đổi 2022 & 2025).
- Nguyên tắc dùng dữ liệu giả (`mock data`) trong giai đoạn phát triển/UAT & bàn giao toàn quyền quản trị (`root/admin`) khi Go-live.
- Quy định kiểm soát công cụ lập trình AI (cấm nạp dữ liệu mật/DLCN của Bên A vào mô hình huấn luyện công cộng) & kiểm soát giấy phép mã nguồn mở copyleft (`GPL/AGPL`).
- Quy định trách nhiệm tách biệt với API/dịch vụ bên thứ ba & điều khoản Không lôi kéo nhân sự (`nonSolicitationMonths`).

### Bước 4 — Xuất trọn bộ Hợp đồng ra A4 HTML và Microsoft Word `.docx`
```bash
python3 <skill-dir>/scripts/render_contract.py \
  --profile contract-profile.json \
  --out ./hop-dong-xuat \
  --format both
```
Sản phẩm đầu ra trong `./hop-dong-xuat/`:
- `00-hop-dong-phat-trien-phan-mem-tron-bo.html` — Bản A4 chuẩn NĐ `30/2020/NĐ-CP` (Ctrl+P → Lưu PDF, lề `20/15/20/30mm`, ngắt trang tự động trước mỗi Phụ lục A/B/C/D).
- `00-hop-dong-phat-trien-phan-mem-tron-bo.docx` — Tệp Microsoft Word gốc chỉnh sửa trực tiếp (OOXML thuần chuẩn A4 NĐ 30/2020, `Times New Roman 13pt`, bảng tự lặp dòng tiêu đề, chân trang `Trang X / Y`, tô vàng mọi `[CẦN ĐIỀN - ...]`).

### Bước 5 — Chạy Kiểm định Pháp lý, Số học & Nhất quán chéo độc lập
```bash
python3 <skill-dir>/scripts/validate_contract.py \
  --profile contract-profile.json \
  --output-dir ./hop-dong-xuat \
  --out bao-cao-tham-dinh-hd.md
```
Chỉ bàn giao bản chính thức để ký khi đạt **`PASS (0 FAIL)`** (hoặc báo rõ từng mục `FAIL`/`WARN` nếu đang ở bản dự thảo Option 1 có ô để trống chủ đích).

### Bước 6 — Hướng dẫn ký kết & Lưu trữ an toàn
- Rà soát thẩm quyền ký (`GCNĐKDN` & `Giấy ủy quyền` bản gốc nếu người ký không phải Người đại diện theo pháp luật), đóng dấu giáp lai toàn bộ Hợp đồng và 04 Phụ lục A/B/C/D (hoặc ký số hợp lệ theo `Luật 20/2023/QH15` & `NĐ 23/2025/NĐ-CP`).
- Nếu dự án xử lý dữ liệu cá nhân diện bắt buộc DPIA/DTIA, liên thông sang bộ kỹ năng `a05-ra-soat-du-lieu` → `a05-soan-ho-so-xu-ly` → `a05-chuyen-du-lieu-nuoc-ngoai` → `a05-kiem-tra-ho-so` để hoàn thiện hồ sơ Cục A05 trong hạn **60 ngày**.
- Nhắc người dùng **không commit** `contract-profile.json`, `phieu-can-tu-dien.md` hay thư mục `./hop-dong-xuat` chứa dữ liệu thật lên kho Git công khai.
