---
name: hd-bao-tri-phan-mem
description: >-
  Thu thập thông số hệ thống vận hành, thu thập dữ liệu hợp đồng chống ảo giác
  theo 02 chế độ (Option 1 tự điền tay offline / Option 2 phỏng vấn từng vòng
  ngắn), soạn thảo trọn bộ Hợp đồng Bảo trì, Vận hành & Hỗ trợ Kỹ thuật Phần
  mềm — SLA Retainer (16 Điều chính + Phụ lục A Hệ thống, Danh mục Bảo trì &
  Bảng giá bóc tách VAT; Phụ lục B Ma trận SLA P1–P4, Escalation & Sao lưu
  RPO/RTO; Phụ lục C Mẫu Biên bản Nghiệm thu Bảo trì Định kỳ & Đối soát Gói giờ
  công CR gọn 01 trang A4; Phụ lục D Thỏa thuận Bảo mật & Xử lý DLCN trong Bảo
  trì — DPA) chuẩn pháp luật Việt Nam cập nhật 2026 (BLDS 91/2015, LTM 36/2005,
  LSHTT sửa đổi 131/2025/QH15, Luật CNCNS 71/2025 & NĐ 353/2025, Luật CĐS
  148/2025, Luật BVDLCN 91/2025, NĐ 356/2025 & NĐ 330/2026, Luật ANM 116/2025 &
  NĐ 331/333/2026, Luật Dữ liệu 60/2024 & NĐ 165/2025, Luật GDĐT 20/2023 & NĐ
  137/2024, 23/2025, Luật Thuế GTGT 48/2024, NĐ 181/2025, NQ 204/2025, NĐ
  174/2025, Luật Viễn thông 24/2023, NĐ 70/2025, TT 32/2025, NĐ 30/2020/NĐ-CP).
  Xuất đồng thời HTML in chuẩn A4 và tệp Microsoft Word .docx chỉnh sửa trực
  tiếp (Python stdlib thuần) kèm kiểm định pháp lý & số học độc lập.
allowed-tools: Read, Write
---

# Hợp đồng Bảo trì, Vận hành & Hỗ trợ Kỹ thuật Phần mềm — SLA Retainer (Chuẩn Pháp luật VN 2026)

## Tệp tham chiếu, mẫu dữ liệu & công cụ đi kèm
- **[`references/khung-phap-ly-hd-bao-tri-2026.md`](./references/khung-phap-ly-hd-bao-tri-2026.md)** — Hệ thống căn cứ pháp lý Việt Nam hiệu lực năm 2026 dành riêng cho bảo trì, vận hành phần mềm & SLA, phân biệt Thương mại vs Dân sự vs Vốn NSNN, quy tắc bóc tách thuế GTGT bảo trì phần mềm vs gia hạn hạ tầng năm 2+, SHTT bản vá/AI, BVDLCN/ANM trong vận hành và 12 bẫy tranh chấp thực tế. **Đọc trước khi soạn thảo.**
- **[`references/huong-dan-sla-va-dam-phan-bao-tri.md`](./references/huong-dan-sla-va-dam-phan-bao-tri.md)** — Cẩm nang thiết kế ma trận SLA P1–P4, gói giờ công nâng cấp nhỏ (CR Hour-Bank), cơ chế giảm trừ phí SLA (Service Credit), RPO/RTO và đàm phán từng điều khoản theo **03 vị thế** (`balanced` cân bằng / `client_favorable` ưu tiên Bên A / `vendor_favorable` ưu tiên Bên B).
- **[`references/kich-ban-phong-van-bao-tri.md`](./references/kich-ban-phong-van-bao-tri.md)** — Hướng dẫn **02 chế độ thu thập dữ liệu** (Option 1: tự điền kỹ thuật/pháp lý chuẩn, để trống mục nhạy cảm điền tay offline; Option 2: phỏng vấn từng vòng ngắn 3–5 câu qua 06 vòng logic).
- **[`templates/maint-profile.blank.json`](./templates/maint-profile.blank.json)** — **Mẫu khởi tạo TRỐNG chuẩn (phiên bản 2026.1)** — BẮT BUỘC khởi tạo mọi hợp đồng bảo trì mới từ tệp này để chống tuyệt đối lỗi sót dữ liệu ví dụ.
- **[`templates/maint-profile.sample.json`](./templates/maint-profile.sample.json)** — Tệp minh họa giả định đầy đủ cấu trúc (chỉ tham khảo định dạng, **tuyệt đối không copy nguyên để ký**).
- **[`scripts/interview_maint_profile.py`](./scripts/interview_maint_profile.py)** — Script Python (stdlib thuần) hỗ trợ **Option 1** (`--mode manual-checklist`), **Option 2** (`--mode next-round --batch-size 5`) có phân nhánh động theo chế độ pháp lý, loại chủ thể, gói giờ công CR, dữ liệu cá nhân/xuyên biên giới và cơ quan tài phán, cùng chế độ `--mode status`.
- **[`scripts/render_maint_contract.py`](./scripts/render_maint_contract.py)** — Script Python (stdlib thuần) tự động tính/đối chiếu tổng phí bảo trì, gia hạn hạ tầng, bóc tách thuế GTGT theo từng dòng, tính phí mỗi kỳ thanh toán, đổi số tiền thành chữ tiếng Việt chuẩn xác và xuất trọn bộ Hợp đồng (16 Điều + Phụ lục A/B/C/D) ra **cả A4 HTML lẫn Microsoft Word `.docx` gốc** (`--format html|docx|both`).
- **[`scripts/validate_maint_contract.py`](./scripts/validate_maint_contract.py)** — Script kiểm định độc lập JSON + HTML + `.docx` theo nhánh đang kích hoạt (trả về mã thoát `0` khi `PASS`/`WARN`, `1` khi còn `FAIL`) và xuất Báo cáo thẩm định Markdown.

---

## Nguyên tắc cốt lõi: ĐỐI CHIẾU THẬT → HỎI XÁC NHẬN → CẤM TUYỆT ĐỐI ẢO GIÁC
1. **Không tự bịa thông tin pháp nhân, thương mại hay cam kết SLA:** Tên pháp nhân, MST/CCCD, địa chỉ hành chính 2 cấp (Tỉnh/Thành phố – Xã/Phường theo chuẩn 2026), số tài khoản, Người đại diện ký, Giấy ủy quyền (`authorizationRef`), phí bảo trì, số giờ CR, đơn giá vượt gói, thời gian phản hồi/khắc phục SLA, đầu mối leo thang L1/L2/L3 hay dịch vụ cloud đều phải lấy từ tài liệu thật hoặc câu trả lời xác nhận của người dùng.
2. **Luôn khởi tạo từ [`templates/maint-profile.blank.json`](./templates/maint-profile.blank.json):** Mọi ô chưa có dữ liệu giữ nguyên `[CẦN ĐIỀN - ...]` để bộ xuất tự động tô nền vàng nổi bật trên cả HTML và `.docx`.
3. **Chọn đúng khung pháp lý động 2026:** Tuyệt đối không trích dẫn văn bản đã hết hiệu lực (`NĐ 13/2023/NĐ-CP`, `Luật CNTT 67/2006/QH11`, `Luật ANM 24/2018/QH14`, `Luật ATTT mạng 86/2015/QH13`, `Luật GDĐT 51/2005/QH11`, `Luật Thuế GTGT 13/2008/QH12`, `NĐ 130/2018/NĐ-CP`, `TT 78/2021/TT-BTC`, `TT 13/2020/TT-BTTTT`). Không viện dẫn Luật Đấu thầu cho dự án B2B tư nhân; không viện dẫn Luật Thương mại cho hợp đồng dân sự thuần túy; không viện dẫn Luật Trọng tài thương mại nếu chọn Tòa án.
4. **05 Ranh giới pháp lý & kỹ thuật bắt buộc khóa chặt trong Hợp đồng Bảo trì:**
   - **Ranh giới Bảo trì trong gói vs Phát triển tính năng mới ngoài gói:** Tách bạch rõ Bảo trì khắc phục (Corrective), Bảo trì phòng ngừa (Preventive), Bảo trì thích ứng nhẹ (Adaptive) và Gói giờ công nâng cấp nhỏ (CR Hour-Bank) với các yêu cầu phát triển phân hệ/tính năng mới ngoài gói (phải qua quy trình CR riêng).
   - **Bóc tách Thuế GTGT 2026:** Dịch vụ bảo trì, sửa lỗi và nâng cấp phần mềm thuộc nhóm dịch vụ phần mềm — **KHÔNG CHỊU THUẾ GTGT (KCT)** theo `Khoản 21 Điều 5 Luật Thuế GTGT 48/2024/QH15` & `Khoản 13 Điều 4 NĐ 181/2025/NĐ-CP`. Nếu Bên B hỗ trợ quản trị gia hạn hạ tầng năm thứ 2+ phải tách riêng dòng: dịch vụ cài đặt/cấu hình CNTT & phí dịch vụ quản trị tên miền chịu **8%** đến hết `31/12/2026` (`NQ 204/2025/QH15` & `NĐ 174/2025/NĐ-CP`), dịch vụ thuê Cloud/VPS/Trung tâm dữ liệu thuộc nhóm viễn thông (`Luật Viễn thông 24/2023/QH15` & Phụ lục I `NĐ 174/2025`) chịu **10%**, lệ phí nhà nước tên miền `.vn` thuộc diện **KCT**.
   - **Trần Phạt vi phạm / Giảm trừ phí SLA:** Hợp đồng thương mại bị khóa trần **≤ 8%** giá trị phần nghĩa vụ bị vi phạm (`Điều 301 Luật Thương mại 36/2005/QH11`), đương nhiên được vừa phạt vừa bồi thường (`K2 Điều 307 LTM`). Hợp đồng dân sự không áp trần 8% nhưng **bắt buộc ghi tường minh thỏa thuận vừa phạt vừa bồi thường thiệt hại** (`K3 Điều 418 BLDS 2015`).
   - **An toàn Dữ liệu cá nhân trong vận hành (`Luật 91/2025`, `NĐ 356/2025`, `NĐ 330/2026`):** Áp dụng nguyên tắc cấp quyền truy cập tạm thời tối thiểu theo từng phiếu sự cố (Ticket), **cấm sao chép cơ sở dữ liệu vận hành thật về máy tính cá nhân kỹ sư**, cấm nạp log chứa DLCN vào công cụ AI công cộng, báo sự cố **≤ 24 giờ** để Bên A kịp nộp `Mẫu số 08` tới Cục A05 trong hạn `72 giờ` (`Điều 23 Luật 91`, `Điều 28–29 NĐ 356`).
   - **Bàn giao chuyển tiếp (Handover & Knowledge Transfer):** Khi chấm dứt hoặc không gia hạn, Bên B phải đồng bộ mã nguồn bản vá mới nhất, bàn giao Runbook/lịch sử sự cố, phối hợp thu hồi 100% tài khoản truy cập và xóa bỏ hoàn toàn bản sao tạm thời dữ liệu của Bên A.

---

## Quy trình thực hiện 06 bước

### Bước 1 — Đối chiếu hồ sơ hệ thống hiện hữu (nếu người dùng cung cấp)
Nếu người dùng cung cấp Hợp đồng phát triển phần mềm gốc, Biên bản nghiệm thu Go-live, tài liệu kiến trúc vận hành hoặc báo giá bảo trì, hãy đọc ở chế độ chỉ đọc để trích xuất: tên hệ thống, URL vận hành, ngăn xếp công nghệ, danh sách phân hệ đang hoạt động, vị trí máy chủ (VN hay nước ngoài), phụ thuộc bên thứ ba và dấu hiệu dữ liệu cá nhân. Phân tách rõ phần **đã xác minh trong tài liệu** và phần **chưa rõ — cần hỏi xác nhận**.

### Bước 2 — Khởi tạo hồ sơ JSON & Đề xuất 02 Chế độ nhập liệu
Khởi tạo tệp hồ sơ mới từ [`templates/maint-profile.blank.json`](./templates/maint-profile.blank.json), điền trước phần thông số kỹ thuật đã xác minh ở Bước 1 (nếu có), sau đó **hỏi người dùng chọn 01 trong 02 chế độ** (xem chi tiết tại [`references/kich-ban-phong-van-bao-tri.md`](./references/kich-ban-phong-van-bao-tri.md)):

- **Option 1 — Điền trước kỹ thuật & điều khoản chuẩn, để trống thông tin nhạy cảm điền tay offline:**
  - Giữ nguyên thông tin pháp nhân, MST/CCCD, tài khoản ngân hàng, họ tên đại diện, đơn giá/phí bảo trì nhạy cảm và danh bạ leo thang ở dạng `[CẦN ĐIỀN - ...]`.
  - Xuất **Phiếu tổng hợp các mục cần tự điền thủ công**:
    ```bash
    python3 scripts/interview_maint_profile.py \
      --profile <duong-dan-maint-profile.json> \
      --mode manual-checklist \
      --out <duong-dan-phieu-can-tu-dien.md>
    ```
  - Xuất sẵn bản dự thảo HTML A4 + Word `.docx` (mọi ô cần điền được **tô nền vàng** nổi bật) để người dùng tự hoàn thiện trên máy.

- **Option 2 — Phỏng vấn từng vòng ngắn (3–5 câu/lượt) để AI điền trọn gói:**
  - Chạy lệnh lấy **đúng 01 vòng 3–5 câu hỏi ngắn** bằng tiếng Việt (không đổ toàn bộ câu hỏi cùng lúc):
    ```bash
    python3 scripts/interview_maint_profile.py \
      --profile <duong-dan-maint-profile.json> \
      --mode next-round --batch-size 5
    ```
  - Hỏi tuần tự 06 vòng động: **(1)** Khung pháp lý, Thời hạn & Gia hạn → **(2)** Thông tin Bên A & Bên B (kèm Giấy ủy quyền nếu không phải NĐD pháp luật ký) → **(3)** Thông số Hệ thống, Phạm vi Bảo trì, Gói giờ công CR & Loại trừ → **(4)** Phí Bảo trì, Gia hạn Hạ tầng (bóc tách VAT) & Chu kỳ Thanh toán → **(5)** Ma trận SLA P1–P4, Kênh tiếp nhận, Sao lưu RPO/RTO & Bảo mật/DLCN (VN-only vs Xuyên biên giới) → **(6)** SHTT bản vá/AI, Giảm trừ SLA/Phạt, Giới hạn trách nhiệm, Handover & Tranh chấp (Tòa án vs VIAC).
  - Sau mỗi lượt trả lời, cập nhật ngay vào tệp hồ sơ JSON và gọi lại `--mode next-round` tới khi đạt `0` trường trống (người dùng luôn có quyền nói `"để trống"` với bất kỳ trường nhạy cảm nào).

### Bước 3 — Hiệu chỉnh Vị thế đàm phán, SLA & Gói giờ công CR
Áp dụng [`references/huong-dan-sla-va-dam-phan-bao-tri.md`](./references/huong-dan-sla-va-dam-phan-bao-tri.md) theo đúng `perspective` (`balanced` / `client_favorable` / `vendor_favorable`):
- Chốt rõ khung giờ hỗ trợ (`8x5`, `8x5_plus_p1_24x7` hoặc `24x7`), mục tiêu Uptime, khung giờ bảo trì dự kiến và mốc phản hồi/tạm khắc phục/khắc phục triệt để P1–P4.
- Chốt rõ cơ chế cộng dồn/hết hạn gói giờ công CR (`no_rollover`, `rollover_next_cycle_cap` hay `rollover_within_term`) và đơn giá giờ công vượt gói.
- Chốt rõ bậc giảm trừ phí SLA (Service Credit) bảo đảm tổng trần không vượt **8%** đối với hợp đồng thương mại (`Điều 301 LTM`).
- Chốt rõ thời hạn chuyển giao (Handover), thu hồi quyền truy cập và xóa bản sao dữ liệu khi chấm dứt hợp đồng.

### Bước 4 — Xuất trọn bộ Hợp đồng Bảo trì ra A4 HTML và Microsoft Word `.docx`
```bash
python3 scripts/render_maint_contract.py \
  --profile <duong-dan-maint-profile.json> \
  --out <thu-muc-xuat-hop-dong> \
  --format both
```
Sản phẩm đầu ra gồm 02 tệp đồng bộ 100% nội dung (16 Điều chính + 04 Phụ lục A, B, C, D):
- Tệp **HTML chuẩn in A4** theo `Nghị định 30/2020/NĐ-CP` (lề `20/15/20/30mm`, ngắt trang tự động trước mỗi Phụ lục A/B/C/D, Phụ lục C gọn sạch 01 trang A4).
- Tệp **Microsoft Word `.docx` gốc** chỉnh sửa trực tiếp (OOXML thuần stdlib, `Times New Roman 13pt`, bảng tự lặp dòng tiêu đề qua trang, chân trang `Trang X / Y`, tô vàng mọi ô `[CẦN ĐIỀN - ...]`).

### Bước 5 — Chạy Kiểm định Pháp lý, Số học & Nhất quán chéo độc lập
```bash
python3 scripts/validate_maint_contract.py \
  --profile <duong-dan-maint-profile.json> \
  --output-dir <thu-muc-xuat-hop-dong> \
  --out <duong-dan-bao-cao-tham-dinh.md>
```
Chỉ bàn giao bản chính thức để ký khi đạt **`PASS (0 FAIL)`** (nếu đang ở bản dự thảo Option 1 có ô để trống chủ đích, liệt kê rõ từng mục cần người dùng tự điền).

### Bước 6 — Hướng dẫn ký kết, nghiệm thu định kỳ & lưu trữ an toàn
- Kiểm tra thẩm quyền ký (`GCNĐKDN` và `Giấy ủy quyền` bản gốc nếu người ký không phải Người đại diện theo pháp luật), đóng dấu giáp lai toàn bộ Hợp đồng và 04 Phụ lục A/B/C/D (hoặc ký số hợp lệ theo `Luật 20/2023/QH15` & `NĐ 23/2025/NĐ-CP`).
- Sử dụng **Phụ lục C** hằng kỳ (Tháng/Quý/Năm) để nghiệm thu công tác bảo trì, chốt tỷ lệ Uptime/SLA và đối soát chính xác số giờ công CR đã dùng – cộng dồn – vượt gói làm căn cứ xuất hóa đơn điện tử.
- Nếu hệ thống xử lý dữ liệu cá nhân thuộc diện phải lập/cập nhật Hồ sơ DPIA hoặc DTIA, kết hợp bộ kỹ năng `a05-ra-soat-du-lieu` → `a05-soan-ho-so-xu-ly` → `a05-chuyen-du-lieu-nuoc-ngoai` → `a05-kiem-tra-ho-so` để hoàn thiện hồ sơ Cục A05 đúng hạn **60 ngày** (hoặc cập nhật `Mẫu 03a` trong **10 ngày** khi có thay đổi).
- Nhắc người dùng **không đưa** tệp hồ sơ JSON thật, phiếu cần tự điền hay thư mục hợp đồng đã xuất lên kho lưu trữ công khai.
