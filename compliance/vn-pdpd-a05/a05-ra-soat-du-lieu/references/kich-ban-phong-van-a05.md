# Hướng dẫn 02 Chế độ Thu thập Thông tin & Kịch bản Phỏng vấn Hồ sơ Cục A05

Sau khi **khám phá xong kho mã nguồn / hệ thống**, AI **BẮT BUỘC đề xuất rõ 02 lựa chọn** dưới đây để người dùng chọn cách hoàn thiện các thông tin không có trong mã nguồn (thông tin pháp nhân, cá nhân DPO, mốc thời gian, hợp đồng đối tác...):

---

## 1. So sánh 02 Chế độ (Option 1 vs Option 2)

| Tiêu chí | **Option 1 — Tự điền phần nội dung kỹ thuật, để trống thông tin nhạy cảm điền thủ công** | **Option 2 — Phỏng vấn từng vòng ngắn để AI hỏi và điền trọn gói** |
|---|---|---|
| **Phù hợp khi** | Người dùng **không muốn nhập thông tin thật** (MST, số ĐKKD, họ tên/SĐT/email NĐD & DPO, số hợp đồng) vào khung chat AI; muốn tự mở file điền tay trên máy. | Người dùng muốn AI **phỏng vấn từng bước ngắn (3–5 câu/lượt)**, tự ghi thẳng câu trả lời vào `a05-profile.json` và xuất ngay bộ hồ sơ hoàn chỉnh sạch `0` chỗ trống. |
| **AI làm gì?** | 1. Tự điền toàn bộ **Nhóm A** (phân loại DLCN, luồng dữ liệu, mục đích, biện pháp kỹ thuật thấy trong code, bảng rủi ro, danh mục Cloud/SaaS).<br>2. Giữ nguyên **Nhóm B** (thông tin pháp nhân, cá nhân DPO, hợp đồng...) ở dạng `[CẦN DOANH NGHIỆP ĐIỀN - ...]`.<br>3. Chạy `interview_a05_profile.py --mode manual-checklist --out phieu-can-tu-dien.md` xuất **Phiếu tổng hợp các ô cần tự điền thủ công**.<br>4. Xuất luôn bộ HTML dự thảo (các ô cần điền được **tô nền vàng nổi bật**). | 1. Tự điền sẵn **Nhóm A** từ bằng chứng code.<br>2. Chạy `interview_a05_profile.py --mode next-round` lấy đúng **01 vòng 3–5 câu hỏi ngắn** bằng tiếng Việt.<br>3. Hỏi người dùng từng vòng (ưu tiên có sẵn gợi ý/trắc nghiệm), cập nhật ngay vào `a05-profile.json`.<br>4. Lặp lại cho đến khi `0` trường trống → xuất bộ HTML hoàn chỉnh và chạy `validate_a05_dossier.py`. |
| **Cách hoàn thiện cuối** | Người dùng mở `a05-profile.json` (theo hướng dẫn trong `phieu-can-tu-dien.md`) điền 1 lần duy nhất rồi chạy lại `render_a05_html.py` + `validate_a05_dossier.py` (hoặc điền trực tiếp trên bản in/HTML). | Không cần tự mở JSON — AI tự điền, render và kiểm định `PASS` trọn gói. |

---

## 2. Danh mục đầy đủ toàn bộ thông tin trong Hồ sơ A05

### Nhóm A — Thông tin chuyên môn/kỹ thuật (AI tự điền trước từ mã nguồn, người dùng chỉ xác nhận lại)
- Tên hệ thống / danh sách sản phẩm gộp (`processing.systems`), URL, mô tả luồng dữ liệu từng giai đoạn (`dataFlows`).
- Danh mục **DLCN cơ bản (`Điều 3 NĐ 356`)**, **DLCN nhạy cảm (`Khoản 1 điểm a–m Điều 4 NĐ 356`)**, dấu hiệu **trẻ em (`Điều 24 Luật 91`)**, **tuyển dụng/NLĐ (`Điều 25`)**, **AI/Big Data/Cloud (`Điều 29`)**.
- Mục đích xử lý (`purposes`), cơ chế đồng ý tách từng mục đích (`consentCheckboxes`), SLA quyền chủ thể theo luật (`Điều 5 NĐ 356`: `02 ngày LV / 10 ngày / 15–20 ngày / 20–30 ngày`).
- Biện pháp kỹ thuật thấy rõ trong code (`HTTPS/TLS`, băm mật khẩu, `RBAC`, audit log...), sơ thảo Ma trận Rủi ro (`2.1`, `2.2`, `2.3`) và bảng từ viết tắt.
- Danh sách dịch vụ Cloud/SaaS/Push/Email/AI nước ngoài quét được từ `scan_cross_border_services.py`.

### Nhóm B — Thông tin pháp nhân, cá nhân & thực tế vận hành (AI KHÔNG tự bịa — điền qua Option 1 hoặc Option 2)

#### Vòng 1 — Phạm vi hồ sơ & Thông tin Pháp nhân (theo GCNĐKDN)
1. **Chủ thể nộp & Phạm vi:** Tổ chức (`Mẫu 01a/02a/03a`) hay Cá nhân (`Mẫu 01b/02b/03b`)? Làm riêng 1 hệ thống hay gộp nhiều sản phẩm?
2. **Tên pháp nhân:** Tên đầy đủ tiếng Việt theo ĐKKD (`organization.nameVi`), tên tiếng Anh (`nameEn`), tên viết tắt (`shortName`), loại hình DN (`enterpriseType`: Công ty CP / TNHH / HKD).
3. **Giấy tờ pháp lý:** **Mã số doanh nghiệp / MST** (`taxCode`), **Số GCN ĐKDN** (`businessLicenseNo`), **Ngày cấp** (`businessLicenseDate`), **Cơ quan cấp** (`businessLicenseIssuer`).
4. **Địa chỉ & Liên hệ:** **Địa chỉ trụ sở chính** theo ĐKKD (`headquartersAddress`), **Địa chỉ liên hệ/giao dịch** (`contactAddress`), số chi nhánh/VPĐD (`branchCount`), **SĐT cơ quan** (`phone`), **Email chính thức** (`email`), **Website** (`website`).
5. **Ngành nghề, Quy mô & Người đại diện pháp luật:** Mã ngành nghề có xử lý DLCN (`businessSectors`), **Quy mô DN** (`household / micro / small / medium / large`, có phải DN khởi nghiệp không — để kiểm tra miễn trừ `Điều 38 Luật 91`), **Họ tên & Chức danh Người đại diện theo pháp luật** (`legalRepresentative.fullName`, `title`).

#### Vòng 2 — Bộ phận / Nhân sự Bảo vệ DLCN (DPO — `Điều 13–16 NĐ 356`)
1. **Hình thức DPO:** **Nội bộ** (`internal`) hay **Thuê ngoài** (`external` — cá nhân hay tổ chức dịch vụ BVDLCN)?
2. **Thông tin cá nhân DPO / Đầu mối:** Tên Bộ phận (`departmentName`), **Họ và tên** (`fullName`), **Chức vụ** (`title`), **Số điện thoại** (`phone`), **Email công vụ** (`email`).
3. **Văn bản chỉ định / Hợp đồng:** **Số & Ngày Quyết định chỉ định DPO** (hoặc số Hợp đồng dịch vụ DPO: `decisionNo`, `decisionDate`).
4. **Năng lực & Thỏa thuận bảo mật (Bắt buộc theo NĐ 356 & NĐ 330/2026):**
   - *Nếu nội bộ:* **Trình độ học vấn** (Cao đẳng / Đại học / Thạc sĩ...), **Số năm kinh nghiệm** (≥ 2 năm kể từ tốt nghiệp) & lĩnh vực (`yearsOfExperience`, `experienceDomain`), thông tin **đào tạo bồi dưỡng BVDLCN** (`hasSpecializedTraining`, `trainingCertificateNote`), và xác nhận **đã ký Thỏa thuận trách nhiệm bảo mật DPO chưa (`hasConfidentialityAgreement` — K5 Điều 13, phạt 10–20tr theo Đ57 NĐ 330/2026 nếu thiếu)**.
   - *Nếu thuê ngoài:* Tên đơn vị/cá nhân cung cấp (`externalVendor`), cá nhân cần ≥ 3 năm chuyên sâu (`Điều 15`), tổ chức cần số nhân sự đạt chuẩn ≥ 3 (`externalPersonnelCount` — `Điều 16`).

#### Vòng 3 — Mốc thời gian pháp lý, Số văn bản & Quy mô chủ thể
1. **Loại hồ sơ & Mốc ngày:** Nộp lần đầu (`initial` — cần **Ngày bắt đầu xử lý DLCN đầu tiên** `firstProcessingDate` để tính hạn **60 ngày**) hay Cập nhật (`periodic_6m` / `urgent_10d` — cần **Số/Ngày hồ sơ lần trước**, **Ngày phát sinh sự kiện thay đổi** `changeEventDate` tính hạn **10 ngày**, nội dung thay đổi)?
2. **Thông tin văn bản:** **Tỉnh/Thành phố** (`documentMeta.city`), **Ngày lập/nộp** (`documentDate`, `submissionDate`), **Số thông báo** (`noticeNoDpia`, `noticeNoDtia`, `noticeNoUpdate`).
3. **Quy mô chủ thể thực tế:** Tổng số chủ thể ước tính (`totalEstimatedSubjects`), phân theo từng nhóm chủ thể (`dataSubjectGroups`), số chủ thể có DLCN nhạy cảm (`totalEstimatedSensitiveSubjects` — đối chiếu ngưỡng `100.000` cơ bản / `10.000` nhạy cảm).
4. **Vai trò đặc thù:** Xác nhận có **kinh doanh dịch vụ xử lý DLCN** (`providesDataProcessingService`), **tham gia sàn dữ liệu** (`participatesDataExchange`), **chuyển giao có thu phí** (`isPaidTransfer`) hay không.

#### Vòng 4 — Xác nhận Hạ tầng & Bảo mật thực tế (Chống khai khống Đ55 NĐ 330/2026)
1. **Trung tâm dữ liệu (DC):** Máy chủ & CSDL production đặt ở DC nào tại Việt Nam (FPT, Viettel, VNPT, CMC...) hay Cloud nước ngoài (`infrastructureMeasures`)? Có **site DR dự phòng riêng** không?
2. **Biện pháp đang có vs Kế hoạch:** Xác nhận thực trạng **MFA**, **mã hóa DB/backup**, **WAF/SIEM**, **pentest/kiểm tra ATTT** (`securityTestingAndAudit`) — mục nào chưa bật trên production phải tách vào `notImplementedYetOrPlanned`.
3. **Biện pháp tổ chức:** Quy chế nội bộ BVDLCN, NDA nhân sự, đào tạo nhận thức, quy trình sự cố 72h (`Mẫu 08`).

#### Vòng 5 — Đối tác liên quan (`Phần B Mẫu 10`) & Dịch vụ nước ngoài (`DTIA Mẫu 09`)
1. **Bên xử lý & Bên thứ ba trong nước (`relatedParties`):** Tên pháp nhân, **MST**, liên hệ, **Số hợp đồng / NDA**, phạm vi dịch vụ của nhà cung cấp DC, ngân hàng/cổng thanh toán, T-VAN, CA...
2. **Chuyển dữ liệu ra nước ngoài (`crossBorder`):** Xác nhận từng dịch vụ Cloud/SaaS/Push/Email/AI phát hiện trong code (và SaaS ngoài code như Google Workspace, M365, CRM): **Region/quốc gia thực tế**, thuộc diện **miễn trừ nào trong 08 nhóm (`exemptionBasis`)** hay phải lập DTIA? Nếu phải lập DTIA: **Ngày bắt đầu chuyển** (`firstTransferDate` — hạn 60 ngày), số chủ thể chuyển đi, **Số/Tên hợp đồng DPA**, đại diện Bên B, đánh giá pháp luật nước nhận, cơ chế khiếu nại và **ý kiến DPO**.

#### Vòng 6 — Xác nhận Tài liệu đính kèm (`QĐ 778/QĐ-BCA-A05`)
- Xác nhận đã chuẩn bị bản sao: **Quyết định DPO / HĐ dịch vụ DPO**, **Giấy tờ chứng minh năng lực DPO** (bằng cấp, thâm niên, chứng nhận đào tạo, Thỏa thuận bảo mật K5 Đ13), **Hợp đồng/DPA**, **Bản sao GCNĐKDN**, **Bản đồng ý / ảnh chụp giao diện consent** (`attachments.*`).

---

## 3. Nguyên tắc vàng khi AI chạy Option 2 (Phỏng vấn)
1. **Mỗi lượt chỉ hỏi ĐÚNG 01 vòng (3–5 câu ngắn)** — không bao giờ đổ cả 25–30 câu cùng lúc.
2. **Luôn hiển thị tiến độ** (VD: *"Vòng 2/6 — Thông tin DPO · Đã xong 14/38 mục"*).
3. **Cho phép người dùng nói `"để trống"` hoặc `"chuyển sang tự điền tay"` ở bất kỳ câu nào** — AI giữ nguyên `[CẦN DOANH NGHIỆP ĐIỀN - ...]` cho câu đó và chuyển sang câu tiếp theo mà không ép nhập thông tin nhạy cảm.
4. **Cập nhật ngay vào `a05-profile.json` sau mỗi lượt trả lời**, rồi gọi lại `interview_a05_profile.py --mode next-round` để lấy đúng vòng tiếp theo.
