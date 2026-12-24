---
name: bao-gia-va-srs-du-an
description: >-
  Lập Đề xuất kỹ thuật, Ước lượng công sức 3 điểm PERT (O/M/P) theo WBS & phân
  bổ vai trò (BA/UI, FE, BE, QA, PM/DevOps), Bảng Báo giá thương mại bóc tách
  thuế GTGT chuẩn pháp luật Việt Nam 2026 (Phần mềm KCT theo K21 Điều 5 Luật
  48/2024/QH15 & K13 Điều 4 NĐ 181/2025; Cài đặt/cấu hình CNTT & phí dịch vụ
  tên miền 8% đến 31/12/2026 theo NQ 204/2025 & NĐ 174/2025; Lệ phí .vn KCT;
  Cloud Server/VPS 10% nhóm viễn thông/DC theo Luật Viễn thông 24/2023 & Phụ
  lục I NĐ 174/2025) và Tài liệu Đặc tả yêu cầu sơ bộ (Preliminary SRS). Hỗ trợ
  02 chế độ chống ảo giác (Option 1 tự điền tay offline / Option 2 phỏng vấn 05
  vòng ngắn), xuất đồng thời HTML A4 chuẩn NĐ 30/2020 và tệp Microsoft Word
  .docx chỉnh sửa trực tiếp (Python stdlib thuần), kèm xuất thẳng dự thảo
  contract-profile.draft.json (v2026.1) liên thông sang hd-phat-trien-phan-mem.
  Use when estimating software effort (PERT/WBS), preparing a Vietnamese
  software commercial quotation with 2026 VAT separation, drafting a
  preliminary SRS, or handing off an approved quote into a software development
  contract.
allowed-tools: Read, Write
---

# Báo giá Bóc tách VAT 2026, Ước lượng Công sức PERT & Đặc tả SRS Sơ bộ

## Tệp tham chiếu, mẫu dữ liệu & công cụ đi kèm
- **[`references/phuong-phap-uoc-luong-va-bao-gia-2026.md`](./references/phuong-phap-uoc-luong-va-bao-gia-2026.md)** — Công thức ước lượng 3 điểm PERT (`(O + 4M + P) / 6`, độ lệch chuẩn dự án, biên độ tin cậy 95%), tỷ trọng phân bổ vai trò chuẩn (BA/UI, FE, BE, QA, PM/DevOps), mức dự phòng rủi ro `10%–25%`, quy tắc bóc tách thuế GTGT Việt Nam 2026 (Phần mềm KCT vs Cài đặt CNTT 8% vs Lệ phí `.vn` KCT vs Cloud Server/VPS 10%) và 08 bẫy ước lượng/phạm vi kinh điển. **Đọc trước khi ước lượng.**
- **[`references/kich-ban-phong-van-bao-gia.md`](./references/kich-ban-phong-van-bao-gia.md)** — Hướng dẫn **02 chế độ thu thập thông tin** (Option 1: AI dựng khung WBS/PERT/SRS kỹ thuật, giữ trống mục thương mại/khách hàng nhạy cảm để tự điền tay offline; Option 2: phỏng vấn 05 vòng ngắn 3–5 câu/lượt).
- **[`templates/proposal-profile.blank.json`](./templates/proposal-profile.blank.json)** — **Mẫu khởi tạo TRỐNG chuẩn (`v2026.1`)** — BẮT BUỘC khởi tạo mọi dự án mới từ tệp này để chống tuyệt đối ảo giác và chống sót dữ liệu ví dụ.
- **[`templates/proposal-profile.sample.json`](./templates/proposal-profile.sample.json)** — Tệp minh họa giả định đầy đủ cấu trúc (chỉ tham khảo định dạng, **tuyệt đối không copy nguyên gửi khách hàng**).
- **[`scripts/interview_proposal_profile.py`](./scripts/interview_proposal_profile.py)** — Script Python (stdlib thuần) hỗ trợ Option 1 (`--mode manual-checklist`), Option 2 (`--mode next-round --batch-size 5`) phân nhánh động theo mô hình giá/cách tính đơn giá/dữ liệu cá nhân/cơ quan tài phán, và `--mode status`.
- **[`scripts/render_proposal.py`](./scripts/render_proposal.py)** — Script Python (stdlib thuần) tự động tính công sức PERT từng tính năng/phân hệ, phân bổ vai trò, dự phòng rủi ro, bóc tách thuế GTGT nhiều mức (`KCT` / `8%` / `10%`), đổi số tiền thành chữ tiếng Việt chuẩn xác, xuất đồng thời **A4 HTML** và **Microsoft Word `.docx` gốc**, đồng thời hỗ trợ `--export-contract-draft` để xuất thẳng dự thảo `contract-profile.draft.json` (`v2026.1`) liên thông sang `hd-phat-trien-phan-mem`.
- **[`scripts/validate_proposal.py`](./scripts/validate_proposal.py)** — Script kiểm định độc lập số học PERT, tỷ trọng vai trò, bóc tách thuế GTGT 2026, chống bỏ trống/sót dữ liệu mẫu và nhất quán chéo JSON ↔ HTML ↔ DOCX (trả về mã thoát `0` khi `PASS`, `1` khi còn `FAIL`).

---

## Nguyên tắc cốt lõi: ƯỚC LƯỢNG MINH BẠCH → HỎI XÁC NHẬN → CẤM TUYỆT ĐỐI ẢO GIÁC
1. **Không tự bịa thông tin khách hàng, đơn giá mật hay cam kết chưa thống nhất:** Tên pháp nhân/MST/SĐT/email khách hàng và đơn vị phát triển, đơn giá ngày công (`dayRateVnd` / `blendedDayRateVnd`), chiết khấu, lịch thanh toán và cam kết hiệu năng CCU đều phải lấy từ tài liệu thật hoặc xác nhận của người dùng.
2. **Luôn khởi tạo từ `templates/proposal-profile.blank.json`:** Mọi trường chưa xác nhận giữ nguyên `[CẦN ĐIỀN - ...]` để hệ thống tự tô nền vàng nổi bật trên cả bản HTML và Word `.docx`.
3. **Bắt buộc bóc tách đúng 04 dòng thuế suất GTGT Việt Nam 2026:**
   - **Phát triển / gia công phần mềm:** **Không chịu thuế GTGT (KCT)** theo `Khoản 21 Điều 5 Luật Thuế GTGT 48/2024/QH15` và `Khoản 13 Điều 4 Nghị định 181/2025/NĐ-CP` (ghi **KCT**, không ghi 0%).
   - **Dịch vụ cài đặt, cấu hình CNTT & phí dịch vụ quản trị tên miền:** Thuế suất giảm **8%** đến hết `31/12/2026` theo `Nghị quyết 204/2025/QH15` và `Nghị định 174/2025/NĐ-CP` (trở lại `10%` từ `01/01/2027` nếu không gia hạn).
   - **Lệ phí đăng ký & phí duy trì nhà nước tên miền quốc gia `.vn`:** Thuộc diện **KCT** (`vatRatePercent: 0`, `taxLabel: "KCT"`).
   - **Thuê Cloud Server / VPS / Trung tâm dữ liệu (DC):** Phân loại dịch vụ viễn thông theo `Luật Viễn thông 24/2023/QH15`, thuộc **Phụ lục I Nghị định 174/2025/NĐ-CP** → chịu thuế suất **10%**.
4. **Cảnh báo chủ động 03 nhóm rủi ro thực chiến:**
   - *Bất thường PERT:* Cảnh báo ngay nếu ước lượng điểm đơn (`O = M = P`) hoặc biên độ rủi ro quá rộng (`P > 3 × O` → đề xuất chạy giai đoạn Discovery/POC trước khi khóa giá Fixed-Price).
   - *Phạm vi Loại trừ & Giả định:* Luôn khóa rõ hạng mục loại trừ (Data Migration, App Mobile Giai đoạn 2, phí bên thứ ba, gia hạn hạ tầng năm 2) và nguyên tắc Mock Data khi Dev/UAT.
   - *Tuân thủ BVDLCN & ANM 2026:* Nếu hệ thống xử lý dữ liệu cá nhân nhạy cảm (`K1 Điều 4 NĐ 356/2025`), dữ liệu trẻ em (`Điều 24 Luật 91/2025`) hoặc dùng Cloud nước ngoài (`Điều 20 Luật 91/2025`), phải cộng công sức thiết kế kỹ thuật bảo vệ tương ứng vào WBS và cảnh báo nghĩa vụ hồ sơ Cục A05 (60 ngày).

---

## Quy trình thực hiện 06 bước

### Bước 1 — Tiếp nhận yêu cầu & Phân rã WBS sơ bộ
Từ mô tả bài toán, RFP, tài liệu nghiệp vụ hoặc mã nguồn hiện có của người dùng, đọc [`references/phuong-phap-uoc-luong-va-bao-gia-2026.md`](./references/phuong-phap-uoc-luong-va-bao-gia-2026.md) rồi phác thảo:
- Các nhóm vai trò người dùng (`userRoles`), nền tảng (`platformTypes`), ngăn xếp công nghệ (`techStack`) và kiến trúc tổng thể.
- Danh mục phân hệ (`modules`) và tính năng (`features`) kèm ước lượng 3 điểm PERT `(O, M, P)` theo ngày công (man-day) — nhớ tính đủ thời gian phân tích, lập trình, kiểm thử, sửa lỗi và triển khai.

### Bước 2 — Khởi tạo hồ sơ đề xuất & Đề xuất 02 Chế độ nhập liệu
Khởi tạo tệp cấu hình dự án từ [`templates/proposal-profile.blank.json`](./templates/proposal-profile.blank.json), điền trước phần kỹ thuật/WBS sơ bộ đã phân tích, rồi **hỏi người dùng chọn 01 trong 02 chế độ** (chi tiết tại [`references/kich-ban-phong-van-bao-gia.md`](./references/kich-ban-phong-van-bao-gia.md)):

- **Option 1 — Tự điền khung kỹ thuật/WBS/SRS, để trống mục khách hàng & đơn giá điền tay offline:**
  - Chạy `scripts/interview_proposal_profile.py` với `--mode manual-checklist` để xuất Phiếu tổng hợp các mục còn trống.
  - Chạy `scripts/render_proposal.py` với `--format both` để xuất ngay dự thảo HTML + `.docx` (các ô cần điền được **tô nền vàng** nổi bật).

- **Option 2 — Phỏng vấn từng vòng ngắn (05 vòng, mỗi lượt 3–5 câu) để AI hỏi và điền trọn gói:**
  - Chạy `scripts/interview_proposal_profile.py` với `--mode next-round --batch-size 5` để lấy đúng 01 lượt 3–5 câu ngắn tiếng Việt.
  - Lần lượt đi qua 05 vòng: **(1)** Thông tin chung, Khách hàng, Đơn vị phát triển & Mô hình giá → **(2)** Kiến trúc, User Roles, WBS/PERT & Đơn giá ngày công/Dự phòng rủi ro → **(3)** Hạ tầng tách riêng, Thuế GTGT 2026, Loại trừ & Giả định → **(4)** Yêu cầu phi chức năng (NFR), Tiêu chí nghiệm thu & Tuân thủ DLCN/ANM 2026 → **(5)** Tiến độ (100%), Thanh toán (100%), Bảo hành & Cấu hình Handoff Hợp đồng.
  - Cập nhật ngay sau mỗi lượt trả lời và lặp lại đến khi còn `0` trường trống (người dùng luôn có quyền nói `"để trống"` với bất kỳ ô nhạy cảm nào).

### Bước 3 — Xuất Đề xuất Báo giá & SRS Sơ bộ ra A4 HTML, Word `.docx` và Dự thảo Hợp đồng
Chạy `scripts/render_proposal.py` với các tham số:
- `--profile <duong-dan-ho-so-json>`: tệp cấu hình báo giá theo chuẩn `v2026.1`.
- `--out <thu-muc-xuat>`: thư mục nhận tệp đầu ra (`00-de-xuat-bao-gia-va-srs.html` và `00-de-xuat-bao-gia-va-srs.docx`).
- `--format both`: xuất đồng thời bản in A4 HTML chuẩn NĐ `30/2020/NĐ-CP` và tệp Microsoft Word `.docx` gốc chỉnh sửa trực tiếp.
- `--export-contract-draft <duong-dan-contract-draft-json>` *(tùy chọn khuyến nghị)*: tự động sinh tệp dự thảo hợp đồng `v2026.1` bảo toàn chính xác 100% phân hệ, tổng giá trị phần mềm, hạ tầng tách riêng từng mức VAT, mốc tiến độ, lịch thanh toán, bảo hành và yêu cầu bảo vệ dữ liệu.

### Bước 4 — Kiểm định Độc lập Số học, PERT, Thuế GTGT & Nhất quán chéo
Chạy `scripts/validate_proposal.py` truyền `--profile`, `--output-dir` và `--out` để kiểm tra toàn diện:
- Không còn placeholder `[CẦN ĐIỀN - ...]` và không sót dữ liệu ví dụ (`example.vn`, tên/MST mẫu).
- Không dẫn chiếu văn bản pháp luật hết hiệu lực (`NĐ 13/2023`, `Luật 13/2008`, `Luật 67/2006`, `TT 78/2021`...).
- Toàn vẹn toán học: `0 < O <= M <= P`, tổng tỷ trọng vai trò = `100%`, tổng mốc tiến độ = `100%`, tổng đợt thanh toán = `100%`, mức dự phòng rủi ro hợp lý, thuế suất GTGT hợp lệ (`0/5/8/10%`), nhất quán 100% giữa JSON, HTML và XML bên trong `.docx`.
- Chỉ gửi khách hàng bản chính thức khi đạt **`PASS (0 FAIL)`**.

### Bước 5 — Chuyển tiếp thẳng sang Hợp đồng Phát triển Phần mềm (`hd-phat-trien-phan-mem`)
Khi khách hàng phê duyệt báo giá:
- Nạp trực tiếp tệp `contract-profile.draft.json` đã xuất ở Bước 3 vào quy trình của kỹ năng `hd-phat-trien-phan-mem` (`interview_contract_profile.py` để bổ sung số hợp đồng, ngày ký, số tài khoản/người đại diện ký của Bên A nếu chưa có → `render_contract.py` → `validate_contract.py`).
- Toàn bộ Phụ lục A (SRS & Bảng giá bóc tách VAT), Phụ lục B (Tiến độ & Thanh toán), thời hạn bảo hành và yêu cầu bảo vệ dữ liệu sẽ khớp tuyệt đối đến từng đồng VNĐ!

### Bước 6 — Bảo mật tệp dữ liệu khách hàng
Nhắc người dùng lưu trữ nội bộ và **không commit** tệp JSON chứa đơn giá/thông tin khách hàng thật hoặc thư mục đầu ra HTML/DOCX lên kho Git công khai.
