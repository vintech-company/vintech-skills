#!/usr/bin/env python3
"""Scan SQL schemas, Backend entities/DTOs/controllers, Frontend forms, and
Mobile app code/manifests for Vietnamese Personal Data Protection under:
  - Law on Personal Data Protection No. 91/2025/QH15 (Article 24 children, etc.)
  - Decree No. 356/2025/ND-CP (Article 3 Basic, Article 4 Clause 1 a-m Sensitive)

Usage:
  python3 scan_pdpd_schema.py <target_dir_or_file> [--all-files] [--out report.md] [--json report.json]
"""

import argparse
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

SKIP_DIRS = {
    ".git", "node_modules", "target", "build", "dist", ".next", ".nuxt", ".venv",
    "venv", "__pycache__", ".idea", ".vscode", ".mvn", "coverage", "vendor",
}

SCAN_EXTS = {
    ".sql", ".java", ".kt", ".ts", ".tsx", ".js", ".jsx", ".vue", ".svelte",
    ".prisma", ".py", ".go", ".cs", ".rb", ".php", ".dart", ".swift",
    ".graphql", ".gql", ".proto", ".xml", ".plist",
}

ALWAYS_SCAN_NAMES = {"AndroidManifest.xml", "Info.plist"}

# Mapped strictly to Article 3 (11 clauses), Article 4 Clause 1 (points a-m) of Decree 356/2025/ND-CP,
# and Article 24 (Children <16) of Law 91/2025/QH15.
RULES = [
    # --- SENSITIVE (Article 4 Clause 1, Decree 356/2025/ND-CP) ---
    ("sensitive", "Khoản 1 điểm i Điều 4 NĐ 356 — Ảnh thẻ CCCD/CMND & tài khoản định danh ĐT",
     r"\b(?:cccd|cmnd|id_?card|identity_?card|citizen_?id)_(?:img|image|photo|front|back|url|path|file)\b|\b(?:vneid|ekyc_?(?:photo|image|selfie))\b"),
    ("sensitive", "Khoản 1 điểm d Điều 4 NĐ 356 — Tình trạng sức khỏe / y tế",
     r"\b(?:health|allergy|allergies|bmi|blood_?type|medical|diagnosis|disease|symptom|vaccine|vaccination|weight_?kg|height_?cm|disability|benh_?an|suc_?khoe|di_?ung)\b"),
    ("sensitive", "Khoản 1 điểm đ Điều 4 NĐ 356 — Dữ liệu sinh trắc học / di truyền",
     r"\b(?:biometric|fingerprint|face_?id|face_?embedding|face_?vector|iris_?scan|voiceprint|dna|genetic|van_?tay|USE_BIOMETRIC|NSFaceIDUsageDescription)\b"),
    ("sensitive", "Khoản 1 điểm h Điều 4 NĐ 356 — Vị trí cá nhân qua dịch vụ định vị (GPS)",
     r"\b(?:latitude|longitude|gps_?coord|geo_?location|user_?location|current_?location|checkin_?lat|checkin_?lng|ACCESS_FINE_LOCATION|NSLocationWhenInUseUsageDescription)\b"),
    ("sensitive", "Khoản 1 điểm k Điều 4 NĐ 356 — Tài khoản/thẻ/giao dịch ngân hàng & tài chính (xác minh phạm vi TCTD/TGTT)",
     r"\b(?:bank_?account|bank_?card|card_?number|iban|swift|credit_?score|bank_?code|vietqr|qr_?pay|bank_?transaction|so_?tai_?khoan|so_?the_?ngan_?hang)\b"),
    ("sensitive", "Khoản 1 điểm a Điều 4 NĐ 356 — Nguồn gốc chủng tộc / dân tộc",
     r"\b(?:ethnicity|ethnic|race|dan_?toc)\b"),
    ("sensitive", "Khoản 1 điểm b Điều 4 NĐ 356 — Quan điểm chính trị / tôn giáo / tín ngưỡng",
     r"\b(?:religion|ton_?giao|political_?view|party_?member|dang_?vien)\b"),
    ("sensitive", "Khoản 1 điểm g Điều 4 NĐ 356 — Dữ liệu tội phạm / vi phạm pháp luật",
     r"\b(?:criminal_?record|ly_?lich_?tu_?phap|conviction|offense)\b"),
    ("sensitive", "Khoản 1 điểm l Điều 4 NĐ 356 — Theo dõi hành vi trên không gian mạng",
     r"\b(?:device_?fingerprint|tracking_?id|ad_?id|idfa|gaid|browsing_?history|behavior_?log|clickstream|fcm_?token|device_?token|ip_?address|user_?agent|cookie_?id)\b"),

    # --- SPECIAL PROTECTION: CHILDREN < 16 (Article 24, Law 91/2025/QH15 — NOT Article 4.12!) ---
    ("children", "Điều 24 Luật 91/2025/QH15 — Dữ liệu trẻ em / học sinh (<16 tuổi)",
     r"\b(?:student_?id|student_?name|student_?code|pupil|child_?name|kid_?name|hoc_?sinh|mam_?non|guardian_?name|parent_?id)\b"),

    # --- FINANCIAL / BILLING REVIEW (Distinguish commercial invoice vs Article 4.1.k bank/credit data) ---
    ("review_financial", "Cần xác minh phạm vi (Hóa đơn thương mại vs Điểm k K1 Điều 4 NĐ 356)",
     r"\b(?:salary|luong|transaction_?history|refund_?amount|student_?invoice|payment_?history|paid_?amount|debt_?amount)\b"),

    # --- BASIC (Article 3, Decree 356/2025/ND-CP — 11 clauses) ---
    ("basic", "Khoản 1 Điều 3 NĐ 356 — Họ và tên cá nhân",
     r"\b(?:full_?name|first_?name|last_?name|middle_?name|ho_?ten|ho_?va_?ten|student_?name|parent_?name|teacher_?name|customer_?name)\b"),
    ("basic", "Khoản 2 Điều 3 NĐ 356 — Ngày, tháng, năm sinh",
     r"\b(?:dob|date_?of_?birth|birth_?date|birthday|ngay_?sinh|nam_?sinh)\b"),
    ("basic", "Khoản 3 Điều 3 NĐ 356 — Giới tính",
     r"\b(?:gender|sex|gioi_?tinh)\b"),
    ("basic", "Khoản 4 Điều 3 NĐ 356 — Địa chỉ / nơi cư trú / quê quán",
     r"\b(?:address|permanent_?address|temporary_?address|home_?address|hometown|birth_?place|dia_?chi|thuong_?tru|tam_?tru|que_?quan)\b"),
    ("basic", "Khoản 5 Điều 3 NĐ 356 — Quốc tịch",
     r"\b(?:nationality|citizenship|quoc_?tich)\b"),
    ("basic", "Khoản 6 Điều 3 NĐ 356 — Hình ảnh cá nhân (avatar)",
     r"\b(?:avatar|avatar_?url|profile_?photo|profile_?image|user_?photo|anh_?dai_?dien)\b"),
    ("basic", "Khoản 7 Điều 3 NĐ 356 — Số điện thoại / CCCD / hộ chiếu / GPLX / biển số xe",
     r"\b(?:phone|phone_?num|phone_?number|mobile|parent_?phone|so_?dien_?thoai|sdt|cccd|cmnd|citizen_?id|identity_?number|passport|driver_?license|license_?plate)\b"),
    ("basic", "Khoản 8 Điều 3 NĐ 356 — Tình trạng hôn nhân",
     r"\b(?:marital_?status|hon_?nhan)\b"),
    ("basic", "Khoản 9 Điều 3 NĐ 356 — Mối quan hệ gia đình",
     r"\b(?:father_?name|mother_?name|spouse_?name|parent_?relation|relationship|nguoi_?giam_?ho|cha_?me)\b"),
    ("basic", "Khoản 10 Điều 3 NĐ 356 — Thông tin tài khoản số",
     r"\b(?:email|user_?name|username|account_?id|login_?id|zalo_?id|facebook_?id)\b"),
    ("basic", "Khoản 11 Điều 3 NĐ 356 — Mã định danh cá nhân khác (MST cá nhân, BHXH, BHYT)",
     r"\b(?:personal_?tax_?code|tax_?code|mst_?ca_?nhan|bhxh|social_?insurance|bhyt|health_?insurance)\b"),
]

COMPILED_RULES = [(cat, label, re.compile(pat, re.I)) for cat, label, pat in RULES]

# Covers backend entities/DTOs/controllers, frontend forms/pages, and mobile screens/manifests
PATH_HINT_RE = re.compile(
    r"(entity|model|schema|dto|migration|sql|table|column|controller|service|form|page|screen|view|register|signup|login|auth|checkout|consent|privacy|student|parent|teacher|customer|user|account|employee|staff|health|invoice|payment|profile|manifest|plist)",
    re.I,
)


def should_scan(path: Path, scan_all: bool) -> bool:
    if path.name in ALWAYS_SCAN_NAMES:
        return True
    if path.suffix.lower() not in SCAN_EXTS:
        return False
    if scan_all or path.suffix.lower() in {".sql", ".prisma", ".graphql", ".gql", ".proto"}:
        return True
    return bool(PATH_HINT_RE.search(str(path)))


def scan_target(target: Path, scan_all: bool = False) -> dict:
    findings = {
        "sensitive": defaultdict(lambda: {"matches": set(), "files": set()}),
        "children": defaultdict(lambda: {"matches": set(), "files": set()}),
        "review_financial": defaultdict(lambda: {"matches": set(), "files": set()}),
        "basic": defaultdict(lambda: {"matches": set(), "files": set()}),
    }
    scanned_files = 0

    files = [target] if target.is_file() else []
    if target.is_dir():
        for dp, dirnames, fns in os.walk(target):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for fn in fns:
                p = Path(dp) / fn
                if should_scan(p, scan_all):
                    files.append(p)

    for p in sorted(files):
        try:
            txt = p.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        if len(txt) > 1_500_000:
            continue
        scanned_files += 1
        rel = str(p.relative_to(target)) if target.is_dir() else p.name
        for cat, label, regex in COMPILED_RULES:
            hits = regex.findall(txt)
            if hits:
                entry = findings[cat][label]
                for h in hits[:20]:
                    entry["matches"].add(h.lower())
                entry["files"].add(rel)

    def serialize(group):
        out = []
        for label, info in sorted(group.items()):
            out.append({
                "category": label,
                "matchedFields": sorted(info["matches"])[:12],
                "fileCount": len(info["files"]),
                "sampleFiles": sorted(info["files"])[:5],
            })
        return out

    sens = serialize(findings["sensitive"])
    children = serialize(findings["children"])
    rev_fin = serialize(findings["review_financial"])
    basic = serialize(findings["basic"])
    has_sensitive = len(sens) > 0
    has_children = len(children) > 0

    return {
        "target": str(target),
        "scannedFiles": scanned_files,
        "summary": {
            "sensitiveGroupCount": len(sens),
            "childrenGroupCount": len(children),
            "financialReviewCount": len(rev_fin),
            "basicGroupCount": len(basic),
            "hasSensitiveData": has_sensitive,
            "hasChildrenData": has_children,
            "smeExemptionBlocked": has_sensitive,
            "dpiaRequired": True if (has_sensitive or len(basic) > 0 or has_children) else False,
        },
        "sensitive": sens,
        "children": children,
        "reviewFinancial": rev_fin,
        "basic": basic,
    }


def render_markdown(data: dict) -> str:
    s = data["summary"]
    lines = [
        "# Báo cáo Quét Dữ liệu Cá nhân (Luật 91/2025/QH15 & NĐ 356/2025/NĐ-CP)",
        "",
        f"- **Nguồn quét:** `{data['target']}`",
        f"- **Số tệp đã quét (Backend/SQL/Frontend/Mobile):** `{data['scannedFiles']}`",
        f"- **Nhóm DLCN Nhạy cảm (Khoản 1 Điều 4 NĐ 356):** `{s['sensitiveGroupCount']}` nhóm",
        f"- **Dấu hiệu dữ liệu trẻ em (<16 tuổi — Điều 24 Luật 91):** `{'CÓ' if s['hasChildrenData'] else 'Không phát hiện'}`",
        f"- **Nhóm DLCN Cơ bản (Điều 3 NĐ 356):** `{s['basicGroupCount']}` nhóm",
        f"- **Đánh giá miễn trừ DN nhỏ/khởi nghiệp (K2 Đ38 — 5 năm) & HKD/siêu nhỏ (K3 Đ38 — vô thời hạn):** "
        + ("**KHÔNG ĐƯỢC MIỄN** (có xử lý DLCN nhạy cảm theo Khoản 1 Điều 4 NĐ 356) — Bắt buộc lập DPIA (`Mẫu 02a + Mẫu 10`) & chỉ định DPO. *(Lưu ý: DTIA Điều 20 không thuộc diện miễn Điều 38.)*"
           if s["smeExemptionBlocked"]
           else "Cần xác minh thêm: (1) có xử lý DLCN nhạy cảm thực tế không, (2) quy mô tích lũy >= 100.000 chủ thể không, (3) có kinh doanh dịch vụ xử lý DLCN không. *(Lưu ý: DTIA Điều 20 KHÔNG được miễn.)*"),
        "",
        "## 1. Dữ liệu cá nhân nhạy cảm phát hiện (`Khoản 1 Điều 4 NĐ 356/2025/NĐ-CP`)",
        "",
    ]
    if not data["sensitive"]:
        lines.append("_Không phát hiện từ khóa DLCN nhạy cảm rõ ràng trong các tệp đã quét (vẫn cần xác minh thủ công quy trình nghiệp vụ)._")
    else:
        lines.append("| Nhóm quy định | Tên trường / cột phát hiện | Số tệp | Tệp tiêu biểu |")
        lines.append("|---|---|---:|---|")
        for item in data["sensitive"]:
            fields = ", ".join(f"`{m}`" for m in item["matchedFields"][:6])
            files = ", ".join(f"`{f}`" for f in item["sampleFiles"][:3])
            lines.append(f"| {item['category']} | {fields} | {item['fileCount']} | {files} |")

    if data["children"] or data["reviewFinancial"]:
        lines += [
            "",
            "## 2. Nhóm bảo vệ đặc thù & Cần xác minh phạm vi (`Điều 24 Luật 91` / `Điểm k K1 Điều 4 NĐ 356`)",
            "",
            "| Nhóm quy định | Tên trường / cột phát hiện | Số tệp | Tệp tiêu biểu |",
            "|---|---|---:|---|",
        ]
        for item in data["children"] + data["reviewFinancial"]:
            fields = ", ".join(f"`{m}`" for m in item["matchedFields"][:6])
            files = ", ".join(f"`{f}`" for f in item["sampleFiles"][:3])
            lines.append(f"| {item['category']} | {fields} | {item['fileCount']} | {files} |")

    lines += [
        "",
        "## 3. Dữ liệu cá nhân cơ bản phát hiện (`Điều 3 NĐ 356/2025/NĐ-CP`)",
        "",
    ]
    if not data["basic"]:
        lines.append("_Không phát hiện trường DLCN cơ bản._")
    else:
        lines.append("| Nhóm quy định | Tên trường / cột phát hiện | Số tệp | Tệp tiêu biểu |")
        lines.append("|---|---|---:|---|")
        for item in data["basic"]:
            fields = ", ".join(f"`{m}`" for m in item["matchedFields"][:6])
            files = ", ".join(f"`{f}`" for f in item["sampleFiles"][:3])
            lines.append(f"| {item['category']} | {fields} | {item['fileCount']} | {files} |")

    lines += [
        "",
        "> _Lưu ý: Kết quả quét tĩnh dựa trên tên bảng/cột/trường; nhân sự kỹ thuật & DPO cần rà soát loại bỏ dương tính giả, xác minh với người dùng và khởi tạo hồ sơ từ `a05-profile.blank.json` (không copy nguyên `a05-profile.sample.json`)._",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan codebase/SQL/Frontend/Mobile for PII under Law 91/2025 & Decree 356/2025.")
    parser.add_argument("target", help="Path to repository, directory, or SQL/schema file")
    parser.add_argument("--all-files", action="store_true", help="Scan all matching source files regardless of path hint")
    parser.add_argument("--out", help="Write Markdown report to file")
    parser.add_argument("--json", dest="json_out", help="Write JSON report to file")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    if not target.exists():
        print(f"Target not found: {target}", file=sys.stderr)
        return 1

    data = scan_target(target, scan_all=args.all_files)
    md = render_markdown(data)

    if args.out:
        Path(args.out).write_text(md, encoding="utf-8")
        print(f"Wrote Markdown report: {args.out}")
    else:
        print(md)

    if args.json_out:
        Path(args.json_out).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote JSON report: {args.json_out}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
