#!/usr/bin/env python3
"""
Independent legal, SLA, mathematical, and cross-document consistency validator
for Vietnamese SaaS / Software Licensing Contracts (`saas-profile.json` +
rendered A4 HTML + native OOXML `.docx`).

Verifies:
  1. Zero unfilled placeholders ([CẦN ĐIỀN...], [TODO], [TBD], {{...}}) across active branches
  2. Zero sample/template leftovers (example.vn, example.com, fictional sample names/MSTs)
  3. Zero repealed/outdated Vietnamese laws (NĐ 13/2023, Luật 13/2008, 51/2005, 67/2006, 24/2018, 86/2015, TT 78/2021, NĐ 130/2018, TT 13/2020)
  4. Exact SaaS arithmetic & VAT integrity (subscription items, onboarding items, recurring/one-time add-ons, billing cycle divisibility, KCT vs 8%/10% VAT rates, original copies sum)
  5. SaaS SLA & Data Portability guardrails (uptime in (0, 100], valid Service Credit tiers, RPO/RTO > 0, Data Export Window > 0, Data Retention before deletion > 0, AI training guard)
  6. Vietnamese 2026 legal guardrails (Art. 301 Commercial Law 8% penalty cap, Art. 418.3 Civil Code dual penalty+damages, Art. 23 Law 91 <72h breach notice, Art. 5 Decree 356 deletion margin, Art. 7.1 & 17 Decree 356 cross-border 7 clauses & DTIA, Art. 24 children consent, Art. 5.21 VAT Law 48/2024 SaaS exemption, individual vs enterprise IDs, VIAC vs Court completeness)
  7. Cross-document consistency & Decree 30/2020 A4 formatting across JSON, HTML, and DOCX (parsing `.docx` XML via stdlib zipfile + xml.etree.ElementTree).

Pure Python 3.10+ standard library. Returns exit code 0 on PASS/WARN, 1 on FAIL.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

PLACEHOLDER_RE = re.compile(
    r"\[(?:CẦN ĐIỀN|CẦN DOANH NGHIỆP ĐIỀN|TÊN |MÃ SỐ|SỐ |ĐỊA CHỈ|HỌ TÊN|SĐT|TODO|TBD|CHƯA RÕ|XXX|\.\.\.|ĐANG CẬP NHẬT)[^\]]*\]|\{\{[^}]*\}\}",
    re.IGNORECASE,
)

SAMPLE_LEFTOVER_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("Tên miền ví dụ example.vn/example.com", re.compile(r"\bexample\.(?:vn|com)\b", re.I)),
    ("Tên công ty mẫu (Bình Minh)", re.compile(r"Công ty\s+Cổ phần\s+Bán lẻ\s+Bình\s+Minh", re.I)),
    ("Tên công ty mẫu (Sao Mai)", re.compile(r"Công ty\s+TNHH\s+Nền tảng\s+Đám mây\s+Sao\s+Mai", re.I)),
    ("Tên sản phẩm mẫu (Sao Mai RetailCloud)", re.compile(r"Sao\s+Mai\s+RetailCloud", re.I)),
    ("Mã số thuế mẫu (0109977661/2)", re.compile(r"\b010997766[12]\b")),
    ("Tên công ty mẫu anh em (Minh Tâm / Đông Phương)", re.compile(r"(?:Minh\s+Tâm|Đông\s+Phương).*010998877[12]|010998877[12]", re.I)),
]

REPEALED_LAW_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("Nghị định 13/2023/NĐ-CP (đã hết hiệu lực, thay bằng Luật 91/2025 & NĐ 356/2025)", re.compile(r"\b13/2023/NĐ-CP\b", re.I)),
    ("Luật Thuế GTGT 13/2008/QH12 (đã thay bằng Luật 48/2024/QH15)", re.compile(r"\b13/2008/QH12\b", re.I)),
    ("Luật Giao dịch điện tử 51/2005/QH11 (đã thay bằng Luật 20/2023/QH15)", re.compile(r"\b51/2005/QH11\b", re.I)),
    ("Luật CNTT 67/2006/QH11 (đã thay bằng Luật Chuyển đổi số 148/2025/QH15)", re.compile(r"\b67/2006/QH11\b", re.I)),
    ("Luật An ninh mạng 24/2018/QH14 (đã thay bằng Luật 116/2025/QH15)", re.compile(r"\b24/2018/QH14\b", re.I)),
    ("Luật ATTT mạng 86/2015/QH13 (đã hợp nhất vào Luật ANM 116/2025/QH15)", re.compile(r"\b86/2015/QH13\b", re.I)),
    ("Thông tư 78/2021/TT-BTC (đã thay bằng Thông tư 32/2025/TT-BTC)", re.compile(r"\b78/2021/TT-BTC\b", re.I)),
    ("Nghị định 130/2018/NĐ-CP (đã thay bằng Nghị định 23/2025/NĐ-CP)", re.compile(r"\b130/2018/NĐ-CP\b", re.I)),
    ("Thông tư 13/2020/TT-BTTTT (hết hiệu lực cho dự án mới từ 01/01/2026 theo Luật 71/2025)", re.compile(r"\b13/2020/TT-BTTTT\b", re.I)),
]


@dataclass
class CheckResult:
    category: str
    code: str
    status: str  # PASS | WARN | FAIL | INFO
    message: str


def safe_int(value: Any, default: int = 0) -> int:
    if isinstance(value, bool):
        return default
    if isinstance(value, (int, float)):
        return int(round(value))
    if isinstance(value, str):
        cleaned = re.sub(r"[.,_\s]", "", value.strip())
        if cleaned.lstrip("-").isdigit():
            return int(cleaned)
    return default


def safe_float(value: Any, default: float = 0.0) -> float:
    if isinstance(value, bool):
        return default
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value.strip().replace(",", "."))
        except ValueError:
            return default
    return default


def fmt_vnd(amount: int) -> str:
    return f"{int(amount):,}".replace(",", ".")


def fmt_pct_vn(val: float) -> str:
    if abs(val - round(val)) < 1e-9:
        return f"{int(round(val))}%"
    return f"{val:.3f}".rstrip("0").rstrip(".").replace(".", ",") + "%"


def get_inactive_branch_prefixes(profile: dict[str, Any]) -> tuple[set[str], tuple[str, ...]]:
    """Return exact paths and path prefixes belonging to inactive conditional branches."""
    party_a = profile.get("partyA") or {}
    party_b = profile.get("partyB") or {}
    scope = profile.get("saasScope") or {}
    onb = scope.get("onboarding") or {}
    ip_ai = profile.get("ipAndAiPolicy") or {}
    data_sec = profile.get("dataAndSecurity") or {}
    dispute = profile.get("disputeResolution") or {}

    exact_ignored: set[str] = set()
    prefix_ignored: list[str] = []

    forum = str(dispute.get("forum") or "court").lower()
    if forum == "viac":
        exact_ignored.add("disputeResolution.courtLocation")
    else:
        exact_ignored.add("disputeResolution.viacPlaceAndLanguage")

    for pkey, pdata in (("partyA", party_a), ("partyB", party_b)):
        ent = str(pdata.get("entityType") or "enterprise").lower()
        if ent == "individual":
            exact_ignored.update({
                f"{pkey}.taxOrBudgetCode",
                f"{pkey}.representativeName",
                f"{pkey}.representativeTitle",
                f"{pkey}.authorizationRef",
            })
        else:
            exact_ignored.update({
                f"{pkey}.businessLicenseOrIdNo",
                f"{pkey}.idIssueDate",
                f"{pkey}.idIssuePlace",
            })

    if not bool(onb.get("dataMigrationIncluded", False)):
        exact_ignored.add("saasScope.onboarding.dataMigrationNote")

    if not bool(ip_ai.get("aiFeaturesEnabled", False)):
        exact_ignored.add("ipAndAiPolicy.aiPolicyNote")

    uses_pii = bool(data_sec.get("usesPersonalData", True))
    residency = str(data_sec.get("dataResidency") or "vietnam_only").lower()
    if not uses_pii:
        exact_ignored.update({
            "dataAndSecurity.basicPersonalDataCategories",
            "dataAndSecurity.sensitivePersonalDataCategories",
            "dataAndSecurity.incidentNotifyHoursBToA",
        })
        prefix_ignored.extend([
            "dataAndSecurity.basicPersonalDataCategories[",
            "dataAndSecurity.sensitivePersonalDataCategories[",
            "dataAndSecurity.crossBorderDetails",
        ])
    elif residency != "cross_border_approved":
        prefix_ignored.append("dataAndSecurity.crossBorderDetails")

    if not bool(data_sec.get("eTransactionOrEInvoiceCompliance", False)):
        exact_ignored.add("dataAndSecurity.eTransactionOrEInvoiceNote")

    return exact_ignored, tuple(prefix_ignored)


def find_placeholders_in_obj(
    obj: Any,
    prefix: str = "",
    exact_ignored: set[str] | None = None,
    prefix_ignored: tuple[str, ...] = (),
) -> list[tuple[str, str]]:
    if prefix:
        if exact_ignored and prefix in exact_ignored:
            return []
        if prefix_ignored and any(prefix == ig or prefix.startswith(ig + ".") or prefix.startswith(ig) for ig in prefix_ignored):
            return []
    found: list[tuple[str, str]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{prefix}.{k}" if prefix else k
            found.extend(find_placeholders_in_obj(v, p, exact_ignored, prefix_ignored))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            found.extend(find_placeholders_in_obj(item, f"{prefix}[{idx}]", exact_ignored, prefix_ignored))
    elif isinstance(obj, str):
        for m in PLACEHOLDER_RE.findall(obj):
            found.append((prefix, m))
    return found


def extract_docx_text_and_xml(docx_path: Path) -> tuple[str, str, list[str]]:
    """Extract plain text and raw document.xml from a .docx file using pure stdlib."""
    errors: list[str] = []
    raw_doc_xml = ""
    texts: list[str] = []
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    try:
        with zipfile.ZipFile(docx_path, "r") as zf:
            names = set(zf.namelist())
            required_parts = {"[Content_Types].xml", "_rels/.rels", "word/document.xml", "word/styles.xml"}
            missing_parts = required_parts - names
            if missing_parts:
                errors.append(f"Thiếu thành phần OOXML bắt buộc: {', '.join(sorted(missing_parts))}")
            for name in names:
                if name.endswith(".xml") or name.endswith(".rels"):
                    data = zf.read(name)
                    try:
                        root = ET.fromstring(data)
                        if name == "word/document.xml":
                            raw_doc_xml = data.decode("utf-8", errors="replace")
                            for p in root.findall(".//w:p", ns):
                                p_txt = "".join(t.text or "" for t in p.findall(".//w:t", ns))
                                if p_txt:
                                    texts.append(p_txt)
                    except ET.ParseError as exc:
                        errors.append(f"XML lỗi cú pháp trong {name}: {exc}")
    except (zipfile.BadZipFile, OSError) as exc:
        errors.append(f"Không thể mở tệp DOCX hợp lệ: {exc}")
    return "\n".join(texts), raw_doc_xml, errors


def check_party(party: dict[str, Any], label: str) -> list[str]:
    ent = str(party.get("entityType") or "enterprise").lower()
    missing: list[str] = []
    for fld in ("name", "address", "phone", "email", "bankAccountNo", "bankName"):
        if not str(party.get(fld) or "").strip():
            missing.append(f"{label}.{fld}")

    if ent == "individual":
        if not str(party.get("businessLicenseOrIdNo") or "").strip():
            missing.append(f"{label}.businessLicenseOrIdNo (CCCD)")
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(party.get("idIssueDate") or "").strip()):
            missing.append(f"{label}.idIssueDate")
        if not str(party.get("idIssuePlace") or "").strip():
            missing.append(f"{label}.idIssuePlace")
    else:
        if not str(party.get("taxOrBudgetCode") or "").strip():
            missing.append(f"{label}.taxOrBudgetCode")
        if not str(party.get("representativeName") or "").strip():
            missing.append(f"{label}.representativeName")
        if not str(party.get("representativeTitle") or "").strip():
            missing.append(f"{label}.representativeTitle")
    return missing


def compute_expected_financials(profile: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    term = profile.get("subscriptionTerm") or {}
    billing = profile.get("pricingAndBilling") or {}
    term_months = max(1, safe_int(term.get("initialTermMonths"), 12))

    saas_exempt = bool(billing.get("saasVatExempt", True))
    saas_vat_rate = 0.0 if saas_exempt else safe_float(billing.get("saasVatRatePercent"), 0.0)
    default_addon_rate = safe_float(billing.get("defaultAddonVatRatePercent"), 8.0)

    bad_vat_rates: list[str] = []
    if saas_vat_rate not in (0.0, 5.0, 8.0, 10.0):
        bad_vat_rates.append(f"saasVatRatePercent ({saas_vat_rate}%)")

    saas_term_pre = 0
    saas_term_vat = 0
    for it in (billing.get("subscriptionItems") or []):
        qty = safe_int(it.get("qty"), 1)
        upm = safe_int(it.get("unitPricePerMonthVnd"), 0)
        months = safe_int(it.get("monthsInInitialTerm"), term_months) or term_months
        line_pre = qty * upm * months
        rate = 0.0 if saas_exempt else (safe_float(it.get("vatRatePercent"), saas_vat_rate) if it.get("vatRatePercent") is not None else saas_vat_rate)
        if rate not in (0.0, 5.0, 8.0, 10.0):
            bad_vat_rates.append(f"{it.get('name')} ({rate}%)")
        saas_term_pre += line_pre
        saas_term_vat += int(round(line_pre * rate / 100.0))

    onb_pre = 0
    onb_vat = 0
    for it in (billing.get("onboardingItems") or []):
        qty = safe_int(it.get("qty"), 1)
        up = safe_int(it.get("unitPriceVnd"), 0)
        line_pre = qty * up
        is_sw = bool(it.get("isSoftwareService", True))
        if is_sw and saas_exempt:
            rate = 0.0
        else:
            rate = safe_float(it.get("vatRatePercent"), default_addon_rate) if it.get("vatRatePercent") is not None else default_addon_rate
        if rate not in (0.0, 5.0, 8.0, 10.0):
            bad_vat_rates.append(f"{it.get('name')} ({rate}%)")
        onb_pre += line_pre
        onb_vat += int(round(line_pre * rate / 100.0))

    addon_term_pre = 0
    addon_term_vat = 0
    for it in (billing.get("addonItems") or []):
        qty = safe_int(it.get("qty"), 1)
        up = safe_int(it.get("unitPriceVnd"), 0)
        freq = str(it.get("billingFrequency") or "monthly").lower()
        mult = term_months if freq == "monthly" else 1
        line_pre = qty * up * mult
        rate = safe_float(it.get("vatRatePercent"), default_addon_rate) if it.get("vatRatePercent") is not None else default_addon_rate
        if rate not in (0.0, 5.0, 8.0, 10.0):
            bad_vat_rates.append(f"{it.get('name')} ({rate}%)")
        addon_term_pre += line_pre
        addon_term_vat += int(round(line_pre * rate / 100.0))

    total_pre = saas_term_pre + onb_pre + addon_term_pre
    total_vat = saas_term_vat + onb_vat + addon_term_vat
    grand_total = total_pre + total_vat
    return {
        "saasTermPre": saas_term_pre,
        "saasTermVat": saas_term_vat,
        "onbPre": onb_pre,
        "onbVat": onb_vat,
        "addonTermPre": addon_term_pre,
        "addonTermVat": addon_term_vat,
        "totalPreTax": total_pre,
        "totalVat": total_vat,
        "grandTotal": grand_total,
    }, bad_vat_rates


def validate_saas_contract(
    profile: dict[str, Any],
    output_dir: Path | None,
    forbidden_terms: list[str],
) -> list[CheckResult]:
    results: list[CheckResult] = []

    def add(category: str, code: str, status: str, message: str) -> None:
        results.append(CheckResult(category, code, status, message))

    meta = profile.get("contractMeta") or {}
    party_a = profile.get("partyA") or {}
    party_b = profile.get("partyB") or {}
    scope = profile.get("saasScope") or {}
    quotas = scope.get("quotas") or {}
    term = profile.get("subscriptionTerm") or {}
    billing = profile.get("pricingAndBilling") or {}
    ip_ai = profile.get("ipAndAiPolicy") or {}
    sla = profile.get("slaAndSupport") or {}
    data_sec = profile.get("dataAndSecurity") or {}
    liab = profile.get("liabilityAndTermination") or {}
    dispute = profile.get("disputeResolution") or {}

    regime = str(meta.get("governingRegime") or "commercial").lower()
    forum = str(dispute.get("forum") or "court").lower()
    uses_pii = bool(data_sec.get("usesPersonalData", True))
    residency = str(data_sec.get("dataResidency") or "vietnam_only").lower()

    # 1. Branch-aware placeholder check
    exact_ig, prefix_ig = get_inactive_branch_prefixes(profile)
    phs = find_placeholders_in_obj(profile, exact_ignored=exact_ig, prefix_ignored=prefix_ig)
    if phs:
        preview = "; ".join(f"{p}={m}" for p, m in phs[:6])
        more = f" (+{len(phs) - 6} vị trí)" if len(phs) > 6 else ""
        add("Chống bỏ trống", "JSON-PLACEHOLDERS", "FAIL", f"Còn {len(phs)} ô chưa điền trong saas-profile.json: {preview}{more}.")
    else:
        add("Chống bỏ trống", "JSON-PLACEHOLDERS", "PASS", "Không còn placeholder chưa điền nào trong các nhánh đang kích hoạt của saas-profile.json.")

    # 2. Sample leftovers & custom forbidden terms
    raw_json = json.dumps(profile, ensure_ascii=False)
    sample_hits = [lbl for lbl, rx in SAMPLE_LEFTOVER_PATTERNS if rx.search(raw_json)]
    for term_str in forbidden_terms:
        if term_str and term_str.lower() in raw_json.lower():
            sample_hits.append(f"Từ khóa cấm ({term_str})")
    if sample_hits:
        add("Chống sót dữ liệu mẫu", "SAMPLE-LEFTOVER", "FAIL", f"Phát hiện dữ liệu ví dụ / từ khóa cấm còn sót trong JSON: {', '.join(sample_hits)}.")
    else:
        add("Chống sót dữ liệu mẫu", "SAMPLE-LEFTOVER", "PASS", "Không phát hiện dữ liệu ví dụ (example.vn, Bình Minh, Sao Mai...) trong JSON.")

    # 3. Repealed laws in JSON
    repealed_json = [lbl for lbl, rx in REPEALED_LAW_PATTERNS if rx.search(raw_json)]
    if repealed_json:
        add("Hiệu lực pháp luật 2026", "REPEALED-LAW-JSON", "FAIL", f"Phát hiện dẫn chiếu văn bản đã hết hiệu lực trong JSON: {'; '.join(repealed_json)}.")
    else:
        add("Hiệu lực pháp luật 2026", "REPEALED-LAW-JSON", "PASS", "Không dẫn chiếu văn bản hết hiệu lực trong JSON.")

    # 4. Party identity & metadata completeness
    miss_a = check_party(party_a, "partyA")
    miss_b = check_party(party_b, "partyB")
    if miss_a or miss_b:
        add("Chủ thể ký kết", "PARTY-REQ", "FAIL", f"Thiếu trường định danh bắt buộc: {', '.join(miss_a + miss_b)}.")
    else:
        add("Chủ thể ký kết", "PARTY-REQ", "PASS", f"Đủ trường định danh hợp lệ (Bên A: {party_a.get('entityType')}, Bên B: {party_b.get('entityType')}).")

    if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(meta.get("signingDate") or "").strip()):
        add("Thông tin chung", "SIGNING-DATE", "FAIL", "Thiếu ngày ký Hợp đồng hợp lệ (contractMeta.signingDate, định dạng YYYY-MM-DD).")
    else:
        add("Thông tin chung", "SIGNING-DATE", "PASS", f"Ngày ký hợp lệ: {meta.get('signingDate')}.")

    if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(term.get("serviceStartDate") or "").strip()):
        add("Thời hạn thuê bao", "SERVICE-START-DATE", "FAIL", "Thiếu ngày bắt đầu dịch vụ hợp lệ (subscriptionTerm.serviceStartDate, YYYY-MM-DD).")
    else:
        add("Thời hạn thuê bao", "SERVICE-START-DATE", "PASS", f"Ngày bắt đầu dịch vụ hợp lệ: {term.get('serviceStartDate')}.")

    tot_c = safe_int(meta.get("originalCopiesTotal"), 0)
    ca = safe_int(meta.get("copiesPartyA"), 0)
    cb_cnt = safe_int(meta.get("copiesPartyB"), 0)
    if tot_c <= 0 or ca + cb_cnt != tot_c:
        add("Thông tin chung", "COPIES-SUM", "FAIL", f"Số bản gốc không khớp: copiesPartyA ({ca}) + copiesPartyB ({cb_cnt}) != originalCopiesTotal ({tot_c}).")
    else:
        add("Thông tin chung", "COPIES-SUM", "PASS", f"Số bản gốc khớp chính xác ({ca} + {cb_cnt} = {tot_c} bản).")

    # 5. Subscription Term & Billing Cycle compatibility
    term_m = safe_int(term.get("initialTermMonths"), 0)
    bcycle = str(term.get("billingCycle") or "annual").lower()
    cycle_months_map = {"monthly": 1, "quarterly": 3, "annual": 12, "multi_year": term_m}
    if term_m <= 0 or bcycle not in cycle_months_map:
        add("Thời hạn thuê bao", "TERM-CYCLE-MATCH", "FAIL", f"Thời hạn thuê bao ({term_m} tháng) hoặc chu kỳ thanh toán ('{bcycle}') không hợp lệ.")
    else:
        cm = cycle_months_map[bcycle]
        if cm <= 0 or term_m < cm or (bcycle != "multi_year" and term_m % cm != 0):
            add("Thời hạn thuê bao", "TERM-CYCLE-MATCH", "FAIL", f"Thời hạn thuê bao ({term_m} tháng) không chia hết cho chu kỳ thanh toán '{bcycle}' ({cm} tháng/kỳ).")
        else:
            add("Thời hạn thuê bao", "TERM-CYCLE-MATCH", "PASS", f"Thời hạn kỳ đầu ({term_m} tháng) tương thích chu kỳ thanh toán '{bcycle}'.")

    # 6. SaaS Quotas
    max_u = safe_int(quotas.get("maxAuthorizedUsers"), 0)
    max_gb = safe_int(quotas.get("storageLimitGb"), 0)
    if max_u <= 0 or max_gb <= 0:
        add("Phạm vi & Hạn mức", "QUOTA-VALID", "FAIL", f"Hạn mức người dùng ({max_u}) và dung lượng lưu trữ ({max_gb} GB) phải > 0.")
    else:
        add("Phạm vi & Hạn mức", "QUOTA-VALID", "PASS", f"Hạn mức gói SaaS hợp lệ: {max_u} Users, {safe_int(quotas.get('maxTenantsOrBranches'), 1)} Tenant/Chi nhánh, {max_gb} GB.")

    # 7. Financials & VAT 2026 Separation
    fin, bad_vat_rates = compute_expected_financials(profile)
    sub_items = billing.get("subscriptionItems") or []
    if not sub_items or fin["saasTermPre"] <= 0:
        add("Số học & Giá trị", "SUB-ITEMS-SUM", "FAIL", "Danh mục phí thuê bao SaaS (pricingAndBilling.subscriptionItems) trống hoặc tổng <= 0 VNĐ.")
    else:
        add("Số học & Giá trị", "SUB-ITEMS-SUM", "PASS", f"Tổng phí thuê bao SaaS kỳ đầu ({len(sub_items)} dòng): {fmt_vnd(fin['saasTermPre'])} VNĐ.")

    if bad_vat_rates:
        add("Thuế GTGT 2026", "VAT-RATES", "FAIL", f"Thuế suất GTGT không hợp lệ tại Việt Nam (chỉ 0/5/8/10%): {', '.join(bad_vat_rates)}.")
    else:
        saas_exempt = bool(billing.get("saasVatExempt", True))
        if not saas_exempt and safe_float(billing.get("saasVatRatePercent"), 0.0) > 0:
            add(
                "Thuế GTGT 2026",
                "SAAS-VAT-EXEMPT",
                "WARN",
                "saasVatExempt=false (đang tính GTGT cho dịch vụ phần mềm SaaS) — lưu ý dịch vụ phần mềm thuộc diện KHÔNG CHỊU THUẾ GTGT theo K21 Điều 5 Luật 48/2024/QH15 & K13 Điều 4 NĐ 181/2025/NĐ-CP; cần kiểm tra lại kế toán thuế.",
            )
        else:
            add(
                "Thuế GTGT 2026",
                "SAAS-VAT-EXEMPT",
                "PASS",
                f"Bóc tách VAT 2026 hợp lệ: SaaS KCT ({fmt_vnd(fin['saasTermPre'])} VNĐ); Onboarding ({fmt_vnd(fin['onbPre'])} + VAT {fmt_vnd(fin['onbVat'])}); Add-ons ({fmt_vnd(fin['addonTermPre'])} + VAT {fmt_vnd(fin['addonTermVat'])}); Tổng kỳ đầu = {fmt_vnd(fin['grandTotal'])} VNĐ.",
            )

    # 8. SLA Uptime, Service Credits & Backup RPO/RTO
    uptime = safe_float(sla.get("uptimeCommitmentPercent"), -1.0)
    if uptime <= 0.0 or uptime > 100.0:
        add("Cam kết SLA", "SLA-UPTIME-RANGE", "FAIL", f"Cam kết SLA Uptime ({uptime}%) KHÔNG HỢP LỆ — bắt buộc nằm trong khoảng (0%, 100%] (thực tế thường 99,5% hoặc 99,9%).")
    elif uptime == 100.0 or uptime < 95.0:
        add("Cam kết SLA", "SLA-UPTIME-RANGE", "WARN", f"Cam kết SLA Uptime ({uptime}%) nằm ngoài thông lệ thị trường SaaS (99,0%–99,99%) — cần rà soát khả năng thực thi kỹ thuật.")
    else:
        add("Cam kết SLA", "SLA-UPTIME-RANGE", "PASS", f"Cam kết SLA Uptime hợp lệ: {fmt_pct_vn(uptime)}/tháng.")

    tiers = sla.get("serviceCreditTiers") or []
    bad_tiers = [t for t in tiers if not (0 < safe_float(t.get("creditPercentOfMonthlyFee"), 0) <= 100)]
    if not tiers or bad_tiers:
        add("Cam kết SLA", "SLA-CREDITS", "FAIL", "Bảng Tín dụng dịch vụ (slaAndSupport.serviceCreditTiers) trống hoặc có tỷ lệ credit ngoài khoảng (0%, 100%].")
    else:
        add("Cam kết SLA", "SLA-CREDITS", "PASS", f"Bảng Tín dụng dịch vụ hợp lệ ({len(tiers)} bậc cấn trừ).")

    rpo = safe_float(sla.get("rpoHours"), 0)
    rto = safe_float(sla.get("rtoHours"), 0)
    if rpo <= 0 or rto <= 0:
        add("Sao lưu & DR", "BACKUP-RPO-RTO", "FAIL", f"Thông số khôi phục thảm họa RPO ({rpo}h) và RTO ({rto}h) phải > 0 giờ.")
    else:
        add("Sao lưu & DR", "BACKUP-RPO-RTO", "PASS", f"Thông số sao lưu & khôi phục hợp lệ: RPO ≤ {rpo:g} giờ, RTO ≤ {rto:g} giờ.")

    # 9. Data Retention, Data Export Window & AI Policy Guardrails
    retention_d = safe_int(billing.get("dataRetentionBeforeDeletionDays"), 0)
    export_d = safe_int(data_sec.get("dataExportWindowDays"), 0)
    if retention_d <= 0 or export_d <= 0:
        add("Quyền Dữ liệu Khách hàng", "DATA-EXPORT-RETENTION", "FAIL", f"Bắt buộc có thời gian lưu giữ dữ liệu khi tạm khóa ({retention_d} ngày) và Data Export Window khi chấm dứt ({export_d} ngày) > 0 để tránh khóa dữ liệu làm con tin (Luật Dữ liệu 60/2024).")
    elif retention_d < 15 or export_d < 15:
        add("Quyền Dữ liệu Khách hàng", "DATA-EXPORT-RETENTION", "WARN", f"Thời gian lưu giữ ({retention_d} ngày) hoặc Data Export Window ({export_d} ngày) < 15 ngày — khuyến nghị tối thiểu 30 ngày.")
    else:
        add("Quyền Dữ liệu Khách hàng", "DATA-EXPORT-RETENTION", "PASS", f"Bảo đảm quyền chủ động dữ liệu: lưu giữ khi tạm khóa {retention_d} ngày, Data Export Window {export_d} ngày.")

    if bool(ip_ai.get("aiFeaturesEnabled", False)) and bool(ip_ai.get("allowCustomerDataForAiTraining", False)):
        add(
            "Chính sách AI",
            "AI-TRAINING-GUARD",
            "WARN",
            "allowCustomerDataForAiTraining=true — cảnh báo rủi ro cao theo Luật BVDLCN 91/2025, Luật Dữ liệu 60/2024 & Luật SHTT 131/2025; khuyến nghị mặc định đặt false trừ khi có văn bản đồng ý tách riêng và đã ẩn danh hoàn toàn dữ liệu.",
        )
    else:
        add("Chính sách AI", "AI-TRAINING-GUARD", "PASS", f"Chính sách AI an toàn (aiFeaturesEnabled={bool(ip_ai.get('aiFeaturesEnabled', False))}, allowCustomerDataForAiTraining=False).")

    # 10. Legal Guardrails (Commercial 8% Cap, Civil Interest, Liability Cap Months)
    pen_cap = safe_float(liab.get("maxPenaltyCapPercent"), 8.0)
    if regime == "commercial" and pen_cap > 8.0:
        add("Chế tài & Pháp lý", "PENALTY-CAP-8", "FAIL", f"Hợp đồng Thương mại có trần phạt vi phạm {pen_cap}% VƯỢT MỨC TRẦN 8% theo Điều 301 Luật Thương mại 36/2005/QH11 (phần vượt sẽ bị vô hiệu)!")
    elif pen_cap <= 0:
        add("Chế tài & Pháp lý", "PENALTY-CAP-8", "WARN", "Trần phạt vi phạm đang <= 0% — cần kiểm tra lại điều khoản chế tài.")
    else:
        add("Chế tài & Pháp lý", "PENALTY-CAP-8", "PASS", f"Trần phạt vi phạm {pen_cap:g}% phù hợp chế độ pháp lý '{regime}'.")

    liab_m = safe_int(liab.get("liabilityCapMonths"), 0)
    if liab_m <= 0:
        add("Chế tài & Pháp lý", "LIABILITY-CAP-MONTHS", "FAIL", "Trần giới hạn trách nhiệm bồi thường (liabilityAndTermination.liabilityCapMonths) phải > 0 tháng (thông lệ SaaS: 06–12 tháng).")
    else:
        add("Chế tài & Pháp lý", "LIABILITY-CAP-MONTHS", "PASS", f"Trần bồi thường thiệt hại chuẩn SaaS: tổng phí dịch vụ {liab_m:02d} tháng liền kề (+ carve-outs).")

    if regime == "civil":
        custom_ir = str(billing.get("latePaymentInterestRule") or "")
        ir_matches = re.findall(r"(\d+(?:[.,]\d+)?)\s*%\s*/\s*năm", custom_ir, re.I)
        excess_rates = [float(x.replace(",", ".")) for x in ir_matches if float(x.replace(",", ".")) > 20.0]
        if excess_rates:
            add(
                "Chế tài & Pháp lý",
                "CIVIL-INTEREST-20",
                "WARN",
                f"Hợp đồng Dân sự có thỏa thuận lãi chậm trả ({max(excess_rates)}%/năm) vượt trần 20%/năm theo Khoản 1 Điều 468 BLDS 91/2015/QH13.",
            )

    # 11. Personal Data Protection (Law 91/2025 & Decree 356/2025)
    if uses_pii:
        notify_h = safe_int(data_sec.get("incidentNotifyHoursBToA"), 0)
        if notify_h <= 0 or notify_h >= 72:
            add("Bảo vệ DLCN", "BREACH-72H", "FAIL", f"Thời hạn Bên B báo sự cố DLCN cho Bên A ({notify_h} giờ) phải > 0 và < 72 giờ để Bên A kịp nộp Mẫu số 08 tới Cục A05 theo Điều 23 Luật 91/2025/QH15 & Điều 28–29 NĐ 356/2025!")
        elif notify_h > 24:
            add("Bảo vệ DLCN", "BREACH-72H", "WARN", f"Thời hạn Bên B báo sự cố ({notify_h} giờ) > 24 giờ — khuyến nghị rút xuống ≤ 24 giờ để bảo đảm biên độ an toàn cho mốc 72 giờ.")
        else:
            add("Bảo vệ DLCN", "BREACH-72H", "PASS", f"Hạn Bên B báo sự cố DLCN ({notify_h} giờ ≤ 24 giờ) bảo đảm biên độ an toàn cho mốc 72 giờ Luật 91/2025.")

        del_d = safe_int(data_sec.get("dataDeletionAfterExportWorkDays"), 10)
        if del_d > 15:
            add("Bảo vệ DLCN", "DEL-SLA", "WARN", f"Thời hạn Bên B xóa dữ liệu sau xuất ({del_d} ngày LV) > 15 ngày — khuyến nghị ≤ 10–15 ngày LV để đáp ứng SLA Điều 5 NĐ 356/2025.")
        else:
            add("Bảo vệ DLCN", "DEL-SLA", "PASS", f"Thời hạn xóa dữ liệu không thể khôi phục ({del_d} ngày LV) phù hợp SLA Điều 5 NĐ 356/2025.")

        if residency == "cross_border_approved":
            cb = data_sec.get("crossBorderDetails") or {}
            cb_missing = []
            if not (cb.get("recipientCountries") or []):
                cb_missing.append("recipientCountries")
            if not (cb.get("services") or []):
                cb_missing.append("services")
            if not str(cb.get("dtiaResponsibility") or "").strip():
                cb_missing.append("dtiaResponsibility")
            if cb.get("mandatory7ClausesIncluded") is not True:
                cb_missing.append("mandatory7ClausesIncluded!=true")
            if cb_missing:
                add("Chuyển DLCN Xuyên biên giới", "CB-DPA-7", "FAIL", f"dataResidency='cross_border_approved' nhưng thiếu cấu hình DPA 07 điều khoản / DTIA: {', '.join(cb_missing)} (Điều 20 Luật 91 & K1 Đ7, Đ17 NĐ 356).")
            else:
                add("Chuyển DLCN Xuyên biên giới", "CB-DPA-7", "PASS", "Đầy đủ phân định DTIA 60 ngày & 07 điều khoản DPA xuyên biên giới theo NĐ 356/2025.")
        else:
            add("Lưu trữ dữ liệu", "VN-RESIDENCY", "PASS", "Cam kết lưu trữ dữ liệu SaaS 100% trong lãnh thổ Việt Nam (không chuyển xuyên biên giới).")
    else:
        add("Bảo vệ DLCN", "NO-PII-MODE", "PASS", "Chế độ không xử lý dữ liệu cá nhân (usesPersonalData=false) đã kích hoạt Phụ lục D phi cá nhân & điều khoản tự kích hoạt DPA nếu mở rộng.")

    # 12. Dispute Resolution (VIAC vs Court)
    if forum == "viac":
        if not str(dispute.get("viacPlaceAndLanguage") or "").strip():
            add("Giải quyết tranh chấp", "FORUM-VIAC", "FAIL", "Chọn Trọng tài VIAC nhưng thiếu địa điểm, ngôn ngữ và số trọng tài viên (disputeResolution.viacPlaceAndLanguage).")
        else:
            add("Giải quyết tranh chấp", "FORUM-VIAC", "PASS", "Điều khoản Trọng tài VIAC đầy đủ địa điểm, ngôn ngữ và số trọng tài viên.")
    else:
        if not str(dispute.get("courtLocation") or "").strip():
            add("Giải quyết tranh chấp", "FORUM-COURT", "FAIL", "Chọn Tòa án nhưng thiếu địa phương Tòa án có thẩm quyền (disputeResolution.courtLocation).")
        else:
            add("Giải quyết tranh chấp", "FORUM-COURT", "PASS", f"Thẩm quyền Tòa án xác định rõ tại: {dispute.get('courtLocation')}.")

    # 13. Rendered Output Cross-Check (HTML + DOCX)
    if output_dir is not None:
        if not output_dir.exists():
            add("Tệp xuất HTML/DOCX", "OUT-DIR", "FAIL", f"Thư mục đầu ra không tồn tại: {output_dir}")
        else:
            html_files = sorted(output_dir.glob("*.html"))
            docx_files = sorted(output_dir.glob("*.docx"))
            if not html_files and not docx_files:
                add("Tệp xuất HTML/DOCX", "OUT-FILES", "FAIL", f"Không tìm thấy tệp .html hoặc .docx nào trong {output_dir}.")
            else:
                add("Tệp xuất HTML/DOCX", "OUT-FILES", "PASS", f"Tìm thấy {len(html_files)} tệp HTML và {len(docx_files)} tệp DOCX để kiểm tra chéo.")

            contract_no = str(meta.get("contractNo") or "").strip()
            service_name = str(meta.get("serviceName") or "").strip()
            plan_name = str(meta.get("planName") or "").strip()
            name_a = str(party_a.get("name") or "").strip()
            name_b = str(party_b.get("name") or "").strip()
            code_a = str(party_a.get("businessLicenseOrIdNo") if str(party_a.get("entityType")).lower() == "individual" else party_a.get("taxOrBudgetCode") or "").strip()
            code_b = str(party_b.get("businessLicenseOrIdNo") if str(party_b.get("entityType")).lower() == "individual" else party_b.get("taxOrBudgetCode") or "").strip()
            pre_tax_fmt = fmt_vnd(fin["totalPreTax"])
            grand_fmt = fmt_vnd(fin["grandTotal"])
            uptime_str = fmt_pct_vn(uptime) if 0 < uptime <= 100 else ""

            core_checks = [
                ("Số HĐ", contract_no),
                ("Tên Dịch vụ SaaS", service_name),
                ("Tên Gói cước", plan_name),
                ("Tên Bên A", name_a),
                ("Tên Bên B", name_b),
                ("MST/CCCD Bên A", code_a),
                ("MST/CCCD Bên B", code_b),
                ("Tổng trước thuế kỳ đầu", pre_tax_fmt),
                ("Tổng thanh toán kỳ đầu", grand_fmt),
                ("Cam kết Uptime", uptime_str),
            ]

            def check_branch_clauses(plain_text: str) -> list[str]:
                errs: list[str] = []
                if "không chuyển giao quyền sở hữu mã nguồn" not in plain_text.lower():
                    errs.append("Thiếu khẳng định KHÔNG chuyển giao quyền sở hữu mã nguồn (đặc trưng SaaS)")
                if regime == "civil" and "Khoản 3 Điều 418" not in plain_text:
                    errs.append("Thiếu thỏa thuận đồng thời phạt+BTTH theo K3 Điều 418 BLDS")
                if uses_pii and residency == "cross_border_approved":
                    if "07 nội dung bắt buộc" not in plain_text or "Khoản 2 Điều 17" not in plain_text:
                        errs.append("Thiếu cụm '07 nội dung bắt buộc' hoặc 'Khoản 2 Điều 17' NĐ 356 cho chuyển dữ liệu xuyên biên giới")
                if uses_pii and bool(data_sec.get("childrenDataInvolved", False)):
                    if "Điều 24" not in plain_text:
                        errs.append("Thiếu dẫn chiếu Điều 24 Luật 91/2025 cho dữ liệu trẻ em")
                return errs

            for hf in html_files:
                raw_h = hf.read_text(encoding="utf-8", errors="ignore")
                plain_h = html.unescape(raw_h)
                ph_h = PLACEHOLDER_RE.findall(plain_h)
                if ph_h:
                    add("Tệp HTML", "HTML-PLACEHOLDERS", "FAIL", f"{hf.name} còn {len(ph_h)} chỗ trống chưa điền (VD: {ph_h[0]}).")
                else:
                    add("Tệp HTML", "HTML-PLACEHOLDERS", "PASS", f"{hf.name} sạch 100% placeholder.")

                rep_h = [lbl for lbl, rx in REPEALED_LAW_PATTERNS if rx.search(plain_h)]
                if rep_h:
                    add("Tệp HTML", "HTML-REPEALED-LAW", "FAIL", f"{hf.name} dẫn chiếu văn bản hết hiệu lực: {'; '.join(rep_h)}.")

                samp_h = [lbl for lbl, rx in SAMPLE_LEFTOVER_PATTERNS if rx.search(plain_h)]
                for term_str in forbidden_terms:
                    if term_str and term_str.lower() in plain_h.lower():
                        samp_h.append(f"Từ khóa cấm ({term_str})")
                if samp_h:
                    add("Tệp HTML", "HTML-SAMPLE", "FAIL", f"{hf.name} còn sót dữ liệu ví dụ/cấm: {', '.join(samp_h)}.")

                if "20mm 15mm 20mm 30mm" not in raw_h:
                    add("Thể thức NĐ 30/2020", "HTML-MARGINS", "WARN", f"{hf.name} không khớp lề chuẩn A4 NĐ 30/2020 (20mm 15mm 20mm 30mm).")
                else:
                    add("Thể thức NĐ 30/2020", "HTML-MARGINS", "PASS", f"{hf.name} khóa đúng lề chuẩn A4 Nghị định 30/2020/NĐ-CP.")

                mismatches_h = [lbl for lbl, val in core_checks if val and not PLACEHOLDER_RE.search(val) and val not in plain_h]
                mismatches_h.extend(check_branch_clauses(plain_h))
                if mismatches_h:
                    add("Nhất quán chéo HTML", "HTML-CONSISTENCY", "FAIL", f"{hf.name} lệch/thiếu trường đối chiếu: {', '.join(mismatches_h)}.")
                else:
                    add("Nhất quán chéo HTML", "HTML-CONSISTENCY", "PASS", f"{hf.name} khớp 100% số HĐ, tên/MST hai Bên, dịch vụ SaaS, tổng tiền & SLA với JSON.")

            for df in docx_files:
                plain_d, raw_doc_xml, xml_errs = extract_docx_text_and_xml(df)
                if xml_errs:
                    add("Tệp DOCX", "DOCX-XML", "FAIL", f"{df.name} lỗi cấu trúc OOXML: {'; '.join(xml_errs)}.")
                    continue
                add("Tệp DOCX", "DOCX-XML", "PASS", f"{df.name} vượt qua kiểm tra toàn vẹn ZIP & cú pháp OOXML.")

                ph_d = PLACEHOLDER_RE.findall(plain_d)
                if ph_d:
                    add("Tệp DOCX", "DOCX-PLACEHOLDERS", "FAIL", f"{df.name} còn {len(ph_d)} chỗ trống chưa điền (VD: {ph_d[0]}).")
                else:
                    add("Tệp DOCX", "DOCX-PLACEHOLDERS", "PASS", f"{df.name} sạch 100% placeholder.")

                rep_d = [lbl for lbl, rx in REPEALED_LAW_PATTERNS if rx.search(plain_d)]
                if rep_d:
                    add("Tệp DOCX", "DOCX-REPEALED-LAW", "FAIL", f"{df.name} dẫn chiếu văn bản hết hiệu lực: {'; '.join(rep_d)}.")

                samp_d = [lbl for lbl, rx in SAMPLE_LEFTOVER_PATTERNS if rx.search(plain_d)]
                for term_str in forbidden_terms:
                    if term_str and term_str.lower() in plain_d.lower():
                        samp_d.append(f"Từ khóa cấm ({term_str})")
                if samp_d:
                    add("Tệp DOCX", "DOCX-SAMPLE", "FAIL", f"{df.name} còn sót dữ liệu ví dụ/cấm: {', '.join(samp_d)}.")

                has_a4 = 'w:w="11906"' in raw_doc_xml and 'w:h="16838"' in raw_doc_xml
                has_mar = 'w:top="1134"' in raw_doc_xml and 'w:right="850"' in raw_doc_xml and 'w:bottom="1134"' in raw_doc_xml and 'w:left="1701"' in raw_doc_xml
                if not (has_a4 and has_mar):
                    add("Thể thức NĐ 30/2020", "DOCX-MARGINS", "WARN", f"{df.name} không khớp kích thước A4 hoặc lề 20/15/20/30mm chuẩn NĐ 30/2020.")
                else:
                    add("Thể thức NĐ 30/2020", "DOCX-MARGINS", "PASS", f"{df.name} khóa đúng khổ giấy A4 (11906×16838 twips) & lề 20/15/20/30mm chuẩn NĐ 30/2020.")

                mismatches_d = [lbl for lbl, val in core_checks if val and not PLACEHOLDER_RE.search(val) and val not in plain_d]
                mismatches_d.extend(check_branch_clauses(plain_d))
                if mismatches_d:
                    add("Nhất quán chéo DOCX", "DOCX-CONSISTENCY", "FAIL", f"{df.name} lệch/thiếu trường đối chiếu: {', '.join(mismatches_d)}.")
                else:
                    add("Nhất quán chéo DOCX", "DOCX-CONSISTENCY", "PASS", f"{df.name} khớp 100% số HĐ, tên/MST hai Bên, dịch vụ SaaS, tổng tiền & SLA với JSON.")

    return results


def render_markdown(profile_path: Path, output_dir: Path | None, results: list[CheckResult]) -> str:
    fails = [r for r in results if r.status == "FAIL"]
    warns = [r for r in results if r.status == "WARN"]
    passes = [r for r in results if r.status == "PASS"]
    verdict = "FAIL — CHƯA ĐỦ ĐIỀU KIỆN KÝ KẾT" if fails else ("PASS WITH WARNINGS" if warns else "PASS — SẴN SÀNG KÝ KẾT")
    today_str = dt.date.today().isoformat()

    lines = [
        "# Báo cáo Kiểm định Pháp lý, SLA, Số học & Nhất quán Hợp đồng SaaS",
        "",
        f"- **Tệp dữ liệu gốc:** `{profile_path}`",
        f"- **Thư mục tệp xuất (HTML/DOCX):** `{output_dir}`" if output_dir else "- **Thư mục tệp xuất:** *(chưa truyền `--output-dir`)*",
        f"- **Ngày kiểm định:** `{today_str}`",
        f"- **Kết luận:** **{verdict}** (`{len(passes)} PASS` | `{len(warns)} WARN` | `{len(fails)} FAIL`)",
        "",
        "## Kết quả chi tiết từng tiêu chí",
        "",
        "| Trạng thái | Nhóm | Mã kiểm tra | Chi tiết |",
        "|---|---|---|---|",
    ]
    for r in results:
        lines.append(f"| **{r.status}** | {r.category} | `{r.code}` | {r.message} |")

    if fails:
        lines.extend(["", "## Danh sách lỗi chặn cần xử lý ngay (`FAIL`)"])
        for idx, r in enumerate(fails, start=1):
            lines.append(f"{idx}. **[{r.code}]** {r.message}")

    if warns:
        lines.extend(["", "## Cảnh báo cần Pháp chế/Kế toán xác nhận (`WARN`)"])
        for idx, r in enumerate(warns, start=1):
            lines.append(f"{idx}. **[{r.code}]** {r.message}")

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate Vietnamese SaaS / Software Licensing Contract (JSON + HTML + DOCX) against 2026 legal, SLA & arithmetic rules."
    )
    parser.add_argument("--profile", required=True, help="Path to saas-profile.json")
    parser.add_argument("--output-dir", help="Optional directory containing rendered HTML and/or DOCX files")
    parser.add_argument("--out", help="Optional Markdown audit report path")
    parser.add_argument("--json", dest="json_out", help="Optional JSON audit report path")
    parser.add_argument("--forbidden-term", action="append", default=[], help="Optional extra forbidden term to guard against leakage")
    args = parser.parse_args()

    profile_path = Path(args.profile).resolve()
    if not profile_path.exists():
        print(f"[ERROR] Profile not found: {profile_path}", file=sys.stderr)
        return 1

    try:
        profile = json.loads(profile_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"[ERROR] Invalid JSON in {profile_path}: {exc}", file=sys.stderr)
        return 1

    out_dir = Path(args.output_dir).resolve() if args.output_dir else None
    results = validate_saas_contract(profile, out_dir, args.forbidden_term)
    fails = [r for r in results if r.status == "FAIL"]
    warns = [r for r in results if r.status == "WARN"]
    passes = [r for r in results if r.status == "PASS"]

    md = render_markdown(profile_path, out_dir, results)
    if args.out:
        out_path = Path(args.out).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(md, encoding="utf-8")
        print(f"[OK] Audit report written to {out_path}")

    if args.json_out:
        json_path = Path(args.json_out).resolve()
        json_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "profile": str(profile_path),
            "outputDir": str(out_dir) if out_dir else None,
            "passed": len(fails) == 0,
            "counts": {"pass": len(passes), "warn": len(warns), "fail": len(fails)},
            "results": [r.__dict__ for r in results],
        }
        json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[OK] JSON audit report written to {json_path}")

    verdict = "FAIL" if fails else ("WARN" if warns else "PASS")
    print(f"[{verdict}] Summary: {len(passes)} PASS | {len(warns)} WARN | {len(fails)} FAIL")
    for r in results:
        if r.status in ("FAIL", "WARN"):
            print(f"  [{r.status}] ({r.code}) {r.message}")

    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
