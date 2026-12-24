# Bộ Kỹ năng Soạn thảo Hợp đồng Chuẩn Pháp luật Việt Nam (`legal/hop-dong/`)

Thư mục này tập trung họ kỹ năng (**Contract Drafting Skill Family**) do Vintech phát triển nhằm chuẩn hóa quy trình khảo sát kỹ thuật, thu thập dữ liệu hợp đồng (chống ảo giác), soạn thảo hợp đồng song phương chuẩn thể thức **Nghị định 30/2020/NĐ-CP** (xuất đồng thời **HTML in A4** và **Microsoft Word `.docx`** chỉnh sửa trực tiếp) và kiểm định pháp lý/số học độc lập theo hệ thống pháp luật Việt Nam cập nhật năm **2026**.

---

## 1. Kiến trúc thiết kế chung (Chuẩn Vintech — tương đồng bộ `a05-*`)

Mỗi kỹ năng hợp đồng trong thư mục này là một **module hoàn toàn độc lập (100% self-contained)**, sẵn sàng cài đặt vào `~/.agents/skills/<ten-skill>` mà không phụ thuộc thư viện Python bên thứ ba (chỉ dùng Python 3.10+ Standard Library):

```text
legal/hop-dong/
├── README.md                          # Tổng quan kiến trúc & lộ trình họ skill Hợp đồng
├── hd-phat-trien-phan-mem/            # Skill 1 (ĐÃ HOÀN THIỆN): Phát triển / Gia công Phần mềm (17 Điều + PL A/B/C/D)
├── hd-cap-quyen-saas/                 # Skill 2 (ĐÃ HOÀN THIỆN): Cung cấp Dịch vụ SaaS / Cấp quyền sử dụng (17 Điều + PL A/B/C/D)
└── hd-bao-tri-phan-mem/               # Skill 3 (ĐÃ HOÀN THIỆN): Bảo trì, Vận hành & SLA Retainer (16 Điều + PL A/B/C/D)
```

### 04 Nguyên tắc cốt lõi bắt buộc ở mọi kỹ năng hợp đồng
1. **Khám phá thật → Hỏi xác nhận → Cấm tuyệt đối ảo giác:** Không tự bịa thông tin pháp nhân, mã số thuế, số tài khoản, người đại diện, giấy ủy quyền, phạm vi kỹ thuật hay mức giá chưa được người dùng xác nhận. Mọi hợp đồng mới phải khởi tạo từ `*.blank.json`.
2. **02 Chế độ nhập liệu linh hoạt (Option 1 vs Option 2):**
   - **Option 1 (Bảo mật tối đa):** AI tự điền phần kỹ thuật/pháp lý chuẩn, giữ nguyên các ô định danh/thương mại nhạy cảm ở dạng `[CẦN ĐIỀN - ...]` (tô vàng nổi bật trên cả HTML và `.docx`) kèm **Phiếu tổng hợp các mục cần tự điền tay** (`phieu-can-tu-dien.md`).
   - **Option 2 (Phỏng vấn từng vòng ngắn):** AI hỏi từng vòng ngắn 3–5 câu bằng tiếng Việt có phân nhánh động, cập nhật thẳng vào JSON đến khi sạch `0` trường trống.
3. **Xuất song song A4 HTML & Native `.docx` không cài thư viện ngoài:** Tuân thủ thể thức hành chính **Nghị định 30/2020/NĐ-CP** (khổ A4, lề trên/dưới `20mm`, trái `30mm`, phải `15mm`, font `Times New Roman 13pt`, bảng tự lặp tiêu đề qua trang, khối ký tên không tách trang, chân trang `Trang X / Y`).
4. **Kiểm định pháp lý & số học độc lập trước khi ký:** Kiểm tra trần phạt 8% (`Điều 301 Luật Thương mại 2005`), sai số cộng tổng tiền/VAT/tỷ lệ đợt thanh toán = 100%/trọng số tiến độ = 100%, điều khoản 72 giờ sự cố DLCN (`Điều 23 Luật 91/2025/QH15`), chống viện dẫn luật hết hiệu lực và chống sót dữ liệu mẫu trên cả JSON, HTML và `.docx`.

---

## 2. Danh mục & Lộ trình Họ Kỹ năng Hợp đồng

| STT | Mã Skill | Loại Hợp đồng | Trạng thái | Căn cứ pháp lý trụ cột (2026) |
|---:|---|---|---|---|
| 1 | **`hd-phat-trien-phan-mem`** | **Hợp đồng Phát triển / Gia công Phần mềm theo đơn đặt hàng** *(17 Điều + Phụ lục A SRS & Giá, B Tiến độ & Thanh toán, C Biên bản nghiệm thu, D DPA)* | **Hoàn thiện (`v2026.1`)** | BLDS `91/2015`, LTM `36/2005`, LSHTT `50/2005` (sửa đổi đến `131/2025/QH15`), Luật CNCNS `71/2025`, Luật CĐS `148/2025`, Luật BVDLCN `91/2025` & NĐ `356/2025`, Luật ANM `116/2025`, Luật Dữ liệu `60/2024`, Luật GDĐT `20/2023`, Luật Thuế GTGT `48/2024` & NĐ `181/2025`, `174/2025` |
| 2 | **`hd-cap-quyen-saas`** | **Hợp đồng Cung cấp Dịch vụ Phần mềm (SaaS) / Cấp quyền Sử dụng** *(17 Điều + Phụ lục A Gói cước/Hạn mức/VAT, B SLA Uptime & Service Credit, C Xuất & Xóa dữ liệu 01 trang A4, D DPA)* | **Hoàn thiện (`v2026.1`)** | BLDS `91/2015`, LTM `36/2005`, LSHTT sửa đổi `131/2025/QH15` (`Đ22`, AI), Luật Dữ liệu `60/2024` & NĐ `165/2025`, Luật BVDLCN `91/2025`, NĐ `356/2025` & NĐ `330/2026`, Luật ANM `116/2025`, Luật GDĐT `20/2023` & NĐ `23/2025`, Luật Thuế GTGT `48/2024`, NĐ `181/2025`, `174/2025`, Luật Viễn thông `24/2023` |
| 3 | **`hd-bao-tri-phan-mem`** | **Hợp đồng Bảo trì, Vận hành & Hỗ trợ Kỹ thuật Phần mềm (SLA Retainer)** *(16 Điều + Phụ lục A Hệ thống/Danh mục Bảo trì/VAT, B Ma trận SLA P1–P4 & RPO/RTO, C Nghiệm thu định kỳ & CR Hour-Bank 01 trang A4, D DPA)* | **Hoàn thiện (`v2026.1`)** | BLDS `91/2015`, LTM `36/2005`, LSHTT sửa đổi `131/2025/QH15`, Luật CNCNS `71/2025`, Luật CĐS `148/2025`, Luật BVDLCN `91/2025` & NĐ `356/2025`, Luật ANM `116/2025` & NĐ `331/333/2026`, Luật Thuế GTGT `48/2024` & NĐ `181/2025`, `174/2025` |
| 4 | `hd-bao-mat-nda` | Thỏa thuận Bảo mật Thông tin (NDA một chiều / hai chiều) & Không lôi kéo nhân sự | *Lộ trình* | BLDS `91/2015`, LTM `36/2005`, LSHTT (bí mật kinh doanh), Luật BVDLCN `91/2025`, BLLĐ `45/2019` |
| 5 | `hd-hop-tac-kinh-doanh` | Hợp đồng Hợp tác Kinh doanh (BCC) / Phân phối / Đại lý Phần mềm | *Lộ trình* | Luật Đầu tư `61/2020`, BLDS `91/2015`, LTM `36/2005`, Luật Thuế GTGT `48/2024` |
| 6 | `hd-lao-dong` | Hợp đồng Lao động & Phụ lục Chuyển giao Quyền SHTT / Bảo mật cho Kỹ sư Phần mềm | *Lộ trình* | BLLĐ `45/2019`, LSHTT Điều 39 K1 (tác phẩm giao nhiệm vụ), Luật BVDLCN `91/2025` Điều 25 (NLĐ) |

---

## 3. Hướng dẫn nhanh sử dụng 03 kỹ năng Hợp đồng đã hoàn thiện

### A. `hd-phat-trien-phan-mem` (Hợp đồng Phát triển / Gia công — có thể nhận thẳng từ `bao-gia-va-srs-du-an`)
```bash
# 1) (Tùy chọn) Quét mã nguồn / tài liệu dự án ở chế độ chỉ đọc để trích xuất phạm vi kỹ thuật
python3 hd-phat-trien-phan-mem/scripts/scan_project_scope.py /duong/dan/du-an \
  --out phieu-khao-sat-pham-vi.md --json phieu-khao-sat-pham-vi.json

# 2) Khởi tạo từ mẫu TRỐNG (hoặc dùng contract-profile.draft.json xuất từ bao-gia-va-srs-du-an)
cp hd-phat-trien-phan-mem/templates/contract-profile.blank.json contract-profile.json

# 3) Option 1 (điền tay offline) hoặc Option 2 (phỏng vấn 3–5 câu/vòng)
python3 hd-phat-trien-phan-mem/scripts/interview_contract_profile.py --profile contract-profile.json --mode next-round --batch-size 5

# 4) Xuất Hợp đồng trọn bộ (17 Điều + Phụ lục A/B/C/D) ra HTML A4 + Word .docx và kiểm định độc lập
python3 hd-phat-trien-phan-mem/scripts/render_contract.py --profile contract-profile.json --out ./hop-dong-xuat --format both
python3 hd-phat-trien-phan-mem/scripts/validate_contract.py --profile contract-profile.json --output-dir ./hop-dong-xuat --out bao-cao-tham-dinh-hd.md
```

### B. `hd-cap-quyen-saas` (Hợp đồng Cung cấp Dịch vụ SaaS / Software License)
```bash
cp hd-cap-quyen-saas/templates/saas-profile.blank.json saas-profile.json
python3 hd-cap-quyen-saas/scripts/interview_saas_profile.py --profile saas-profile.json --mode next-round --batch-size 5
python3 hd-cap-quyen-saas/scripts/render_saas_contract.py --profile saas-profile.json --out ./hop-dong-saas-xuat --format both
python3 hd-cap-quyen-saas/scripts/validate_saas_contract.py --profile saas-profile.json --output-dir ./hop-dong-saas-xuat --out bao-cao-tham-dinh-saas.md
```

### C. `hd-bao-tri-phan-mem` (Hợp đồng Bảo trì, Vận hành & SLA Retainer)
```bash
cp hd-bao-tri-phan-mem/templates/maint-profile.blank.json maint-profile.json
python3 hd-bao-tri-phan-mem/scripts/interview_maint_profile.py --profile maint-profile.json --mode next-round --batch-size 5
python3 hd-bao-tri-phan-mem/scripts/render_maint_contract.py --profile maint-profile.json --out ./hop-dong-bao-tri-xuat --format both
python3 hd-bao-tri-phan-mem/scripts/validate_maint_contract.py --profile maint-profile.json --output-dir ./hop-dong-bao-tri-xuat --out bao-cao-tham-dinh-bao-tri.md
```

> **Lưu ý bảo mật:** Tuyệt đối không commit `contract-profile.json` chứa thông tin thật, `phieu-can-tu-dien.md` hay thư mục `./hop-dong-xuat` lên kho Git công khai (luôn thêm vào `.gitignore`).
