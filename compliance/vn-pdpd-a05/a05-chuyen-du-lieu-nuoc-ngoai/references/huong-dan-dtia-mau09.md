# Hướng dẫn lập Hồ sơ Đánh giá Tác động Chuyển DLCN Xuyên biên giới (DTIA) — Chuẩn 2026

> **Căn cứ pháp lý hiệu lực 2026:** Điều 20 Luật Bảo vệ dữ liệu cá nhân số `91/2025/QH15` (`01/01/2026`), Điều 17 & Điều 18 Nghị định `356/2025/NĐ-CP` (`01/01/2026`), Quyết định `778/QĐ-BCA-A05` (`09/02/2026`), **Nghị định `330/2026/NĐ-CP`** (`19/08/2026` — Điều 56 xử phạt vi phạm DTIA) và Nghị định `30/2020/NĐ-CP`.

---

## 1. 03 Tình huống cấu thành Chuyển DLCN Xuyên biên giới (`Điều 17 NĐ 356/2025`)
1. **Điểm a:** Chuyển DLCN thu thập, lưu trữ tại Việt Nam tới máy chủ/hệ thống lưu trữ đặt ngoài lãnh thổ Việt Nam hoặc trên nền tảng điện toán đám mây của nhà cung cấp nước ngoài.
2. **Điểm b:** Cơ quan, tổ chức, cá nhân tại Việt Nam chuyển/chia sẻ DLCN cho tổ chức, cá nhân ở nước ngoài (bao gồm truy cập từ xa từ nước ngoài vào CSDL tại Việt Nam).
3. **Điểm c:** Sử dụng nền tảng đặt ngoài lãnh thổ Việt Nam để xử lý DLCN thu thập tại Việt Nam.

> **LƯU Ý CỰC QUAN TRỌNG VỚI SME / SIÊU NHỎ / KHỞI NGHIỆP / HKD:** Khoản 2 & 3 Điều 38 Luật 91/2025 **KHÔNG miễn Điều 20 (DTIA)**! Dù doanh nghiệp nhỏ/siêu nhỏ/hộ kinh doanh được miễn lập DPIA, vẫn **BẮT BUỘC nộp Hồ sơ DTIA (`Mẫu 01a/01b + Mẫu 09`)** nếu chuyển DLCN ra nước ngoài không thuộc 08 trường hợp miễn trừ dưới đây.

---

## 2. Đủ 08 Trường hợp MIỄN lập Hồ sơ DTIA (`K6 Điều 20 Luật 91` & `K3 Điều 17 NĐ 356/2025`)

| # | Mã `exemptionBasis` | Trường hợp được miễn lập DTIA | Căn cứ |
|---:|---|---|---|
| 1 | `state_agency` | Chuyển DLCN xuyên biên giới của cơ quan nhà nước có thẩm quyền phục vụ quản lý hành chính, ngoại giao, quốc phòng, an ninh, tương trợ tư pháp | K6 Điều 20 Luật 91 |
| 2 | `employee_cloud` | Cơ quan, tổ chức **chỉ lưu trữ DLCN của chính nhân viên mình** trên dịch vụ điện toán đám mây *(lưu ý: nếu cùng dịch vụ đó có chứa dữ liệu khách hàng/học sinh thì KHÔNG được miễn!)* | K6 Điều 20 Luật 91 |
| 3 | `self_transfer` | Chủ thể dữ liệu tự chuyển DLCN của chính mình xuyên biên giới | K6 Điều 20 Luật 91 |
| 4 | `journalism_media` | Hoạt động báo chí, truyền thông hợp pháp theo quy định pháp luật | K3 Điều 17 NĐ 356 |
| 5 | `public_data` | Chuyển DLCN đã được công khai hợp pháp theo quy định pháp luật | K3 Điều 17 NĐ 356 |
| 6 | `emergency` | Tình huống khẩn cấp, thực sự cần thiết nhằm bảo vệ tính mạng, sức khỏe, an toàn tài sản cá nhân hoặc thực hiện nghĩa vụ pháp lý cấp bách | K3 Điều 17 NĐ 356 |
| 7 | `hr_cross_border` | Quản lý nhân sự xuyên biên giới theo nội quy/quy chế lao động, thỏa ước lao động tập thể phù hợp pháp luật | K3 Điều 17 NĐ 356 |
| 8 | `travel_logistics_payment_visa` | Ký kết hợp đồng, thực hiện thủ tục vận chuyển xuyên biên giới, logistics, chuyển tiền, thanh toán quốc tế, đặt phòng khách sạn, xin thị thực (visa), xin học bổng | K3 Điều 17 NĐ 356 |

---

## 3. 07 Nội dung bắt buộc của Thỏa thuận chuyển giao dữ liệu — DPA (`Điều 17 NĐ 356/2025`)
Theo `Điều 17 NĐ 356/2025`, văn bản thỏa thuận/hợp đồng chuyển giao dữ liệu (DPA) với Bên nhận ở nước ngoài phải ràng buộc rõ **07 nội dung cốt lõi**:
1. **Mục đích chuyển giao** DLCN;
2. **Đối tượng chủ thể dữ liệu** và **loại DLCN** chuyển giao phù hợp mục đích;
3. **Thời hạn xử lý** DLCN và yêu cầu rõ về **xóa, hủy dữ liệu** khi hoàn thành mục đích *(lưu ý: thời hạn Bên nhận xóa phải **≤ 10–15 ngày** để Bên chuyển đảm bảo tổng hạn 20–30 ngày với chủ thể theo Điều 5 NĐ 356)*;
4. **Cơ sở pháp lý** của việc chuyển giao DLCN;
5. **Trách nhiệm bảo vệ DLCN** của các bên trong quá trình chuyển giao & xử lý;
6. **Trách nhiệm thực hiện các quyền của chủ thể dữ liệu** (`Điều 4 Luật 91` & `Điều 5 NĐ 356`);
7. **Trách nhiệm phối hợp và tuân thủ** khi phát hiện vi phạm (báo Bên chuyển trong **24 giờ** để kịp báo Cục A05 theo `Mẫu số 08` trong **72 giờ**).

---

## 4. Thành phần Hồ sơ DTIA (`Điều 18 NĐ 356/2025` & `QĐ 778/QĐ-BCA-A05`) & Chế tài `Điều 56 NĐ 330/2026`
- **Hạn nộp:** Trong vòng **60 ngày** kể từ ngày đầu tiên chuyển DLCN xuyên biên giới. Cục A05 thẩm định **15 ngày (không tính ngày nghỉ lễ, Tết)**; thời hạn bổ sung **30 ngày**.
- **Thành phần:** `Mẫu số 01a/01b` (01 bản chính) + `Mẫu số 09` Phần A & Phần B (01 bản chính) + Bản sao QĐ phân công DPO / HĐ dịch vụ DPO + Bản sao giấy tờ chứng minh năng lực DPO + **Bản sao Hợp đồng/Thỏa thuận chuyển giao (DPA)** với từng Bên nhận nước ngoài + tài liệu đối chiếu liên quan.
- **Chế tài tổ chức theo `Điều 56 NĐ 330/2026/NĐ-CP` (`19/08/2026`):**
  - Không lập/không nộp hồ sơ DTIA hoặc không xác lập thỏa thuận ràng buộc DPA: phạt **30–100 triệu đồng**.
  - Vi phạm nghiêm trọng làm lộ/mất dữ liệu xuyên biên giới hoặc tiếp tục chuyển trái phép sau yêu cầu ngừng: phạt **1%–5% tổng doanh thu** năm trước liền kề tại Việt Nam (hoặc tới **3 tỷ đồng** nếu không có doanh thu).

---

## 5. Bảng tham chiếu nhanh dịch vụ Cloud / SaaS / AI phổ biến

| Dịch vụ / Nhà cung cấp | Vùng máy chủ phổ biến | Mức rủi ro PII (Đ3 & K1 Đ4 NĐ 356) | Tài liệu DPA tham chiếu |
|---|---|---|---|
| **AWS** (S3, RDS, SES, CloudFront) | Singapore (`ap-southeast-1`), US | Cao nếu chứa DB/file/email khách hàng | AWS Customer Agreement + AWS DPA |
| **Google Cloud / Firebase** (FCM, Auth, Maps, GA4) | US, Singapore, Global | Cao (GPS `Điểm h`, hành vi `Điểm l` K1 Đ4) | Google Cloud DPA (CDPA) |
| **Apple APNs / OneSignal / Crashlytics** | US / Global | Cao nếu payload push/crash log chứa PII | Apple / Provider DPA |
| **Microsoft Azure / M365** | Singapore, Global | Chú ý tách nhân sự (`employee_cloud`) vs khách hàng | Microsoft Products & Services DPA |
| **Cloudflare** (CDN, WAF, R2, Turnstile) | Global Anycast Edge | Trung bình–Cao (R2/Images chứa ảnh CCCD `Điểm i` K1 Đ4) | Cloudflare Customer DPA |
| **OpenAI / Anthropic / Gemini / DeepSeek** | US / Global | Cao nếu gửi prompt có PII; tắt training dữ liệu API | Enterprise/API DPA |
| **SendGrid / Mailgun / Resend / Gmail SMTP** | US / EU | Trung bình–Cao (email, tên, OTP, thông báo) | Provider DPA |
| **Sentry / Datadog / Mixpanel / PostHog / TikTok Pixel** | US / EU / Global | Cao (`Điểm l` K1 Đ4 theo dõi hành vi); bật PII scrubbing | Provider DPA + consent cookie |
| **Stripe / PayPal** | US / Singapore / Global | Cao (`Điểm k` K1 Đ4 tài chính/thanh toán) | Payment Processor DPA |
| **Cloudinary / Twilio / Agora / Zoom** | US / Singapore / Global | Cao (ảnh CCCD `Điểm i`, sinh trắc/video `Điểm đ` K1 Đ4) | Provider DPA |
| **Auth0 / Clerk / Okta / HubSpot / Zendesk / Intercom** | US / EU / Global | Cao (hồ sơ tài khoản, ticket CSKH chứa PII) | Provider DPA |
