# Hướng dẫn 02 Chế độ Thu thập Thông tin & Kịch bản Phỏng vấn Báo giá – SRS Sơ bộ

Sau khi tiếp nhận yêu cầu dự án (hoặc tài liệu RFP/mô tả nghiệp vụ), AI **BẮT BUỘC đề xuất rõ 02 lựa chọn** dưới đây để người dùng chọn cách hoàn thiện tệp cấu hình `proposal-profile.json`:

---

## 1. So sánh 02 Chế độ (Option 1 vs Option 2)

| Tiêu chí | **Option 1 — Tự điền khung WBS/PERT/SRS kỹ thuật, để trống thông tin nhạy cảm điền tay offline** | **Option 2 — Phỏng vấn từng vòng ngắn (05 vòng) để AI hỏi và điền trọn gói** |
|---|---|---|
| **Phù hợp khi** | Người dùng **không muốn dán thông tin nhạy cảm** (tên pháp nhân khách hàng, MST, SĐT/email lãnh đạo, đơn giá ngày công nội bộ, chiết khấu) vào khung chat AI; muốn tự điền tay trên máy. | Người dùng muốn AI **hỏi từng vòng ngắn (3–5 câu/lượt)**, tự ghi vào `proposal-profile.json`, tự tính PERT/VAT/bằng chữ và xuất ngay HTML + Word `.docx` + dự thảo Hợp đồng sạch `0` chỗ trống. |
| **AI làm gì?** | 1. Khởi tạo từ `templates/proposal-profile.blank.json`, tự điền **Nhóm A** (kiến trúc sơ bộ, vai trò người dùng, danh mục phân hệ WBS, ước lượng PERT `(O, M, P)` tham chiếu, NFR, tiêu chí nghiệm thu, chính sách thuế 2026).<br>2. Giữ nguyên **Nhóm B** (thông tin khách hàng, nhà cung cấp, số báo giá, đơn giá/chiết khấu nhạy cảm...) ở dạng `[CẦN ĐIỀN - ...]`.<br>3. Chạy `scripts/interview_proposal_profile.py --mode manual-checklist` để xuất **Phiếu tổng hợp các mục cần tự điền thủ công**.<br>4. Chạy `scripts/render_proposal.py --format both` để xuất ngay dự thảo **HTML + Word `.docx`** (mọi ô cần điền tự động **tô nền vàng nổi bật**). | 1. Tự điền sẵn **Nhóm A** từ mô tả ban đầu của người dùng.<br>2. Chạy `scripts/interview_proposal_profile.py --mode next-round --batch-size 5` để lấy **đúng 01 vòng 3–5 câu ngắn** tiếng Việt.<br>3. Hỏi từng vòng kèm gợi ý thực tế, cập nhật ngay câu trả lời vào `proposal-profile.json`.<br>4. Lặp lại tới khi còn `0` trường trống → chạy `scripts/render_proposal.py --format both --export-contract-draft` và `scripts/validate_proposal.py` đạt **`PASS`**. |
| **Cách hoàn thiện cuối** | Người dùng mở `proposal-profile.json` trên máy điền các khóa theo bảng checklist rồi chạy lại `render_proposal.py` + `validate_proposal.py`, hoặc điền trực tiếp vào các ô tô vàng trong tệp `.docx`. | AI tự tính toán, xuất trọn bộ HTML + `.docx` + `contract-profile.draft.json` và thẩm định đạt `PASS`. |

---

## 2. Cấu trúc 05 Vòng Phỏng vấn Động (Phân nhánh thông minh)

### Nhóm A — Nội dung kỹ thuật & khung chuẩn AI dự thảo trước (người dùng chỉ rà soát/xác nhận)
- Phác thảo kiến trúc tổng thể, danh sách nền tảng (`platformTypes`), tech stack đề xuất (`techStack`), bảng vai trò người dùng (`userRoles`).
- Cấu trúc phân rã công việc (WBS `srs.modules`) kèm ước lượng 3 điểm PERT `(O, M, P)` cho từng tính năng và phân bổ 05 vai trò (`BA_UI`, `FE`, `BE`, `QA`, `PM_DEVOPS` = `100%`).
- Bộ Yêu cầu phi chức năng (NFR), Tiêu chí nghiệm thu, Sản phẩm bàn giao, Giả định chuẩn và Chính sách thuế GTGT Việt Nam 2026.

### Nhóm B — 05 Vòng thông tin cần xác nhận (có phân nhánh tự động)

1. **Vòng 1/5 — Thông tin Chung, Khách hàng, Đơn vị Phát hành & Mô hình Định giá:**
   - Số báo giá (`proposalMeta.proposalNo`), Tên dự án (`projectName`), Giai đoạn (`projectPhase`), Ngày phát hành (`issueDate`), Địa danh (`issueCity`), Thời hạn hiệu lực (`validDays`, mặc định 30 ngày), Tóm tắt điều hành (`executiveSummary`).
   - Mô hình định giá (`pricingModel`: `fixed_price` vs `tm_with_cap`).
     - *Nhánh động:* Nếu chọn `tm_with_cap` → hỏi thêm ghi chú Rate Card & ngưỡng cảnh báo trần ngân sách (`proposalMeta.tmRateCardNote`).
   - Thông tin Khách hàng (`client`: tên, địa chỉ, đầu mối, chức vụ, SĐT, email) & Đơn vị phát triển (`vendor`: tên, MST, địa chỉ, người đại diện ký, chức vụ, SĐT, email).

2. **Vòng 2/5 — Kiến trúc, Vai trò Người dùng, WBS/PERT & Đơn giá Ngày công:**
   - Xác nhận mục tiêu nghiệp vụ (`srs.objective`), kiến trúc tổng thể (`srs.architectureOverview`), nền tảng (`platformTypes`), tech stack (`techStack`), danh mục vai trò người dùng (`userRoles`).
   - Xác nhận danh mục phân hệ & tính năng kèm 3 điểm PERT `(O, M, P)` (`srs.modules`).
   - Chọn cơ chế đơn giá (`estimation.pricingBasis`: `role_rates` theo 05 vai trò hoặc `blended` đơn giá chung) và mức dự phòng rủi ro (`estimation.contingencyPercent`: `10%–25%`).
     - *Nhánh động:* Nếu `blended` → bắt buộc hỏi `estimation.blendedDayRateVnd`; nếu `role_rates` → rà soát bảng `estimation.roleAllocation` (tổng tỷ trọng = `100%`, đơn giá từng vai trò > 0).

3. **Vòng 3/5 — Hạ tầng Tách riêng, Bóc tách Thuế GTGT 2026 & Phạm vi Loại trừ:**
   - Có báo giá kèm hạng mục hạ tầng tách riêng (`infrastructureItems`: Cloud Server/VPS `10%`, cài đặt cấu hình CNTT `8%`, lệ phí `.vn` `KCT`, phí dịch vụ quản trị tên miền `8%`) hay Khách hàng tự trang bị?
   - Xác nhận diện thuế Phần mềm (`pricingAndVat.softwareVatExempt = true` — KCT theo `K21 Điều 5 Luật 48/2024/QH15`) và chiết khấu thương mại nếu có (`discountVnd`).
   - Xác nhận danh mục Loại trừ (`srs.exclusions`), Giả định (`srs.assumptions`) và Phụ thuộc bên thứ ba (`srs.thirdPartyDependencies`).

4. **Vòng 4/5 — Yêu cầu Phi chức năng (NFR), Nghiệm thu & Tuân thủ Dữ liệu/ANM 2026:**
   - Xác nhận Yêu cầu hiệu năng CCU/thời gian phản hồi (`srs.nonFunctionalRequirements`) và Tiêu chí nghiệm thu (`srs.acceptanceCriteria`).
   - Khai báo tuân thủ dữ liệu (`srs.dataAndCompliance`): có xử lý dữ liệu cá nhân không (`usesPersonalData`), nhóm DLCN cơ bản (`Điều 3 NĐ 356/2025`), DLCN nhạy cảm (`K1 Điều 4 NĐ 356/2025`), dữ liệu trẻ em (`Điều 24 Luật 91/2025`), vị trí lưu trữ (`vietnam_only` vs `cross_border_approved`).
     - *Nhánh động:* Nếu `usesPersonalData = true` → hỏi danh mục DLCN cơ bản; nếu `dataResidency = cross_border_approved` → bắt buộc hỏi quốc gia (`crossBorderCountries`) và dịch vụ Cloud/API nước ngoài (`crossBorderServices`).
     - *Nhánh động:* Nếu `eInvoiceOrETransactionCompliance = true` → hỏi ghi chú tích hợp giao dịch điện tử / HĐĐT (`eInvoiceOrETransactionNote`).

5. **Vòng 5/5 — Tiến độ (100%), Thanh toán (100%), Bảo hành & Cấu hình Handoff Hợp đồng:**
   - Tổng thời gian triển khai (`scheduleAndPayment.totalDurationText`), địa điểm triển khai (`deliveryLocation`), bảng chặng tiến độ (`milestones` — tổng tỷ trọng = `100%`).
   - Kế hoạch thanh toán (`installments` — tổng tỷ lệ = `100%`) và thời hạn bảo hành miễn phí (`warrantyMonths`, mặc định `6` tháng).
   - Thiết lập liên thông Hợp đồng (`contractHandoff`): chế độ pháp lý (`commercial` / `civil` / `public_budget`), vị thế (`balanced` / `client_favorable` / `vendor_favorable`), cơ quan giải quyết tranh chấp (`court` vs `viac`).
     - *Nhánh động:* Nếu `court` → hỏi tỉnh/thành phố Tòa án (`courtLocation`); nếu `viac` → hỏi địa điểm, ngôn ngữ và số Trọng tài viên (`viacPlaceAndLanguage`).

---

## 3. Quy tắc Vàng khi chạy Option 2 (Phỏng vấn)
1. **Mỗi lượt chỉ hỏi 03–05 câu ngắn gọn** theo đúng đầu ra của `interview_proposal_profile.py --mode next-round --batch-size 5`.
2. **Luôn hiển thị tiến độ** (VD: *"Vòng 2/5 — Kiến trúc, WBS & PERT · Đã xong 12/28 mục"*).
3. **Cho phép nói `"để trống"` hoặc `"chuyển sang Option 1"` bất cứ lúc nào** — AI giữ nguyên `[CẦN ĐIỀN - ...]` để người dùng tự điền trên máy sau.
4. **Cập nhật ngay vào `proposal-profile.json` sau mỗi lượt trả lời** và kiểm tra lại bằng `--mode status` hoặc `--mode next-round`.
