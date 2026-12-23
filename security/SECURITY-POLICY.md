# Chính sách Bảo mật & Kiểm định Bắt buộc cho AI Agent Skills (Vintech)

> **Nguyên tắc tiên quyết — KHÔNG THỂ BỊ PHÁ VỠ:** Mọi AI Agent Skill do Vintech tự phát triển **hoặc** tham khảo / đồng bộ từ mã nguồn mở bên ngoài **BẮT BUỘC** phải đi qua cổng kiểm định **NVIDIA SkillSpector** (`skillspector`) + **Rà soát ngữ nghĩa (`skill-inspector`)** trước khi được merge vào `main`, đồng bộ upstream hay cài đặt cục bộ vào `~/.agents/skills/`.

---

## 1. Quy trình Kiểm định 03 Cổng Bắt buộc

| Cổng | Nội dung kiểm tra | Cơ chế cưỡng chế | Điều kiện ĐẠT (`APPROVE`) |
|---|---|---|---|
| **Cổng 1 — Sàng lọc Nguồn Tin cậy** *(chỉ áp dụng cho skill ngoài)* | Chỉ tham khảo từ tổ chức chính thức (Anthropic, NVIDIA, Vercel, Microsoft, Trail of Bits, Cloudflare, Supabase, Sentry, Stripe...) hoặc repo cộng đồng uy tín (sao cao, fork nhiều, bảo trì tích cực, giấy phép rõ ràng MIT/Apache-2.0, **khóa commit SHA hoặc Git tag** — cấm `curl \| bash` hoặc kéo nhánh mặc định không kiểm soát). | Danh mục `upstream-skills.json` + quy trình review PR | Rõ tác giả, giấy phép hợp pháp cho thương mại, có commit SHA/tag cố định. |
| **Cổng 2 — Quét Tĩnh NVIDIA SkillSpector (`--no-llm`)** | Chạy `skillspector scan <dir> --no-llm --format json` kiểm tra **71 mẫu lỗ hổng trên 17 nhóm nguy cơ** (prompt injection, data exfiltration, privilege escalation, supply chain/OSV CVE, AST dangerous code, taint tracking, YARA, MCP least privilege & tool poisoning). | **Tự động khóa cứng (fail-closed)** trong:<br>• `scripts/verify-skills.sh`<br>• `scripts/sync-upstream.py`<br>• `.github/workflows/verify-skills.yml`<br>• `.github/workflows/sync-upstream.yml` | `execution_successful == true`, `0` phát hiện `CRITICAL`/`HIGH` chưa được giải trình bằng chứng, `risk_score <= 35`, `recommendation == "SAFE"`. |
| **Cổng 3 — Thẩm định Ngữ nghĩa (`skill-inspector`)** | Đọc trực tiếp `SKILL.md`, toàn bộ script thực thi, manifest phụ thuộc và cấu hình MCP theo **10 tiêu chí NVIDIA `skill-inspector`** (Purpose fit, Permission fit, Sensitive access, External transmission, Execution risk, Persistence, Prompt risk, Trigger risk, Supply chain, User control). | Bắt buộc có kết luận tường minh trong báo cáo review / PR | Phán quyết `APPROVE` (hoặc `CAUTION` kèm giới hạn rõ ràng cho hành vi hợp lệ có giải trình). Tuyệt đối **từ chối (`REJECT`)** mọi hành vi ẩn, đánh cắp token/SSH/.env, hoặc tự sửa file. |

---

## 2. Quy tắc Xử lý Cảnh báo Dương tính giả (Audited Baselines)

- **Đối với skill nguồn ngoài (`--strict-external`):** **TUYỆT ĐỐI KHÔNG tự động tin cậy** tệp `.skillspector-baseline.yaml` đi kèm từ tác giả bên ngoài. Mọi phát hiện phải hiển thị nguyên trạng để người thẩm định đọc mã nguồn kiểm chứng.
- **Đối với skill nội bộ hoặc skill ngoài đã được đội ngũ Vintech thẩm định mã nguồn 100%:** Chỉ những phát hiện dương tính giả đã xác minh (VD: hàm phòng thủ `is_secret_file()` kiểm tra tên `.env` để **bỏ qua không đọc**, hoặc regex quét `Info.plist` iOS) mới được phép ghi vào tệp `security/baselines/<ten-skill>.yaml` bằng **SHA-256 fingerprint gắn chặt nội dung tệp + dòng lệnh + bằng chứng + lý do (`reason`)**.
- Bất kỳ chỉnh sửa nào làm thay đổi mã nguồn hoặc phát sinh cảnh báo mới đều sẽ làm mất khớp SHA-256 fingerprint và **lập tức chặn cổng kiểm định (exit code 1)**.

---

## 3. Lệnh Kiểm định Bắt buộc

```bash
# 1) Cài đặt NVIDIA SkillSpector (Python 3.13 độc lập qua uv)
uv tool install --python 3.13 skillspector

# 2) Kiểm định toàn bộ skill trong kho vintech-skills (bắt buộc trước khi commit/push)
./scripts/verify-skills.sh

# 3) Kiểm định NGHIÊM NGẶT (không dùng baseline) một skill bên ngoài hoặc URL GitHub trước khi tham khảo/cài đặt
./scripts/verify-skills.sh --strict-external /duong/dan/hoac/url-skill-ngoai
```
