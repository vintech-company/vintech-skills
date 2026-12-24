#!/usr/bin/env python3
"""
Independent legal, mathematical, and cross-document consistency validator for
Vietnamese Software Maintenance & SLA Retainer Contracts (`maint-profile.json`
+ rendered A4 HTML + native OOXML `.docx`).

Verifies:
  1. Zero unfilled placeholders in active conditional branches
  2. Zero sample/template leftovers (`example.vn`, sample company names & MSTs)
  3. Zero repealed/outdated Vietnamese laws & strict dynamic regime hygiene
  4. Exact arithmetic integrity (line-item qty * unitPrice == amount, VAT rates
     0/5/8/10%, KCT software maintenance, billing periods, term dates, copies sum)
  5. Vietnamese 2026 legal & SLA guardrails (Art. 301 Commercial Law 8% cap on
     both penalty & SLA Service Credit, Art. 418.3 Civil Code dual penalty +
     damages, Art. 23 Law 91 <72h breach notice, Art. 5 Decree 356 deletion SLA,
     Art. 7.1 & 17 Decree 356 cross-border 7 clauses & DTIA, CR Hour-Bank,
     P1-P4 matrix, Handover transition, VIAC vs Court)
  6. Cross-document consistency & Decree 30/2020 A4 formatting across JSON,
     HTML, and DOCX (pure stdlib zipfile + xml.etree.ElementTree).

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
    ("Tên công ty mẫu (Vận tải Bắc Nam)", re.compile(r"Vận\s+tải\s+và\s+Logistics\s+Bắc\s+Nam", re.I)),
    ("Tên công ty mẫu (Phần mềm An Phát)", re.compile(r"Giải\s+pháp\s+Phần\s+mềm\s+An\s+Phát", re.I)),
    ("Mã số thuế mẫu (0108877661/2)", re.compile(r"\b010887766[12]\b")),
    ("Tên công ty mẫu skill khác (Minh Tâm / Đông Phương)", re.compile(r"Công ty\s+(?:TNHH\s+Công nghệ\s+Minh\s+Tâm|Cổ phần\s+Thương mại\s+Đông\s+Phương)", re.I)),
    ("Mã số thuế mẫu skill khác (0109988771/2)", re.compile(r"\b010998877[12]\b")),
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
    ("Thông tư 13/2020/TT-BTTTT (hết hiệu lực từ 01/01/2026 theo Luật 71/2025)", re.compile(r"\b13/2020/TT-BTTTT\b", re.I)),
]


@dataclass
class CheckResult:
    category: str
    code: str
    status: str  # PASS | WARN | FAIL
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


def fmt_pct(pct: float | int) -> str:
    val = float(pct)
    if abs(val - round(val)) < 1e-9:
        return f"{int(round(val))}%"
    return f"{val:.2f}".rstrip("0").rstrip(".").replace(".", ",") + "%"


def parse_iso_date(value: Any) -> dt.date | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        return dt.date.fromisoformat(value.strip()[:10])
    except ValueError:
        return None


def get_inactive_branch_prefixes(profile: dict[str, Any]) -> tuple[set[str], tuple[str, ...]]:
    party_a = profile.get("partyA") or {}
    party_b = profile.get("partyB") or {}
    cr = profile.get("crHourBank") or {}
    sla = profile.get("slaAndSupport") or {}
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

    if not bool(cr.get("enabled", True)):
        exact_ignored.update({
            "crHourBank.includedHoursPerCycle",
            "crHourBank.rolloverCapPercent",
            "crHourBank.overageHourlyRateVnd",
        })
        prefix_ignored.append("crHourBank.eligibleMinorTasks")
    elif str(cr.get("rolloverPolicy") or "no_rollover").lower() != "rollover_next_cycle_cap":
        exact_ignored.add("crHourBank.rolloverCapPercent")

    if not bool(sla.get("serviceCreditEnabled", True)):
        exact_ignored.add("slaAndSupport.maxServiceCreditCapPercent")
        prefix_ignored.append("slaAndSupport.serviceCreditTiers")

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
    for k in ("name", "address", "phone", "email", "bankAccountNo", "bankName"):
        if not str(party.get(k) or "").strip():
            missing.append(f"{label}.{k}")
    if ent == "individual":
        if not str(party.get("businessLicenseOrIdNo") or "").strip():
            missing.append(f"{label}.businessLicenseOrIdNo (CCCD)")
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(party.get("idIssueDate") or "").strip()):
            missing.append(f"{label}.idIssueDate")
        if not str(party.get("idIssuePlace") or "").strip():
            missing.append(f"{label}.idIssuePlace")
    else:
        for k in ("taxOrBudgetCode", "representativeName", "representativeTitle"):
            if not str(party.get(k) or "").strip():
                missing.append(f"{label}.{k}")
    return missing


def validate_maint_contract(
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
    cr = profile.get("crHourBank") or {}
    term = profile.get("termAndRenewal") or {}
    pricing = profile.get("pricingAndPayment") or {}
    sla = profile.get("slaAndSupport") or {}
    data_sec = profile.get("dataAndSecurity") or {}
    liab = profile.get("liabilityAndTermination") or {}
    dispute = profile.get("disputeResolution") or {}

    regime = str(meta.get("governingRegime") or "commercial").lower()
    forum = str(dispute.get("forum") or "court").lower()
    uses_pii = bool(data_sec.get("usesPersonalData", True))
    residency = str(data_sec.get("dataResidency") or "vietnam_only").lower()

    # 1. Placeholders in JSON (branch-aware)
    exact_ig, prefix_ig = get_inactive_branch_prefixes(profile)
    phs = find_placeholders_in_obj(profile, exact_ignored=exact_ig, prefix_ignored=prefix_ig)
    if phs:
        preview = "; ".join(f"{p}={m}" for p, m in phs[:6])
        more = f" (+{len(phs) - 6} vị trí)" if len(phs) > 6 else ""
        add("Chống bỏ trống", "JSON-PLACEHOLDERS", "FAIL", f"Còn {len(phs)} ô chưa điền trong maint-profile.json: {preview}{more}.")
    else:
        add("Chống bỏ trống", "JSON-PLACEHOLDERS", "PASS", "Không còn placeholder chưa điền nào trong các nhánh đang kích hoạt của maint-profile.json.")

    # 2. Sample leftovers & forbidden terms
    raw_json = json.dumps(profile, ensure_ascii=False)
    sample_hits = [lbl for lbl, rx in SAMPLE_LEFTOVER_PATTERNS if rx.search(raw_json)]
    for t_str in forbidden_terms:
        if t_str and t_str.lower() in raw_json.lower():
            sample_hits.append(f"Từ khóa cấm ({t_str})")
    if sample_hits:
        add("Chống sót dữ liệu mẫu", "SAMPLE-LEFTOVER", "FAIL", f"Phát hiện dữ liệu ví dụ / từ khóa cấm còn sót trong JSON: {', '.join(sample_hits)}.")
    else:
        add("Chống sót dữ liệu mẫu", "SAMPLE-LEFTOVER", "PASS", "Không phát hiện dữ liệu ví dụ (example.vn, Bắc Nam, An Phát...) trong JSON.")

    # 3. Repealed laws in JSON
    repealed_json = [lbl for lbl, rx in REPEALED_LAW_PATTERNS if rx.search(raw_json)]
    if repealed_json:
        add("Hiệu lực pháp luật 2026", "REPEALED-LAW-JSON", "FAIL", f"Phát hiện dẫn chiếu văn bản đã hết hiệu lực trong JSON: {'; '.join(repealed_json)}.")
    else:
        add("Hiệu lực pháp luật 2026", "REPEALED-LAW-JSON", "PASS", "Không dẫn chiếu văn bản hết hiệu lực trong JSON.")

    # 4. Party identity & Meta dates/copies
    miss_a = check_party(party_a, "partyA")
    miss_b = check_party(party_b, "partyB")
    if miss_a or miss_b:
        add("Chủ thể ký kết", "PARTY-REQ", "FAIL", f"Thiếu trường định danh bắt buộc: {', '.join(miss_a + miss_b)}.")
    else:
        add("Chủ thể ký kết", "PARTY-REQ", "PASS", f"Đủ trường định danh hợp lệ (Bên A: {party_a.get('entityType')}, Bên B: {party_b.get('entityType')}).")

    if not parse_iso_date(meta.get("signingDate")):
        add("Thông tin chung", "SIGNING-DATE", "FAIL", "Thiếu ngày ký Hợp đồng hợp lệ (contractMeta.signingDate, định dạng YYYY-MM-DD).")
    else:
        add("Thông tin chung", "SIGNING-DATE", "PASS", f"Ngày ký hợp lệ: {meta.get('signingDate')}.")

    sd = parse_iso_date(term.get("startDate"))
    ed = parse_iso_date(term.get("endDate"))
    tm = safe_int(term.get("termMonths"), 0)
    if not sd or not ed or ed <= sd or tm <= 0:
        add("Thời hạn bảo trì", "TERM-DATES", "FAIL", f"Thời hạn bảo trì không hợp lệ: termMonths={tm}, startDate={term.get('startDate')}, endDate={term.get('endDate')} (cần endDate > startDate).")
    else:
        add("Thời hạn bảo trì", "TERM-DATES", "PASS", f"Thời hạn bảo trì hợp lệ: {tm:02d} tháng ({sd.isoformat()} → {ed.isoformat()}).")

    tot_c = safe_int(meta.get("originalCopiesTotal"), 0)
    ca = safe_int(meta.get("copiesPartyA"), 0)
    cb_cnt = safe_int(meta.get("copiesPartyB"), 0)
    if tot_c <= 0 or ca + cb_cnt != tot_c:
        add("Thông tin chung", "COPIES-SUM", "FAIL", f"Số bản gốc không khớp: copiesPartyA ({ca}) + copiesPartyB ({cb_cnt}) != originalCopiesTotal ({tot_c}).")
    else:
        add("Thông tin chung", "COPIES-SUM", "PASS", f"Số bản gốc khớp chính xác ({ca} + {cb_cnt} = {tot_c} bản).")

    # 5. Arithmetic & 2026 VAT Separation
    maint_items = pricing.get("maintenanceItems") or []
    infra_items = pricing.get("infrastructureRenewalItems") or []
    default_sw_exempt = bool(pricing.get("softwareMaintenanceVatExempt", True))

    maint_sub = 0
    maint_vat = 0
    infra_sub = 0
    infra_vat = 0
    line_math_errs: list[str] = []
    bad_vat_rates: list[str] = []
    taxed_maint_warn = False

    if not maint_items:
        add("Số học & Giá trị", "MAINT-EMPTY", "FAIL", "Danh mục phí bảo trì phần mềm (pricingAndPayment.maintenanceItems) đang trống.")
    else:
        for idx, it in enumerate(maint_items, start=1):
            qty = safe_float(it.get("qty"), 1.0)
            up = safe_int(it.get("unitPriceVnd"), 0)
            amt = safe_int(it.get("amountVnd"), 0)
            if up > 0 and amt > 0 and abs(int(round(qty * up)) - amt) > 1:
                line_math_errs.append(f"MT{idx} ({it.get('name')}): qty×unitPrice={fmt_vnd(int(round(qty * up)))} != amountVnd={fmt_vnd(amt)}")
            eff_amt = amt if amt > 0 else int(round(qty * up))
            exempt = bool(it.get("vatExempt", default_sw_exempt))
            rate = 0.0 if exempt else safe_float(it.get("vatRatePercent"), 0.0)
            if rate not in (0.0, 5.0, 8.0, 10.0):
                bad_vat_rates.append(f"{it.get('name')} ({rate}%)")
            if not exempt and rate > 0:
                taxed_maint_warn = True
            maint_sub += eff_amt
            maint_vat += int(round(eff_amt * rate / 100.0))

    for idx, it in enumerate(infra_items, start=1):
        qty = safe_float(it.get("qty"), 1.0)
        up = safe_int(it.get("unitPriceVnd"), 0)
        amt = safe_int(it.get("amountVnd"), 0)
        if up > 0 and amt > 0 and abs(int(round(qty * up)) - amt) > 1:
            line_math_errs.append(f"HT{idx} ({it.get('name')}): qty×unitPrice={fmt_vnd(int(round(qty * up)))} != amountVnd={fmt_vnd(amt)}")
        eff_amt = amt if amt > 0 else int(round(qty * up))
        exempt = bool(it.get("vatExempt", False))
        rate = 0.0 if exempt else safe_float(it.get("vatRatePercent"), 8.0)
        if rate not in (0.0, 5.0, 8.0, 10.0):
            bad_vat_rates.append(f"{it.get('name')} ({rate}%)")
        infra_sub += eff_amt
        infra_vat += int(round(eff_amt * rate / 100.0))

    total_pre = maint_sub + infra_sub
    total_vat = maint_vat + infra_vat
    grand_total = total_pre + total_vat

    if line_math_errs:
        add("Số học & Giá trị", "ITEM-MATH", "FAIL", "Sai lệch số học dòng chi tiết: " + "; ".join(line_math_errs) + ".")
    elif maint_sub <= 0:
        add("Số học & Giá trị", "MAINT-SUM", "FAIL", "Tổng phí bảo trì phần mềm phải > 0 VNĐ.")
    else:
        add("Số học & Giá trị", "MAINT-SUM", "PASS", f"Tổng trước thuế {fmt_vnd(total_pre)} VNĐ (Bảo trì PM: {fmt_vnd(maint_sub)} | Hạ tầng: {fmt_vnd(infra_sub)}) + VAT {fmt_vnd(total_vat)} = {fmt_vnd(grand_total)} VNĐ.")

    if bad_vat_rates:
        add("Thuế GTGT 2026", "VAT-RATE", "FAIL", f"Thuế suất GTGT không hợp lệ tại Việt Nam (chỉ 0/5/8/10%): {', '.join(bad_vat_rates)}.")
    elif taxed_maint_warn:
        add("Thuế GTGT 2026", "SW-VAT-EXEMPT", "WARN", "Có hạng mục bảo trì phần mềm đang tính thuế GTGT > 0% — lưu ý dịch vụ bảo trì phần mềm thuộc diện KHÔNG CHỊU THUẾ GTGT theo K21 Điều 5 Luật 48/2024/QH15 & K13 Điều 4 NĐ 181/2025/NĐ-CP.")
    else:
        add("Thuế GTGT 2026", "SW-VAT-EXEMPT", "PASS", "Bóc tách thuế GTGT 2026 chuẩn xác (Bảo trì PM KCT; Hạ tầng áp đúng thuế suất từng dòng).")

    bp_cnt = safe_int(pricing.get("billingPeriodsCount"), 0)
    if bp_cnt <= 0:
        add("Thanh toán định kỳ", "BILLING-PERIODS", "FAIL", "Số kỳ thanh toán (pricingAndPayment.billingPeriodsCount) phải ≥ 1.")
    else:
        add("Thanh toán định kỳ", "BILLING-PERIODS", "PASS", f"Lịch thanh toán chia đều {bp_cnt} kỳ ({pricing.get('billingCycle', 'quarterly')}, {pricing.get('paymentTiming', 'postpaid')}).")

    # 6. CR Hour-Bank, SLA Matrix, Service Credit & Penalty Guardrails
    if bool(cr.get("enabled", True)):
        cr_h = safe_int(cr.get("includedHoursPerCycle"), 0)
        cr_r = safe_int(cr.get("overageHourlyRateVnd"), 0)
        cr_pol = str(cr.get("rolloverPolicy") or "no_rollover").lower()
        cr_cap = safe_float(cr.get("rolloverCapPercent"), 0.0)
        cr_errs = []
        if cr_h <= 0:
            cr_errs.append("includedHoursPerCycle <= 0")
        if cr_r <= 0:
            cr_errs.append("overageHourlyRateVnd <= 0")
        if cr_pol == "rollover_next_cycle_cap" and not (0 < cr_cap <= 100):
            cr_errs.append(f"rolloverCapPercent={cr_cap} phải trong (0, 100]")
        if cr_errs:
            add("Gói giờ công CR", "CR-HOURS", "FAIL", f"Cấu hình CR Hour-Bank chưa hợp lệ: {', '.join(cr_errs)}.")
        else:
            add("Gói giờ công CR", "CR-HOURS", "PASS", f"Gói CR Hour-Bank hợp lệ: {cr_h} giờ/{cr.get('cycleUnit', 'quý')} ({cr_pol}), vượt gói {fmt_vnd(cr_r)} VNĐ/giờ.")

    sev = sla.get("severityMatrix") or []
    sev_blob = " ".join(str(x.get("level", "")) for x in sev)
    missing_p = [p for p in ("P1", "P2", "P3", "P4") if p not in sev_blob]
    if missing_p:
        add("Ma trận SLA", "SLA-MATRIX", "FAIL", f"Ma trận SLA thiếu cấp độ sự cố bắt buộc: {', '.join(missing_p)}.")
    else:
        add("Ma trận SLA", "SLA-MATRIX", "PASS", "Đầy đủ ma trận SLA 04 cấp độ P1–P4.")

    uptime = safe_float(sla.get("uptimeTargetPercent"), 0.0)
    if not (90.0 <= uptime <= 100.0):
        add("Ma trận SLA", "SLA-UPTIME", "FAIL", f"Mục tiêu Uptime ({uptime}%) nằm ngoài ngưỡng hợp lý [90%, 100%].")
    else:
        add("Ma trận SLA", "SLA-UPTIME", "PASS", f"Mục tiêu Uptime hợp lệ: {fmt_pct(uptime)}.")

    sc_enabled = bool(sla.get("serviceCreditEnabled", True))
    sc_cap = safe_float(sla.get("maxServiceCreditCapPercent"), 8.0)
    pen_cap = safe_float(liab.get("maxPenaltyCapPercent"), 8.0)
    if sc_enabled:
        tier_max = max((safe_float(t.get("creditPercentOfCycleFee"), 0.0) for t in (sla.get("serviceCreditTiers") or [])), default=0.0)
        if tier_max > sc_cap + 1e-6:
            add("Chế tài & SLA Credit", "SLA-TIER-EXCEEDS-CAP", "FAIL", f"Bậc giảm trừ phí SLA ({tier_max}%) vượt quá trần maxServiceCreditCapPercent ({sc_cap}%).")
        if regime == "commercial" and sc_cap > 8.0:
            add("Chế tài & SLA Credit", "SLA-CREDIT-CAP-8", "FAIL", f"Hợp đồng Thương mại có trần giảm trừ phí SLA {sc_cap}% VƯỢT TRẦN 8% theo Điều 301 Luật Thương mại 36/2005/QH11!")
        else:
            add("Chế tài & SLA Credit", "SLA-CREDIT-CAP-8", "PASS", f"Trần giảm trừ phí SLA ({sc_cap}%) phù hợp chế độ pháp lý '{regime}'.")

    if regime == "commercial" and pen_cap > 8.0:
        add("Chế tài & Pháp lý", "PENALTY-CAP-8", "FAIL", f"Hợp đồng Thương mại có trần phạt vi phạm {pen_cap}% VƯỢT TRẦN 8% theo Điều 301 Luật Thương mại 36/2005/QH11!")
    elif pen_cap <= 0:
        add("Chế tài & Pháp lý", "PENALTY-CAP", "WARN", "Trần phạt vi phạm đang <= 0%.")
    else:
        add("Chế tài & Pháp lý", "PENALTY-CAP-8", "PASS", f"Trần phạt vi phạm ({pen_cap}%) phù hợp chế độ '{regime}'.")

    if regime == "civil":
        custom_ir = str(pricing.get("latePaymentInterestRule") or "")
        ir_matches = re.findall(r"(\d+(?:[.,]\d+)?)\s*%\s*/\s*năm", custom_ir, re.I)
        excess = [float(x.replace(",", ".")) for x in ir_matches if float(x.replace(",", ".")) > 20.0]
        if excess:
            add("Chế tài & Pháp lý", "CIVIL-INTEREST-20", "WARN", f"Hợp đồng Dân sự có lãi chậm trả ({max(excess)}%/năm) vượt trần 20%/năm theo K1 Điều 468 BLDS 2015.")

    ho_days = safe_int(liab.get("handoverTransitionDays"), 0)
    if ho_days <= 0:
        add("Bàn giao chuyển tiếp", "HANDOVER-DAYS", "FAIL", "Thiếu thời hạn bàn giao chuyển tiếp khi chấm dứt (liabilityAndTermination.handoverTransitionDays phải > 0).")
    else:
        add("Bàn giao chuyển tiếp", "HANDOVER-DAYS", "PASS", f"Có điều khoản bàn giao chuyển tiếp (Handover) {ho_days:02d} ngày khi chấm dứt.")

    # 7. Personal Data Protection & Cross-Border
    if uses_pii:
        notify_h = safe_int(data_sec.get("incidentNotifyHoursBToA"), 0)
        if notify_h <= 0 or notify_h >= 72:
            add("Bảo vệ DLCN", "BREACH-72H", "FAIL", f"Hạn Bên B báo sự cố DLCN ({notify_h} giờ) phải > 0 và < 72 giờ để kịp mốc Mẫu 08 Cục A05 (Điều 23 Luật 91/2025 & Điều 28–29 NĐ 356/2025)!")
        elif notify_h > 24:
            add("Bảo vệ DLCN", "BREACH-72H", "WARN", f"Hạn báo sự cố ({notify_h} giờ) > 24 giờ — khuyến nghị rút ≤ 24 giờ để bảo đảm biên độ an toàn cho mốc 72 giờ.")
        else:
            add("Bảo vệ DLCN", "BREACH-72H", "PASS", f"Hạn Bên B báo sự cố DLCN ({notify_h} giờ ≤ 24 giờ) an toàn cho mốc 72 giờ Luật 91/2025.")

        del_d = safe_int(data_sec.get("dataReturnAndDeletionWorkDays"), 10)
        if del_d > 15:
            add("Bảo vệ DLCN", "DEL-SLA", "WARN", f"Thời hạn xóa bản sao dữ liệu ({del_d} ngày LV) > 15 ngày — khuyến nghị ≤ 10–15 ngày LV theo Điều 5 NĐ 356/2025.")
        else:
            add("Bảo vệ DLCN", "DEL-SLA", "PASS", f"Thời hạn xóa bản sao dữ liệu ({del_d} ngày LV) phù hợp SLA Điều 5 NĐ 356/2025.")

        if residency == "cross_border_approved":
            cb = data_sec.get("crossBorderDetails") or {}
            cb_miss = []
            if not (cb.get("recipientCountries") or []):
                cb_miss.append("recipientCountries")
            if not (cb.get("services") or []):
                cb_miss.append("services")
            if not str(cb.get("dtiaResponsibility") or "").strip():
                cb_miss.append("dtiaResponsibility")
            if not str(cb.get("recipientLawSafeguards") or "").strip():
                cb_miss.append("recipientLawSafeguards")
            if cb.get("mandatory7ClausesIncluded") is not True:
                cb_miss.append("mandatory7ClausesIncluded!=true")
            if cb_miss:
                add("Chuyển DLCN Xuyên biên giới", "CB-DPA-7", "FAIL", f"dataResidency='cross_border_approved' nhưng thiếu cấu hình DPA 07 nội dung / DTIA: {', '.join(cb_miss)}.")
            else:
                add("Chuyển DLCN Xuyên biên giới", "CB-DPA-7", "PASS", "Đủ phân định DTIA 60 ngày & 07 nội dung DPA xuyên biên giới (K1 Đ7 & Đ17 NĐ 356/2025).")
        else:
            add("Lưu trữ dữ liệu", "VN-RESIDENCY", "PASS", "Cam kết lưu trữ dữ liệu 100% tại Việt Nam (không chuyển xuyên biên giới).")
    else:
        add("Bảo vệ DLCN", "NO-PII-MODE", "PASS", "Chế độ không xử lý dữ liệu cá nhân (usesPersonalData=false); áp dụng quản trị dữ liệu phi cá nhân theo Luật 60/2024.")

    # 8. Dispute resolution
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

    # 9. Cross-document consistency (HTML + DOCX)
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
            sys_name = str(meta.get("systemName") or "").strip()
            name_a = str(party_a.get("name") or "").strip()
            name_b = str(party_b.get("name") or "").strip()
            code_a = str(party_a.get("businessLicenseOrIdNo") if str(party_a.get("entityType")).lower() == "individual" else party_a.get("taxOrBudgetCode") or "").strip()
            code_b = str(party_b.get("businessLicenseOrIdNo") if str(party_b.get("entityType")).lower() == "individual" else party_b.get("taxOrBudgetCode") or "").strip()

            core_checks = [
                ("Số HĐ", contract_no),
                ("Tên hệ thống", sys_name),
                ("Tên Bên A", name_a),
                ("Tên Bên B", name_b),
                ("MST/CCCD Bên A", code_a),
                ("MST/CCCD Bên B", code_b),
                ("Tổng trước thuế", fmt_vnd(total_pre)),
                ("Tổng VAT", fmt_vnd(total_vat)),
                ("Tổng thanh toán", fmt_vnd(grand_total)),
                ("Uptime", fmt_pct(uptime)),
            ]

            def check_rendered_text(plain_txt: str, fname: str, kind: str) -> None:
                ph = PLACEHOLDER_RE.findall(plain_txt)
                if ph:
                    add(f"Tệp {kind}", f"{kind}-PLACEHOLDERS", "FAIL", f"{fname} còn {len(ph)} chỗ trống chưa điền (VD: {ph[0]}).")
                else:
                    add(f"Tệp {kind}", f"{kind}-PLACEHOLDERS", "PASS", f"{fname} sạch 100% placeholder.")

                rep = [lbl for lbl, rx in REPEALED_LAW_PATTERNS if rx.search(plain_txt)]
                if rep:
                    add(f"Tệp {kind}", f"{kind}-REPEALED-LAW", "FAIL", f"{fname} dẫn chiếu văn bản hết hiệu lực: {'; '.join(rep)}.")

                samp = [lbl for lbl, rx in SAMPLE_LEFTOVER_PATTERNS if rx.search(plain_txt)]
                for t_str in forbidden_terms:
                    if t_str and t_str.lower() in plain_txt.lower():
                        samp.append(f"Từ khóa cấm ({t_str})")
                if samp:
                    add(f"Tệp {kind}", f"{kind}-SAMPLE", "FAIL", f"{fname} còn sót dữ liệu ví dụ/cấm: {', '.join(samp)}.")

                mismatches = [lbl for lbl, val in core_checks if val and not PLACEHOLDER_RE.search(val) and val not in plain_txt]
                # Dynamic regime & branch checks
                if regime == "civil":
                    if "Khoản 3 Điều 418" not in plain_txt:
                        mismatches.append("Thiếu thỏa thuận đồng thời phạt+BTTH theo K3 Điều 418 BLDS")
                    if "Luật Thương mại số 36/2005/QH11" in plain_txt:
                        mismatches.append("HĐ Dân sự nhưng vẫn dẫn chiếu Luật Thương mại 36/2005/QH11")
                if regime != "public_budget" and "Luật Đấu thầu" in plain_txt:
                    mismatches.append("HĐ tư nhân nhưng dẫn chiếu Luật Đấu thầu")
                if regime == "public_budget" and "Luật Đấu thầu" not in plain_txt:
                    mismatches.append("HĐ vốn NSNN nhưng thiếu căn cứ Luật Đấu thầu")
                if forum == "viac" and "Trung tâm Trọng tài Quốc tế Việt Nam (VIAC)" not in plain_txt:
                    mismatches.append("Chọn VIAC nhưng thiếu điều khoản mẫu VIAC")
                if forum == "court" and "Luật Trọng tài thương mại" in plain_txt:
                    mismatches.append("Chọn Tòa án nhưng vẫn dẫn chiếu Luật Trọng tài thương mại")
                if uses_pii and residency == "cross_border_approved":
                    if "07 nội dung bắt buộc" not in plain_txt or "Khoản 2 Điều 17" not in plain_txt:
                        mismatches.append("Thiếu cụm '07 nội dung bắt buộc' hoặc 'Khoản 2 Điều 17' NĐ 356 cho chuyển DLCN xuyên biên giới")
                if not uses_pii and "KHÔNG PHÁT SINH XỬ LÝ DỮ LIỆU CÁ NHÂN" not in plain_txt:
                    mismatches.append("usesPersonalData=false nhưng Phụ lục D không chuyển sang chế độ phi cá nhân")

                if mismatches:
                    add(f"Nhất quán chéo {kind}", f"{kind}-CONSISTENCY", "FAIL", f"{fname} lệch/thiếu trường đối chiếu: {', '.join(mismatches)}.")
                else:
                    add(f"Nhất quán chéo {kind}", f"{kind}-CONSISTENCY", "PASS", f"{fname} khớp 100% định danh, số tiền, SLA & nhánh pháp lý với JSON.")

            for hf in html_files:
                raw_h = hf.read_text(encoding="utf-8", errors="ignore")
                plain_h = html.unescape(raw_h)
                if "20mm 15mm 20mm 30mm" not in raw_h:
                    add("Thể thức NĐ 30/2020", "HTML-MARGINS", "WARN", f"{hf.name} không khớp lề chuẩn A4 NĐ 30/2020 (20mm 15mm 20mm 30mm).")
                else:
                    add("Thể thức NĐ 30/2020", "HTML-MARGINS", "PASS", f"{hf.name} khóa đúng lề chuẩn A4 Nghị định 30/2020/NĐ-CP.")
                check_rendered_text(plain_h, hf.name, "HTML")

            for df in docx_files:
                plain_d, raw_doc_xml, xml_errs = extract_docx_text_and_xml(df)
                if xml_errs:
                    add("Tệp DOCX", "DOCX-XML", "FAIL", f"{df.name} lỗi cấu trúc OOXML: {'; '.join(xml_errs)}.")
                    continue
                add("Tệp DOCX", "DOCX-XML", "PASS", f"{df.name} vượt qua kiểm tra toàn vẹn ZIP & cú pháp OOXML.")

                has_a4 = 'w:w="11906"' in raw_doc_xml and 'w:h="16838"' in raw_doc_xml
                has_mar = 'w:top="1134"' in raw_doc_xml and 'w:right="850"' in raw_doc_xml and 'w:bottom="1134"' in raw_doc_xml and 'w:left="1701"' in raw_doc_xml
                if not (has_a4 and has_mar):
                    add("Thể thức NĐ 30/2020", "DOCX-MARGINS", "WARN", f"{df.name} không khớp kích thước A4 hoặc lề 20/15/20/30mm chuẩn NĐ 30/2020.")
                else:
                    add("Thể thức NĐ 30/2020", "DOCX-MARGINS", "PASS", f"{df.name} khóa đúng khổ giấy A4 (11906×16838 twips) & lề 20/15/20/30mm chuẩn NĐ 30/2020.")
                check_rendered_text(plain_d, df.name, "DOCX")

    return results


def render_markdown(profile_path: Path, output_dir: Path | None, results: list[CheckResult]) -> str:
    fails = [r for r in results if r.status == "FAIL"]
    warns = [r for r in results if r.status == "WARN"]
    passes = [r for r in results if r.status == "PASS"]
    verdict = "FAIL — CHƯA ĐỦ ĐIỀU KIỆN KÝ KẾT" if fails else ("PASS WITH WARNINGS" if warns else "PASS — SẴN SÀNG KÝ KẾT")
    today_str = dt.date.today().isoformat()

    lines = [
        "# Báo cáo Kiểm định Pháp lý, Số học & Nhất quán Hợp đồng Bảo trì Phần mềm",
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
        description="Validate Vietnamese Software Maintenance & SLA Retainer Contract (JSON + HTML + DOCX) against 2026 legal & arithmetic rules."
    )
    parser.add_argument("--profile", required=True, help="Path to maint-profile.json")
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
    results = validate_maint_contract(profile, out_dir, args.forbidden_term)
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
