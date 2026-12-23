# Bộ AI Agent Skills — Hồ sơ Bảo vệ Dữ liệu Cá nhân nộp Cục A05 (Bộ Công an)

Bộ 4 kỹ năng chuyên sâu (`SKILL.md` + biểu mẫu HTML chuẩn A4 theo **Nghị định 30/2020/NĐ-CP** + script Python tự động quét/kiểm tra) giúp doanh nghiệp rà soát dữ liệu, lập **Hồ sơ Đánh giá tác động xử lý DLCN (DPIA)**, **Hồ sơ Đánh giá tác động chuyển DLCN xuyên biên giới (DTIA)** và kiểm tra chéo trước khi nộp **Cục A05 (Bộ Công an)**.

## Căn cứ pháp lý áp dụng (hiệu lực 2026)
- **Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15** (hiệu lực `01/01/2026` — Điều 4, 8, 9, 10, 14, 17, 19, 20, 21, 22, 23, 24, 25, 29, 33, 38).
- **Nghị định 356/2025/NĐ-CP** (ban hành `31/12/2025`, hiệu lực `01/01/2026`, **thay thế hoàn toàn Nghị định 13/2023/NĐ-CP**).
- **Quyết định 778/QĐ-BCA-A05** (ban hành `09/02/2026` — công bố 06 TTHC mới & chuẩn hóa biểu mẫu nộp Cục A05).
- **Nghị định 330/2026/NĐ-CP** (ban hành & hiệu lực `19/08/2026` — xử phạt vi phạm hành chính lĩnh vực an ninh mạng & bảo vệ DLCN: Điều 54–57).
- **Nghị định 30/2020/NĐ-CP** (thể thức văn bản hành chính A4 cho bản in & ký số).

## Nguyên tắc vận hành bắt buộc (Khám phá thật · 02 Chế độ điền thông tin · Cấm ảo giác)
1. **Khám phá toàn bộ hệ thống trước:** Agent luôn đọc/quét toàn bộ repo (backend, frontend, mobile, infra, auth, logging, integrations) trước khi đề xuất phân loại hay nội dung hồ sơ.
2. **Hỗ trợ 02 chế độ linh hoạt cho các thông tin cần điền (`interview_a05_profile.py`):**
   - **Option 1 (Điền trước phần nội dung kỹ thuật, để trống thông tin pháp nhân/cá nhân điền tay):** Bảo mật tuyệt đối (không cần dán MST/Họ tên/SĐT vào chat AI); AI tự điền phần kỹ thuật, xuất **Phiếu tổng hợp các mục cần tự điền (`phieu-can-tu-dien.md`)** và bản dự thảo HTML tô vàng các ô trống để bạn tự điền trên máy.
   - **Option 2 (Phỏng vấn từng vòng ngắn 3–5 câu/lượt):** AI phỏng vấn lần lượt 06 vòng (Pháp nhân → DPO → Mốc ngày/Quy mô → Hạ tầng thực tế → Đối tác/Cloud → Đính kèm), tự ghi vào `a05-profile.json` đến khi sạch `0` chỗ trống.
3. **Hỗ trợ cả DPIA đơn sản phẩm và DPIA gộp nhiều sản phẩm** cùng một pháp nhân.

## Quy trình 04 giai đoạn (4 Skill độc lập, liên kết qua `a05-profile.json`)

```text
[1] a05-ra-soat-du-lieu   ──► Quét DB/code/quy trình → ROPA + a05-profile.json
         │
         ├──► [2] a05-soan-ho-so-xu-ly      ──► Mẫu 02a + Mẫu 10 + QĐ phân công DPO + Mẫu 03a
         │
         └──► [3] a05-chuyen-du-lieu-nuoc-ngoai   ──► Quét Cloud/SaaS nước ngoài → Mẫu 01a + Mẫu 09 + Phụ lục DPA
                       │
                       ▼
              [4] a05-kiem-tra-ho-so ──► Thẩm định chéo QĐ 778/QĐ-BCA-A05, hạn 60/10 ngày & 6 tháng → PASS/FAIL
```

| # | Skill | Thư mục | Sản phẩm đầu ra chính |
|---|---|---|---|
| 1 | [`a05-ra-soat-du-lieu`](./a05-ra-soat-du-lieu/SKILL.md) | `a05-ra-soat-du-lieu/` | Bảng kiểm kê DLCN (ROPA), phân loại Điều 3 & Khoản 1 điểm a–m Điều 4 NĐ 356, trẻ em Điều 24, miễn trừ K2/K3 Điều 38 Luật 91, khởi tạo từ `a05-profile.blank.json` |
| 2 | [`a05-soan-ho-so-xu-ly`](./a05-soan-ho-so-xu-ly/SKILL.md) | `a05-soan-ho-so-xu-ly/` | `Mẫu 02a`, `Mẫu 10` (Phần A đủ 12 mục + Ma trận rủi ro + Phần B), `QĐ chỉ định DPO`, `Bản đồng ý xử lý DLCN`, `Mẫu 03a` (HTML chuẩn A4 NĐ 30/2020) |
| 3 | [`a05-chuyen-du-lieu-nuoc-ngoai`](./a05-chuyen-du-lieu-nuoc-ngoai/SKILL.md) | `a05-chuyen-du-lieu-nuoc-ngoai/` | Báo cáo quét Cloud/SaaS nước ngoài, lọc miễn trừ K6 Điều 20 Luật 91, `Mẫu 01a`, `Mẫu 09`, `Phụ lục DPA` |
| 4 | [`a05-kiem-tra-ho-so`](./a05-kiem-tra-ho-so/SKILL.md) | `a05-kiem-tra-ho-so/` | Báo cáo kiểm tra chéo trước nộp A05 (đủ giấy tờ, năng lực DPO, hạn 60 ngày/10 ngày/6 tháng, chống lọt `{{placeholder}}`/CCCD thật) |

## Cài đặt nhanh
```bash
npx -y skills add vintech-company/vschool-skills --skill a05-ra-soat-du-lieu --full-depth -g
npx -y skills add vintech-company/vschool-skills --skill a05-soan-ho-so-xu-ly --full-depth -g
npx -y skills add vintech-company/vschool-skills --skill a05-chuyen-du-lieu-nuoc-ngoai --full-depth -g
npx -y skills add vintech-company/vschool-skills --skill a05-kiem-tra-ho-so --full-depth -g
```

## Lưu ý pháp lý & Bảo mật
- Bộ skill hỗ trợ rà soát kỹ thuật và soạn thảo dự thảo chuẩn cấu trúc Luật 91/2025/QH15, Nghị định 356/2025/NĐ-CP và Quyết định 778/QĐ-BCA-A05; **không thay thế tư vấn pháp lý chuyên sâu**. Trước khi ký số/nộp chính thức, nhân sự DPO/pháp chế cần đối chiếu bản biểu mẫu mới nhất trên Cổng Dịch vụ công Bộ Công an / `baovedlcn.gov.vn`.
- **Tuyệt đối không commit** `a05-profile.json` chứa thông tin thật (CCCD, ĐKKD, email/SĐT cá nhân, danh sách khách hàng/học sinh) hoặc thư mục hồ sơ đã xuất lên kho mã công khai.
