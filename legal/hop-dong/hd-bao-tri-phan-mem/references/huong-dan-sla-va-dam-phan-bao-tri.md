# Cẩm nang Thiết kế SLA, Gói Giờ công CR & Đàm phán Hợp đồng Bảo trì Phần mềm (03 Vị thế)

Tài liệu này hỗ trợ hiệu chỉnh các cam kết SLA, gói giờ công nâng cấp nhỏ (CR Hour-Bank), cơ chế giảm trừ phí SLA (Service Credit) và ngôn ngữ điều khoản theo đúng **03 vị thế đàm phán** (`contractMeta.perspective`: `balanced` / `client_favorable` / `vendor_favorable`) phù hợp thông lệ doanh nghiệp và thực tiễn xét xử tại Việt Nam.

---

## 1. Ma trận Đàm phán theo 03 Vị thế (`perspective`)

| Điều khoản trọng yếu | `balanced` (Cân bằng — Mặc định khuyến nghị) | `client_favorable` (Bảo vệ tối đa Bên A — Khách hàng) | `vendor_favorable` (Bảo vệ tối đa Bên B — Đơn vị Bảo trì) |
|---|---|---|---|
| **Ranh giới Bảo trì vs Tính năng mới (`Điều 2 & Điều 11`)** | Bảo trì gồm Corrective + Preventive + Adaptive nhẹ; nâng cấp nhỏ trừ vào gói giờ CR; tính năng mới hoặc CR vượt ngưỡng (`> 16` giờ) lập báo giá riêng. | Mở rộng tối đa Adaptive (bao gồm cập nhật tương thích bản nâng cấp vừa của OS/DB/trình duyệt & thư viện bảo mật) trong phí trọn gói; miễn phí hỗ trợ báo cáo định kỳ. | Khóa chặt bảo trì chỉ gồm sửa lỗi mã nguồn đúng SRS gốc + kiểm tra định kỳ theo checklist; mọi thay đổi báo cáo/nghiệp vụ hoặc nâng cấp phiên bản lớn tính phí CR riêng. |
| **Gói giờ công CR Hour-Bank & Cộng dồn (`Điều 3`)** | Cho phép cộng dồn có trần sang kỳ liền kề (`rollover_next_cycle_cap`, VD: tối đa `25%–50%`) hoặc không cộng dồn (`no_rollover`) nếu đơn giá đã chiết khấu tốt; báo giá CR trong `03` ngày LV. | Cho phép cộng dồn tối đa trong suốt năm hợp đồng (`rollover_within_term`) hoặc tối thiểu `50%` sang kỳ sau; giảm bước tính tối thiểu xuống `15–30 phút`. | Không cộng dồn sang kỳ sau (`no_rollover`) để ổn định phân bổ nguồn lực kỹ sư; bước tính tối thiểu `30–60 phút`; đơn giá vượt gói áp dụng ngay khi hết định mức. |
| **Khung giờ hỗ trợ & SLA P1–P4 (`Điều 6 & Phụ lục B`)** | `8x5` giờ hành chính cho P2–P4 + trực khẩn cấp `24x7` riêng cho sự cố P1 (sập hệ thống); Uptime cam kết `99,5%`; bảo trì dự kiến báo trước `48h`. | Hỗ trợ `24x7` cho cả P1 & P2; Uptime cam kết `99,9%`; bắt buộc phân tích nguyên nhân gốc (RCA) bằng văn bản trong `03` ngày LV sau mỗi sự cố P1/P2. | Hỗ trợ `8x5` giờ hành chính (P1 ngoài giờ xử lý theo nỗ lực hợp lý hoặc phụ phí trực); Uptime cam kết `99,0%–99,5%` chỉ tính phần ứng dụng không bao gồm hạ tầng bên thứ ba. |
| **Nghiệm thu định kỳ & Thanh toán (`Điều 4 & Điều 5`)** | Nghiệm thu theo Quý (`postpaid`) trong `05` ngày LV kể từ ngày gửi Báo cáo bảo trì; có Nghiệm thu mặc nhiên (`Deemed Acceptance`) nếu quá hạn không phản hồi; thanh toán trong `07` ngày LV. | Thanh toán sau (`postpaid`) chỉ sau khi ký Biên bản nghiệm thu bằng văn bản (bỏ `Deemed Acceptance`); quyền tạm giữ phần phí tương ứng với sự cố P1/P2 chưa xử lý dứt điểm. | Thanh toán trước đầu kỳ (`prepaid`) theo Quý/Năm; khóa cứng `Deemed Acceptance` sau `03–05` ngày LV; quyền tạm dừng dịch vụ nếu quá hạn thanh toán `07–15` ngày LV. |
| **Giảm trừ phí SLA & Giới hạn trách nhiệm (`Điều 12`)** | Bậc giảm trừ `2% / 5% / 8%` phí kỳ vi phạm (khóa trần **≤ 8%** cho HĐ thương mại `Đ301 LTM`); trần bồi thường = `100%` phí bảo trì 12 tháng (`annual_fee`), ngoại trừ cố ý, NDA, SHTT, rò rỉ DLCN nghiêm trọng. | Bậc giảm trừ lũy tiến sát trần `8%` (hoặc cao hơn nếu HĐ dân sự) kèm quyền chấm dứt không phạt nếu vi phạm SLA `02–03` kỳ liên tiếp; trần bồi thường = `100%–200%` tổng giá trị HĐ. | Service Credit chỉ bù trừ vào kỳ thanh toán kế tiếp (không hoàn tiền mặt), tổng không quá `5%–8%` phí kỳ vi phạm; trần bồi thường = `50%–100%` phí đã thực nhận trong `06–12` tháng gần nhất; loại trừ hoàn toàn thiệt hại gián tiếp. |
| **Gia hạn & Trần điều chỉnh giá (`Điều 4`)** | Thỏa thuận gia hạn bằng văn bản (`written_agreement`) trước `30` ngày; trần điều chỉnh giá năm sau ≤ `10%`. | Bên A có quyền đơn phương chọn gia hạn theo cùng điều kiện giá hoặc trần tăng giá ≤ `5%`; cấm tự động gia hạn ràng buộc Bên A. | Tự động gia hạn thêm 12 tháng (`auto_renew_with_notice`) nếu không báo trước `30–60` ngày; điều chỉnh phí theo CPI hoặc tối đa `10%–15%`. |
| **Chấm dứt thuận tiện & Bàn giao chuyển tiếp (`Điều 15`)** | Báo trước `30` ngày, thanh toán đủ kỳ đã thực hiện và chi phí gia hạn hạ tầng thực tế; Bên B bàn giao chuyển tiếp (Handover) trong `15` ngày không thu thêm phí cho bộ tài liệu chuẩn. | Bên A được chấm dứt thuận tiện báo trước `15–30` ngày không phạt; Bên B bắt buộc hỗ trợ bàn giao chuyển tiếp `30` ngày cho đội ngũ mới của Bên A trước khi tất toán kỳ cuối. | Không cho chấm dứt thuận tiện giữa kỳ năm (hoặc phải thanh toán đủ tối thiểu 01 kỳ tiếp theo/phí hạ tầng cam kết); hỗ trợ đào tạo chuyển giao ngoài bộ tài liệu cơ bản tính theo đơn giá giờ công CR. |

---

## 2. Hướng dẫn Chuẩn hóa Ma trận SLA (P1–P4), Leo thang & Sao lưu RPO/RTO

### A. Phân loại 04 Mức độ Sự cố chuẩn thực tiễn
- **P1 — Khẩn cấp (Critical):** Hệ thống Production ngừng hoạt động hoàn toàn, không thể đăng nhập/giao dịch trên diện rộng, sai lệch/mất dữ liệu nghiêm trọng hoặc phát hiện dấu hiệu tấn công/rò rỉ dữ liệu cá nhân.
  - *Mốc khuyến nghị:* Phản hồi `≤ 30 phút` | Giải pháp tạm (Workaround) `≤ 02 giờ` | Khắc phục triệt để `≤ 04–08 giờ` (`24x7` nếu bật `8x5_plus_p1_24x7` hoặc `24x7`).
- **P2 — Nghiêm trọng (High):** Một phân hệ/luồng nghiệp vụ trọng yếu bị lỗi ảnh hưởng nhiều người dùng hoặc tốc độ hệ thống suy giảm nghiêm trọng nhưng hệ thống vẫn hoạt động một phần.
  - *Mốc khuyến nghị:* Phản hồi `≤ 01 giờ LV` | Tạm khắc phục `≤ 04 giờ LV` | Khắc phục triệt để `≤ 01 ngày LV`.
- **P3 — Trung bình (Medium):** Lỗi chức năng phụ hoặc ảnh hưởng nhóm nhỏ người dùng, đã có cách xử lý thay thế tạm thời.
  - *Mốc khuyến nghị:* Phản hồi `≤ 04 giờ LV` | Khắc phục `≤ 03 ngày LV`.
- **P4 — Thấp / Hỗ trợ vận hành (Low):** Lỗi hiển thị nhỏ, câu chữ, câu hỏi hướng dẫn sử dụng, hỗ trợ tra cứu log.
  - *Mốc khuyến nghị:* Phản hồi `≤ 08 giờ LV` | Khắc phục `≤ 05 ngày LV`.

### B. Cách tính Thời gian Sẵn sàng (Uptime) minh bạch
$$\text{Uptime (\%)} = \frac{\text{Tổng thời gian trong kỳ} - \text{Thời gian ngừng ngoài kế hoạch do lỗi ứng dụng/quản trị Bên B}}{\text{Tổng thời gian trong kỳ}} \times 100\%$$
- **Không tính vào thời gian ngừng (Downtime):** (i) Thời gian bảo trì dự kiến đã thông báo trước đúng hạn (`plannedMaintenanceWindow`); (ii) Sự cố xuất phát từ hạ tầng/API bên thứ ba ngoài phạm vi quản lý của Bên B, mất điện, đứt cáp quang, sự kiện bất khả kháng; (iii) Sự cố do Bên A tự ý sửa mã nguồn/CSDL hoặc chậm cấp quyền truy cập cho Bên B.

### C. Chỉ số Sao lưu & Khôi phục (`RPO` / `RTO`) và Diễn tập (`DR Drill`)
- **RPO (Recovery Point Objective — Ngưỡng mất dữ liệu tối đa chấp nhận được):** Thường `≤ 24 giờ` (backup hằng ngày) cho hệ thống quản trị nội bộ, hoặc `≤ 01–04 giờ` cho hệ thống giao dịch mật độ cao.
- **RTO (Recovery Time Objective — Thời gian khôi phục mục tiêu):** Thường `≤ 04 giờ` (cần dựng lại dịch vụ & nạp bản sao lưu gần nhất).
- **Diễn tập khôi phục định kỳ (`drDrillFrequency`):** Tối thiểu `01 lần/quý` hoặc `01 lần/6 tháng` phục hồi thử trên môi trường Staging để chứng minh bản sao lưu không bị hỏng.

---

## 3. Danh mục Kiểm tra 16 Điều khoản & 04 Phụ lục Chuẩn (Benchmark Bảo trì VN 2026)

| Vị trí | Tiêu đề | Điểm kiểm tra bắt buộc |
|---|---|---|
| Mở đầu | Quốc hiệu, Tiêu ngữ, Số HĐ, Căn cứ pháp lý 2026, Thông tin Hai Bên | Sạch 100% luật hết hiệu lực; có căn cứ Hợp đồng phát triển/nghiệm thu gốc hoặc báo giá; địa chỉ hành chính chuẩn 2 cấp 2026; `authorizationRef` nếu ký ủy quyền. |
| **Điều 1** | Giải thích từ ngữ | Đủ 08 khái niệm xương sống: Hệ thống được bảo trì, Bảo trì khắc phục (Corrective), Bảo trì phòng ngừa (Preventive), Bảo trì thích ứng (Adaptive), Gói giờ công CR (Hour-Bank), Sự cố P1–P4, SLA, Thời gian ngừng dự kiến. |
| **Điều 2** | Phạm vi dịch vụ bảo trì, vận hành & hỗ trợ kỹ thuật | Chi tiết 03 nhóm dịch vụ + hỗ trợ đầu mối; quản trị gia hạn hạ tầng năm 2+ tách riêng (nếu có); **khóa rõ ranh giới Bảo trì trong gói vs Phát triển tính năng mới ngoài gói**. |
| **Điều 3** | Gói giờ công nâng cấp nhỏ (CR Hour-Bank) | Số giờ định mức/chu kỳ, cơ chế `rollover` (không cộng dồn / cộng dồn có trần / trong năm), đơn giá giờ công vượt gói, bước làm tròn phút, ngưỡng CR lớn tách phụ lục. |
| **Điều 4** | Thời hạn hợp đồng, nghiệm thu định kỳ & cơ chế gia hạn | Ngày bắt đầu/kết thúc, chu kỳ nghiệm thu (Tháng/Quý/Năm), hạn gửi báo cáo & duyệt biên bản, Deemed Acceptance (theo cấu hình), cơ chế gia hạn & trần tăng giá. |
| **Điều 5** | Phí bảo trì, Bóc tách Thuế GTGT 2026 & Thanh toán | Bảng giá bóc tách KCT bảo trì phần mềm (`K21 Đ5 Luật 48/2024` & `K13 Đ4 NĐ 181/2025`) vs Hạ tầng gia hạn (`10%` Cloud/VPS viễn thông, `8%` cài đặt CNTT đến `31/12/2026`, `KCT` lệ phí `.vn`), số tiền Bằng chữ, lịch thanh toán kỳ, HĐĐT `NĐ 70/2025` & `TT 32/2025`, chậm trả. |
| **Điều 6** | Cam kết SLA (P1–P4), Kênh tiếp nhận, Khung giờ & Báo cáo định kỳ | Khung giờ (`8x5` / `8x5 + P1 24x7` / `24x7`), Uptime, bảo trì dự kiến, kênh Helpdesk/Email/Hotline, bảng SLA tóm tắt (chi tiết tại Phụ lục B) & Báo cáo bảo trì định kỳ. |
| **Điều 7** | Quyền và Nghĩa vụ của Các Bên | Quyền truy cập tạm thời/có kiểm soát của Bên B (gắn Ticket); **nghĩa vụ Bên A không tự ý sửa code/DB trái quy trình**; chính sách kiểm soát nhà thầu phụ. |
| **Điều 8** | Quyền Sở hữu trí tuệ đối với bản vá lỗi & mã nguồn nâng cấp | Quyền của Bên A với bản vá/nâng cấp theo `Đ22 & K2 Đ39 Luật SHTT` sửa đổi `131/2025/QH15`; quyền tự sửa chữa nâng cấp; Background IP; Open-source cấm Copyleft; **kiểm soát công cụ AI khi sửa lỗi**. |
| **Điều 9** | Bảo mật (NDA), Bảo vệ DLCN & Quản trị dữ liệu | NDA tối thiểu `3` năm; nguyên tắc truy cập tối thiểu/tạm thời theo ticket; **cấm copy DB thật về máy cá nhân**; báo sự cố `≤ 24h` kịp mốc `72h Mẫu 08`; lưu trữ VN vs xuyên biên giới (`Luật 91/2025`, `NĐ 356/2025`, `NĐ 330/2026`, `Luật 60/2024`). |
| **Điều 10** | An ninh mạng, Vá lỗ hổng định kỳ, Sao lưu & Diễn tập khôi phục | Vá lỗ hổng bảo mật định kỳ/CVE khẩn cấp, sao lưu tự động, `RPO/RTO`, diễn tập khôi phục, hồ sơ cấp độ ANM (`Luật 116/2025`, `NĐ 331/333/2026`). |
| **Điều 11** | Các trường hợp loại trừ bảo trì miễn phí & Quy trình CR ngoài gói | Danh mục loại trừ rõ (tự ý sửa code/DB, sự cố bên thứ ba, nâng cấp tính năng mới...) và quy trình xử lý CR ngoài gói bằng văn bản. |
| **Điều 12** | Vi phạm hợp đồng, Phạt / Giảm trừ phí SLA & Giới hạn trách nhiệm | Bậc Service Credit & trần **≤ 8%** (`Đ301 LTM`) cho `commercial` vs thỏa thuận đồng thời phạt + BTTH (`K3 Đ418 BLDS`) cho `civil`; trần bồi thường & ngoại lệ `carve-outs`. |
| **Điều 13** | Không lôi kéo nhân sự & Tuân thủ liêm chính | `Non-solicitation` có ngoại lệ ứng tuyển công khai + cam kết chống hối lộ. |
| **Điều 14** | Sự kiện bất khả kháng | Đúng 03 tiêu chí `K1 Điều 156 BLDS 2015`, hạn thông báo & quyền chấm dứt khi kéo dài quá hạn. |
| **Điều 15** | Chấm dứt hợp đồng, **Bàn giao chuyển tiếp (Handover)** & Survival | Các trường hợp chấm dứt, **kế hoạch chuyển giao mã nguồn/Runbook/lịch sử sự cố trong `X` ngày**, thu hồi quyền truy cập, xóa bản sao dữ liệu & danh mục điều khoản `Survival`. |
| **Điều 16** | Giải quyết tranh chấp & Điều khoản chung / Chữ ký điện tử | Thương lượng → Tòa án hoặc VIAC; 04 Phụ lục không tách rời; email/ticket & chữ ký số (`Luật 20/2023`, `NĐ 23/2025`); số bản gốc & khối ký tên. |
| **Phụ lục A–D** | 04 Phụ lục đính kèm | **A:** Hệ thống được bảo trì, Danh mục bảo trì định kỳ vs Loại trừ & Bảng giá bóc tách VAT; **B:** Ma trận SLA P1–P4, Kênh tiếp nhận, Leo thang L1–L3 & Sao lưu RPO/RTO; **C:** Mẫu Biên bản Nghiệm thu định kỳ & Đối soát Giờ công CR (**gọn 01 trang A4**); **D:** Thỏa thuận Bảo mật & Xử lý DLCN trong Bảo trì (DPA, linh hoạt VN-only / Xuyên biên giới / `usesPersonalData=false`). |
