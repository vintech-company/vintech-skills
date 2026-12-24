# Hướng dẫn 02 Chế độ Thu thập Dữ liệu & Kịch bản Phỏng vấn Hợp đồng Bảo trì Phần mềm

Sau khi tiếp nhận yêu cầu (và đọc hồ sơ hệ thống/hợp đồng gốc hoặc báo giá bảo trì nếu người dùng cung cấp), AI **BẮT BUỘC đề xuất rõ 02 chế độ** để người dùng chọn cách hoàn thiện tệp `maint-profile.json`:

---

## 1. So sánh 02 Chế độ (Option 1 vs Option 2)

| Tiêu chí | **Option 1 — Tự điền kỹ thuật/pháp lý chuẩn, để trống thông tin nhạy cảm điền tay offline** | **Option 2 — Phỏng vấn từng vòng ngắn (3–5 câu/lượt) để AI điền trọn gói** |
|---|---|---|
| **Phù hợp khi** | Người dùng **không muốn nhập thông tin nhạy cảm** (tên pháp nhân thật, MST/CCCD, số tài khoản ngân hàng, SĐT/email lãnh đạo, mức phí bảo trì, danh bạ kỹ sư trực L1–L3) vào khung chat AI; muốn tự mở file hoàn thiện offline trên máy. | Người dùng muốn AI **hỏi từng vòng ngắn 3–5 câu** tiếng Việt có gợi ý sẵn, tự động cập nhật vào `maint-profile.json`, tự tính tổng tiền/bóc tách VAT/phí từng kỳ và xuất ngay bản HTML A4 + Word `.docx` sạch `0` chỗ trống. |
| **AI thực hiện** | 1. Khởi tạo từ `templates/maint-profile.blank.json`, điền sẵn thông số kỹ thuật đã xác minh và khung pháp lý 2026 theo đúng vị thế đàm phán.<br>2. Giữ nguyên thông tin định danh/thương mại nhạy cảm ở dạng `[CẦN ĐIỀN - ...]`.<br>3. Chạy `interview_maint_profile.py --mode manual-checklist` xuất **Phiếu tổng hợp các mục cần tự điền thủ công**.<br>4. Chạy `render_maint_contract.py --format both` xuất sẵn dự thảo **HTML A4 + Word `.docx`** (các ô cần điền tự động **tô nền vàng**). | 1. Khởi tạo từ `templates/maint-profile.blank.json` và điền sẵn thông số kỹ thuật đã xác minh (nếu có).<br>2. Chạy `interview_maint_profile.py --mode next-round --batch-size 5` lấy **đúng 01 vòng 3–5 câu ngắn**.<br>3. Ghi nhận câu trả lời vào `maint-profile.json` và lặp đến khi còn `0` trường trống.<br>4. Chạy `render_maint_contract.py --format both` và `validate_maint_contract.py` đạt `PASS`. |
| **Hoàn thiện cuối** | Người dùng mở `maint-profile.json` điền 1 lần theo bảng khóa JSON trong phiếu (hoặc gõ trực tiếp vào ô tô vàng trong tệp `.docx`), rồi chạy lại bộ render & kiểm định. | AI tự điền đủ, kiểm toán số học & pháp lý 2026 và bàn giao bộ tệp sẵn sàng ký kết. |

---

## 2. Cấu trúc 06 Vòng Phỏng vấn Động (Phân nhánh thông minh)

1. **Vòng 1/6 — Khung pháp lý, Thông tin chung, Thời hạn & Cơ chế Gia hạn:**
   - Số hợp đồng (`contractNo`), Tên hệ thống được bảo trì (`systemName`), Căn cứ hợp đồng phát triển gốc hoặc báo giá bảo trì (`originalContractRef`), Ngày ký & Địa danh (`signingDate`, `signingCity`).
   - Chế độ pháp lý (`governingRegime`: `commercial` / `civil` / `public_budget`), Vị thế đàm phán (`perspective`: `balanced` / `client_favorable` / `vendor_favorable`).
   - Thời hạn bảo trì (`termMonths`, VD: 12 tháng), Ngày bắt đầu (`startDate`) & Ngày kết thúc (`endDate`), Chu kỳ nghiệm thu (`acceptanceCycle`: `monthly` / `quarterly` / `semiannual` / `annual`), Cơ chế gia hạn (`renewalMechanism`: `written_agreement` / `auto_renew_with_notice`).

2. **Vòng 2/6 — Thông tin Pháp lý của Bên A (Khách hàng) & Bên B (Đơn vị Bảo trì):**
   - Loại chủ thể từng bên (`entityType`: `enterprise` / `public_agency` / `household` / `individual`).
   - *Nhánh tổ chức/doanh nghiệp:* Tên đầy đủ, MST / Mã ĐVQHNS, Địa chỉ trụ sở (chuẩn hành chính 2 cấp 2026), Người đại diện ký & Chức vụ, **Giấy ủy quyền (`authorizationRef`)** nếu không phải NĐD pháp luật ký trực tiếp, SĐT, Email chính thức, Số tài khoản & Ngân hàng/Kho bạc, Đầu mối vận hành.
   - *Nhánh cá nhân (`individual`):* Họ tên, Số CCCD/Hộ chiếu, Ngày cấp, Nơi cấp, Địa chỉ thường trú, SĐT, Email, Số tài khoản & Ngân hàng.

3. **Vòng 3/6 — Thông số Hệ thống được Bảo trì, Phạm vi Bảo trì, Gói giờ công CR & Loại trừ:**
   - Mô tả tổng quát hệ thống (`systemInventory.description`), URL vận hành (`productionUrls`), loại nền tảng (`platformTypes`), ngăn xếp công nghệ (`techStack`), danh sách phân hệ trong phạm vi (`modulesInScope`), vị trí máy chủ (`hostingLocation`).
   - Danh mục hạng mục loại trừ khỏi phí bảo trì trọn gói (`maintenanceScope.exclusions`), chính sách thầu phụ (`subcontractingPolicy`).
   - *Nhánh động Gói giờ công nâng cấp nhỏ (`crHourBank.enabled`):* Nếu có gói giờ công CR → hỏi số giờ định mức/chu kỳ (`includedHoursPerCycle`), đơn vị chu kỳ (`cycleUnit`), cơ chế cộng dồn (`rolloverPolicy`: `no_rollover` / `rollover_next_cycle_cap` / `rollover_within_term`) và đơn giá giờ công vượt gói (`overageHourlyRateVnd`).

4. **Vòng 4/6 — Phí Bảo trì, Gia hạn Hạ tầng (Bóc tách VAT 2026) & Chu kỳ Thanh toán:**
   - Danh mục phí dịch vụ bảo trì phần mềm (`pricingAndPayment.maintenanceItems` — mặc định **KCT GTGT** theo K21 Đ5 Luật 48/2024 & K13 Đ4 NĐ 181/2025).
   - Các hạng mục gia hạn hạ tầng năm 2+ tách riêng nếu có (`pricingAndPayment.infrastructureRenewalItems` — lưu ý thuế suất riêng từng dòng: `10%` Cloud/VPS/DC viễn thông, `8%` cài đặt CNTT & phí DV tên miền đến `31/12/2026`, `0% KCT` lệ phí nhà nước `.vn`).
   - Chu kỳ thanh toán (`billingCycle`), số kỳ thanh toán (`billingPeriodsCount`), thanh toán trước hay sau (`paymentTiming`: `prepaid` / `postpaid`), hạn thanh toán (`paymentDueWorkDays`).

5. **Vòng 5/6 — Cam kết SLA (P1–P4), Kênh hỗ trợ, Sao lưu RPO/RTO & Bảo mật/DLCN:**
   - Khung giờ hỗ trợ (`supportWindowType`: `8x5` / `8x5_plus_p1_24x7` / `24x7`), mục tiêu Uptime (`uptimeTargetPercent`), kênh Helpdesk, Email tiếp nhận sự cố & Hotline khẩn cấp P1.
   - Thông tin đầu mối leo thang sự cố 03 cấp L1 / L2 / L3 (`slaAndSupport.escalationMatrix`).
   - Mục tiêu sao lưu/khôi phục `RPO`, `RTO` và lịch diễn tập khôi phục (`drDrillFrequency`).
   - *Nhánh động Dữ liệu cá nhân (`dataAndSecurity.usesPersonalData`):*
     - Nếu `true`: danh mục DLCN cơ bản (`Điều 3 NĐ 356`), nhạy cảm (`K1 Điều 4`), trẻ em (`Điều 24 Luật 91`), hạn Bên B báo sự cố (`incidentNotifyHoursBToA` — bắt buộc `< 72`, khuyến nghị `≤ 24` giờ), vị trí lưu trữ (`dataResidency`: `vietnam_only` vs `cross_border_approved`).
     - Nếu `cross_border_approved`: bắt buộc hỏi quốc gia tiếp nhận, dịch vụ nước ngoài, phân định trách nhiệm lập DTIA 60 ngày và biện pháp bảo vệ tương đương (đủ 07 nội dung `K1 Đ7 & Đ17 NĐ 356`).

6. **Vòng 6/6 — Phạt/Giảm trừ SLA, Giới hạn trách nhiệm, Bàn giao chuyển tiếp (Handover) & Tranh chấp:**
   - Trần giảm trừ phí SLA (`maxServiceCreditCapPercent`) và trần phạt vi phạm (`maxPenaltyCapPercent` — **bắt buộc ≤ 8%** nếu `commercial` theo `Điều 301 LTM`).
   - Thời gian bàn giao chuyển tiếp khi chấm dứt (`handoverTransitionDays`) và thời hạn xóa/hoàn trả bản sao dữ liệu (`dataReturnAndDeletionWorkDays`).
   - Cơ quan giải quyết tranh chấp (`disputeResolution.forum`: `court` vs `viac`):
     - *Nhánh `court`:* Tỉnh/Thành phố Tòa án nhân dân có thẩm quyền (`courtLocation`).
     - *Nhánh `viac`:* Địa điểm trọng tài, ngôn ngữ tố tụng và số Trọng tài viên VIAC (`viacPlaceAndLanguage`).

---

## 3. Quy tắc Vàng khi chạy Option 2
1. **Mỗi lượt chỉ hỏi tối đa 03–05 câu ngắn gọn** theo đúng kết quả từ `interview_maint_profile.py --mode next-round`.
2. **Luôn hiển thị tiến độ** (VD: *"Vòng 3/6 — Hệ thống & Gói giờ công CR · Đã xong 16/44 mục"*).
3. **Cho phép nói `"để trống"` hoặc `"chuyển sang Option 1"` bất kỳ lúc nào** để bảo vệ dữ liệu nhạy cảm.
4. **Cập nhật ngay vào `maint-profile.json` sau mỗi lượt trả lời** và kiểm tra lại bằng `--mode status` hoặc `--mode next-round`.
