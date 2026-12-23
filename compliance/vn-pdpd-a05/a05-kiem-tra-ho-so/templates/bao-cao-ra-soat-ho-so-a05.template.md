# Báo cáo Kiểm tra Chéo Hồ sơ Nộp Cục A05 (Bộ Công an)

- **Đơn vị kiểm tra:** `{{organization.nameVi}}`
- **Ngày rà soát:** `YYYY-MM-DD`
- **Căn cứ đối chiếu:** Luật Bảo vệ DLCN `91/2025/QH15`, Nghị định `356/2025/NĐ-CP`, Quyết định `778/QĐ-BCA-A05` (`09/02/2026`), Nghị định xử phạt `330/2026/NĐ-CP` (`19/08/2026`), Nghị định `30/2020/NĐ-CP`.
- **Kết luận tổng thể:** `PASS` / `PASS WITH WARNINGS` / `FAIL (CHƯA ĐỦ ĐIỀU KIỆN NỘP)`

---

## 1. Bảng chấm điểm tổng quan

| Nhóm kiểm tra | Trạng thái | Ghi chú chính |
|---|---|---|
| 1. Pháp nhân, nhất quán chéo 6 trường (`Tên, MST, ĐKKD, Địa chỉ, NĐD, DPO`) | `PASS / FAIL` | |
| 2. Đánh giá miễn trừ `K2/K3 Điều 38 Luật 91` & `Điều 41 NĐ 356` (lưu ý không miễn DTIA) | `PASS / INFO` | |
| 3. Tiêu chuẩn DPO (`Điều 13–16 NĐ 356`) + **Thỏa thuận bảo mật K5 Đ13** + chứng minh năng lực | `PASS / FAIL` | |
| 4. Thời hạn nộp (`60 ngày` lần đầu / `10 ngày` đột xuất / `06 tháng` định kỳ) | `PASS / FAIL` | |
| 5. Đủ thành phần & chất lượng DPIA (`Mẫu 02a/02b`, `Mẫu 10` Phần A & B, SLA Điều 5, AI Điều 29) | `PASS / FAIL` | |
| 6. Đủ thành phần & chất lượng DTIA (`Mẫu 01a/01b`, `Mẫu 09`, DPA riêng từng bên đủ 07 ĐK Đ17) | `PASS / N/A / FAIL` | |
| 7. Thể thức A4 NĐ 30/2020, 0 placeholder, **0 dấu vết dữ liệu ví dụ (`SAMPLE-LEFTOVER`)** | `PASS / FAIL` | |
| 8. Chống khai khống (`Điều 55 NĐ 330/2026`) & chống lộ dữ liệu thật lên Git công khai | `PASS / WARN` | |

---

## 2. Kiểm tra mốc thời hạn nộp

| Loại hồ sơ | Ngày mốc (bắt đầu / sự kiện) | Hạn chót luật định | Ngày dự kiến nộp | Đánh giá |
|---|---|---|---|---|
| DPIA (`Mẫu 02a/10` hoặc `03a`) | `YYYY-MM-DD` | `YYYY-MM-DD` | `YYYY-MM-DD` | `ĐÚNG HẠN / QUÁ HẠN` |
| DTIA (`Mẫu 01a/09` hoặc `03a`) | `YYYY-MM-DD` | `YYYY-MM-DD` | `YYYY-MM-DD` | `ĐÚNG HẠN / QUÁ HẠN / N/A` |

---

## 3. Các lỗi chặn bắt buộc phải sửa trước khi nộp (`FAIL`)
1. *(Liệt kê chi tiết từng lỗi FAIL, tệp liên quan và cách khắc phục cụ thể)*

## 4. Các cảnh báo / khuyến nghị hoàn thiện (`WARN`)
1. *(Liệt kê các điểm cần DPO/Pháp chế xác minh trước khi ký số)*

## 5. Danh mục kiểm tra cuối cùng trước khi ký số & nộp Cục A05
- [ ] Đã xuất toàn bộ biểu mẫu HTML sang PDF chuẩn A4 (lề `20/15/20/30mm`, đánh số trang từ trang 2, tắt Header/Footer trình duyệt).
- [ ] Đã đính kèm bản sao **QĐ chỉ định DPO**, **Giấy tờ chứng minh năng lực DPO**, **Thỏa thuận bảo mật DPO (K5 Đ13)** và **Hợp đồng/DPA riêng từng bên** (nếu có).
- [ ] Người đại diện pháp luật đã ký đóng dấu / ký số hợp lệ; không còn sót thông tin mẫu (`example.vn`, `[CẦN ĐIỀN]`).
- [ ] Đã lưu bản gốc tại doanh nghiệp, sẵn sàng quy trình sự cố 72h (`Mẫu 08`) và KHÔNG commit hồ sơ chứa thông tin thật lên Git công khai.
