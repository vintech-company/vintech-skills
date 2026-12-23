#!/usr/bin/env python3
"""
Independent legal, mathematical, and cross-document consistency validator for
Vietnamese Software Development Contracts (`contract-profile.json` + rendered
A4 HTML + native OOXML `.docx`).

Verifies:
  1. Zero unfilled placeholders ([CẦN ĐIỀN...], [TODO], [TBD], {{...}})
  2. Zero sample/template leftovers (example.vn, example.com, fictional sample names/MSTs)
  3. Zero repealed/outdated Vietnamese laws (NĐ 13/2023, Luật 13/2008, 51/2005, 67/2006, 24/2018, 86/2015, TT 78/2021, NĐ 130/2018, TT 13/2020)
  4. Exact arithmetic integrity (modules, infra, VAT separation, installment sum = 100%, milestone weight sum = 100%, original copies sum)
  5. Vietnamese 2026 legal guardrails (Art. 301 Commercial Law 8% penalty cap, Art. 418.3 Civil Code dual penalty+damages, Art. 23 Law 91 <72h breach notice, Art. 5 Decree 356 deletion margin, Art. 7.1 & 17 Decree 356 cross-border 7 clauses & DTIA, Art. 5.21 VAT Law 48/2024 software exemption, individual vs enterprise IDs, VIAC vs Court completeness)
  6. Cross-document consistency & Decree 30/2020 A4 formatting across JSON, HTML, and DOCX (parsing `.docx` XML via stdlib zipfile + xml.etree.ElementTree).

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
    ("Tên công ty mẫu (Minh Tâm)", re.compile(r"Công ty\s+TNHH\s+Công nghệ\s+Minh\s+Tâm", re.I)),
    ("Tên công ty mẫu (Đông Phương)", re.compile(r"Công ty\s+Cổ phần\s+Thương mại\s+Đông\s+Phương", re.I)),
    ("Mã số thuế mẫu (0109988771/2)", re.compile(r"\b010998877[12]\b")),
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


def get_inactive_branch_prefixes(profile: dict[str, Any]) -> tuple[set[str], tuple[str, ...]]:
    """Return exact paths and path prefixes belonging to inactive conditional branches."""
    meta = profile.get("contractMeta") or {}
    party_a = profile.get("partyA") or {}
    party_b = profile.get("partyB") or {}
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

    if str(meta.get("pricingModel") or "fixed_price").lower() != "tm_with_cap":
        exact_ignored.add("contractMeta.tmMonthlyRateCapNote")

    if not bool(data_sec.get("eInvoiceOrETransactionCompliance", False)):
        exact_ignored.add("dataAndSecurity.eInvoiceOrETransactionNote")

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
    if not str(party.get("name") or "").strip():
        missing.append(f"{label}.name")
    if not str(party.get("address") or "").strip():
        missing.append(f"{label}.address")
    if not str(party.get("phone") or "").strip():
        missing.append(f"{label}.phone")
    if not str(party.get("email") or "").strip():
        missing.append(f"{label}.email")
    if not str(party.get("bankAccountNo") or "").strip():
        missing.append(f"{label}.bankAccountNo")
    if not str(party.get("bankName") or "").strip():
        missing.append(f"{label}.bankName")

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


def validate_contract(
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
    scope = profile.get("scope") or {}
    sched = profile.get("scheduleAndAcceptance") or {}
    pricing = profile.get("pricingAndPayment") or {}
    data_sec = profile.get("dataAndSecurity") or {}
    warranty = profile.get("warrantyAndMaintenance") or {}
    cr_liab = profile.get("changeRequestAndLiability") or {}
    dispute = profile.get("disputeResolution") or {}

    regime = str(meta.get("governingRegime") or "commercial").lower()
    pricing_model = str(meta.get("pricingModel") or "fixed_price").lower()
    forum = str(dispute.get("forum") or "court").lower()
    residency = str(data_sec.get("dataResidency") or "vietnam_only").lower()

    # 1. Placeholders in JSON (branch-aware!)
    exact_ig, prefix_ig = get_inactive_branch_prefixes(profile)
    phs = find_placeholders_in_obj(profile, exact_ignored=exact_ig, prefix_ignored=prefix_ig)
    if phs:
        preview = "; ".join(f"{p}={m}" for p, m in phs[:6])
        more = f" (+{len(phs) - 6} vị trí)" if len(phs) > 6 else ""
        add("Chống bỏ trống", "JSON-PLACEHOLDERS", "FAIL", f"Còn {len(phs)} ô chưa điền trong contract-profile.json: {preview}{more}.")
    else:
        add("Chống bỏ trống", "JSON-PLACEHOLDERS", "PASS", "Không còn placeholder chưa điền nào trong các nhánh đang kích hoạt của contract-profile.json.")

    # 2. Sample leftovers & custom forbidden terms in JSON
    raw_json = json.dumps(profile, ensure_ascii=False)
    sample_hits = [lbl for lbl, rx in SAMPLE_LEFTOVER_PATTERNS if rx.search(raw_json)]
    for term in forbidden_terms:
        if term and term.lower() in raw_json.lower():
            sample_hits.append(f"Từ khóa cấm ({term})")
    if sample_hits:
        add("Chống sót dữ liệu mẫu", "SAMPLE-LEFTOVER", "FAIL", f"Phát hiện dữ liệu ví dụ / từ khóa cấm còn sót trong JSON: {', '.join(sample_hits)}.")
    else:
        add("Chống sót dữ liệu mẫu", "SAMPLE-LEFTOVER", "PASS", "Không phát hiện dữ liệu ví dụ (example.vn, Minh Tâm, Đông Phương...) trong JSON.")

    # 3. Repealed law check in JSON
    repealed_json = [lbl for lbl, rx in REPEALED_LAW_PATTERNS if rx.search(raw_json)]
    if repealed_json:
        add("Hiệu lực pháp luật 2026", "REPEALED-LAW-JSON", "FAIL", f"Phát hiện dẫn chiếu văn bản đã hết hiệu lực trong JSON: {'; '.join(repealed_json)}.")
    else:
        add("Hiệu lực pháp luật 2026", "REPEALED-LAW-JSON", "PASS", "Không dẫn chiếu văn bản hết hiệu lực trong JSON.")

    # 4. Party identity completeness (enterprise/public vs individual)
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

    # Original copies sum check
    tot_c = safe_int(meta.get("originalCopiesTotal"), 0)
    ca = safe_int(meta.get("copiesPartyA"), 0)
    cb_cnt = safe_int(meta.get("copiesPartyB"), 0)
    if tot_c <= 0 or ca + cb_cnt != tot_c:
        add("Thông tin chung", "COPIES-SUM", "FAIL", f"Số bản gốc không khớp: copiesPartyA ({ca}) + copiesPartyB ({cb_cnt}) != originalCopiesTotal ({tot_c}).")
    else:
        add("Thông tin chung", "COPIES-SUM", "PASS", f"Số bản gốc khớp chính xác ({ca} + {cb_cnt} = {tot_c} bản).")

    # Pricing model T&M check
    if pricing_model == "tm_with_cap" and not str(meta.get("tmMonthlyRateCapNote") or "").strip():
        add("Mô hình giá", "TM-RATECARD", "FAIL", "pricingModel='tm_with_cap' nhưng thiếu bảng đơn giá ngày công & ngưỡng cảnh báo trần ngân sách (contractMeta.tmMonthlyRateCapNote).")
    else:
        add("Mô hình giá", "TM-RATECARD", "PASS", f"Mô hình định giá hợp lệ ({pricing_model}).")

    # 5. Arithmetic Integrity (Modules, Infra, VAT, Installments, Milestones)
    modules = scope.get("modules") or []
    infra_items = scope.get("infrastructureItems") or []
    sw_subtotal = 0
    feat_mismatch: list[str] = []
    if not modules:
        add("Số học & Giá trị", "MOD-EMPTY", "FAIL", "Danh sách phân hệ phần mềm (scope.modules) đang trống.")
    else:
        for idx, m in enumerate(modules, start=1):
            sub = safe_int(m.get("subtotalVnd"), 0)
            feats = m.get("features") or []
            pos_feat_sum = sum(safe_int(f.get("amountVnd"), 0) for f in feats)
            if pos_feat_sum > 0 and sub > 0 and pos_feat_sum != sub:
                feat_mismatch.append(f"Module {idx} ({m.get('name')}): tổng tính năng {fmt_vnd(pos_feat_sum)} != subtotalVnd {fmt_vnd(sub)}")
            sw_subtotal += sub if sub > 0 else pos_feat_sum
        if sw_subtotal <= 0:
            add("Số học & Giá trị", "MOD-SUM", "FAIL", "Tổng giá trị phát triển Phần mềm phải > 0 VNĐ.")
        elif feat_mismatch:
            add("Số học & Giá trị", "MOD-FEAT-SUM", "FAIL", "Sai lệch tổng tiền tính năng vs tổng Module: " + "; ".join(feat_mismatch) + ".")
        else:
            add("Số học & Giá trị", "MOD-SUM", "PASS", f"Tổng giá trị Phần mềm ({len(modules)} phân hệ): {fmt_vnd(sw_subtotal)} VNĐ.")

    default_infra_rate = safe_float(pricing.get("infraVatRatePercent"), 8.0)
    infra_subtotal = 0
    infra_vat = 0
    bad_vat_rates: list[str] = []
    for it in infra_items:
        amt = safe_int(it.get("amountVnd"), 0)
        rate = safe_float(it.get("vatRatePercent"), default_infra_rate) if it.get("vatRatePercent") is not None else default_infra_rate
        if rate not in (0.0, 5.0, 8.0, 10.0):
            bad_vat_rates.append(f"{it.get('name')} ({rate}%)")
        infra_subtotal += amt
        infra_vat += int(round(amt * rate / 100.0))
    if bad_vat_rates:
        add("Thuế GTGT", "INFRA-VAT-RATE", "FAIL", f"Thuế suất GTGT hạ tầng không hợp lệ tại Việt Nam (chỉ 0/5/8/10%): {', '.join(bad_vat_rates)}.")

    sw_exempt = bool(pricing.get("softwareVatExempt", True))
    sw_vat_rate = 0.0 if sw_exempt else safe_float(pricing.get("softwareVatRatePercent"), 0.0)
    sw_vat = int(round(sw_subtotal * sw_vat_rate / 100.0))
    total_pre_tax = sw_subtotal + infra_subtotal
    total_vat = sw_vat + infra_vat
    grand_total = total_pre_tax + total_vat

    if not sw_exempt and sw_vat_rate > 0:
        add(
            "Thuế GTGT",
            "SW-VAT-EXEMPT",
            "WARN",
            f"softwareVatExempt=false (đang tính {sw_vat_rate}% GTGT cho phần mềm) — lưu ý sản phẩm/dịch vụ phần mềm thuộc đối tượng KHÔNG CHỊU THUẾ GTGT theo K21 Điều 5 Luật 48/2024/QH15 & K13 Điều 4 NĐ 181/2025/NĐ-CP; cần kiểm tra lại kế toán thuế.",
        )
    else:
        add("Thuế GTGT", "SW-VAT-EXEMPT", "PASS", f"Bóc tách thuế GTGT hợp lệ: Phần mềm KCT ({fmt_vnd(sw_subtotal)} VNĐ); Hạ tầng ({fmt_vnd(infra_subtotal)} VNĐ + VAT {fmt_vnd(infra_vat)} VNĐ); Tổng = {fmt_vnd(grand_total)} VNĐ.")

    # Installment percentage sum = 100%
    installments = pricing.get("installments") or []
    inst_sum = sum(safe_float(x.get("percent"), 0.0) for x in installments)
    if not installments or abs(inst_sum - 100.0) > 0.01:
        add("Số học & Giá trị", "INSTALLMENT-100", "FAIL", f"Tổng tỷ lệ các đợt thanh toán phải bằng 100% (hiện tại: {inst_sum:.2f}% qua {len(installments)} đợt).")
    else:
        add("Số học & Giá trị", "INSTALLMENT-100", "PASS", f"Tổng tỷ lệ {len(installments)} đợt thanh toán đạt chính xác 100%.")

    # Milestone weights sum = 100%
    milestones = sched.get("milestones") or []
    ms_sum = sum(safe_float(x.get("weightPercent"), 0.0) for x in milestones)
    if not milestones or abs(ms_sum - 100.0) > 0.01:
        add("Tiến độ", "MILESTONE-100", "FAIL", f"Tổng tỷ trọng khối lượng các chặng tiến độ (milestones) phải bằng 100% (hiện tại: {ms_sum:.2f}% qua {len(milestones)} chặng).")
    else:
        add("Tiến độ", "MILESTONE-100", "PASS", f"Tổng tỷ trọng {len(milestones)} chặng tiến độ đạt chính xác 100%.")

    # 6. Legal Guardrails
    pen_cap = safe_float(cr_liab.get("maxPenaltyCapPercent"), 8.0)
    if regime == "commercial" and pen_cap > 8.0:
        add("Chế tài & Pháp lý", "PENALTY-CAP-8", "FAIL", f"Hợp đồng Thương mại có trần phạt vi phạm {pen_cap}% VƯỢT MỨC TRẦN 8% theo Điều 301 Luật Thương mại 36/2005/QH11 (phần vượt sẽ bị vô hiệu)!")
    elif pen_cap <= 0:
        add("Chế tài & Pháp lý", "PENALTY-CAP", "WARN", "Trần phạt vi phạm đang <= 0% — cần kiểm tra lại điều khoản ràng buộc tiến độ.")
    else:
        add("Chế tài & Pháp lý", "PENALTY-CAP-8", "PASS", f"Trần phạt vi phạm {pen_cap}% phù hợp chế độ pháp lý '{regime}'.")

    # Civil interest ceiling check (>20%/year under K1 Điều 468 BLDS 2015)
    if regime == "civil":
        custom_ir = str(pricing.get("latePaymentInterestRule") or "")
        ir_matches = re.findall(r"(\d+(?:[.,]\d+)?)\s*%\s*/\s*năm", custom_ir, re.I)
        excess_rates = [float(x.replace(",", ".")) for x in ir_matches if float(x.replace(",", ".")) > 20.0]
        if excess_rates:
            add(
                "Chế tài & Pháp lý",
                "CIVIL-INTEREST-20",
                "WARN",
                f"Hợp đồng Dân sự có thỏa thuận lãi chậm trả ({max(excess_rates)}%/năm) vượt trần 20%/năm theo Khoản 1 Điều 468 Bộ luật Dân sự 91/2015/QH13 (phần vượt 20%/năm không có hiệu lực).",
            )

    if data_sec.get("usesPersonalData", True):
        notify_h = safe_int(data_sec.get("incidentNotifyHoursBToA"), 0)
        if notify_h <= 0 or notify_h >= 72:
            add("Bảo vệ DLCN", "BREACH-72H", "FAIL", f"Thời hạn Bên B báo sự cố DLCN cho Bên A ({notify_h} giờ) phải > 0 và < 72 giờ để Bên A kịp nộp Mẫu số 08 tới Cục A05 theo Điều 23 Luật 91/2025/QH15 & Điều 28–29 NĐ 356/2025!")
        elif notify_h > 24:
            add("Bảo vệ DLCN", "BREACH-72H", "WARN", f"Thời hạn Bên B báo sự cố ({notify_h} giờ) > 24 giờ — khuyến nghị rút xuống ≤ 24 giờ để Bên A có đủ thời gian xác minh & nộp Mẫu 08 trong 72 giờ.")
        else:
            add("Bảo vệ DLCN", "BREACH-72H", "PASS", f"Hạn Bên B báo sự cố DLCN ({notify_h} giờ ≤ 24 giờ) bảo đảm biên độ an toàn cho mốc 72 giờ Luật 91/2025.")

        del_d = safe_int(data_sec.get("dataReturnAndDeletionWorkDays"), 15)
        if del_d > 15:
            add("Bảo vệ DLCN", "DEL-SLA", "WARN", f"Thời hạn Bên B xóa dữ liệu ({del_d} ngày làm việc) > 15 ngày — cần cân nhắc rút ≤ 10–15 ngày để Bên A đáp ứng tổng mốc 20–30 ngày xóa theo Điều 5 NĐ 356/2025.")
        else:
            add("Bảo vệ DLCN", "DEL-SLA", "PASS", f"Thời hạn hoàn trả/xóa dữ liệu ({del_d} ngày làm việc) phù hợp SLA Điều 5 NĐ 356/2025.")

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
            add("Lưu trữ dữ liệu", "VN-RESIDENCY", "PASS", "Cam kết lưu trữ dữ liệu 100% tại Việt Nam (không chuyển xuyên biên giới).")

    # Dispute resolution check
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

    # 7. Rendered Output Consistency (HTML + DOCX)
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

            # Core identity tokens that MUST match across JSON, HTML, and DOCX
            contract_no = str(meta.get("contractNo") or "").strip()
            name_a = str(party_a.get("name") or "").strip()
            name_b = str(party_b.get("name") or "").strip()
            code_a = str(party_a.get("businessLicenseOrIdNo") if str(party_a.get("entityType")).lower() == "individual" else party_a.get("taxOrBudgetCode") or "").strip()
            code_b = str(party_b.get("businessLicenseOrIdNo") if str(party_b.get("entityType")).lower() == "individual" else party_b.get("taxOrBudgetCode") or "").strip()
            pre_tax_fmt = fmt_vnd(total_pre_tax)
            grand_fmt = fmt_vnd(grand_total)
            wm_str = f"{safe_int(warranty.get('warrantyMonths'), 6):02d} tháng"

            core_checks = [
                ("Số HĐ", contract_no),
                ("Tên Bên A", name_a),
                ("Tên Bên B", name_b),
                ("MST/CCCD Bên A", code_a),
                ("MST/CCCD Bên B", code_b),
                ("Tổng trước thuế", pre_tax_fmt),
                ("Tổng thanh toán", grand_fmt),
                ("Thời hạn bảo hành", wm_str),
            ]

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
                for term in forbidden_terms:
                    if term and term.lower() in plain_h.lower():
                        samp_h.append(f"Từ khóa cấm ({term})")
                if samp_h:
                    add("Tệp HTML", "HTML-SAMPLE", "FAIL", f"{hf.name} còn sót dữ liệu ví dụ/cấm: {', '.join(samp_h)}.")

                if "20mm 15mm 20mm 30mm" not in raw_h:
                    add("Thể thức NĐ 30/2020", "HTML-MARGINS", "WARN", f"{hf.name} không khớp lề chuẩn A4 NĐ 30/2020 (20mm 15mm 20mm 30mm).")
                else:
                    add("Thể thức NĐ 30/2020", "HTML-MARGINS", "PASS", f"{hf.name} khóa đúng lề chuẩn A4 Nghị định 30/2020/NĐ-CP.")

                mismatches_h = [lbl for lbl, val in core_checks if val and not PLACEHOLDER_RE.search(val) and val not in plain_h]
                if regime == "civil" and "Khoản 3 Điều 418" not in plain_h:
                    mismatches_h.append("Thiếu thỏa thuận đồng thời phạt+BTTH theo K3 Điều 418 BLDS")
                if data_sec.get("usesPersonalData", True) and residency == "cross_border_approved":
                    if "07 nội dung bắt buộc" not in plain_h or "Khoản 2 Điều 17" not in plain_h:
                        mismatches_h.append("Thiếu cụm '07 nội dung bắt buộc' hoặc 'Khoản 2 Điều 17' NĐ 356 cho chuyển dữ liệu xuyên biên giới")
                if mismatches_h:
                    add("Nhất quán chéo HTML", "HTML-CONSISTENCY", "FAIL", f"{hf.name} lệch/thiếu trường đối chiếu: {', '.join(mismatches_h)}.")
                else:
                    add("Nhất quán chéo HTML", "HTML-CONSISTENCY", "PASS", f"{hf.name} khớp 100% số HĐ, tên/MST hai Bên, tổng tiền & bảo hành với JSON.")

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
                for term in forbidden_terms:
                    if term and term.lower() in plain_d.lower():
                        samp_d.append(f"Từ khóa cấm ({term})")
                if samp_d:
                    add("Tệp DOCX", "DOCX-SAMPLE", "FAIL", f"{df.name} còn sót dữ liệu ví dụ/cấm: {', '.join(samp_d)}.")

                has_a4 = 'w:w="11906"' in raw_doc_xml and 'w:h="16838"' in raw_doc_xml
                has_mar = 'w:top="1134"' in raw_doc_xml and 'w:right="850"' in raw_doc_xml and 'w:bottom="1134"' in raw_doc_xml and 'w:left="1701"' in raw_doc_xml
                if not (has_a4 and has_mar):
                    add("Thể thức NĐ 30/2020", "DOCX-MARGINS", "WARN", f"{df.name} không khớp kích thước A4 hoặc lề 20/15/20/30mm chuẩn NĐ 30/2020.")
                else:
                    add("Thể thức NĐ 30/2020", "DOCX-MARGINS", "PASS", f"{df.name} khóa đúng khổ giấy A4 (11906×16838 twips) & lề 20/15/20/30mm chuẩn NĐ 30/2020.")

                mismatches_d = [lbl for lbl, val in core_checks if val and not PLACEHOLDER_RE.search(val) and val not in plain_d]
                if regime == "civil" and "Khoản 3 Điều 418" not in plain_d:
                    mismatches_d.append("Thiếu thỏa thuận đồng thời phạt+BTTH theo K3 Điều 418 BLDS")
                if data_sec.get("usesPersonalData", True) and residency == "cross_border_approved":
                    if "07 nội dung bắt buộc" not in plain_d or "Khoản 2 Điều 17" not in plain_d:
                        mismatches_d.append("Thiếu cụm '07 nội dung bắt buộc' hoặc 'Khoản 2 Điều 17' NĐ 356 cho chuyển dữ liệu xuyên biên giới")
                if mismatches_d:
                    add("Nhất quán chéo DOCX", "DOCX-CONSISTENCY", "FAIL", f"{df.name} lệch/thiếu trường đối chiếu: {', '.join(mismatches_d)}.")
                else:
                    add("Nhất quán chéo DOCX", "DOCX-CONSISTENCY", "PASS", f"{df.name} khớp 100% số HĐ, tên/MST hai Bên, tổng tiền & bảo hành với JSON.")

    return results


def render_markdown(profile_path: Path, output_dir: Path | None, results: list[CheckResult]) -> str:
    fails = [r for r in results if r.status == "FAIL"]
    warns = [r for r in results if r.status == "WARN"]
    passes = [r for r in results if r.status == "PASS"]
    verdict = "FAIL — CHƯA ĐỦ ĐIỀU KIỆN KÝ KẾT" if fails else ("PASS WITH WARNINGS" if warns else "PASS — SẴN SÀNG KÝ KẾT")
    today_str = dt.date.today().isoformat()

    lines = [
        "# Báo cáo Kiểm định Pháp lý, Số học & Nhất quán Hợp đồng Phần mềm",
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
        description="Validate Vietnamese Software Development Contract (JSON + HTML + DOCX) against 2026 legal & arithmetic rules."
    )
    parser.add_argument("--profile", required=True, help="Path to contract-profile.json")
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
    results = validate_contract(profile, out_dir, args.forbidden_term)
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
