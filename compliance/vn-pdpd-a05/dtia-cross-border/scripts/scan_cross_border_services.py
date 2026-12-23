#!/usr/bin/env python3
"""
Read-only scanner for detecting foreign Cloud, SaaS, AI, Analytics, Email,
Payment, and Observability integrations that may trigger a Cross-Border
Personal Data Transfer Impact Assessment (DTIA — Mẫu 01a/09) under
Vietnam Law 91/2025/QH15 (Article 20) and Decree 356/2025/NĐ-CP.

Pure Python 3 standard library. Never prints secret values or credentials.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SKIP_DIRS = {
    ".git",
    "node_modules",
    "dist",
    "build",
    "target",
    ".next",
    ".nuxt",
    ".venv",
    "venv",
    "__pycache__",
    "vendor",
    ".idea",
    ".vscode",
    "coverage",
    "out",
}

SCAN_EXTENSIONS = {
    ".json",
    ".xml",
    ".gradle",
    ".kts",
    ".txt",
    ".toml",
    ".yml",
    ".yaml",
    ".properties",
    ".conf",
    ".env",
    ".example",
    ".sample",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".mjs",
    ".cjs",
    ".java",
    ".kt",
    ".py",
    ".go",
    ".php",
    ".rb",
    ".cs",
    ".html",
    ".vue",
    ".svelte",
}

SPECIAL_FILENAMES = {
    "Dockerfile",
    "docker-compose.yml",
    "docker-compose.yaml",
    "requirements.txt",
    "pyproject.toml",
    "package.json",
    "pom.xml",
    "build.gradle",
    "go.mod",
    "composer.json",
}

MAX_FILE_BYTES = 1_500_000


@dataclass(frozen=True)
class ServiceRule:
    service_id: str
    provider: str
    category: str
    typical_region: str
    pii_risk: str
    exemption_note: str
    patterns: tuple[re.Pattern[str], ...]


def _compile(*exprs: str) -> tuple[re.Pattern[str], ...]:
    return tuple(re.compile(e, re.IGNORECASE) for e in exprs)


RULES: tuple[ServiceRule, ...] = (
    ServiceRule(
        "aws",
        "Amazon Web Services (AWS — S3/SES/CloudFront/Cognito/RDS)",
        "Cloud Infrastructure & Storage",
        "Singapore (ap-southeast-1) / US / Global",
        "Cao — Kiểm tra vùng máy chủ & loại file/email lưu trữ",
        "Cần lập DTIA nếu lưu DLCN khách hàng/học sinh hoặc gửi email qua SES ngoài VN",
        _compile(
            r"amazonaws\.com",
            r"aws-sdk",
            r"@aws-sdk/",
            r"software\.amazon\.awssdk",
            r"\bboto3\b",
            r"\bAWS_ACCESS_KEY_ID\b",
            r"\bAWS_S3_BUCKET\b",
            r"cloudfront\.net",
        ),
    ),
    ServiceRule(
        "firebase_fcm",
        "Google Firebase (FCM Push / Auth / Firestore / Storage)",
        "Mobile Push & Cloud Backend",
        "US / Singapore / Global",
        "Cao — FCM payload & Auth chứa định danh người dùng/thiết bị",
        "Cần lập DTIA nếu gửi thông báo chứa PII hoặc lưu tài khoản người dùng trên Firebase",
        _compile(
            r"firebase-admin",
            r"firebaseio\.com",
            r"fcm\.googleapis\.com",
            r"firebasestorage\.googleapis\.com",
            r"\bfirebase\b[\"']\s*:",
            r"com\.google\.firebase",
            r"FIREBASE_PROJECT_ID",
        ),
    ),
    ServiceRule(
        "gcp",
        "Google Cloud Platform (GCS / Maps / OAuth / Workspace API)",
        "Cloud & API Services",
        "US / Singapore (asia-southeast1) / Global",
        "Cao — Kiểm tra dữ liệu vị trí (GPS = nhạy cảm Điều 4.8) & lưu trữ file",
        "Miễn trừ K6 Điều 20 chỉ áp dụng nếu chỉ lưu hồ sơ nhân viên nội bộ",
        _compile(
            r"storage\.googleapis\.com",
            r"maps\.googleapis\.com",
            r"accounts\.google\.com",
            r"@google-cloud/",
            r"com\.google\.cloud",
            r"GOOGLE_APPLICATION_CREDENTIALS",
        ),
    ),
    ServiceRule(
        "azure",
        "Microsoft Azure (Blob / AD / Cognitive / OpenAI)",
        "Cloud Infrastructure",
        "Singapore (Southeast Asia) / US / Global",
        "Cao — Kiểm tra vùng triển khai & phạm vi khách hàng vs nhân viên",
        "Miễn trừ K6 Điều 20 chỉ áp dụng nếu chỉ lưu hồ sơ nhân viên nội bộ",
        _compile(
            r"blob\.core\.windows\.net",
            r"azure\.com",
            r"@azure/",
            r"com\.azure",
            r"AZURE_STORAGE_",
        ),
    ),
    ServiceRule(
        "cloudflare",
        "Cloudflare (CDN / WAF / R2 / Turnstile / Workers)",
        "Edge Network & Storage",
        "Global Anycast Edge",
        "Trung bình–Cao (IP/Header qua Edge; Cao nếu dùng R2/KV lưu ảnh/tệp DLCN)",
        "Kiểm tra xem R2/Images có lưu ảnh cá nhân, ảnh CCCD hay hồ sơ khách hàng không",
        _compile(
            r"r2\.cloudflarestorage\.com",
            r"challenges\.cloudflare\.com",
            r"imagedelivery\.net",
            r"CLOUDFLARE_API_TOKEN",
            r"CLOUDFLARE_R2_",
        ),
    ),
    ServiceRule(
        "openai",
        "OpenAI API (ChatGPT / Embeddings / Vision)",
        "External AI / LLM API",
        "United States",
        "Cao — Nguy cơ gửi PII/dữ liệu nhạy cảm trong prompt",
        "Cần lập DTIA nếu truyền dữ liệu định danh người dùng; tắt data training trên API",
        _compile(
            r"api\.openai\.com",
            r"[\"']openai[\"']\s*:",
            r"OPENAI_API_KEY",
            r"from\s+openai\s+import",
        ),
    ),
    ServiceRule(
        "anthropic_gemini",
        "Anthropic Claude / Google Gemini AI API",
        "External AI / LLM API",
        "United States / Global",
        "Cao — Nguy cơ gửi PII trong prompt/tài liệu đính kèm",
        "Cần lập DTIA nếu truyền dữ liệu cá nhân nhận diện được người dùng",
        _compile(
            r"api\.anthropic\.com",
            r"generativelanguage\.googleapis\.com",
            r"@anthropic-ai/sdk",
            r"@google/generative-ai",
            r"ANTHROPIC_API_KEY",
            r"GEMINI_API_KEY",
        ),
    ),
    ServiceRule(
        "email_transactional",
        "Dịch vụ Email nước ngoài (SendGrid / Mailgun / Resend / Postmark / Gmail SMTP)",
        "Transactional Email",
        "United States / EU",
        "Trung bình–Cao (Email, họ tên, mã OTP, thông báo biên lai/học phí)",
        "Cần lập DTIA khi gửi email định danh khách hàng/phụ huynh qua máy chủ nước ngoài",
        _compile(
            r"api\.sendgrid\.com",
            r"@sendgrid/mail",
            r"SENDGRID_API_KEY",
            r"api\.mailgun\.net",
            r"MAILGUN_API_KEY",
            r"api\.resend\.com",
            r"RESEND_API_KEY",
            r"api\.postmarkapp\.com",
            r"smtp\.gmail\.com",
        ),
    ),
    ServiceRule(
        "observability",
        "Giám sát lỗi & Log nước ngoài (Sentry / Datadog / New Relic / LogRocket)",
        "Observability & APM",
        "United States / EU",
        "Cao nếu không bật PII scrubbing (rò rỉ IP, email, body request)",
        "Khuyến nghị cấu hình lọc PII tại nguồn và đánh giá DTIA nếu còn định danh người dùng",
        _compile(
            r"@sentry/",
            r"sentry-sdk",
            r"io\.sentry",
            r"SENTRY_DSN",
            r"ingest\.sentry\.io",
            r"datadoghq\.com",
            r"DD_API_KEY",
            r"newrelic",
            r"logrocket",
        ),
    ),
    ServiceRule(
        "analytics_ads",
        "Phân tích hành vi & Quảng cáo (Google Analytics / GTM / Meta Pixel / Mixpanel / PostHog)",
        "Analytics & Tracking",
        "United States / Global",
        "Cao — Theo dõi hành vi trực tuyến thuộc DLCN nhạy cảm (Điều 4.11 NĐ 356)",
        "Bắt buộc xin đồng ý rõ ràng (cookie consent) và xem xét DTIA nếu định danh người dùng",
        _compile(
            r"googletagmanager\.com",
            r"google-analytics\.com",
            r"connect\.facebook\.net",
            r"fbq\s*\(",
            r"mixpanel",
            r"posthog",
            r"amplitude",
            r"hotjar",
        ),
    ),
    ServiceRule(
        "payments_intl",
        "Cổng thanh toán quốc tế (Stripe / PayPal)",
        "International Payments",
        "United States / Singapore / Global",
        "Cao — Thông tin tài chính/giao dịch là DLCN nhạy cảm (Điều 4.10)",
        "Cần lập DTIA nếu xử lý giao dịch của chủ thể dữ liệu tại Việt Nam",
        _compile(
            r"api\.stripe\.com",
            r"[\"']stripe[\"']\s*:",
            r"STRIPE_SECRET_KEY",
            r"api-m\.paypal\.com",
            r"PAYPAL_CLIENT_ID",
        ),
    ),
    ServiceRule(
        "media_comms",
        "Lưu trữ Media & Truyền thông quốc tế (Cloudinary / Twilio / Agora / Zoom)",
        "Media CDN & Real-time Comms",
        "United States / Singapore / Global",
        "Cao — Ảnh chân dung/CCCD, SĐT, giọng nói/video (Điều 4.5, 4.9)",
        "Cần lập DTIA khi lưu ảnh/video hoặc gửi SMS/OTP người dùng qua hạ tầng nước ngoài",
        _compile(
            r"api\.cloudinary\.com",
            r"res\.cloudinary\.com",
            r"CLOUDINARY_URL",
            r"api\.twilio\.com",
            r"TWILIO_ACCOUNT_SID",
            r"agora\.io",
            r"api\.zoom\.us",
        ),
    ),
    ServiceRule(
        "paas_baas",
        "Nền tảng Cloud PaaS / DB quốc tế (Supabase / Vercel / MongoDB Atlas / Heroku / Render)",
        "Cloud Hosting & Managed DB",
        "Singapore / US / EU",
        "Cao — Lưu trữ trực tiếp cơ sở dữ liệu ứng dụng ở nước ngoài",
        "Bắt buộc lập DTIA (và rà soát quy định lưu trữ dữ liệu tại VN theo Luật ANM nếu thuộc diện)",
        _compile(
            r"supabase\.co",
            r"@supabase/supabase-js",
            r"mongodb\.net",
            r"vercel\.app",
            r"herokuapp\.com",
            r"onrender\.com",
        ),
    ),
    ServiceRule(
        "messaging_webhooks",
        "Kênh nhắn tin / cảnh báo quốc tế (Telegram / Slack / Discord)",
        "Messaging & Ops Alerts",
        "Global / United States / EU",
        "Trung bình — Rủi ro nếu bot/webhook đẩy thông tin khách hàng/đơn hàng chứa PII",
        "Nếu chỉ dùng nội bộ nhân sự cho cảnh báo kỹ thuật không chứa PII khách hàng → xem xét miễn trừ",
        _compile(
            r"api\.telegram\.org",
            r"hooks\.slack\.com",
            r"discord\.com/api/webhooks",
        ),
    ),
)


def should_scan(path: Path) -> bool:
    if path.name in SPECIAL_FILENAMES:
        return True
    if path.name.startswith(".env"):
        return True
    return path.suffix.lower() in SCAN_EXTENSIONS


def sanitize_evidence(line: str, matched_token: str) -> str:
    """Return a safe evidence snippet without leaking secrets, env values, or service account emails."""
    stripped = line.strip()
    if "=" in stripped and not stripped.startswith("http"):
        key_part = stripped.split("=", 1)[0].strip()
        if any(k in key_part.upper() for k in ("KEY", "SECRET", "TOKEN", "PASS", "CREDENTIAL", "DSN", "URL")):
            return f"{key_part}=<REDACTED>"
    if re.search(r'"(?:client_email|private_key|private_key_id|client_id|api_key|secret)"\s*:', stripped, re.IGNORECASE):
        key_match = re.match(r'"([^"]+)"', stripped)
        key_name = key_match.group(1) if key_match else "credential"
        return f'"{key_name}": "<REDACTED>"'
    redacted = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "<REDACTED_EMAIL>", stripped)
    redacted = re.sub(r"([A-Za-z0-9_\-]{24,})", "<REDACTED_TOKEN>", redacted)
    if len(redacted) > 120:
        return f"... {matched_token} ..."
    return redacted


def scan_repo(root: Path) -> dict[str, Any]:
    findings: dict[str, list[dict[str, Any]]] = defaultdict(list)
    files_scanned = 0

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fname in filenames:
            fpath = Path(dirpath) / fname
            if not should_scan(fpath):
                continue
            try:
                if fpath.stat().st_size > MAX_FILE_BYTES:
                    continue
                content = fpath.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue

            files_scanned += 1
            rel_path = str(fpath.relative_to(root))

            for rule in RULES:
                matched_lines: list[tuple[int, str, str]] = []
                for idx, line in enumerate(content.splitlines(), start=1):
                    for pat in rule.patterns:
                        m = pat.search(line)
                        if m:
                            matched_lines.append((idx, m.group(0), sanitize_evidence(line, m.group(0))))
                            break
                    if len(matched_lines) >= 3:
                        break
                if matched_lines:
                    findings[rule.service_id].append(
                        {
                            "file": rel_path,
                            "matches": [
                                {"line": ln, "indicator": tok, "snippet": snip}
                                for ln, tok, snip in matched_lines
                            ],
                        }
                    )

    rule_map = {r.service_id: r for r in RULES}
    services_summary = []
    for sid, file_hits in sorted(findings.items(), key=lambda kv: len(kv[1]), reverse=True):
        rule = rule_map[sid]
        services_summary.append(
            {
                "serviceId": sid,
                "provider": rule.provider,
                "category": rule.category,
                "typicalRegion": rule.typical_region,
                "piiRisk": rule.pii_risk,
                "exemptionNote": rule.exemption_note,
                "fileCount": len(file_hits),
                "evidence": file_hits[:10],
            }
        )

    return {
        "scannedPath": str(root),
        "filesScanned": files_scanned,
        "detectedServiceCount": len(services_summary),
        "services": services_summary,
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Báo cáo Quét Dịch vụ Cloud / SaaS / API Nước ngoài (Đầu vào DTIA — Cục A05)",
        "",
        f"- **Thư mục quét:** `{report['scannedPath']}`",
        f"- **Số tệp đã kiểm tra:** `{report['filesScanned']}`",
        f"- **Số nhóm dịch vụ nước ngoài phát hiện:** `{report['detectedServiceCount']}`",
        "",
        "> **Lưu ý:** Kết quả chỉ mang tính phát hiện dấu hiệu kỹ thuật (không chứa mật khẩu/API key). Cần xác minh thực tế dịch vụ nào đang bật trên môi trường Production và đối chiếu miễn trừ **Khoản 6 Điều 20 Luật 91/2025/QH15** trước khi đưa vào `Mẫu số 09`.",
        "",
    ]

    if not report["services"]:
        lines.append("Không phát hiện dấu hiệu tích hợp Cloud/SaaS/API nước ngoài trong mã nguồn đã quét.")
        lines.append("")
        lines.append("*Lưu ý: Vẫn cần phỏng vấn thủ công bộ phận vận hành/IT về các SaaS không nằm trong code (Google Workspace, Microsoft 365, CRM, Email Marketing, công cụ AI).*")
        return "\n".join(lines) + "\n"

    lines.extend(
        [
            "## 1. Bảng tổng hợp dịch vụ phát hiện",
            "",
            "| # | Nhà cung cấp / Dịch vụ | Nhóm | Vùng máy chủ phổ biến | Số tệp | Đánh giá rủi ro & DTIA |",
            "|---|---|---|---|---:|---|",
        ]
    )
    for idx, svc in enumerate(report["services"], start=1):
        lines.append(
            f"| {idx} | **{svc['provider']}** | {svc['category']} | {svc['typicalRegion']} | {svc['fileCount']} | {svc['piiRisk']} |"
        )

    lines.extend(["", "## 2. Chi tiết bằng chứng kỹ thuật & Ghi chú miễn trừ"])
    for idx, svc in enumerate(report["services"], start=1):
        lines.append("")
        lines.append(f"### 2.{idx}. {svc['provider']}")
        lines.append(f"- **Nhóm:** {svc['category']}")
        lines.append(f"- **Vùng máy chủ tham chiếu:** {svc['typicalRegion']}")
        lines.append(f"- **Lưu ý pháp lý / Miễn trừ:** {svc['exemptionNote']}")
        lines.append("- **Vị trí phát hiện (tối đa 10 tệp tiêu biểu):**")
        for ev in svc["evidence"]:
            first = ev["matches"][0]
            lines.append(f"  - `{ev['file']}:{first['line']}` — dấu hiệu `{first['indicator']}` (`{first['snippet']}`)")

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Scan repository configs/dependencies/source for foreign Cloud/SaaS/AI services (DTIA pre-audit)."
    )
    parser.add_argument("target", help="Path to repository or config directory to scan (read-only)")
    parser.add_argument("--out", help="Write Markdown report to this file")
    parser.add_argument("--json", dest="json_out", help="Write JSON report to this file")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    if not target.exists():
        print(f"[ERROR] Target path does not exist: {target}", file=sys.stderr)
        return 1

    report = scan_repo(target)
    md = render_markdown(report)

    if args.out:
        out_path = Path(args.out).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(md, encoding="utf-8")
        print(f"[OK] Markdown report written to {out_path}")
    else:
        print(md)

    if args.json_out:
        json_path = Path(args.json_out).resolve()
        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[OK] JSON report written to {json_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
