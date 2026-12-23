#!/usr/bin/env python3
"""Scan SQL schemas, Java/JPA entities, Prisma, TypeORM, and TS/JS models for
Vietnamese Personal Data Protection (Law 91/2025/QH15 & Decree 356/2025/ND-CP).

Usage:
  python3 scan_pdpd_schema.py <target_dir_or_file> [--out report.md] [--json report.json]
"""

import argparse
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

SKIP_DIRS = {
    ".git", "node_modules", "target", "build", "dist", ".next", ".venv",
    "venv", "__pycache__", ".idea", ".vscode", ".mvn", "coverage",
}

SCAN_EXTS = {
    ".sql", ".java", ".kt", ".ts", ".tsx", ".prisma", ".py", ".go", ".cs", ".rb", ".php",
}

# Classification rules mapped directly to Article 3 (Basic) & Article 4 (Sensitive) of Decree 356/2025/ND-CP
RULES = [
    # --- SENSITIVE (Article 4, Decree 356/2025/ND-CP) ---
    ("sensitive", "Điều 4.9 — Ảnh thẻ CCCD / CMND / định danh điện tử",
     r"\b(?:cccd|cmnd|id_?card|identity_?card|citizen_?id)_(?:img|image|photo|front|back|url|path|file)\b|\b(?:vneid|ekyc_?(?:photo|image|selfie))\b"),
    ("sensitive", "Điều 4.4 — Tình trạng sức khỏe / y tế",
     r"\b(?:health|allergy|allergies|bmi|blood_?type|medical|diagnosis|disease|symptom|vaccine|vaccination|weight_?kg|height_?cm|disability|benh_?an|suc_?khoe|di_?ung)\b"),
    ("sensitive", "Điều 4.5 — Sinh trắc học / di truyền",
     r"\b(?:biometric|fingerprint|face_?id|face_?embedding|face_?vector|iris_?scan|voiceprint|dna|genetic|van_?tay)\b"),
    ("sensitive", "Điều 4.8 — Vị trí định vị (GPS)",
     r"\b(?:latitude|longitude|gps_?coord|geo_?location|user_?location|current_?location|checkin_?lat|checkin_?lng)\b"),
    ("sensitive", "Điều 4.10 — Tài chính / ngân hàng / lịch sử giao dịch",
     r"\b(?:bank_?account|bank_?card|card_?number|iban|swift|credit_?score|salary|luong|bank_?code|vietqr|qr_?pay|transaction_?history|refund_?amount|student_?invoice|payment_?history|paid_?amount|debt_?amount|mst_?bank|so_?tai_?khoan)\b"),
    ("sensitive", "Điều 4.1 — Chủng tộc / dân tộc",
     r"\b(?:ethnicity|ethnic|race|dan_?toc)\b"),
    ("sensitive", "Điều 4.2 — Chính trị / tôn giáo / tín ngưỡng",
     r"\b(?:religion|ton_?giao|political_?view|party_?member|dang_?vien)\b"),
    ("sensitive", "Điều 4.7 — Dữ liệu tội phạm / vi phạm pháp luật",
     r"\b(?:criminal_?record|ly_?lich_?tu_?phap|conviction|offense)\b"),
    ("sensitive", "Điều 4.11 — Theo dõi hành vi trực tuyến",
     r"\b(?:device_?fingerprint|tracking_?id|ad_?id|idfa|gaid|browsing_?history|behavior_?log|clickstream|fcm_?token|device_?token)\b"),
    ("sensitive", "Điều 4.12 — Dữ liệu trẻ em / học sinh (<16 tuổi)",
     r"\b(?:student_?id|student_?name|student_?code|pupil|child_?name|kid_?name|hoc_?sinh|mam_?non|guardian_?name|parent_?id)\b"),

    # --- BASIC (Article 3, Decree 356/2025/ND-CP) ---
    ("basic", "Điều 3.1 — Họ và tên cá nhân",
     r"\b(?:full_?name|first_?name|last_?name|middle_?name|ho_?ten|ho_?va_?ten|student_?name|parent_?name|teacher_?name|customer_?name)\b"),
    ("basic", "Điều 3.2 — Ngày, tháng, năm sinh",
     r"\b(?:dob|date_?of_?birth|birth_?date|birthday|ngay_?sinh|nam_?sinh)\b"),
    ("basic", "Điều 3.3 — Giới tính",
     r"\b(?:gender|sex|gioi_?tinh)\b"),
    ("basic", "Điều 3.4 — Địa chỉ / nơi cư trú / quê quán",
     r"\b(?:address|permanent_?address|temporary_?address|home_?address|hometown|birth_?place|dia_?chi|thuong_?tru|tam_?tru|que_?quan)\b"),
    ("basic", "Điều 3.5 — Quốc tịch",
     r"\b(?:nationality|citizenship|quoc_?tich)\b"),
    ("basic", "Điều 3.6 — Hình ảnh cá nhân (avatar)",
     r"\b(?:avatar|avatar_?url|profile_?photo|profile_?image|user_?photo|anh_?dai_?dien)\b"),
    ("basic", "Điều 3.7 — Số điện thoại / CCCD / hộ chiếu / biển số xe",
     r"\b(?:phone|phone_?num|phone_?number|mobile|parent_?phone|so_?dien_?thoai|sdt|cccd|cmnd|citizen_?id|identity_?number|passport|driver_?license|license_?plate)\b"),
    ("basic", "Điều 3.8 — Tình trạng hôn nhân",
     r"\b(?:marital_?status|hon_?nhan)\b"),
    ("basic", "Điều 3.9 — Mối quan hệ gia đình",
     r"\b(?:father_?name|mother_?name|spouse_?name|parent_?relation|relationship|nguoi_?giam_?ho|cha_?me)\b"),
    ("basic", "Điều 3.10 — Thông tin tài khoản số",
     r"\b(?:email|user_?name|username|account_?id|login_?id|zalo_?id|facebook_?id)\b"),
]

COMPILED_RULES = [(cat, label, re.compile(pat, re.I)) for cat, label, pat in RULES]

# Only inspect likely schema / model / entity / DTO files to reduce noise
SCHEMA_HINT_RE = re.compile(
    r"(entity|model|schema|dto|migration|sql|table|column|student|parent|teacher|customer|user|account|employee|staff|health|invoice|payment|profile)",
    re.I,
)


def should_scan(path: Path) -> bool:
    if path.suffix.lower() not in SCAN_EXTS:
        return False
    if path.suffix.lower() in {".sql", ".prisma"}:
        return True
    return bool(SCHEMA_HINT_RE.search(str(path)))


def scan_target(target: Path) -> dict:
    findings = {
        "sensitive": defaultdict(lambda: {"matches": set(), "files": set()}),
        "basic": defaultdict(lambda: {"matches": set(), "files": set()}),
    }
    scanned_files = 0

    files = [target] if target.is_file() else []
    if target.is_dir():
        for dp, dirnames, fns in os.walk(target):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for fn in fns:
                p = Path(dp) / fn
                if should_scan(p):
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
    basic = serialize(findings["basic"])
    has_sensitive = len(sens) > 0
    has_children = any("Điều 4.12" in item["category"] for item in sens)

    return {
        "target": str(target),
        "scannedFiles": scanned_files,
        "summary": {
            "sensitiveGroupCount": len(sens),
            "basicGroupCount": len(basic),
            "hasSensitiveData": has_sensitive,
            "hasChildrenData": has_children,
            "smeExemptionBlocked": has_sensitive,
            "dpiaRequired": True if (has_sensitive or len(basic) > 0) else False,
        },
        "sensitive": sens,
        "basic": basic,
    }


def render_markdown(data: dict) -> str:
    s = data["summary"]
    lines = [
        "# Báo cáo Quét Dữ liệu Cá nhân (Luật 91/2025/QH15 & NĐ 356/2025/NĐ-CP)",
        "",
        f"- **Nguồn quét:** `{data['target']}`",
        f"- **Số tệp lược đồ/model đã quét:** `{data['scannedFiles']}`",
        f"- **Nhóm DLCN Nhạy cảm (Điều 4):** `{s['sensitiveGroupCount']}` nhóm",
        f"- **Nhóm DLCN Cơ bản (Điều 3):** `{s['basicGroupCount']}` nhóm",
        f"- **Phát hiện dấu hiệu dữ liệu trẻ em/học sinh:** `{'CÓ' if s['hasChildrenData'] else 'Không rõ'}`",
        f"- **Đánh giá miễn giảm 5 năm DN nhỏ/khởi nghiệp (Điều 41 NĐ 356):** "
        + ("**KHÔNG ĐƯỢC MIỄN** (có xử lý DLCN nhạy cảm) — Bắt buộc lập DPIA (`Mẫu 02a + Mẫu 10`) & chỉ định DPO."
           if s["smeExemptionBlocked"]
           else "Cần kiểm tra thêm quy mô (<100.000 chủ thể) và có kinh doanh dịch vụ xử lý DLCN hay không."),
        "",
        "## 1. Dữ liệu cá nhân nhạy cảm phát hiện (Điều 4 NĐ 356/2025/NĐ-CP)",
        "",
    ]
    if not data["sensitive"]:
        lines.append("_Không phát hiện từ khóa DLCN nhạy cảm trong các tệp đã quét (vẫn cần kiểm tra thủ công quy trình nghiệp vụ)._")
    else:
        lines.append("| Nhóm quy định | Tên trường / cột phát hiện | Số tệp | Tệp tiêu biểu |")
        lines.append("|---|---|---:|---|")
        for item in data["sensitive"]:
            fields = ", ".join(f"`{m}`" for m in item["matchedFields"][:6])
            files = ", ".join(f"`{f}`" for f in item["sampleFiles"][:3])
            lines.append(f"| {item['category']} | {fields} | {item['fileCount']} | {files} |")

    lines += [
        "",
        "## 2. Dữ liệu cá nhân cơ bản phát hiện (Điều 3 NĐ 356/2025/NĐ-CP)",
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
        "> _Lưu ý: Kết quả quét tĩnh dựa trên tên bảng/cột/trường; nhân sự kỹ thuật & DPO cần rà soát loại bỏ dương tính giả (false positives) và bổ sung luồng dữ liệu ngoại tuyến (Excel, giấy tờ, Zalo...) vào `a05-profile.json`._",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan codebase/SQL for PII under Decree 356/2025/ND-CP.")
    parser.add_argument("target", help="Path to repository, directory, or SQL/schema file")
    parser.add_argument("--out", help="Write Markdown report to file")
    parser.add_argument("--json", dest="json_out", help="Write JSON report to file")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    if not target.exists():
        print(f"Target not found: {target}", file=sys.stderr)
        return 1

    data = scan_target(target)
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
