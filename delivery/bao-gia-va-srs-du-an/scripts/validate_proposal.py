#!/usr/bin/env python3
"""
Independent arithmetic, PERT sanity, 2026 Vietnamese VAT, placeholder,
sample-leftover, and cross-document consistency validator for Software
Proposals & Preliminary SRS (`proposal-profile.json` + rendered A4 HTML +
native OOXML `.docx`).

Pure Python 3.10+ standard library. Returns exit code 0 on PASS/WARN, 1 on FAIL.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import math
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
    ("Tên khách hàng mẫu (Kho vận An Phát)", re.compile(r"Công ty\s+Cổ phần\s+Vận tải\s+và\s+Kho vận\s+An\s+Phát", re.I)),
    ("Tên nhà cung cấp mẫu (Phần mềm Sao Việt)", re.compile(r"Công ty\s+TNHH\s+Giải pháp\s+Phần mềm\s+Sao\s+Việt", re.I)),
    ("Mã số thuế mẫu (0309988771 / 0109988775)", re.compile(r"\b(?:0309988771|0109988775)\b")),
]

REPEALED_LAW_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("Nghị định 13/2023/NĐ-CP (đã thay bằng Luật 91/2025 & NĐ 356/2025)", re.compile(r"\b13/2023/NĐ-CP\b", re.I)),
    ("Luật Thuế GTGT 13/2008/QH12 (đã thay bằng Luật 48/2024/QH15)", re.compile(r"\b13/2008/QH12\b", re.I)),
    ("Luật Giao dịch điện tử 51/2005/QH11 (đã thay bằng Luật 20/2023/QH15)", re.compile(r"\b51/2005/QH11\b", re.I)),
    ("Luật CNTT 67/2006/QH11 (đã thay bằng Luật Chuyển đổi số 148/2025/QH15)", re.compile(r"\b67/2006/QH11\b", re.I)),
    ("Luật An ninh mạng 24/2018/QH14 (đã thay bằng Luật 116/2025/QH15)", re.compile(r"\b24/2018/QH14\b", re.I)),
    ("Luật ATTT mạng 86/2015/QH13 (đã hợp nhất vào Luật ANM 116/2025/QH15)", re.compile(r"\b86/2015/QH13\b", re.I)),
    ("Thông tư 78/2021/TT-BTC (đã thay bằng Thông tư 32/2025/TT-BTC)", re.compile(r"\b78/2021/TT-BTC\b", re.I)),
    ("Nghị định 130/2018/NĐ-CP (đã thay bằng Nghị định 23/2025/NĐ-CP)", re.compile(r"\b130/2018/NĐ-CP\b", re.I)),
    ("Thông tư 13/2020/TT-BTTTT (hết hiệu lực cho dự án mới từ 01/01/2026)", re.compile(r"\b13/2020/TT-BTTTT\b", re.I)),
]

TELECOM_VPS_HINT_RE = re.compile(
    r"\b(?:cloud\s*server|vps|virtual\s*private\s*server|datacenter|data\s*center|trung\s*tâm\s*dữ\s*liệu|colocation|hosting)\b",
    re.I,
)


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


def round_vnd(value: float, unit: int) -> int:
    unit_safe = max(1, int(unit))
    return int(round(value / unit_safe) * unit_safe)


def fmt_vnd(amount: int) -> str:
    return f"{int(amount):,}".replace(",", ".")


def fmt_days(val: float) -> str:
    if abs(val - round(val)) < 1e-6:
        return f"{val:.1f}".replace(".", ",")
    s = f"{val:.2f}".rstrip("0").rstrip(".")
    return s.replace(".", ",")


def get_inactive_branch_prefixes(profile: dict[str, Any]) -> tuple[set[str], tuple[str, ...]]:
    meta = profile.get("proposalMeta") or {}
    vendor = profile.get("vendor") or {}
    est = profile.get("estimation") or {}
    srs = profile.get("srs") or {}
    data_comp = srs.get("dataAndCompliance") or {}
    handoff = profile.get("contractHandoff") or {}

    exact_ignored: set[str] = set()
    prefix_ignored: list[str] = []

    if str(meta.get("pricingModel") or "fixed_price").lower() != "tm_with_cap":
        exact_ignored.add("proposalMeta.tmRateCardNote")

    if str(vendor.get("entityType") or "enterprise").lower() == "individual":
        exact_ignored.update({
            "vendor.taxOrBudgetCode",
            "vendor.representativeName",
            "vendor.representativeTitle",
        })

    if str(est.get("pricingBasis") or "role_rates").lower() == "blended":
        prefix_ignored.append("estimation.roleAllocation")
    else:
        exact_ignored.add("estimation.blendedDayRateVnd")

    uses_pii = bool(data_comp.get("usesPersonalData", True))
    residency = str(data_comp.get("dataResidency") or "vietnam_only").lower()
    if not uses_pii:
        prefix_ignored.extend([
            "srs.dataAndCompliance.basicPersonalDataCategories",
            "srs.dataAndCompliance.sensitivePersonalDataCategories",
            "srs.dataAndCompliance.crossBorderCountries",
            "srs.dataAndCompliance.crossBorderServices",
        ])
    elif residency != "cross_border_approved":
        prefix_ignored.extend([
            "srs.dataAndCompliance.crossBorderCountries",
            "srs.dataAndCompliance.crossBorderServices",
        ])

    if not bool(data_comp.get("eInvoiceOrETransactionCompliance", False)):
        exact_ignored.add("srs.dataAndCompliance.eInvoiceOrETransactionNote")

    if str(handoff.get("disputeForum") or "court").lower() == "viac":
        exact_ignored.add("contractHandoff.courtLocation")
    else:
        exact_ignored.add("contractHandoff.viacPlaceAndLanguage")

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
        if prefix_ignored and any(
            prefix == ig or prefix.startswith(ig + ".") or prefix.startswith(ig + "[")
            for ig in prefix_ignored
        ):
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


def validate_proposal(
    profile: dict[str, Any],
    output_dir: Path | None,
    forbidden_terms: list[str],
) -> list[CheckResult]:
    results: list[CheckResult] = []

    def add(category: str, code: str, status: str, message: str) -> None:
        results.append(CheckResult(category, code, status, message))

    meta = profile.get("proposalMeta") or {}
    client = profile.get("client") or {}
    vendor = profile.get("vendor") or {}
    est = profile.get("estimation") or {}
    srs = profile.get("srs") or {}
    data_comp = srs.get("dataAndCompliance") or {}
    pricing = profile.get("pricingAndVat") or {}
    sched = profile.get("scheduleAndPayment") or {}
    handoff = profile.get("contractHandoff") or {}
    infra_items = profile.get("infrastructureItems") or []

    # 1. Placeholders (branch-aware)
    exact_ig, prefix_ig = get_inactive_branch_prefixes(profile)
    phs = find_placeholders_in_obj(profile, exact_ignored=exact_ig, prefix_ignored=prefix_ig)
    if phs:
        preview = "; ".join(f"{p}={m}" for p, m in phs[:6])
        more = f" (+{len(phs) - 6} vị trí)" if len(phs) > 6 else ""
        add("Chống bỏ trống", "JSON-PLACEHOLDERS", "FAIL", f"Còn {len(phs)} ô chưa điền trong proposal-profile.json: {preview}{more}.")
    else:
        add("Chống bỏ trống", "JSON-PLACEHOLDERS", "PASS", "Không còn placeholder chưa điền nào trong các nhánh đang kích hoạt.")

    # 2. Sample leftovers & forbidden terms
    raw_json = json.dumps(profile, ensure_ascii=False)
    sample_hits = [lbl for lbl, rx in SAMPLE_LEFTOVER_PATTERNS if rx.search(raw_json)]
    for term in forbidden_terms:
        if term and term.lower() in raw_json.lower():
            sample_hits.append(f"Từ khóa cấm ({term})")
    if sample_hits:
        add("Chống sót dữ liệu mẫu", "SAMPLE-LEFTOVER", "FAIL", f"Phát hiện dữ liệu ví dụ / từ khóa cấm còn sót trong JSON: {', '.join(sample_hits)}.")
    else:
        add("Chống sót dữ liệu mẫu", "SAMPLE-LEFTOVER", "PASS", "Không phát hiện dữ liệu ví dụ (example.vn, An Phát, Sao Việt...) trong JSON.")

    # 3. Repealed law check
    rep_json = [lbl for lbl, rx in REPEALED_LAW_PATTERNS if rx.search(raw_json)]
    if rep_json:
        add("Hiệu lực pháp luật 2026", "REPEALED-LAW-JSON", "FAIL", f"Phát hiện dẫn chiếu văn bản hết hiệu lực trong JSON: {'; '.join(rep_json)}.")
    else:
        add("Hiệu lực pháp luật 2026", "REPEALED-LAW-JSON", "PASS", "Không dẫn chiếu văn bản pháp luật hết hiệu lực trong JSON.")

    # 4. Metadata & Party completeness
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(meta.get("issueDate") or "").strip()):
        add("Thông tin chung", "ISSUE-DATE", "FAIL", "Thiếu ngày phát hành Báo giá hợp lệ (proposalMeta.issueDate, định dạng YYYY-MM-DD).")
    else:
        add("Thông tin chung", "ISSUE-DATE", "PASS", f"Ngày phát hành hợp lệ: {meta.get('issueDate')}.")

    valid_days = safe_int(meta.get("validDays"), 0)
    if valid_days <= 0:
        add("Thông tin chung", "VALID-DAYS", "FAIL", "Thời hạn hiệu lực báo giá (proposalMeta.validDays) phải > 0 ngày.")
    elif valid_days > 60:
        add("Thông tin chung", "VALID-DAYS", "WARN", f"Thời hạn hiệu lực báo giá ({valid_days} ngày) khá dài — khuyến nghị 15–30 ngày để tránh rủi ro biến động chi phí hạ tầng/nguồn lực.")
    else:
        add("Thông tin chung", "VALID-DAYS", "PASS", f"Thời hạn hiệu lực báo giá hợp lý: {valid_days} ngày.")

    miss_parties: list[str] = []
    for k in ("name", "address", "contactName", "phone", "email"):
        if not str(client.get(k) or "").strip():
            miss_parties.append(f"client.{k}")
    for k in ("name", "address", "phone", "email"):
        if not str(vendor.get(k) or "").strip():
            miss_parties.append(f"vendor.{k}")
    if str(vendor.get("entityType") or "enterprise").lower() != "individual":
        for k in ("taxOrBudgetCode", "representativeName", "representativeTitle"):
            if not str(vendor.get(k) or "").strip():
                miss_parties.append(f"vendor.{k}")
    if miss_parties:
        add("Chủ thể báo giá", "PARTY-REQ", "FAIL", f"Thiếu trường định danh bắt buộc của Khách hàng / Đơn vị phát triển: {', '.join(miss_parties)}.")
    else:
        add("Chủ thể báo giá", "PARTY-REQ", "PASS", "Đầy đủ thông tin định danh Khách hàng và Đơn vị phát hành báo giá.")

    # 5. PERT Effort Sanity & Role Weights
    pricing_basis = str(est.get("pricingBasis") or "role_rates").lower()
    rounding_unit = max(1, safe_int(est.get("roundingUnitVnd"), 100000))
    contingency_pct = safe_float(est.get("contingencyPercent"), 15.0)
    role_alloc = est.get("roleAllocation") or []

    role_weight_sum = sum(safe_float(r.get("weightPercent"), 0.0) for r in role_alloc)
    if not role_alloc or abs(role_weight_sum - 100.0) > 0.01:
        add("Phân bổ vai trò", "ROLE-WEIGHT-100", "FAIL", f"Tổng tỷ trọng các vai trò (estimation.roleAllocation) phải bằng 100% (hiện tại: {role_weight_sum:.2f}%).")
    else:
        add("Phân bổ vai trò", "ROLE-WEIGHT-100", "PASS", f"Tổng tỷ trọng {len(role_alloc)} vai trò chuyên môn đạt chính xác 100%.")

    if pricing_basis == "blended":
        effective_day_rate = float(safe_int(est.get("blendedDayRateVnd"), 0))
        if effective_day_rate <= 0:
            add("Đơn giá ngày công", "RATE-POS", "FAIL", "pricingBasis='blended' nhưng estimation.blendedDayRateVnd <= 0.")
        else:
            add("Đơn giá ngày công", "RATE-POS", "PASS", f"Đơn giá ngày công tổng hợp: {fmt_vnd(int(effective_day_rate))} VNĐ/ngày.")
    else:
        bad_roles = [str(r.get("name") or r.get("code")) for r in role_alloc if safe_int(r.get("dayRateVnd"), 0) <= 0]
        effective_day_rate = sum(
            safe_float(r.get("weightPercent"), 0.0) / 100.0 * safe_int(r.get("dayRateVnd"), 0)
            for r in role_alloc
        )
        if bad_roles or effective_day_rate <= 0:
            add("Đơn giá ngày công", "RATE-POS", "FAIL", f"Đơn giá ngày công theo vai trò phải > 0 VNĐ (lỗi tại: {', '.join(bad_roles) or 'roleAllocation'}).")
        else:
            add("Đơn giá ngày công", "RATE-POS", "PASS", f"Đơn giá bình quân gia quyền theo vai trò: {fmt_vnd(int(round(effective_day_rate)))} VNĐ/ngày.")

    if contingency_pct < 0 or contingency_pct > 50:
        add("Dự phòng rủi ro", "CONTINGENCY-RANGE", "FAIL", f"Tỷ lệ dự phòng rủi ro ({contingency_pct}%) bất hợp lý (phải nằm trong 0%–50%).")
    elif contingency_pct < 10 or contingency_pct > 25:
        add("Dự phòng rủi ro", "CONTINGENCY-RANGE", "WARN", f"Tỷ lệ dự phòng rủi ro ({contingency_pct}%) nằm ngoài dải chuẩn khuyến nghị 10%–25%.")
    else:
        add("Dự phòng rủi ro", "CONTINGENCY-RANGE", "PASS", f"Tỷ lệ dự phòng rủi ro ({contingency_pct}%) nằm trong khung chuẩn 10%–25%.")

    modules = srs.get("modules") or []
    pert_order_errors: list[str] = []
    wide_uncertainty: list[str] = []
    total_feat_count = 0
    single_point_count = 0
    base_days = 0.0
    total_var = 0.0
    software_base_subtotal = 0

    if not modules:
        add("Ước lượng PERT & WBS", "MOD-EMPTY", "FAIL", "Danh mục phân hệ WBS (srs.modules) đang trống.")
    else:
        for m_idx, mod in enumerate(modules, start=1):
            feats = mod.get("features") or []
            if not feats:
                pert_order_errors.append(f"Module {m_idx} ({mod.get('name')}) không có tính năng nào")
                continue
            m_e = 0.0
            for f_idx, f in enumerate(feats, start=1):
                total_feat_count += 1
                o_d = safe_float(f.get("optimisticDays"), -1.0)
                m_d = safe_float(f.get("mostLikelyDays"), -1.0)
                p_d = safe_float(f.get("pessimisticDays"), -1.0)
                f_code = str(f.get("code") or f"{m_idx}.{f_idx}")
                if not (o_d > 0 and o_d <= m_d <= p_d):
                    pert_order_errors.append(f"{f_code} ({f.get('name')}): O={o_d}, M={m_d}, P={p_d} vi phạm 0 < O <= M <= P")
                else:
                    if abs(o_d - m_d) < 1e-9 and abs(m_d - p_d) < 1e-9:
                        single_point_count += 1
                    if p_d > 3.0 * o_d:
                        wide_uncertainty.append(f"{f_code} (P={p_d} > 3×O={o_d})")
                e_d = (o_d + 4.0 * m_d + p_d) / 6.0
                sd = (p_d - o_d) / 6.0
                m_e += e_d
                total_var += sd * sd
            override_vnd = safe_int(mod.get("overrideSubtotalVnd"), 0)
            m_base_vnd = override_vnd if override_vnd > 0 else round_vnd(m_e * effective_day_rate, rounding_unit)
            software_base_subtotal += m_base_vnd
            base_days += m_e

        if pert_order_errors:
            add("Ước lượng PERT & WBS", "PERT-SANITY", "FAIL", "Lỗi công thức PERT 3 điểm: " + "; ".join(pert_order_errors[:5]) + ".")
        else:
            total_sigma = math.sqrt(total_var)
            add(
                "Ước lượng PERT & WBS",
                "PERT-SANITY",
                "PASS",
                f"Toàn bộ {total_feat_count} tính năng ({len(modules)} phân hệ) hợp lệ 0 < O <= M <= P; Base PERT = {fmt_days(base_days)} ngày (SD = {total_sigma:.2f}).",
            )
            if total_feat_count > 0 and single_point_count == total_feat_count:
                add("Ước lượng PERT & WBS", "PERT-SINGLE-POINT", "WARN", "Tất cả tính năng đều có O == M == P (ước lượng điểm đơn ngụy trang PERT) — nên rà soát lại biên độ rủi ro.")
            if wide_uncertainty:
                add("Ước lượng PERT & WBS", "PERT-HIGH-SPREAD", "WARN", f"Có tính năng độ bất định rất cao (P > 3×O): {', '.join(wide_uncertainty[:4])} — cân nhắc tách giai đoạn Discovery/POC trước khi khóa giá Fixed-Price.")

    # 6. Financial & 2026 VAT Verification
    contingency_days = base_days * contingency_pct / 100.0
    total_quoted_days = base_days + contingency_days
    contingency_vnd = round_vnd(software_base_subtotal * contingency_pct / 100.0, rounding_unit) if contingency_pct > 0 else 0
    discount_vnd = safe_int(pricing.get("discountVnd"), 0)
    if discount_vnd < 0:
        add("Số học & Chiết khấu", "DISCOUNT-NEG", "FAIL", "Chiết khấu thương mại (pricingAndVat.discountVnd) không được âm.")
    elif discount_vnd >= software_base_subtotal + contingency_vnd and (software_base_subtotal + contingency_vnd) > 0:
        add("Số học & Chiết khấu", "DISCOUNT-EXCESS", "FAIL", "Chiết khấu thương mại >= tổng giá trị phần mềm trước chiết khấu.")

    software_net_subtotal = max(0, software_base_subtotal + contingency_vnd - max(0, discount_vnd))
    sw_exempt = bool(pricing.get("softwareVatExempt", True))
    sw_vat_rate = 0.0 if sw_exempt else safe_float(pricing.get("softwareVatRatePercent"), 0.0)
    software_vat = int(round(software_net_subtotal * sw_vat_rate / 100.0))

    default_infra_rate = safe_float(pricing.get("defaultInfraVatRatePercent"), 8.0)
    infra_subtotal = 0
    infra_vat = 0
    bad_vat_rates: list[str] = []
    vps_8pct_warnings: list[str] = []
    for it in infra_items:
        amt = safe_int(it.get("amountVnd"), 0)
        if amt < 0:
            bad_vat_rates.append(f"{it.get('name')} (amountVnd < 0)")
        rate = safe_float(it.get("vatRatePercent"), default_infra_rate) if it.get("vatRatePercent") is not None else default_infra_rate
        if rate not in (0.0, 5.0, 8.0, 10.0):
            bad_vat_rates.append(f"{it.get('name')} ({rate}%)")
        blob_it = f"{it.get('name', '')} {it.get('description', '')}"
        if rate == 8.0 and TELECOM_VPS_HINT_RE.search(blob_it) and "cài đặt" not in str(it.get("name", "")).lower() and "cấu hình" not in str(it.get("name", "")).lower():
            vps_8pct_warnings.append(str(it.get("name") or it.get("code")))
        infra_subtotal += amt
        infra_vat += int(round(amt * rate / 100.0))

    total_pre_tax = software_net_subtotal + infra_subtotal
    total_vat = software_vat + infra_vat
    grand_total = total_pre_tax + total_vat

    if software_net_subtotal <= 0:
        add("Số học & Giá trị", "SW-TOTAL-POS", "FAIL", "Tổng giá trị Phần mềm ròng phải > 0 VNĐ.")
    else:
        add("Số học & Giá trị", "SW-TOTAL-POS", "PASS", f"Tổng giá trị Phần mềm (ròng): {fmt_vnd(software_net_subtotal)} VNĐ; Hạ tầng: {fmt_vnd(infra_subtotal)} VNĐ; VAT: {fmt_vnd(total_vat)} VNĐ; Tổng thanh toán: {fmt_vnd(grand_total)} VNĐ.")

    if bad_vat_rates:
        add("Thuế GTGT 2026", "INFRA-VAT-RATE", "FAIL", f"Thuế suất GTGT / giá trị hạ tầng không hợp lệ (thuế suất hợp lệ tại VN: 0/5/8/10%): {', '.join(bad_vat_rates)}.")
    else:
        add("Thuế GTGT 2026", "INFRA-VAT-RATE", "PASS", f"Thuế suất GTGT các hạng mục hạ tầng ({len(infra_items)} mục) hợp lệ theo khung 2026.")

    if vps_8pct_warnings:
        add(
            "Thuế GTGT 2026",
            "VPS-TELECOM-10",
            "WARN",
            f"Hạng mục có dấu hiệu thuê Cloud Server/VPS/Datacenter đang áp 8%: {', '.join(vps_8pct_warnings)} — lưu ý dịch vụ viễn thông/DC theo Luật Viễn thông 24/2023 & Phụ lục I NĐ 174/2025 chịu thuế suất 10%, cần đối chiếu mã ngành xuất hóa đơn!",
        )

    if not sw_exempt and sw_vat_rate > 0:
        add(
            "Thuế GTGT 2026",
            "SW-VAT-EXEMPT",
            "WARN",
            f"softwareVatExempt=false (đang tính {sw_vat_rate}% GTGT cho phần mềm) — sản phẩm/dịch vụ phần mềm thuộc đối tượng KCT theo K21 Điều 5 Luật 48/2024/QH15 & K13 Điều 4 NĐ 181/2025/NĐ-CP.",
        )
    else:
        add("Thuế GTGT 2026", "SW-VAT-EXEMPT", "PASS", "Phần mềm áp dụng đúng diện không chịu thuế GTGT (KCT) theo K21 Điều 5 Luật 48/2024/QH15.")

    # 7. SRS, Milestones 100%, Installments 100%, Warranty & Handoff
    if not (srs.get("userRoles") or []):
        add("Đặc tả SRS", "SRS-ROLES", "FAIL", "Thiếu danh mục Vai trò người dùng (srs.userRoles) trong Đặc tả SRS sơ bộ.")
    else:
        add("Đặc tả SRS", "SRS-ROLES", "PASS", f"Đã đặc tả {len(srs.get('userRoles') or [])} vai trò người dùng (RBAC).")

    milestones = sched.get("milestones") or []
    ms_sum = sum(safe_float(x.get("weightPercent"), 0.0) for x in milestones)
    if not milestones or abs(ms_sum - 100.0) > 0.01:
        add("Tiến độ", "MILESTONE-100", "FAIL", f"Tổng tỷ trọng các chặng tiến độ (milestones) phải bằng 100% (hiện tại: {ms_sum:.2f}%).")
    else:
        add("Tiến độ", "MILESTONE-100", "PASS", f"Tổng tỷ trọng {len(milestones)} chặng tiến độ đạt chính xác 100%.")

    installments = sched.get("installments") or []
    inst_sum = sum(safe_float(x.get("percent"), 0.0) for x in installments)
    if not installments or abs(inst_sum - 100.0) > 0.01:
        add("Thanh toán", "INSTALLMENT-100", "FAIL", f"Tổng tỷ lệ các đợt thanh toán (installments) phải bằng 100% (hiện tại: {inst_sum:.2f}%).")
    else:
        add("Thanh toán", "INSTALLMENT-100", "PASS", f"Tổng tỷ lệ {len(installments)} đợt thanh toán đạt chính xác 100%.")

    wm = safe_int(sched.get("warrantyMonths"), 0)
    if wm <= 0:
        add("Bảo hành", "WARRANTY-POS", "FAIL", "Thời hạn bảo hành miễn phí (scheduleAndPayment.warrantyMonths) phải > 0 tháng.")
    else:
        add("Bảo hành", "WARRANTY-POS", "PASS", f"Thời hạn bảo hành miễn phí: {wm:02d} tháng.")

    if bool(data_comp.get("usesPersonalData", True)) and str(data_comp.get("dataResidency") or "vietnam_only").lower() == "cross_border_approved":
        if not (data_comp.get("crossBorderCountries") or []) or not (data_comp.get("crossBorderServices") or []):
            add("Tuân thủ DLCN 2026", "CB-DETAIL", "FAIL", "dataResidency='cross_border_approved' nhưng thiếu danh sách quốc gia hoặc dịch vụ nước ngoài.")
        else:
            add("Tuân thủ DLCN 2026", "CB-DETAIL", "PASS", "Đã khai báo quốc gia và dịch vụ chuyển dữ liệu xuyên biên giới (cần lập DTIA 60 ngày khi triển khai).")

    forum = str(handoff.get("disputeForum") or "court").lower()
    if forum == "viac" and not str(handoff.get("viacPlaceAndLanguage") or "").strip():
        add("Liên thông Hợp đồng", "HANDOFF-FORUM", "FAIL", "Chọn Trọng tài VIAC nhưng thiếu contractHandoff.viacPlaceAndLanguage.")
    elif forum != "viac" and not str(handoff.get("courtLocation") or "").strip():
        add("Liên thông Hợp đồng", "HANDOFF-FORUM", "FAIL", "Chọn Tòa án nhưng thiếu contractHandoff.courtLocation.")
    else:
        add("Liên thông Hợp đồng", "HANDOFF-FORUM", "PASS", f"Cấu hình liên thông Hợp đồng hợp lệ (regime={handoff.get('governingRegime', 'commercial')}, forum={forum}).")

    # 8. Cross-Document Verification (HTML + DOCX)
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

            core_checks = [
                ("Số báo giá", str(meta.get("proposalNo") or "").strip()),
                ("Tên dự án", str(meta.get("projectName") or "").strip()),
                ("Tên khách hàng", str(client.get("name") or "").strip()),
                ("Tên đơn vị phát triển", str(vendor.get("name") or "").strip()),
                ("Base PERT", fmt_days(base_days)),
                ("Tổng ngày công báo giá", fmt_days(total_quoted_days)),
                ("Tổng trước thuế", fmt_vnd(total_pre_tax)),
                ("Tổng thanh toán", fmt_vnd(grand_total)),
                ("Thời hạn bảo hành", f"{wm:02d} tháng"),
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
                if mismatches_h:
                    add("Nhất quán chéo HTML", "HTML-CONSISTENCY", "FAIL", f"{hf.name} lệch/thiếu trường đối chiếu: {', '.join(mismatches_h)}.")
                else:
                    add("Nhất quán chéo HTML", "HTML-CONSISTENCY", "PASS", f"{hf.name} khớp 100% số báo giá, PERT, tổng tiền & bảo hành với JSON.")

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
                has_mar = (
                    'w:top="1134"' in raw_doc_xml
                    and 'w:right="850"' in raw_doc_xml
                    and 'w:bottom="1134"' in raw_doc_xml
                    and 'w:left="1701"' in raw_doc_xml
                )
                if not (has_a4 and has_mar):
                    add("Thể thức NĐ 30/2020", "DOCX-MARGINS", "WARN", f"{df.name} không khớp kích thước A4 hoặc lề 20/15/20/30mm chuẩn NĐ 30/2020.")
                else:
                    add("Thể thức NĐ 30/2020", "DOCX-MARGINS", "PASS", f"{df.name} khóa đúng khổ giấy A4 (11906×16838 twips) & lề 20/15/20/30mm chuẩn NĐ 30/2020.")

                mismatches_d = [lbl for lbl, val in core_checks if val and not PLACEHOLDER_RE.search(val) and val not in plain_d]
                if mismatches_d:
                    add("Nhất quán chéo DOCX", "DOCX-CONSISTENCY", "FAIL", f"{df.name} lệch/thiếu trường đối chiếu: {', '.join(mismatches_d)}.")
                else:
                    add("Nhất quán chéo DOCX", "DOCX-CONSISTENCY", "PASS", f"{df.name} khớp 100% số báo giá, PERT, tổng tiền & bảo hành với JSON.")

    return results


def render_markdown(profile_path: Path, output_dir: Path | None, results: list[CheckResult]) -> str:
    fails = [r for r in results if r.status == "FAIL"]
    warns = [r for r in results if r.status == "WARN"]
    passes = [r for r in results if r.status == "PASS"]
    verdict = "FAIL — CHƯA ĐỦ ĐIỀU KIỆN GỬI KHÁCH HÀNG" if fails else ("PASS WITH WARNINGS" if warns else "PASS — SẴN SÀNG GỬI KHÁCH HÀNG")
    today_str = dt.date.today().isoformat()

    lines = [
        "# Báo cáo Kiểm định Số học PERT, Thuế GTGT 2026 & Nhất quán Báo giá – SRS",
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
        lines.extend(["", "## Cảnh báo cần rà soát trước khi gửi (`WARN`)"])
        for idx, r in enumerate(warns, start=1):
            lines.append(f"{idx}. **[{r.code}]** {r.message}")

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate Vietnamese Software Proposal & Preliminary SRS (JSON + HTML + DOCX) against PERT, 2026 VAT, and consistency rules."
    )
    parser.add_argument("--profile", required=True, help="Path to proposal-profile.json")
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
    results = validate_proposal(profile, out_dir, args.forbidden_term)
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
