# Hướng dẫn lập Hồ sơ Đánh giá Tác động Chuyển DLCN Xuyên biên giới (DTIA) — Chuẩn 2026

> **Căn cứ pháp lý:** Điều 20 Luật Bảo vệ dữ liệu cá nhân số `91/2025/QH15` (hiệu lực `01/01/2026`), Nghị định `356/2025/NĐ-CP` (hiệu lực `01/01/2026`), Quyết định `778/QĐ-BCA-A05` (ban hành `09/02/2026`) và Nghị định `30/2020/NĐ-CP`.

---

## 1. Khi nào phát sinh nghĩa vụ lập Hồ sơ DTIA?
Theo Luật Bảo vệ dữ liệu cá nhân `91/2025/QH15`, hoạt động **chuyển dữ liệu cá nhân xuyên biên giới** bao gồm cả 03 tình huống sau (chỉ cần phát sinh 01 tình huống và không thuộc diện miễn trừ):
1. **Chuyển dữ liệu ra khỏi lãnh thổ Việt Nam:** Truyền, gửi, đồng bộ hoặc sao lưu dữ liệu cá nhân của công dân Việt Nam sang máy chủ/nền tảng đặt tại quốc gia hoặc vùng lãnh thổ ngoài Việt Nam (AWS Singapore, GCP, Firebase, OpenAI, SendGrid, Sentry...).
2. **Xử lý tại nền tảng ngoài Việt Nam:** Sử dụng địa điểm, hạ tầng điện toán đám mây ở nước ngoài để xử lý dữ liệu cá nhân thu thập tại Việt Nam.
3. **Truy cập từ xa từ nước ngoài:** Tổ chức, cá nhân ở nước ngoài (công ty mẹ, đội kỹ thuật thuê ngoài, đối tác phân tích ở nước ngoài) truy cập từ xa vào cơ sở dữ liệu cá nhân đặt tại Việt Nam.

---

## 2. 04 Trường hợp MIỄN lập Hồ sơ DTIA (Khoản 6 Điều 20 Luật 91/2025/QH15)
Không phải lập Hồ sơ Đánh giá tác động chuyển DLCN xuyên biên giới đối với:
1. Chuyển dữ liệu cá nhân xuyên biên giới của **cơ quan nhà nước có thẩm quyền** phục vụ công vụ theo quy định pháp luật.
2. **Cơ quan, tổ chức lưu trữ dữ liệu cá nhân của chính nhân viên mình trên dịch vụ điện toán đám mây** (VD: chỉ lưu hồ sơ/email nhân sự nội bộ trên Google Workspace / Microsoft 365 / Slack — **lưu ý:** ngay khi cùng dịch vụ đó lưu thêm dữ liệu khách hàng, phụ huynh hoặc học sinh thì **KHÔNG còn được miễn**!).
3. **Chủ thể dữ liệu tự chuyển** dữ liệu cá nhân của chính mình xuyên biên giới.
4. Các trường hợp khác theo quy định chi tiết của Chính phủ.

---

## 3. Thành phần Hồ sơ DTIA nộp Cục A05 (theo QĐ 778/QĐ-BCA-A05)
**Thời hạn nộp:** Trong vòng **60 ngày** kể từ ngày đầu tiên thực hiện chuyển dữ liệu cá nhân xuyên biên giới.
1. **Thông báo gửi Hồ sơ đánh giá tác động chuyển DLCN xuyên biên giới:**
   - **Mẫu số 01a** (dành cho **tổ chức / doanh nghiệp**).
   - **Mẫu số 01b** (dành cho **cá nhân**).
2. **Báo cáo Đánh giá tác động chuyển dữ liệu cá nhân xuyên biên giới — Mẫu số 09** (01 bản chính ký đóng dấu / ký số), gồm:
   - **Phần A:** Thông tin Bên chuyển DLCN tại Việt Nam + Thông tin Bộ phận/Nhân sự DPO.
   - **Phần B:** Thông tin chi tiết từng Bên nhận ở nước ngoài (tên, quốc gia, địa chỉ, quan hệ pháp lý, dịch vụ), mục đích, loại DLCN, số lượng chủ thể, phương thức truyền/lưu trữ, hợp đồng/DPA ràng buộc, biện pháp bảo vệ của Bên nhận, đánh giá rủi ro và **ý kiến của Bộ phận/Nhân sự DPO**.
3. **Bản sao Giấy chứng nhận đăng ký doanh nghiệp / Quyết định thành lập** của Bên chuyển.
4. **Bản sao Quyết định phân công DPO** hoặc **Hợp đồng thuê tổ chức dịch vụ bảo vệ DLCN**.
5. **Bản sao Hợp đồng / Thỏa thuận chuyển giao & xử lý DLCN (DPA)** thể hiện trách nhiệm pháp lý ràng buộc giữa Bên chuyển và Bên nhận ở nước ngoài (kèm bản dịch tiếng Việt hoặc Phụ lục DPA nếu hợp đồng gốc bằng tiếng Anh).

**Cập nhật hồ sơ DTIA:** Dùng `Mẫu số 03a/03b` + `Mẫu số 09` bản cập nhật theo cùng quy tắc Điều 20 NĐ 356/2025 (**định kỳ 06 tháng** khi thêm/đổi bên nhận nước ngoài hoặc mục đích; **đột xuất 10 ngày** khi tổ chức lại/sáp nhập/đổi DPO ngoài/đổi ngành nghề).

---

## 4. Bảng tham chiếu nhanh các dịch vụ Cloud / SaaS / AI phổ biến

| Dịch vụ / Nhà cung cấp | Vùng máy chủ phổ biến | Mức rủi ro PII | Tài liệu DPA tham chiếu cần kiểm tra |
|---|---|---|---|
| **Amazon Web Services (AWS)** (S3, RDS, SES, CloudFront) | Singapore (`ap-southeast-1`), Tokyo, US | Cao nếu chứa DB/file/email khách hàng | AWS Customer Agreement + AWS GDPR/Global DPA |
| **Google Cloud / Firebase** (FCM, Auth, Firestore, GA4) | US, Singapore (`asia-southeast1`), Global | Cao (FCM/Auth/Analytics mang định danh người dùng) | Google Cloud Data Processing Addendum (CDPA) |
| **Microsoft Azure / M365** | Southeast Asia (Singapore), East Asia | Trung bình–Cao (chú ý tách nhân sự vs khách hàng) | Microsoft Products and Services DPA |
| **Cloudflare** (CDN, WAF, R2, Workers) | Global Anycast Edge | Trung bình (xử lý IP, header, lưu lượng TLS/R2) | Cloudflare Customer DPA |
| **OpenAI / Anthropic / Google Gemini API** | US / Global | Cao nếu gửi prompt chứa tên/SĐT/hồ sơ người dùng | Enterprise/API DPA (tắt huấn luyện từ dữ liệu API) |
| **SendGrid / Mailgun / Resend / Postmark** | US / EU | Trung bình–Cao (email, tên, nội dung hóa đơn/OTP) | Provider DPA |
| **Sentry / Datadog / Mixpanel / PostHog** | US / EU | Cao nếu không bật PII scrubbing (lộ IP, email, payload) | Provider DPA + cấu hình lọc PII tại nguồn |
| **Stripe / PayPal / Apple / Google Billing** | US / Singapore / Global | Cao (DLCN nhạy cảm tài chính — Điều 4.10) | Payment Processor DPA |
| **Twilio / Vonage / Agora / Zoom** | US / Singapore / Global | Cao (SĐT, nội dung SMS/OTP, giọng nói/video) | Provider DPA |
| **Cloudinary / Imgix / BunnyCDN** | US / EU / Global | Cao nếu lưu ảnh chân dung học sinh/ảnh CCCD | Provider DPA |

> **Khuyến nghị kỹ thuật giảm nghĩa vụ DTIA:**
> - Giữ cơ sở dữ liệu chính và bản sao lưu có DLCN nhạy cảm (hồ sơ học sinh, sức khỏe, ảnh CCCD, tài chính) tại trung tâm dữ liệu đặt tại **Việt Nam** (VNPT, Viettel IDC, FPT, CMC, VNG Cloud...).
> - Bật chế độ **ẩn danh/cắt bỏ PII** trước khi gửi log sang Sentry/Datadog/Analytics hoặc gửi prompt sang AI API.
> - Không nhúng họ tên đầy đủ, số CCCD hay chi tiết học phí nhạy cảm vào payload push notification đi qua Firebase/APNs (chỉ gửi mã thông báo/ID rồi ứng dụng tải nội dung trực tiếp từ máy chủ Việt Nam).
