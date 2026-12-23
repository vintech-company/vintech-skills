# Cẩm nang Soạn thảo & Đàm phán từng Điều khoản (03 Vị thế & 02 Mô hình Giá)

Tài liệu này giúp rà soát, hiệu chỉnh ngôn ngữ điều khoản hợp đồng theo đúng vị thế đàm phán (`contractMeta.perspective`) và mô hình định giá (`contractMeta.pricingModel`), được đối chiếu chuẩn mực với thực tiễn xét xử VIAC và các mẫu hợp đồng phát triển phần mềm uy tín tại Việt Nam.

---

## 1. Ma trận Điều chỉnh theo 03 Vị thế Đàm phán (`perspective`)

| Điều khoản trọng yếu | `balanced` (Cân bằng — Mặc định khuyến nghị) | `client_favorable` (Bảo vệ tối đa Bên A — Khách hàng) | `vendor_favorable` (Bảo vệ tối đa Bên B — Đơn vị phát triển) |
|---|---|---|---|
| **Thời điểm chuyển giao quyền SHTT (`Điều 7`)** | Chuyển toàn bộ quyền tài sản khi Bên A thanh toán đủ 100% giá trị Hợp đồng (`full_transfer_on_full_payment`). | Chuyển quyền từng phần ngay khi thanh toán xong mỗi đợt nghiệm thu (`full_transfer_per_milestone`) + quyền giữ bản sao mã nguồn định kỳ (Git repository do Bên A sở hữu). | Chỉ chuyển khi thanh toán 100% toàn bộ HĐ **và** mọi Phụ lục CR phát sinh; bảo lưu chặt Background IP & quyền tái sử dụng kỹ năng/thuật toán chung không chứa bí mật Bên A. |
| **Nghiệm thu mặc nhiên (`Điều 4`)** | Có Deemed Acceptance sau `5–7` ngày làm việc nếu Bên A không gửi danh sách lỗi bằng văn bản mà không có lý do chính đáng, hoặc khi Bên A đưa vào khai thác thực tế. | Kéo dài thời gian UAT (`10–15` ngày làm việc); bỏ hoặc hạn chế Deemed Acceptance (chỉ nghiệm thu khi ký Biên bản bằng văn bản; cho phép giữ lại thanh toán nếu còn lỗi ảnh hưởng vận hành). | Khóa cứng Deemed Acceptance sau `3–5` ngày làm việc; giới hạn tối đa 02 vòng sửa lỗi UAT cho mỗi hạng mục đã đúng SRS; tính phí nếu Bên A yêu cầu thay đổi cảm tính. |
| **Thanh toán & Tạm dừng (`Điều 5`)** | 3–4 đợt cân bằng (VD: `30% – 30% – 30% – 10%`); tạm dừng sau `15` ngày làm việc chậm thanh toán (sau khi nhắc bằng văn bản). | Tạm ứng thấp (`15%–20%`), dồn tỷ trọng cao về Go-live & bàn giao đủ mã nguồn (`20%–30%`); yêu cầu hóa đơn điện tử hợp lệ trước mỗi đợt thanh toán. | Tạm ứng cao (`40%–50%`), tỷ trọng cuối nhỏ (`≤ 10%`); quyền tạm dừng ngay sau `7` ngày làm việc quá hạn và gia hạn tiến độ cộng thêm thời gian khởi động lại nguồn lực. |
| **Thầu phụ (`Điều 2`)** | Thông báo trước bằng văn bản (`notify_prior_written`) hoặc xin chấp thuận trước (`prior_written_consent`); Bên B chịu trách nhiệm 100%. | Cấm giao thầu phụ (`prohibited`) hoặc bắt buộc **chấp thuận trước bằng văn bản** (`prior_written_consent`) kèm quyền yêu cầu thay nhân sự không đạt chuẩn. | Cho phép sử dụng thầu phụ/chuyên gia cộng tác đã ký NDA miễn Bên B chịu trách nhiệm toàn bộ chất lượng và tiến độ (`notify_prior_written`). |
| **Giới hạn trách nhiệm (`Điều 12`)** | Trần bồi thường = `100%` giá trị HĐ đã thực nhận, loại trừ cố ý, NDA, SHTT bên thứ ba và vi phạm nghiêm trọng BVDLCN/ANM. | Trần bồi thường = `100%–200%` tổng giá trị HĐ (kể cả chưa thanh toán hết); mở rộng ngoại lệ cho lỗi nghiêm trọng làm ngưng trệ kinh doanh hoặc rò rỉ dữ liệu. | Trần bồi thường = `50%–100%` số tiền **thực nhận trong 06–12 tháng gần nhất**; loại trừ hoàn toàn thiệt hại gián tiếp, mất lợi nhuận, mất cơ hội kinh doanh (`consequential/indirect damages`). |
| **Chấm dứt tiện ích (`Điều 14`)** | Chỉ chấm dứt khi vi phạm nghiêm trọng quá `15` ngày không khắc phục hoặc bất khả kháng quá `30` ngày (hoặc báo trước `30` ngày kèm thanh toán phần đã làm). | Cho phép Bên A chấm dứt vì lý do thuận tiện (`termination for convenience`) báo trước `15–30` ngày, chỉ thanh toán phần milestone đã nghiệm thu đạt chuẩn và nhận mã nguồn tương ứng. | Không cho chấm dứt tiện ích, hoặc nếu Bên A đơn phương hủy không do lỗi Bên B thì phải thanh toán toàn bộ công việc đã thực hiện + chi phí cam kết nguồn lực/hạ tầng + phí hủy (`kill-fee` trong khung pháp lý). |
| **Không lôi kéo nhân sự (`Điều 13`)** | Ràng buộc hai chiều (`12 tháng`), miễn trừ ứng tuyển công khai không tác động trước. | Rút ngắn (`6 tháng`) hoặc chỉ ràng buộc Bên B không lôi kéo nhân sự/khách hàng của Bên A. | Ràng buộc mạnh (`12–24 tháng`) bảo vệ toàn bộ đội ngũ kỹ sư tham gia dự án kèm nghĩa vụ bồi thường chi phí tuyển dụng & đào tạo thay thế. |

---

## 2. Phân biệt 02 Mô hình Định giá (`pricingModel`)

### A. Trọn gói theo phạm vi cố định (`fixed_price`)
- **Khi nào dùng:** Yêu cầu nghiệp vụ rõ ràng, đã có Bảng báo giá hoặc SRS sơ bộ phân chia theo từng phân hệ (Module).
- **Cơ chế bắt buộc trong Hợp đồng:**
  - Khóa danh mục tính năng tại **Phụ lục A** và danh mục **Loại trừ (Exclusions)** tại **Điều 2**.
  - Mọi yêu cầu thêm/đổi ngoài SRS phải đi qua **Quy trình Thay đổi Phạm vi — Change Request (`Điều 11`)** có báo giá bổ sung và điều chỉnh tiến độ trước khi thực hiện.
  - Tiến độ thanh toán gắn chặt các **chặng bàn giao/nghiệm thu (Milestones)** tại **Phụ lục B**.

### B. Tính theo Thời gian & Nguồn lực có Trần ngân sách (`tm_with_cap` — Time & Material with Cap)
- **Khi nào dùng:** Dự án phát triển theo Agile/Scrum, yêu cầu còn tiến hóa theo từng Sprint, hoặc tích hợp nhiều hệ thống phức tạp chưa thể cố định 100% SRS ngay từ ngày ký.
- **Cơ chế bắt buộc trong Hợp đồng:**
  - Quy định rõ **đơn giá ngày công / giờ công (Rate Card)** theo cấp bậc nhân sự (Tech Lead, Senior, Middle, QA, BA) và **mức trần ngân sách tối đa (Budget Cap)** tại Điều 5 & Phụ lục A (`contractMeta.tmMonthlyRateCapNote`).
  - Đối soát **Bảng chấm công / Báo cáo Sprint (Timesheet & Sprint Review Report)** định kỳ hằng tháng hoặc mỗi 02 tuần làm căn cứ nghiệm thu thanh toán.
  - Quy định **ngưỡng cảnh báo sớm** (VD: khi sử dụng đạt `80%` trần ngân sách, Bên B phải thông báo bằng văn bản để Bên A quyết định giữ trần, cắt giảm backlog ưu tiên thấp hay ký Phụ lục nâng trần).

---

## 3. Danh mục Kiểm tra Thực tiễn 17 Điều khoản Chuẩn (Benchmark Mẫu Hợp đồng VN & VIAC)

| Điều | Tên Điều khoản | Điểm kiểm tra bắt buộc (Không được thiếu) |
|---:|---|---|
| Mở đầu | Quốc hiệu, Tiêu ngữ, Số HĐ, Căn cứ pháp lý, Thông tin Hai Bên | Căn cứ pháp lý động 2026 sạch luật hết hiệu lực; đủ thông tin MST/ĐKKD (hoặc CCCD nếu cá nhân), **Giấy ủy quyền (`authorizationRef`)** nếu người ký không phải NĐD pháp luật, tài khoản ngân hàng & đầu mối liên hệ kỹ thuật. |
| **Điều 1** | Giải thích từ ngữ | Định nghĩa rõ: Phần mềm, Sản phẩm bàn giao, Nghiệm thu, Ngày làm việc/Giờ hành chính, Tài liệu đặc tả (SRS), Dữ liệu cá nhân (`Luật 91/2025`), Dữ liệu & An ninh mạng (`Luật 60/2024`, `116/2025`), Yêu cầu thay đổi (CR). |
| **Điều 2** | Phạm vi công việc, Hạ tầng, Loại trừ, Phụ thuộc bên thứ ba & Thầu phụ | Tóm tắt phân hệ (chi tiết ở Phụ lục A); hạ tầng VN hay khách tự chuẩn bị; **danh mục loại trừ rõ ràng**; **miễn trừ sự cố từ API/dịch vụ bên thứ ba**; quyền sở hữu tài khoản gốc (`root/admin`); chính sách nhà thầu phụ. |
| **Điều 3** | Tiến độ, Địa điểm & Hình thức bàn giao | Thời gian tổng thể, **điều kiện kích hoạt ngày bắt đầu (T0)** (ký HĐ + tạm ứng Đợt 1 + nhận đủ đầu vào), địa điểm triển khai, danh mục bàn giao đầy đủ, **tự động gia hạn tiến độ nếu Bên A chậm phản hồi/cung cấp đầu vào**. |
| **Điều 4** | Kiểm tra, Chạy thử (UAT) & Nghiệm thu | Hạn kiểm tra Demo & UAT, phân loại lỗi nghiêm trọng vs thông thường & SLA sửa lỗi nghiệm thu, cơ chế **Nghiệm thu mặc nhiên (Deemed Acceptance)** (theo cấu hình), bảo lưu nghĩa vụ bảo hành lỗi ẩn. |
| **Điều 5** | Giá trị Hợp đồng, Thuế GTGT & Thanh toán | Bảng giá tổng hợp **bóc tách rõ Phần mềm (KCT GTGT theo K21 Đ5 Luật 48/2024 & K13 Đ4 NĐ 181/2025) vs Hạ tầng chịu thuế (`8%` theo NQ 204/NĐ 174 trong 2025–2026 hoặc `10%`)**, số tiền **Bằng chữ** chính xác, lịch thanh toán tổng = `100%`, hóa đơn điện tử `NĐ 70/2025` & `TT 32/2025`, xử lý chậm trả & tạm dừng. |
| **Điều 6** | Quyền và Nghĩa vụ của Các Bên | Trách nhiệm đầu mối phối hợp, tính hợp pháp dữ liệu đầu vào của Bên A, nghĩa vụ chất lượng/cảnh báo rủi ro của Bên B. |
| **Điều 7** | Quyền Sở hữu trí tuệ, OSS & Công cụ AI | Chuyển quyền tài sản theo `Đ39 Luật SHTT` sửa đổi `131/2025/QH15`; **thỏa thuận bằng văn bản cho phép Bên A sửa chữa, nâng cấp (`K1 Đ22`)**; tách Background IP; cấm Copyleft (`GPL/AGPL`) khi chưa có đồng ý bằng văn bản; kiểm soát công cụ lập trình AI (cấm nạp dữ liệu mật/DLCN); bồi hoàn xâm phạm bản quyền bên thứ ba; bàn giao mã nguồn tự chủ `build/deploy`. |
| **Điều 8** | Bảo mật thông tin (NDA), BVDLCN & Quản trị dữ liệu | NDA tối thiểu `3–5` năm sau chấm dứt; vai trò Bên kiểm soát vs Bên xử lý (`Luật 91/2025` & `NĐ 356/2025`); **nguyên tắc Mock Data khi Dev/UAT**; bảo vệ dữ liệu nhạy cảm (`K1 Đ4 NĐ 356`) & trẻ em (`Đ24 Luật 91` nếu có); lưu trữ 100% tại VN **hoặc** cơ chế xuyên biên giới đủ 07 điều khoản & DTIA; sở hữu dữ liệu (`Luật 60/2024`); **báo sự cố `≤ 24 giờ`** để kịp mốc `72 giờ Mẫu 08`. |
| **Điều 9** | An ninh mạng, ATTT theo cấp độ & Giao dịch điện tử | Phòng chống OWASP (SQLi/XSS/CSRF/Brute-force), không mã độc/backdoor, audit log, phối hợp hồ sơ cấp độ ANM (`Luật 116/2025`, `NĐ 331/2026`, `NĐ 333/2026`); tính toàn vẹn chứng từ điện tử (`Luật 20/2023`, `NĐ 137/2024`, `NĐ 23/2025`, và chuẩn HĐĐT nếu có tích hợp). |
| **Điều 10** | Bảo hành, Hỗ trợ kỹ thuật (SLA) & Nâng cấp | Thời hạn bảo hành miễn phí, ranh giới bảo hành (lỗi code/thiết kế) vs bảo trì/tính năng mới, bảng SLA (phản hồi ban đầu, lỗi nghiêm trọng/trung bình/nhỏ), các trường hợp loại trừ bảo hành, tùy chọn bảo trì sau bảo hành. |
| **Điều 11** | Quản lý Thay đổi Phạm vi (Change Request) | Quy trình lập CR bằng văn bản, thời hạn đánh giá tác động chi phí/tiến độ, chỉ thực hiện sau khi hai Bên phê duyệt bằng Phụ lục/Biên bản CR. |
| **Điều 12** | Vi phạm Hợp đồng, Phạt vi phạm & Giới hạn trách nhiệm | Chuẩn hóa theo `governingRegime` (Thương mại: trần 8% `Đ301` + `K2 Đ307` vs Dân sự: ghi rõ đồng thời phạt + BTTH theo `K3 Đ418 BLDS`), trần bồi thường & danh mục ngoại lệ không giới hạn trần (`carve-outs`). |
| **Điều 13** | Không lôi kéo nhân sự & Tuân thủ liêm chính | Ràng buộc `Non-solicitation` (nếu cấu hình `> 0` tháng) có ngoại lệ tuyển dụng công khai + cam kết chống hối lộ, xung đột lợi ích. |
| **Điều 14** | Sự kiện Bất khả kháng | Đúng 03 tiêu chí `K1 Điều 156 BLDS 2015`, hạn thông báo kèm chứng minh, tự động gia hạn, quyền chấm dứt không phạt khi kéo dài quá `30` ngày. |
| **Điều 15** | Chấm dứt Hợp đồng & Nghĩa vụ tồn tại sau chấm dứt | Chấm dứt do hoàn thành, thỏa thuận, vi phạm nghiêm trọng quá `cureDays`, phá sản/giải thể, bất khả kháng, (tùy chọn) chấm dứt thuận tiện; công thức quyết toán dở dang + bàn giao mã nguồn + xóa dữ liệu; danh mục điều khoản tiếp tục có hiệu lực (`Survival`). |
| **Điều 16** | Giải quyết Tranh chấp & Luật áp dụng | Cơ chế 02 tầng (thương lượng `X` ngày → Tòa án có thẩm quyền **hoặc** điều khoản mẫu nguyên văn của **VIAC** gồm địa điểm, ngôn ngữ, số trọng tài viên); luật áp dụng là pháp luật CHXHCN Việt Nam. |
| **Điều 17** | Điều khoản chung, Chữ ký điện tử & Hiệu lực | Danh mục 04 Phụ lục không tách rời, kênh liên lạc chính thức làm chứng cứ số (`Luật 20/2023` & `NĐ 23/2025`), hiệu lực từng phần (`Severability`), không từ bỏ quyền (`No Waiver`), số bản gốc, thời điểm có hiệu lực & khối ký tên. |
| **Phụ lục A–D** | 04 Phụ lục đính kèm | **Phụ lục A:** SRS chi tiết từng phân hệ, bảng giá bóc tách, yêu cầu phi chức năng & tiêu chí nghiệm thu; **Phụ lục B:** Tiến độ triển khai (tổng trọng số = `100%`) & Lịch thanh toán (tổng = `100%`); **Phụ lục C:** Mẫu Biên bản bàn giao & nghiệm thu; **Phụ lục D:** Thỏa thuận xử lý DLCN & An ninh dữ liệu (đủ `07` nội dung bắt buộc `K1 Đ7` & `Đ17 NĐ 356/2025`). |
