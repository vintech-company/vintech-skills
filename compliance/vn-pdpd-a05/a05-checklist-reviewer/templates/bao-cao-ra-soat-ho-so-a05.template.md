# Báo cáo Kiểm tra Chéo Hồ sơ Nộp Cục A05 (Bộ Công an)

- **Đơn vị kiểm tra:** `{{organization.nameVi}}`
- **Ngày rà soát:** `YYYY-MM-DD`
- **Căn cứ đối chiếu:** Luật Bảo vệ DLCN `91/2025/QH15`, Nghị định `356/2025/NĐ-CP`, Quyết định `778/QĐ-BCA-A05` (`09/02/2026`), Nghị định `30/2020/NĐ-CP`.
- **Kết luận tổng thể:** `PASS` / `PASS WITH WARNINGS` / `FAIL (CHƯA ĐỦ ĐIỀU KIỆN NỘP)`

---

## 1. Bảng chấm điểm tổng quan

| Nhóm kiểm tra | Trạng thái | Ghi chú chính |
|---|---|---|
| 1. Thông tin pháp nhân & Tính nhất quán giữa các giấy tờ | `PASS / FAIL` | |
| 2. Đánh giá miễn giảm DN nhỏ/khởi nghiệp (Điều 41 NĐ 356) | `PASS / INFO` | |
| 3. Tiêu chuẩn Bộ phận / Nhân sự DPO (NĐ 356/2025) | `PASS / FAIL` | |
| 4. Thời hạn nộp hồ sơ (60 ngày / 10 ngày / 6 tháng) | `PASS / FAIL` | |
| 5. Đủ thành phần & chất lượng nội dung DPIA (`Mẫu 02a`, `Mẫu 10`) | `PASS / FAIL` | |
| 6. Đủ thành phần & chất lượng nội dung DTIA (`Mẫu 01a`, `Mẫu 09`, `DPA`) | `PASS / N/A / FAIL` | |
| 7. Thể thức A4 NĐ 30/2020, không sót `{{...}}` / `[CẦN ĐIỀN]` | `PASS / FAIL` | |
| 8. An toàn chống lọt dữ liệu nhạy cảm / CCCD thật ra kho công khai | `PASS / WARN` | |

---

## 2. Kiểm tra mốc thời hạn nộp

| Loại hồ sơ | Ngày bắt đầu thực tế | Hạn chót (60 ngày) | Ngày dự kiến nộp | Số ngày chênh lệch | Đánh giá |
|---|---|---|---|---:|---|
| DPIA (`Mẫu 02a + 10`) | `YYYY-MM-DD` | `YYYY-MM-DD` | `YYYY-MM-DD` | `XX ngày` | `ĐÚNG HẠN / QUÁ HẠN` |
| DTIA (`Mẫu 01a + 09`) | `YYYY-MM-DD` | `YYYY-MM-DD` | `YYYY-MM-DD` | `XX ngày` | `ĐÚNG HẠN / QUÁ HẠN / N/A` |

---

## 3. Các lỗi chặn bắt buộc phải sửa trước khi nộp (`FAIL`)
1. *(Liệt kê chi tiết từng lỗi FAIL, tệp liên quan và cách khắc phục cụ thể)*

## 4. Các cảnh báo / khuyến nghị hoàn thiện (`WARN`)
1. *(Liệt kê các điểm cần DPO/Pháp chế xác minh trước khi ký số)*

## 5. Danh mục kiểm tra cuối cùng trước khi ký số & nộp Cục A05
- [ ] Đã xuất toàn bộ biểu mẫu HTML sang PDF chuẩn A4 (tắt Header/Footer trình duyệt, kiểm tra không bị cắt bảng/chữ ký).
- [ ] Đã đính kèm bản sao **Giấy chứng nhận đăng ký doanh nghiệp** và **Hợp đồng/Phụ lục DPA** (nếu có).
- [ ] Người đại diện theo pháp luật (hoặc người được ủy quyền kèm Giấy ủy quyền) đã ký đóng dấu / ký số hợp lệ.
- [ ] Đã lưu bản gốc tại doanh nghiệp và KHÔNG commit hồ sơ chứa thông tin thật lên Git công khai.
