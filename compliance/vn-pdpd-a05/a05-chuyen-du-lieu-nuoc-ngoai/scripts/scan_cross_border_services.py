#!/usr/bin/env python3
"""
Read-only scanner for detecting foreign Cloud, SaaS, AI, Analytics, Push, Email,
Payment, Auth, CRM, and Observability integrations that may trigger a Cross-Border
Personal Data Transfer Impact Assessment (DTIA — Mẫu 01a/09) under:
  - Law on Personal Data Protection No. 91/2025/QH15 (Article 20)
  - Decree No. 356/2025/NĐ-CP (Articles 4, 17, 18)
  - Decree No. 330/2026/NĐ-CP (Article 56 sanctions)

Pure Python 3 standard library. Preserves safe env variable names while redacting
secrets in ENV, YAML, JSON credentials, and connection URIs.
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
    ".git", "node_modules", "dist", "build", "target", ".next", ".nuxt",
    ".venv", "venv", "__pycache__", "vendor", ".idea", ".vscode", "coverage", "out",
}

SCAN_EXTENSIONS = {
    ".json", ".xml", ".gradle", ".kts", ".txt", ".toml", ".yml", ".yaml",
    ".properties", ".conf", ".env", ".example", ".sample", ".plist",
    ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".java", ".kt", ".py",
    ".go", ".php", ".rb", ".cs", ".dart", ".swift", ".html", ".vue", ".svelte",
}

SPECIAL_FILENAMES = {
    "Dockerfile", "docker-compose.yml", "docker-compose.yaml",
    "requirements.txt", "pyproject.toml", "package.json", "pom.xml",
    "build.gradle", "go.mod", "composer.json", "pubspec.yaml", "Podfile",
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
        "aws", "Amazon Web Services (AWS — S3/SES/CloudFront/Cognito/RDS)",
        "Cloud Infrastructure & Storage", "Singapore (ap-southeast-1) / US / Global",
        "Cao — Kiểm tra vùng máy chủ & loại file/email lưu trữ",
        "Bắt buộc lập DTIA nếu lưu DLCN khách hàng/học sinh hoặc gửi email qua SES ngoài VN (SME KHÔNG miễn Đ20)",
        _compile(r"amazonaws\.com", r"aws-sdk", r"@aws-sdk/", r"software\.amazon\.awssdk", r"\bboto3\b", r"\bAWS_ACCESS_KEY_ID\b", r"\bAWS_S3_BUCKET\b", r"cloudfront\.net"),
    ),
    ServiceRule(
        "firebase_fcm", "Google Firebase (FCM Push / Auth / Firestore / Crashlytics)",
        "Mobile Push & Cloud Backend", "US / Singapore / Global",
        "Cao — FCM payload, Crashlytics & Auth chứa định danh người dùng/thiết bị (Điểm l K1 Điều 4)",
        "Cần lập DTIA nếu gửi thông báo chứa PII, dùng Firebase Auth hoặc Crashlytics thu thập định danh người dùng",
        _compile(r"firebase-admin", r"firebaseio\.com", r"fcm\.googleapis\.com", r"firebasestorage\.googleapis\.com", r"\bfirebase\b[\"']\s*:", r"com\.google\.firebase", r"FIREBASE_PROJECT_ID", r"crashlytics"),
    ),
    ServiceRule(
        "apple_apns_onesignal", "Apple APNs / OneSignal (Mobile & Web Push)",
        "Mobile & Web Push Notifications", "United States / Global",
        "Cao — Device token & nội dung thông báo đẩy có thể chứa PII người dùng",
        "Giảm thiểu bằng cách không đưa họ tên/số tiền/CCCD vào payload push; đánh giá DTIA nếu còn định danh cá nhân",
        _compile(r"api\.push\.apple\.com", r"api\.sandbox\.push\.apple\.com", r"onesignal\.com", r"onesignal-node", r"ONESIGNAL_API_KEY"),
    ),
    ServiceRule(
        "gcp", "Google Cloud Platform (GCS / Maps / OAuth / reCAPTCHA)",
        "Cloud & API Services", "US / Singapore (asia-southeast1) / Global",
        "Cao — Kiểm tra dữ liệu vị trí GPS (Điểm h K1 Điều 4 NĐ 356) & lưu trữ file",
        "Miễn trừ K6 Điều 20 chỉ áp dụng nếu CHỈ lưu hồ sơ nhân viên nội bộ (employee_cloud)",
        _compile(r"storage\.googleapis\.com", r"maps\.googleapis\.com", r"accounts\.google\.com", r"google\.com/recaptcha", r"@google-cloud/", r"com\.google\.cloud", r"GOOGLE_APPLICATION_CREDENTIALS"),
    ),
    ServiceRule(
        "azure", "Microsoft Azure (Blob / AD / Cognitive / OpenAI)",
        "Cloud Infrastructure", "Singapore (Southeast Asia) / US / Global",
        "Cao — Kiểm tra vùng triển khai & phạm vi khách hàng vs nhân viên",
        "Miễn trừ K6 Điều 20 chỉ áp dụng nếu chỉ lưu hồ sơ nhân viên nội bộ",
        _compile(r"blob\.core\.windows\.net", r"azure\.com", r"@azure/", r"com\.azure", r"AZURE_STORAGE_"),
    ),
    ServiceRule(
        "cloudflare_captcha", "Cloudflare (CDN / WAF / R2 / Turnstile) & hCaptcha",
        "Edge Network & Anti-Bot", "Global Anycast Edge",
        "Trung bình–Cao (IP/Header qua Edge; Cao nếu dùng R2/Images lưu ảnh CCCD — Điểm i K1 Đ4)",
        "Kiểm tra xem R2/Images có lưu ảnh cá nhân, ảnh CCCD hay hồ sơ khách hàng không",
        _compile(r"r2\.cloudflarestorage\.com", r"challenges\.cloudflare\.com", r"imagedelivery\.net", r"CLOUDFLARE_API_TOKEN", r"CLOUDFLARE_R2_", r"hcaptcha\.com"),
    ),
    ServiceRule(
        "ai_llm_apis", "External AI / LLM APIs (OpenAI / Anthropic / Gemini / DeepSeek / Groq)",
        "External AI / LLM API (Điều 29 Luật 91)", "United States / Global",
        "Cao — Nguy cơ truyền PII trong prompt/tài liệu & áp dụng thêm Điều 29 Luật 91 về AI",
        "Bắt buộc lập DTIA nếu truyền dữ liệu định danh người dùng; tắt huấn luyện từ dữ liệu API & ẩn danh trước khi gọi",
        _compile(
            r"api\.openai\.com", r"[\"']openai[\"']\s*:", r"OPENAI_API_KEY", r"from\s+openai\s+import",
            r"api\.anthropic\.com", r"generativelanguage\.googleapis\.com", r"@anthropic-ai/sdk", r"@google/generative-ai",
            r"ANTHROPIC_API_KEY", r"GEMINI_API_KEY", r"api\.deepseek\.com", r"DEEPSEEK_API_KEY", r"api\.groq\.com", r"GROQ_API_KEY",
        ),
    ),
    ServiceRule(
        "email_transactional", "Dịch vụ Email nước ngoài (SendGrid / Mailgun / Resend / Postmark / Gmail SMTP)",
        "Transactional Email", "United States / EU",
        "Trung bình–Cao (Email, họ tên, mã OTP, thông báo giao dịch)",
        "Cần lập DTIA khi gửi email định danh khách hàng/phụ huynh qua máy chủ nước ngoài",
        _compile(r"api\.sendgrid\.com", r"@sendgrid/mail", r"SENDGRID_API_KEY", r"api\.mailgun\.net", r"MAILGUN_API_KEY", r"api\.resend\.com", r"RESEND_API_KEY", r"api\.postmarkapp\.com", r"smtp\.gmail\.com"),
    ),
    ServiceRule(
        "observability", "Giám sát lỗi & Log nước ngoài (Sentry / Datadog / New Relic / LogRocket)",
        "Observability & APM", "United States / EU",
        "Cao nếu không bật PII scrubbing (rò rỉ IP, email, payload HTTP — Điểm l K1 Điều 4)",
        "Bật lọc PII tại nguồn và đánh giá DTIA nếu còn truyền định danh người dùng",
        _compile(r"@sentry/", r"sentry-sdk", r"io\.sentry", r"SENTRY_DSN", r"ingest\.sentry\.io", r"datadoghq\.com", r"DD_API_KEY", r"newrelic", r"logrocket"),
    ),
    ServiceRule(
        "analytics_ads", "Phân tích hành vi & Quảng cáo (GA4 / GTM / Meta Pixel / TikTok Pixel / Mixpanel / PostHog)",
        "Analytics & Tracking", "United States / Singapore / Global",
        "Cao — Theo dõi hành vi trực tuyến thuộc DLCN nhạy cảm (Điểm l Khoản 1 Điều 4 NĐ 356)",
        "Bắt buộc xin đồng ý tách mục đích (Điều 9 Luật 91 & Điều 6 NĐ 356) và đánh giá DTIA nếu định danh người dùng",
        _compile(r"googletagmanager\.com", r"google-analytics\.com", r"connect\.facebook\.net", r"fbq\s*\(", r"analytics\.tiktok\.com", r"ttq\.", r"mixpanel", r"posthog", r"amplitude", r"hotjar"),
    ),
    ServiceRule(
        "auth_identity_saas", "Nền tảng Xác thực nước ngoài (Auth0 / Clerk / Okta)",
        "Identity & Auth SaaS", "United States / EU / Global",
        "Cao — Lưu trực tiếp danh tính, email, SĐT, phiên đăng nhập toàn bộ người dùng ở nước ngoài",
        "Bắt buộc lập DTIA (và xác minh DPA đủ 07 điều khoản Điều 17 NĐ 356)",
        _compile(r"\.auth0\.com", r"@auth0/", r"AUTH0_DOMAIN", r"clerk\.dev", r"clerk\.accounts\.dev", r"@clerk/", r"CLERK_SECRET_KEY", r"\.okta\.com"),
    ),
    ServiceRule(
        "crm_support_saas", "CRM & CSKH nước ngoài (HubSpot / Zendesk / Intercom / Salesforce)",
        "CRM & Customer Support", "United States / EU / Global",
        "Cao — Lưu trữ trực tiếp thông tin liên hệ, lịch sử hỗ trợ, khiếu nại khách hàng",
        "Bắt buộc lập DTIA nếu lưu dữ liệu khách hàng/phụ huynh Việt Nam trên hạ tầng nước ngoài",
        _compile(r"api\.hubapi\.com", r"hubspot", r"\.zendesk\.com", r"api\.intercom\.io", r"intercom\.com", r"salesforce\.com"),
    ),
    ServiceRule(
        "payments_intl", "Cổng thanh toán quốc tế (Stripe / PayPal)",
        "International Payments", "United States / Singapore / Global",
        "Cao — Thông tin thẻ/tài chính thuộc DLCN nhạy cảm (Điểm k Khoản 1 Điều 4 NĐ 356)",
        "Kiểm tra miễn trừ thanh toán quốc tế (K3 Điều 17 NĐ 356) vs nghĩa vụ lập DTIA cho hồ sơ khách hàng lưu định kỳ",
        _compile(r"api\.stripe\.com", r"[\"']stripe[\"']\s*:", r"STRIPE_SECRET_KEY", r"api-m\.paypal\.com", r"PAYPAL_CLIENT_ID"),
    ),
    ServiceRule(
        "media_comms", "Lưu trữ Media & Truyền thông quốc tế (Cloudinary / Twilio / Agora / Zoom)",
        "Media CDN & Real-time Comms", "United States / Singapore / Global",
        "Cao — Ảnh CCCD (Điểm i), sinh trắc/video (Điểm đ Khoản 1 Điều 4 NĐ 356), SĐT/OTP",
        "Bắt buộc lập DTIA khi lưu ảnh/video hoặc gửi SMS/OTP người dùng qua hạ tầng nước ngoài",
        _compile(r"api\.cloudinary\.com", r"res\.cloudinary\.com", r"CLOUDINARY_URL", r"api\.twilio\.com", r"TWILIO_ACCOUNT_SID", r"agora\.io", r"api\.zoom\.us"),
    ),
    ServiceRule(
        "intl_cloud_hosting", "Cloud Hosting / VPS / DB quốc tế (Supabase / Vercel / MongoDB Atlas / DigitalOcean / Vultr / Hetzner / Alibaba / Tencent)",
        "Cloud Hosting & Managed DB", "Singapore / US / EU / China",
        "Cao — Lưu trữ trực tiếp CSDL / ứng dụng tại máy chủ đặt ngoài lãnh thổ Việt Nam",
        "Bắt buộc lập DTIA (Điều 20 Luật 91) và rà soát quy định lưu trữ dữ liệu tại VN theo NĐ 53/2022 nếu thuộc diện",
        _compile(
            r"supabase\.co", r"@supabase/supabase-js", r"mongodb\.net", r"vercel\.app", r"herokuapp\.com", r"onrender\.com",
            r"digitaloceanspaces\.com", r"vultr\.com", r"hetzner\.com", r"aliyuncs\.com", r"myqcloud\.com",
        ),
    ),
    ServiceRule(
        "messaging_webhooks", "Kênh nhắn tin / cảnh báo quốc tế (Telegram / Slack / Discord)",
        "Messaging & Ops Alerts", "Global / United States / EU",
        "Trung bình — Rủi ro nếu bot/webhook đẩy thông tin khách hàng/học sinh chứa PII",
        "Nếu chỉ cảnh báo vận hành nội bộ không chứa PII khách hàng → kiểm tra miễn trừ",
        _compile(r"api\.telegram\.org", r"hooks\.slack\.com", r"discord\.com/api/webhooks"),
    ),
)

SECRET_KEY_WORDS = ("KEY", "SECRET", "TOKEN", "PASS", "PASSWORD", "CREDENTIAL", "DSN", "AUTH", "PRIVATE")
ENV_VAR_NAME_RE = re.compile(r"^[A-Z][A-Z0-9_]{3,}$")


def should_scan(path: Path) -> bool:
    if path.name in SPECIAL_FILENAMES:
        return True
    if path.name.startswith(".env"):
        return True
    return path.suffix.lower() in SCAN_EXTENSIONS


def sanitize_evidence(line: str, matched_token: str) -> str:
    """Return a safe evidence snippet without leaking secrets in ENV/YAML/JSON/URIs,
    while preserving safe uppercase env variable names like GOOGLE_APPLICATION_CREDENTIALS."""
    stripped = line.strip()

    # 1. ENV / properties style: KEY=value
    if "=" in stripped and not stripped.startswith(("http://", "https://")):
        key_part = stripped.split("=", 1)[0].strip()
        if any(k in key_part.upper() for k in SECRET_KEY_WORDS):
            return f"{key_part}=<REDACTED>"

    # 2. JSON credential fields
    if re.search(r'"(?:client_email|private_key|private_key_id|client_id|api_key|secret|password|token)"\s*:', stripped, re.IGNORECASE):
        key_match = re.match(r'"([^"]+)"', stripped)
        key_name = key_match.group(1) if key_match else "credential"
        return f'"{key_name}": "<REDACTED>"'

    # 3. YAML style: api_key: secret-val
    yaml_m = re.match(r"^([A-Za-z0-9_.-]+)\s*:\s*(.+)$", stripped)
    if yaml_m and not stripped.startswith(("http://", "https://")):
        ykey = yaml_m.group(1)
        if any(k in ykey.upper() for k in SECRET_KEY_WORDS):
            return f"{ykey}: <REDACTED>"

    # 4. Connection URI credentials: scheme://user:pass@host
    redacted = re.sub(r"([a-zA-Z][a-zA-Z0-9+.-]*://)([^/\s@]+)@", r"\1<REDACTED_CRED>@", stripped)
    # 5. Email addresses
    redacted = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "<REDACTED_EMAIL>", redacted)

    # 6. Long secret-looking tokens (preserve ALL_CAPS env variable names!)
    def _mask_token(m: re.Match[str]) -> str:
        tok = m.group(0)
        if ENV_VAR_NAME_RE.match(tok):
            return tok
        return "<REDACTED_TOKEN>"

    redacted = re.sub(r"\b[A-Za-z0-9_\-]{24,}\b", _mask_token, redacted)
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
        "> **Lưu ý:** Kết quả chỉ mang tính phát hiện dấu hiệu kỹ thuật (đã ẩn bí mật ENV/YAML/URI/JSON). Cần xác minh dịch vụ đang chạy trên Production, đối chiếu **08 trường hợp miễn trừ** (`K6 Điều 20 Luật 91` & `K3 Điều 17 NĐ 356`) và lưu ý SME/HKD **KHÔNG được miễn DTIA** (chế tài Điều 56 NĐ `330/2026/NĐ-CP`).",
        "",
    ]

    if not report["services"]:
        lines.append("Không phát hiện dấu hiệu tích hợp Cloud/SaaS/API nước ngoài trong mã nguồn đã quét.")
        lines.append("")
        lines.append("*Lưu ý: Vẫn cần hỏi xác nhận thủ công về các SaaS không nằm trong code (Google Workspace, M365, CRM, Email Marketing, AI doanh nghiệp).*")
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
