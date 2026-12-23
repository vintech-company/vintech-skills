#!/usr/bin/env python3
"""
Read-only technical scope scanner for Vietnamese Software Development / Outsourcing
contracts (`hd-phat-trien-phan-mem`).

Scans source code, database schemas (SQL/JPA/Prisma/TypeORM), package manifests,
Docker/Nginx configs, and SRS/proposal Markdown files to extract:
  1. Platform types & Tech stack
  2. Business modules / database entities / API controllers
  3. Third-party APIs, payment/e-invoice gateways & Cloud/Hosting signals
  4. Personal data signals (Law 91/2025/QH15 & Decree 356/2025/NĐ-CP)

Secret-safe by design: NEVER emits secret values, tokens, passwords, or URI credentials.
Pure Python 3.10+ standard library.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

SKIP_DIRS = {
    ".git", "node_modules", "target", "build", "dist", ".next", ".nuxt", ".venv",
    "venv", "__pycache__", ".idea", ".vscode", ".mvn", "coverage", "vendor",
    ".gradle", "out", "bin", "obj", ".terraform",
}

TEXT_EXTS = {
    ".sql", ".java", ".kt", ".ts", ".tsx", ".js", ".jsx", ".vue", ".svelte",
    ".prisma", ".py", ".go", ".cs", ".rb", ".php", ".dart", ".swift",
    ".graphql", ".gql", ".proto", ".xml", ".plist", ".json", ".yaml", ".yml",
    ".toml", ".md", ".txt", ".conf", ".env.example", ".properties", ".gradle",
}

MANIFEST_NAMES = {
    "package.json", "pom.xml", "build.gradle", "build.gradle.kts", "pyproject.toml",
    "requirements.txt", "go.mod", "composer.json", "pubspec.yaml", "Cargo.toml",
    "Dockerfile", "docker-compose.yml", "docker-compose.yaml", "compose.yml",
    "compose.yaml", "nginx.conf", "AndroidManifest.xml", "Info.plist",
}

SECRET_LINE_RE = re.compile(
    r"(?i)(?:password|passwd|secret|api[_-]?key|access[_-]?key|private[_-]?key|client[_-]?secret|token|bearer|jdbc:|mongodb(?:\+srv)?://|postgres(?:ql)?://|mysql://|redis://)\s*[:=]\s*\S+"
)

# --- Tech stack detectors ---
TECH_PATTERNS: list[tuple[str, str, re.Pattern[str]]] = [
    ("Frontend", "React", re.compile(r'"react"\s*:|from\s+["\']react["\']', re.I)),
    ("Frontend", "Next.js", re.compile(r'"next"\s*:|next\.config', re.I)),
    ("Frontend", "Vue.js / Nuxt", re.compile(r'"vue"\s*:|"nuxt"\s*:', re.I)),
    ("Frontend", "Angular", re.compile(r'"@angular/core"', re.I)),
    ("Frontend", "TypeScript", re.compile(r'"typescript"\s*:', re.I)),
    ("Frontend", "Tailwind CSS", re.compile(r'"tailwindcss"\s*:', re.I)),
    ("Mobile", "Flutter / Dart", re.compile(r"\bflutter:\s*\n|\bsdk:\s*flutter\b", re.I)),
    ("Mobile", "React Native / Expo", re.compile(r'"react-native"\s*:|"expo"\s*:', re.I)),
    ("Mobile", "Android (Native)", re.compile(r"AndroidManifest\.xml|<manifest\s+xmlns:android", re.I)),
    ("Mobile", "iOS (Native)", re.compile(r"CFBundleIdentifier|NSLocationWhenInUseUsageDescription", re.I)),
    ("Backend", "Java Spring Boot", re.compile(r"spring-boot-starter|org\.springframework\.boot", re.I)),
    ("Backend", "Node.js / Express / NestJS", re.compile(r'"express"\s*:|"@nestjs/core"|"fastify"\s*:', re.I)),
    ("Backend", "Python FastAPI / Django / Flask", re.compile(r"\b(?:fastapi|django|flask)\b", re.I)),
    ("Backend", "Go (Gin / Fiber / Echo)", re.compile(r"github\.com/(?:gin-gonic/gin|gofiber/fiber|labstack/echo)", re.I)),
    ("Backend", "PHP Laravel / Symfony", re.compile(r'"laravel/framework"|"symfony/', re.I)),
    ("Backend", ".NET / ASP.NET Core", re.compile(r"Microsoft\.AspNetCore|Microsoft\.NET\.Sdk\.Web", re.I)),
    ("Database", "PostgreSQL", re.compile(r"\bpostgresql\b|\bpsycopg|\bpg\b|image:\s*postgres", re.I)),
    ("Database", "MySQL / MariaDB", re.compile(r"\bmysql\b|\bmariadb\b|mysql-connector|image:\s*(?:mysql|mariadb)", re.I)),
    ("Database", "MongoDB", re.compile(r"\bmongodb\b|\bmongoose\b|image:\s*mongo", re.I)),
    ("Database", "Redis", re.compile(r"\bredis\b|ioredis|spring-boot-starter-data-redis|image:\s*redis", re.I)),
    ("Database", "SQL Server / Oracle", re.compile(r"\bmssql\b|sqlserver|ojdbc|oracledb", re.I)),
    ("Infra", "Docker / Docker Compose", re.compile(r"^\s*FROM\s+\S+|^\s*services:\s*$", re.M)),
    ("Infra", "Nginx", re.compile(r"\bproxy_pass\b|\bserver_name\b|image:\s*nginx", re.I)),
    ("Infra", "Keycloak / OAuth2 / OIDC", re.compile(r"\bkeycloak\b|oauth2-resource-server|next-auth", re.I)),
]

# --- Third-party / Cloud / Cross-border detectors ---
INTEGRATION_PATTERNS: list[tuple[str, str, str, re.Pattern[str]]] = [
    ("Cloud Nước ngoài", "AWS (S3/RDS/SES/CloudFront)", "Kiểm tra region (DTIA nếu ngoài VN)",
     re.compile(r"amazonaws\.com|@aws-sdk/|software\.amazon\.awssdk|\bboto3\b|\baws_s3\b", re.I)),
    ("Cloud Nước ngoài", "Google Cloud / Firebase / FCM", "Kiểm tra region & payload PII (DTIA)",
     re.compile(r"firebaseio\.com|firebase-admin|googleapis\.com|@google-cloud/|fcm\.googleapis", re.I)),
    ("Cloud Nước ngoài", "Microsoft Azure / Graph", "Kiểm tra region & tách nhân sự vs khách hàng",
     re.compile(r"azure\.com|@azure/|windows\.net|graph\.microsoft\.com", re.I)),
    ("Cloud Nước ngoài", "Cloudflare (CDN/WAF/R2)", "Kiểm tra R2/Images lưu ảnh CCCD/PII",
     re.compile(r"cloudflare\.com|r2\.cloudflarestorage|turnstile|cf-connecting-ip", re.I)),
    ("Push / Analytics / Log", "Apple APNs / OneSignal / Sentry / GA4", "Kiểm tra PII scrubbing & hành vi (Điểm l K1 Đ4)",
     re.compile(r"api\.push\.apple\.com|onesignal\.com|sentry\.io|@sentry/|gtag\(|mixpanel|posthog", re.I)),
    ("AI / LLM API", "OpenAI / Anthropic / Gemini / DeepSeek", "Cấm nạp dữ liệu mật/DLCN vào model training; kiểm tra DTIA",
     re.compile(r"api\.openai\.com|api\.anthropic\.com|generativelanguage\.googleapis|api\.deepseek\.com", re.I)),
    ("Email / SMS Quốc tế", "SendGrid / Mailgun / Resend / Twilio", "Kiểm tra dữ liệu người nhận (DTIA)",
     re.compile(r"sendgrid\.net|api\.mailgun\.net|api\.resend\.com|api\.twilio\.com", re.I)),
    ("Thanh toán VN", "VNPay / MoMo / ZaloPay / VietQR / SePay", "Phụ thuộc cổng thanh toán bên thứ ba; kiểm tra dữ liệu tài chính",
     re.compile(r"\bvnpay\b|\bmomo\.vn\b|\bzalopay\b|\bvietqr\b|\bsepay\b|\bpayos\b", re.I)),
    ("Hóa đơn điện tử VN", "Cổng HĐĐT (Viettel / MISA / FAST / VNPT / BKAV)", "Tuân thủ NĐ 123/2020, NĐ 70/2025 & TT 32/2025/TT-BTC",
     re.compile(r"\bsinvoice\b|\bmeinvoice\b|\bvnpt-invoice\b|\beinvoice\b|\bhoa_?don_?dien_?tu\b|\bfast\.com\.vn\b", re.I)),
    ("Hạ tầng / DC Việt Nam", "Viettel IDC / FPT / VNPT / CMC / Tenten / Bizfly / VNG Cloud", "Lưu trữ trong lãnh thổ Việt Nam",
     re.compile(r"viettelidc|fptcloud|vnptcloud|cmccloud|tenten\.vn|bizflycloud|vngcloud", re.I)),
    ("Giao dịch ĐT / Chữ ký số", "CA / USB Token / HSM / VNeID", "Tuân thủ Luật GDĐT 20/2023 & NĐ 23/2025/NĐ-CP",
     re.compile(r"\bvgca\b|\bvnpt-ca\b|\bviettel-ca\b|\bfpt-ca\b|\bvneid\b|\bdigital_?signature\b|\bchu_?ky_?so\b", re.I)),
]

# --- Personal Data signals (Law 91/2025 & Decree 356/2025) ---
PII_PATTERNS: list[tuple[str, str, re.Pattern[str]]] = [
    ("sensitive", "Điểm i K1 Điều 4 NĐ 356 — Ảnh CCCD/CMND & định danh điện tử",
     re.compile(r"\b(?:cccd|cmnd|id_?card|citizen_?id)_(?:img|image|photo|front|back|url)\b|\b(?:vneid|ekyc)\b", re.I)),
    ("sensitive", "Điểm d K1 Điều 4 NĐ 356 — Tình trạng sức khỏe / y tế",
     re.compile(r"\b(?:health_?status|allergy|allergies|bmi|blood_?type|medical_?record|diagnosis|vaccine|benh_?an|suc_?khoe)\b", re.I)),
    ("sensitive", "Điểm đ K1 Điều 4 NĐ 356 — Sinh trắc học / di truyền",
     re.compile(r"\b(?:biometric|fingerprint|face_?id|face_?embedding|voiceprint|van_?tay)\b", re.I)),
    ("sensitive", "Điểm h K1 Điều 4 NĐ 356 — Vị trí định vị GPS",
     re.compile(r"\b(?:gps_?coord|geo_?location|user_?location|checkin_?lat|checkin_?lng|ACCESS_FINE_LOCATION)\b", re.I)),
    ("sensitive", "Điểm k K1 Điều 4 NĐ 356 — Tài khoản/thẻ/giao dịch ngân hàng",
     re.compile(r"\b(?:bank_?account|bank_?card|card_?number|iban|bank_?transaction|so_?tai_?khoan)\b", re.I)),
    ("sensitive", "Điểm l K1 Điều 4 NĐ 356 — Theo dõi hành vi / thiết bị mạng",
     re.compile(r"\b(?:device_?fingerprint|tracking_?id|fcm_?token|device_?token|ip_?address|user_?agent|behavior_?log)\b", re.I)),
    ("children", "Điều 24 Luật 91/2025 — Dữ liệu trẻ em / học sinh (<16 tuổi)",
     re.compile(r"\b(?:student_?id|student_?name|pupil|child_?name|hoc_?sinh|mam_?non|guardian_?name|parent_?id)\b", re.I)),
    ("basic", "Điều 3 NĐ 356 — DLCN cơ bản (Họ tên, ngày sinh, SĐT, email, địa chỉ, số CCCD, tài khoản)",
     re.compile(r"\b(?:full_?name|ho_?ten|date_of_birth|ngay_?sinh|phone_?number|so_?dien_?thoai|email|address|dia_?chi|citizen_?id|cccd|avatar_?url|username)\b", re.I)),
]

SQL_TABLE_RE = re.compile(r"(?i)\bCREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?[`\"\[]?([a-zA-Z0-9_.-]+)[`\"\]]?")
PRISMA_MODEL_RE = re.compile(r"^\s*model\s+([A-Z][a-zA-Z0-9_]+)\s*\{", re.M)
JAVA_ENTITY_RE = re.compile(r"@Entity[\s\S]{0,200}?\bclass\s+([A-Z][a-zA-Z0-9_]+)")
CONTROLLER_RE = re.compile(
    r"(?:@(?:RestController|Controller|RequestMapping)\s*(?:\([^)]*\))?[\s\S]{0,160}?\bclass\s+([A-Z][a-zA-Z0-9_]+)|@(?:Controller)\(['\"]([^'\"]+)['\"]\))"
)
MD_HEADING_RE = re.compile(r"^#{1,3}\s+(.{3,90})$", re.M)


SECRET_FILENAME_RE = re.compile(
    r"(?:service[-_]?account|firebase.*key|credentials|secret)",
    re.I,
)


def is_secret_file(path: Path) -> bool:
    if path.name == ".env" or (path.name.startswith(".env.") and not path.name.endswith(".example")):
        return True
    if path.suffix.lower() in {".pem", ".key", ".p12", ".pfx", ".jks", ".crt", ".sqlite", ".db"}:
        return True
    if path.suffix.lower() == ".json" and SECRET_FILENAME_RE.search(path.name):
        return True
    return False


def should_scan(path: Path) -> bool:
    if is_secret_file(path):
        return False
    if path.name in MANIFEST_NAMES:
        return True
    if path.name.endswith(".env.example"):
        return True
    return path.suffix.lower() in TEXT_EXTS


def safe_read_text(path: Path) -> str | None:
    try:
        if path.stat().st_size > 1_200_000:
            return None
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def redact_secrets(text: str) -> str:
    return SECRET_LINE_RE.sub("[REDACTED_SECRET]", text)


def scan_project(target: Path) -> dict[str, Any]:
    tech_hits: dict[tuple[str, str], set[str]] = defaultdict(set)
    integration_hits: dict[tuple[str, str, str], set[str]] = defaultdict(set)
    pii_hits: dict[tuple[str, str], dict[str, set[str]]] = defaultdict(lambda: {"matches": set(), "files": set()})
    sql_tables: dict[str, str] = {}
    entities: dict[str, str] = {}
    controllers: dict[str, str] = {}
    doc_headings: list[dict[str, str]] = []
    manifest_files: list[str] = []
    scanned_files = 0
    skipped_secret_files = 0

    candidates: list[Path] = []
    if target.is_file():
        candidates.append(target)
    else:
        for dp, dirnames, fns in os.walk(target):
            dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
            for fn in sorted(fns):
                p = Path(dp) / fn
                if is_secret_file(p):
                    skipped_secret_files += 1
                    continue
                if should_scan(p):
                    candidates.append(p)

    for p in candidates:
        raw = safe_read_text(p)
        if raw is None:
            continue
        scanned_files += 1
        rel = str(p.relative_to(target)) if target.is_dir() else p.name
        if p.name in MANIFEST_NAMES:
            manifest_files.append(rel)

        # Redact any embedded secret values before pattern processing
        txt = redact_secrets(raw)

        # Tech stack
        if p.name in MANIFEST_NAMES or p.suffix.lower() in {".yml", ".yaml", ".conf", ".json", ".toml", ".xml", ".gradle", ".kts"}:
            for layer, tech, rx in TECH_PATTERNS:
                if rx.search(txt) or rx.search(p.name):
                    tech_hits[(layer, tech)].add(rel)

        # Integrations & Cloud
        for group, name, note, rx in INTEGRATION_PATTERNS:
            if rx.search(txt):
                integration_hits[(group, name, note)].add(rel)

        # PII signals (focus on code/schema/doc files, skip huge lockfiles)
        if p.name not in {"package-lock.json", "yarn.lock", "pnpm-lock.yaml"}:
            for cat, label, rx in PII_PATTERNS:
                hits = rx.findall(txt)
                if hits:
                    bucket = pii_hits[(cat, label)]
                    for h in hits[:15]:
                        bucket["matches"].add(str(h).lower())
                    bucket["files"].add(rel)

        # Modules / Entities / Tables
        ext = p.suffix.lower()
        if ext == ".sql":
            for m in SQL_TABLE_RE.finditer(txt):
                tbl = m.group(1)
                sql_tables.setdefault(tbl, rel)
        elif ext == ".prisma":
            for m in PRISMA_MODEL_RE.finditer(txt):
                entities.setdefault(m.group(1), rel)
        elif ext in {".java", ".kt"}:
            for m in JAVA_ENTITY_RE.finditer(txt):
                entities.setdefault(m.group(1), rel)
            for m in CONTROLLER_RE.finditer(txt):
                cname = m.group(1) or m.group(2)
                if cname:
                    controllers.setdefault(cname, rel)
        elif ext == ".md" and len(doc_headings) < 60:
            for m in MD_HEADING_RE.finditer(txt):
                title = m.group(1).strip()
                if title and not title.startswith("["):
                    doc_headings.append({"file": rel, "heading": title})

    # Derive suggested platform types
    layers_present = {layer for (layer, _tech) in tech_hits}
    platforms: list[str] = []
    if "Frontend" in layers_present:
        platforms.append("Web Application")
    if "Backend" in layers_present:
        platforms.append("Backend REST API")
    if "Mobile" in layers_present:
        platforms.append("Mobile Application (iOS/Android)")
    if not platforms and sql_tables:
        platforms.append("Hệ thống Phần mềm & Cơ sở dữ liệu")

    has_foreign_cloud = any(g in ("Cloud Nước ngoài", "AI / LLM API", "Email / SMS Quốc tế", "Push / Analytics / Log") for (g, _, _) in integration_hits)
    has_einvoice_or_ca = any(g in ("Hóa đơn điện tử VN", "Giao dịch ĐT / Chữ ký số") for (g, _, _) in integration_hits)
    has_sensitive_pii = any(cat == "sensitive" for (cat, _) in pii_hits)
    has_children_pii = any(cat == "children" for (cat, _) in pii_hits)
    has_basic_pii = any(cat == "basic" for (cat, _) in pii_hits)

    return {
        "target": str(target),
        "scannedFiles": scanned_files,
        "skippedSecretFiles": skipped_secret_files,
        "manifestFiles": sorted(manifest_files)[:25],
        "suggestedPlatforms": platforms,
        "techStack": [
            {"layer": layer, "technology": tech, "evidenceFiles": sorted(files)[:5]}
            for (layer, tech), files in sorted(tech_hits.items())
        ],
        "integrations": [
            {"group": grp, "service": svc, "contractImpact": note, "evidenceFiles": sorted(files)[:5]}
            for (grp, svc, note), files in sorted(integration_hits.items())
        ],
        "discoveredModules": {
            "sqlTables": [{"name": k, "file": v} for k, v in sorted(sql_tables.items())[:80]],
            "entities": [{"name": k, "file": v} for k, v in sorted(entities.items())[:80]],
            "controllers": [{"name": k, "file": v} for k, v in sorted(controllers.items())[:80]],
            "docHeadings": doc_headings[:40],
        },
        "personalDataSignals": [
            {
                "category": cat,
                "label": label,
                "matchedFields": sorted(info["matches"])[:10],
                "fileCount": len(info["files"]),
                "sampleFiles": sorted(info["files"])[:4],
            }
            for (cat, label), info in sorted(pii_hits.items())
        ],
        "contractFlagsHint": {
            "usesPersonalData": has_basic_pii or has_sensitive_pii or has_children_pii,
            "hasSensitivePersonalData": has_sensitive_pii,
            "childrenDataInvolved": has_children_pii,
            "possibleCrossBorderCloud": has_foreign_cloud,
            "eInvoiceOrETransactionCompliance": has_einvoice_or_ca,
        },
    }


def render_markdown(report: dict[str, Any]) -> str:
    flags = report["contractFlagsHint"]
    has_pii_lbl = "Có" if flags["usesPersonalData"] else "Chưa thấy"
    has_sens_lbl = "Có" if flags["hasSensitivePersonalData"] else "Chưa thấy"
    has_child_lbl = "Có" if flags["childrenDataInvolved"] else "Chưa thấy"
    has_cb_lbl = "Có tín hiệu — CẦN XÁC MINH REGION" if flags["possibleCrossBorderCloud"] else "Chưa thấy"
    has_etx_lbl = "Có" if flags["eInvoiceOrETransactionCompliance"] else "Chưa thấy"
    signals_summary = (
        f"DLCN={has_pii_lbl} | Nhạy cảm={has_sens_lbl} | Trẻ em Đ24={has_child_lbl} "
        f"| Cloud/API nước ngoài={has_cb_lbl} | HĐĐT/GDĐT={has_etx_lbl}"
    )
    lines = [
        "# Phiếu Khảo sát Phạm vi Kỹ thuật & Bằng chứng Dự án (`VERIFIED_IN_PROJECT`)",
        "",
        f"- **Nguồn quét (chỉ đọc):** `{report['target']}`",
        f"- **Số tệp đã quét:** `{report['scannedFiles']}` (đã tự động bỏ qua `{report['skippedSecretFiles']}` tệp cấu hình nhạy cảm)",
        f"- **Nền tảng gợi ý:** {', '.join(report['suggestedPlatforms']) or 'Chưa xác định rõ — cần xác nhận'}",
        f"- **Tín hiệu pháp lý phát hiện:** {signals_summary}",
        "",
        "## 1. Ngăn xếp Công nghệ Phát hiện (`VERIFIED_IN_PROJECT`)",
        "",
    ]
    if not report["techStack"]:
        lines.append("_Không phát hiện manifest công nghệ rõ ràng (thư mục có thể chỉ chứa tài liệu SRS/báo giá)._")
    else:
        lines.append("| Lớp | Công nghệ | Tệp bằng chứng |")
        lines.append("|---|---|---|")
        for item in report["techStack"]:
            evs = ", ".join(f"`{f}`" for f in item["evidenceFiles"][:3])
            lines.append(f"| {item['layer']} | **{item['technology']}** | {evs} |")

    lines += ["", "## 2. Tích hợp Bên thứ ba & Hạ tầng Cloud/DC (`VERIFIED_IN_PROJECT`)", ""]
    if not report["integrations"]:
        lines.append("_Chưa phát hiện tích hợp bên thứ ba rõ ràng trong mã nguồn (vẫn cần hỏi xác nhận Bên A/B)._")
    else:
        lines.append("| Nhóm | Dịch vụ / Tích hợp | Tác động điều khoản Hợp đồng | Tệp bằng chứng |")
        lines.append("|---|---|---|---|")
        for item in report["integrations"]:
            evs = ", ".join(f"`{f}`" for f in item["evidenceFiles"][:3])
            lines.append(f"| {item['group']} | **{item['service']}** | {item['contractImpact']} | {evs} |")

    lines += ["", "## 3. Phân hệ / Bảng CSDL / Thực thể Nghiệp vụ (`VERIFIED_IN_PROJECT`)", ""]
    mods = report["discoveredModules"]
    lines.append(f"- **Bảng SQL phát hiện ({len(mods['sqlTables'])}):** " + (", ".join(f"`{x['name']}`" for x in mods["sqlTables"][:25]) or "_Không có_"))
    lines.append(f"- **Entity/Model phát hiện ({len(mods['entities'])}):** " + (", ".join(f"`{x['name']}`" for x in mods["entities"][:25]) or "_Không có_"))
    lines.append(f"- **Controller/API phát hiện ({len(mods['controllers'])}):** " + (", ".join(f"`{x['name']}`" for x in mods["controllers"][:25]) or "_Không có_"))
    if mods["docHeadings"]:
        lines.append(f"- **Đề mục tài liệu SRS/Markdown ({len(mods['docHeadings'])}):** " + "; ".join(f"`{h['heading']}`" for h in mods["docHeadings"][:12]))

    lines += ["", "## 4. Tín hiệu Dữ liệu Cá nhân (`Luật 91/2025/QH15` & `NĐ 356/2025/NĐ-CP`)", ""]
    if not report["personalDataSignals"]:
        lines.append("_Chưa phát hiện trường dữ liệu cá nhân rõ ràng._")
    else:
        lines.append("| Nhóm | Quy định liên quan | Trường khớp mẫu | Số tệp |")
        lines.append("|---|---|---|---:|")
        for item in report["personalDataSignals"]:
            fields = ", ".join(f"`{m}`" for m in item["matchedFields"][:6])
            lines.append(f"| `{item['category']}` | {item['label']} | {fields} | {item['fileCount']} |")

    lines += [
        "",
        "## 5. Các mục CHƯA RÕ — Bắt buộc Hỏi Xác nhận Người dùng (`UNKNOWN`)",
        "",
        "1. Chế độ pháp lý (`commercial` / `civil` / `public_budget`), mô hình giá (`fixed_price` / `tm_with_cap`) và vị thế đàm phán (`balanced` / `client_favorable` / `vendor_favorable`).",
        "2. Thông tin định danh Bên A và Bên B (tên đầy đủ, MST/CCCD, ĐKKD, địa chỉ, người đại diện ký, Giấy ủy quyền nếu có, tài khoản ngân hàng).",
        "3. Phân tách giá từng phân hệ phần mềm (`KCT GTGT`) và hạng mục hạ tầng chịu thuế (`8%` / `10%`), danh mục loại trừ, tiến độ & lịch thanh toán.",
        "4. Xác nhận thực tế vị trí máy chủ (100% tại Việt Nam hay chuyển xuyên biên giới cần DPA 07 điều khoản & DTIA Cục A05), thời hạn bảo hành/SLA và cơ quan giải quyết tranh chấp (**Tòa án** hay **VIAC**).",
        "",
        "> _Ghi chú an toàn: Script chỉ đọc mã nguồn, tự động bỏ qua tệp `.env` và che giấu mọi giá trị mật khẩu/API key._",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Read-only project scope scanner for Vietnamese software development contracts."
    )
    parser.add_argument("target", help="Path to repository, directory, SRS folder, or file")
    parser.add_argument("--out", help="Write Markdown report to file")
    parser.add_argument("--json", dest="json_out", help="Write JSON report to file")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    if not target.exists():
        print(f"[ERROR] Target not found: {target}", file=sys.stderr)
        return 1

    report = scan_project(target)
    md = render_markdown(report)

    if args.out:
        out_path = Path(args.out).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(md, encoding="utf-8")
        print(f"[OK] Wrote scope scan Markdown report: {out_path}")
    else:
        print(md)

    if args.json_out:
        json_path = Path(args.json_out).resolve()
        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[OK] Wrote scope scan JSON report: {json_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
