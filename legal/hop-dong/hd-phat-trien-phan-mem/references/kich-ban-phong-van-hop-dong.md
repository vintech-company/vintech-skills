# Hướng dẫn 02 Chế độ Thu thập Thông tin & Kịch bản Phỏng vấn Hợp đồng Phần mềm

Sau khi tiếp nhận yêu cầu (và quét mã nguồn/báo giá/SRS nếu có), AI **BẮT BUỘC đề xuất rõ 02 lựa chọn** dưới đây để người dùng chọn cách hoàn thiện `contract-profile.json`:

---

## 1. So sánh 02 Chế độ (Option 1 vs Option 2)

| Tiêu chí | **Option 1 — Tự điền kỹ thuật/pháp lý, để trống thông tin nhạy cảm điền tay offline** | **Option 2 — Phỏng vấn từng vòng ngắn để AI hỏi và điền trọn gói** |
|---|---|---|
| **Phù hợp khi** | Người dùng **không muốn dán thông tin nhạy cảm** (tên pháp nhân thật, MST/CCCD, số tài khoản ngân hàng, SĐT/email lãnh đạo, đơn giá mật) vào khung chat AI; muốn tự mở file điền tay trên máy. | Người dùng muốn AI **hỏi từng vòng ngắn (3–5 câu/lượt)**, tự ghi thẳng vào `contract-profile.json`, tự động kiểm toán số học và xuất ngay bản HTML + Word `.docx` sạch `0` chỗ trống. |
| **AI làm gì?** | 1. Khởi tạo từ `contract-profile.blank.json`, tự điền **Nhóm A** (phân hệ/kỹ thuật quét được, khung pháp lý 2026, điều khoản mẫu theo vị thế đã chọn).<br>2. Giữ nguyên **Nhóm B** (thông tin Bên A/B, giá, số HĐ...) ở dạng `[CẦN ĐIỀN - ...]`.<br>3. Chạy `interview_contract_profile.py --mode manual-checklist --out phieu-can-tu-dien.md` xuất **Phiếu tổng hợp các ô cần tự điền thủ công**.<br>4. Chạy `render_contract.py --format both` xuất sẵn dự thảo **HTML + Word `.docx`** (các ô cần điền được **tô nền vàng nổi bật**). | 1. Tự điền sẵn **Nhóm A** từ bằng chứng dự án/mô tả ban đầu.<br>2. Chạy `interview_contract_profile.py --mode next-round --batch-size 5` lấy **đúng 01 vòng 3–5 câu ngắn** tiếng Việt.<br>3. Hỏi từng vòng có gợi ý/lựa chọn sẵn, ghi ngay câu trả lời vào `contract-profile.json`.<br>4. Lặp lại tới khi còn `0` trường trống → xuất HTML + `.docx` và chạy `validate_contract.py` đạt `PASS`. |
| **Cách hoàn thiện cuối** | Người dùng mở `contract-profile.json` (theo đúng khóa JSON trong `phieu-can-tu-dien.md`) điền 1 lần rồi chạy lại `render_contract.py` + `validate_contract.py`, hoặc điền trực tiếp trên tệp `.docx` đã xuất. | AI tự điền, tính tổng/bằng chữ, render HTML + `.docx` và thẩm định `PASS` trọn gói. |

---

## 2. Cấu trúc 06 Vòng Phỏng vấn Động (Phân nhánh thông minh)

### Nhóm A — Thông tin kỹ thuật/pháp lý AI dự thảo trước (người dùng chỉ xác nhận)
- Tech stack, danh sách nền tảng (`platformTypes`), danh mục phân hệ & tính năng quét từ dự án/SRS.
- Dấu hiệu dữ liệu cá nhân cơ bản (`Điều 3 NĐ 356`), nhạy cảm (`K1 Điều 4 NĐ 356`), trẻ em (`Điều 24 Luật 91`), dịch vụ Cloud/API bên thứ ba.
- Bộ điều khoản chuẩn 2026 theo đúng vị thế (`balanced` / `client_favorable` / `vendor_favorable`).

### Nhóm B — 06 Vòng thông tin cần xác nhận (có phân nhánh tự động)

1. **Vòng 1/6 — Khung pháp lý, Loại hợp đồng & Thông tin chung:**
   - Số hợp đồng (`contractNo`), Tên dự án (`projectName`), Giai đoạn (`projectPhase`), Ngày ký & Địa danh (`signingDate`, `signingCity`).
   - Chế độ pháp lý (`governingRegime`: `commercial` / `civil` / `public_budget`), Mô hình giá (`pricingModel`: `fixed_price` / `tm_with_cap`), Vị thế đàm phán (`perspective`: `balanced` / `client_favorable` / `vendor_favorable`), Căn cứ báo giá/đề xuất (`basedOnProposalRef`).
   - *Nhánh động:* Nếu `tm_with_cap` → hỏi thêm Rate Card & Trần ngân sách (`tmMonthlyRateCapNote`).

2. **Vòng 2/6 — Thông tin Pháp lý của Bên A (Khách hàng) & Bên B (Đơn vị phát triển):**
   - Loại chủ thể từng bên (`entityType`: `enterprise` / `public_agency` / `household` / `individual`).
   - Tên đầy đủ, MST / Mã ĐVQHNS (nếu tổ chức) hoặc Số CCCD + Ngày/Nơi cấp (nếu cá nhân `individual`), Địa chỉ trụ sở/thường trú, Người đại diện ký & Chức vụ, **Giấy ủy quyền (`authorizationRef`)** nếu không phải NĐD pháp luật ký trực tiếp, SĐT/Email chính thức, Tài khoản ngân hàng/Kho bạc, Đầu mối dự án (PM).

3. **Vòng 3/6 — Phạm vi Kỹ thuật, Hạ tầng & Bảng giá Bóc tách Thuế GTGT:**
   - Mục tiêu hệ thống (`scope.objective`), danh sách phân hệ & giá từng phân hệ (`scope.modules`), danh mục hạ tầng đi kèm nếu có (`scope.infrastructureItems`), danh mục loại trừ (`scope.exclusions`), sản phẩm bàn giao (`scope.deliverables`), chính sách thầu phụ (`subcontractingPolicy`).
   - Xác nhận thuế GTGT phần mềm (`softwareVatExempt`: mặc định `true` — KCT theo K21 Đ5 Luật 48/2024) và thuế suất hạ tầng (`infraVatRatePercent`: `8%` theo NQ 204/NĐ 174 giai đoạn 01/07/2025–31/12/2026 hoặc `10%`).

4. **Vòng 4/6 — Tiến độ, Kiểm thử Nghiệm thu (UAT) & Lịch Thanh toán:**
   - Tổng thời gian triển khai (`totalDurationText`), điều kiện kích hoạt ngày T0 (`startTriggerCondition`), địa điểm triển khai (`deliveryLocation`), bảng chặng tiến độ (`milestones` — tổng tỷ trọng = `100%`).
   - Hạn kiểm tra Demo / UAT, thời hạn sửa lỗi nghiêm trọng / thông thường, có bật Nghiệm thu mặc nhiên (`deemedAcceptanceEnabled`) & tự động gia hạn khi Bên A chậm (`clientDelayAutoExtension`) không.
   - Bảng đợt thanh toán (`installments` — tổng = `100%`), hạn thanh toán từng đợt, thời gian ân hạn & mức tạm dừng khi chậm trả.

5. **Vòng 5/6 — Sở hữu trí tuệ, OSS/AI, Bảo mật, Dữ liệu cá nhân & An ninh mạng:**
   - Mô hình chuyển giao SHTT (`ownershipModel`), danh mục giấy phép OSS cho phép, chính sách AI coding (`aiCodingToolPolicy`).
   - Thời hạn bảo mật NDA sau chấm dứt (`ndaSurvivalYears`), có xử lý DLCN thật không (`usesPersonalData`), có áp dụng nguyên tắc Mock Data khi Dev/UAT không (`mockDataInDevUatRule`), có dữ liệu nhạy cảm / trẻ em không (`childrenDataInvolved`).
   - Vị trí lưu trữ dữ liệu (`dataResidency`: `vietnam_only` vs `cross_border_approved`).
     - *Nhánh động:* Nếu `cross_border_approved` → bắt buộc hỏi quốc gia/dịch vụ nước ngoài, đơn vị chịu trách nhiệm lập DTIA Cục A05, xác nhận đủ 07 điều khoản DPA (`K1 Đ7 & Đ17 NĐ 356`).
   - Hạn Bên B báo sự cố dữ liệu (`incidentNotifyHoursBToA` — bắt buộc `< 72`, mặc định `24` giờ), thời hạn xóa/hoàn trả dữ liệu (`dataReturnAndDeletionWorkDays` — khuyến nghị `≤ 15` ngày làm việc), cấp độ ANM hệ thống (`infoSystemSecurityLevel`), có tích hợp giao dịch ĐT / HĐĐT không.

6. **Vòng 6/6 — Bảo hành/SLA, Thay đổi phạm vi (CR), Chế tài & Giải quyết Tranh chấp:**
   - Thời gian bảo hành miễn phí (`warrantyMonths`), kênh/giờ hỗ trợ, SLA phản hồi & khắc phục lỗi.
   - Thời hạn phản hồi CR (`crResponseWorkDays`), phạt chậm tiến độ/tuần & trần phạt (`maxPenaltyCapPercent` — **khóa ≤ 8%** nếu `commercial`), trần bồi thường (`liabilityCapPercent`), thời hạn Không lôi kéo nhân sự (`nonSolicitationMonths`), bất khả kháng & điều kiện chấm dứt sớm.
   - Cơ quan giải quyết tranh chấp (`disputeResolution.forum`: `court` vs `viac`):
     - *Nhánh động:* Nếu `court` → hỏi địa phương Tòa án có thẩm quyền (`courtLocation`); nếu `viac` → hỏi địa điểm trọng tài, ngôn ngữ tố tụng & số trọng tài viên (`viacPlaceAndLanguage`).

---

## 3. Quy tắc Vàng khi chạy Option 2 (Phỏng vấn)
1. **Mỗi lượt chỉ hỏi 03–05 câu ngắn gọn** theo đúng đầu ra của `interview_contract_profile.py --mode next-round`.
2. **Luôn hiển thị tiến độ** (VD: *"Vòng 2/6 — Thông tin Bên A & Bên B · Đã xong 10/42 mục"*).
3. **Cho phép nói `"để trống"` hoặc `"chuyển sang Option 1"` bất cứ lúc nào** — AI giữ nguyên ô `[CẦN ĐIỀN - ...]` để người dùng tự điền trên máy sau.
4. **Cập nhật ngay vào `contract-profile.json` sau mỗi lượt trả lời** và kiểm tra lại bằng `--mode status` hoặc `--mode next-round`.
