# Hướng dẫn 02 Chế độ Thu thập Thông tin & Kịch bản Phỏng vấn Hợp đồng SaaS

Sau khi tiếp nhận yêu cầu soạn Hợp đồng Cung cấp Dịch vụ Phần mềm (SaaS) — và đọc tài liệu gói cước/Order Form/SLA nếu người dùng cung cấp — AI **BẮT BUỘC đề xuất rõ 02 lựa chọn** dưới đây để người dùng chọn cách hoàn thiện hồ sơ JSON:

---

## 1. So sánh 02 Chế độ (Option 1 vs Option 2)

| Tiêu chí | **Option 1 — Điền sẵn cấu hình kỹ thuật/SLA/pháp lý chuẩn, để trống mục nhạy cảm điền tay offline** | **Option 2 — Phỏng vấn từng vòng ngắn để AI hỏi và điền trọn gói** |
|---|---|---|
| **Phù hợp khi** | Người dùng **không muốn dán thông tin nhạy cảm** (tên pháp nhân thật, MST/CCCD, số tài khoản ngân hàng, SĐT/email lãnh đạo, đơn giá mật) vào khung chat AI; muốn tự mở file điền tay trên máy. | Người dùng muốn AI **hỏi từng vòng ngắn (3–5 câu/lượt)**, tự ghi thẳng vào hồ sơ JSON, tự tính tổng phí theo chu kỳ/kỳ hạn + bóc tách VAT và xuất ngay bản HTML + Word `.docx` sạch `0` chỗ trống. |
| **AI làm gì?** | 1. Khởi tạo từ `templates/saas-profile.blank.json`, tự điền **Nhóm A** (cấu hình gói SaaS, SLA/RPO/RTO, khung pháp lý 2026 theo vị thế đã chọn).<br>2. Giữ nguyên **Nhóm B** (thông tin Bên A/B, đơn giá, số HĐ...) ở dạng `[CẦN ĐIỀN - ...]`.<br>3. Chạy `scripts/interview_saas_profile.py --mode manual-checklist` xuất **Phiếu tổng hợp các ô cần tự điền thủ công**.<br>4. Chạy `scripts/render_saas_contract.py --format both` xuất sẵn dự thảo **HTML + Word `.docx`** (các ô cần điền được **tô nền vàng nổi bật**). | 1. Tự điền sẵn **Nhóm A** từ Order Form/mô tả ban đầu.<br>2. Chạy `scripts/interview_saas_profile.py --mode next-round --batch-size 5` lấy **đúng 01 vòng 3–5 câu ngắn** tiếng Việt.<br>3. Hỏi từng vòng có gợi ý/lựa chọn sẵn, ghi ngay câu trả lời vào hồ sơ JSON.<br>4. Lặp lại tới khi còn `0` trường trống → xuất HTML + `.docx` và chạy `scripts/validate_saas_contract.py` đạt `PASS`. |
| **Cách hoàn thiện cuối** | Người dùng mở tệp hồ sơ JSON ngay trên máy điền theo đúng khóa trong Phiếu điền tay rồi chạy lại `render_saas_contract.py` + `validate_saas_contract.py`, hoặc điền trực tiếp lên các ô tô vàng của tệp `.docx`. | AI tự điền, tính tổng/bằng chữ, render HTML + `.docx` và thẩm định `PASS` trọn gói. |

---

## 2. Cấu trúc 06 Vòng Phỏng vấn Động (Phân nhánh thông minh)

### Nhóm A — Thông tin kỹ thuật/SLA/pháp lý AI dự thảo trước (người dùng chỉ xác nhận)
- Cơ chế cách ly dữ liệu multi-tenant, phân loại sự cố P1–P4, bảng Tín dụng dịch vụ (Service Credit), chính sách Backup `RPO/RTO` và định dạng xuất dữ liệu (`CSV/Excel/JSON/SQL`).
- Bộ điều khoản SaaS 2026 theo đúng vị thế (`balanced` / `customer_favorable` / `vendor_favorable`).

### Nhóm B — 06 Vòng thông tin cần xác nhận (có phân nhánh tự động)

1. **Vòng 1/6 — Khung pháp lý, Tên Dịch vụ SaaS, Gói cước & Thông tin chung:**
   - Số hợp đồng (`contractNo`), Tên nền tảng SaaS (`serviceName`), Tên gói cước (`planName`), Ngày ký & Địa danh (`signingDate`, `signingCity`), Căn cứ Đơn đặt hàng / Báo giá (`basedOnOrderFormRef`).
   - Chế độ pháp lý (`governingRegime`: `commercial` / `civil` / `public_budget`) và Vị thế đàm phán (`perspective`: `balanced` / `customer_favorable` / `vendor_favorable`).

2. **Vòng 2/6 — Thông tin Pháp lý của Bên A (Khách hàng) & Bên B (Nhà cung cấp SaaS):**
   - Loại chủ thể từng bên (`entityType`: `enterprise` / `public_agency` / `household` / `individual`).
   - Tên đầy đủ, MST / Mã ĐVQHNS (nếu tổ chức) hoặc Số CCCD + Ngày/Nơi cấp (nếu cá nhân `individual`), Địa chỉ 2 cấp chuẩn 2026 (Phường/Xã — Tỉnh/Thành phố), Người đại diện ký & Chức vụ, **Giấy ủy quyền (`authorizationRef`)** nếu không phải NĐD pháp luật ký trực tiếp, SĐT/Email chính thức, Tài khoản ngân hàng/Kho bạc, Đầu mối quản trị kỹ thuật.

3. **Vòng 3/6 — Phạm vi Cấp quyền SaaS, Hạn mức (Quotas), Onboarding & Tích hợp:**
   - Mô tả dịch vụ (`serviceDescription`), kênh truy cập (`accessChannels`: Web, Mobile App, REST API...), tên miền/mã Tenant (`tenantDomainOrId`), danh sách phân hệ được mở (`includedModules`).
   - Hạn mức sử dụng: số người dùng tối đa (`maxAuthorizedUsers`), số chi nhánh/Tenant (`maxTenantsOrBranches`), dung lượng lưu trữ (`storageLimitGb`), hạn mức API (`apiCallsPerMonth`), danh mục loại trừ (`exclusions`).
   - Triển khai ban đầu (Onboarding): thời gian cấp Tenant (`provisioningWorkDays`), phạm vi cấu hình (`configurationScope`), số buổi đào tạo (`trainingSessions`), có di chuyển dữ liệu ban đầu không (`dataMigrationIncluded` → *nhánh động* hỏi `dataMigrationNote`).

4. **Vòng 4/6 — Thời hạn Thuê bao, Gia hạn, Bảng giá Bóc tách VAT 2026 & Trần tăng giá:**
   - Thời hạn thuê bao ban đầu (`initialTermMonths`), Ngày bắt đầu tính dịch vụ (`serviceStartDate`), Chu kỳ thanh toán (`billingCycle`: `monthly` / `quarterly` / `annual` / `multi_year`), Chế độ gia hạn (`renewalMode`: `manual_renew` vs `auto_renew`).
   - Danh mục phí thuê bao SaaS (`subscriptionItems` — mặc định **KCT GTGT** theo `K21 Điều 5 Luật 48/2024`), phí Onboarding (nếu có), và các dịch vụ bổ trợ ngoài phần mềm (`addonItems` như SMS Brandname `10%`, Cloud riêng `10%`, Email marketing/đào tạo tại chỗ `8%` đến `31/12/2026`).
   - Trần tăng giá kỳ gia hạn (`maxRenewalPriceIncreasePercent`) & thời gian bảo toàn dữ liệu trước khi xóa khi quá hạn (`dataRetentionBeforeDeletionDays`).

5. **Vòng 5/6 — Chính sách AI, Cam kết SLA Uptime / RPO–RTO, Lưu trữ & Dữ liệu cá nhân:**
   - Nền tảng có tích hợp tính năng AI không (`aiFeaturesEnabled` → *nhánh động* hỏi `aiPolicyNote` và xác nhận `allowCustomerDataForAiTraining = false`).
   - Cam kết SLA Uptime (`uptimeCommitmentPercent`, VD `99.5%` / `99.9%`), khung giờ bảo trì định kỳ, `RPO/RTO`.
   - Địa điểm lưu trữ dữ liệu (`hostingLocationSummary`), có xử lý DLCN không (`usesPersonalData`), có dữ liệu nhạy cảm / trẻ em không (`childrenDataInvolved`), hạn Bên B báo sự cố (`incidentNotifyHoursBToA` — bắt buộc `< 72`, khuyến nghị `24` giờ).
   - Vị trí lưu trữ (`dataResidency`: `vietnam_only` vs `cross_border_approved`):
     - *Nhánh động:* Nếu `cross_border_approved` → bắt buộc hỏi quốc gia tiếp nhận, dịch vụ Cloud/SaaS/AI nước ngoài, phân định trách nhiệm lập **DTIA 60 ngày** (`Điều 20 Luật 91`), biện pháp bảo vệ tương đương & xác nhận đủ **07 điều khoản DPA** (`K1 Đ7 & Đ17 NĐ 356`).
   - *Nhánh động:* Nếu `eTransactionOrEInvoiceCompliance = true` → hỏi chi tiết chuẩn chứng từ/HĐĐT (`eTransactionOrEInvoiceNote`).

6. **Vòng 6/6 — Xuất dữ liệu (Data Export Window), Chế tài, Giới hạn Trách nhiệm & Tranh chấp:**
   - Thời gian xuất dữ liệu sau chấm dứt (`dataExportWindowDays`, khuyến nghị `30` ngày) và thời hạn xóa vĩnh viễn sau khi xuất (`dataDeletionAfterExportWorkDays`, khuyến nghị `≤ 10–15` ngày LV).
   - Trần phạt vi phạm (`maxPenaltyCapPercent` — **khóa ≤ 8%** nếu `commercial`) và Trần bồi thường thiệt hại (`liabilityCapMonths` — thường `06–12` tháng phí liền kề).
   - Cơ quan giải quyết tranh chấp (`disputeResolution.forum`: `court` vs `viac`):
     - *Nhánh động:* Nếu `court` → hỏi địa phương Tòa án có thẩm quyền (`courtLocation`); nếu `viac` → hỏi địa điểm, ngôn ngữ & số Trọng tài viên (`viacPlaceAndLanguage`).

---

## 3. Quy tắc Vàng khi chạy Option 2 (Phỏng vấn)
1. **Mỗi lượt chỉ hỏi 03–05 câu ngắn gọn** theo đúng đầu ra của `interview_saas_profile.py --mode next-round`.
2. **Luôn hiển thị tiến độ** (VD: *"Vòng 2/6 — Thông tin Bên A & Bên B · Đã xong 8/38 mục"*).
3. **Cho phép nói `"để trống"` hoặc `"chuyển sang Option 1"` bất cứ lúc nào** — AI giữ nguyên ô `[CẦN ĐIỀN - ...]` để người dùng tự điền offline trên máy sau.
4. **Cập nhật ngay vào tệp JSON sau mỗi lượt trả lời** và kiểm tra lại bằng `--mode status` hoặc `--mode next-round`.
