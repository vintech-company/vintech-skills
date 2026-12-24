#!/usr/bin/env python3
"""
Render complete Vietnamese Software Proposal, 3-Point PERT Effort Estimation,
2026 VAT-Separated Commercial Quotation & Preliminary SRS from
`proposal-profile.json` (schema v2026.1) into BOTH:
  1. Print-ready A4 HTML compliant with Decree No. 30/2020/NĐ-CP; AND
  2. Native editable Microsoft Word (.docx) using pure Python 3.10+ stdlib
     (zipfile + OOXML XML, zero third-party dependencies).

Also supports `--export-contract-draft <path>` to export a schema v2026.1
`contract-profile.draft.json` ready to feed directly into
`hd-phat-trien-phan-mem/scripts/render_contract.py` with exact VND parity.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import math
import re
import sys
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape as xml_escape

PLACEHOLDER_RE = re.compile(
    r"\[(?:CẦN ĐIỀN|CẦN DOANH NGHIỆP ĐIỀN|TÊN |MÃ SỐ|SỐ |ĐỊA CHỈ|HỌ TÊN|SĐT|TODO|TBD|CHƯA RÕ|XXX|\.\.\.|ĐANG CẬP NHẬT)[^\]]*\]",
    re.IGNORECASE,
)

# ---------------------------------------------------------------------------
# Vietnamese Currency-to-Words Converter (Standard Administrative/Banking VN)
# ---------------------------------------------------------------------------

_VN_DIGITS = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]


def _read_triplet(n: int, force_hundreds: bool) -> str:
    h = n // 100
    t = (n % 100) // 10
    u = n % 10
    parts: list[str] = []
    if h > 0 or force_hundreds:
        parts.append(f"{_VN_DIGITS[h]} trăm")
        if t == 0 and u > 0:
            parts.append("linh")
    if t > 1:
        parts.append(f"{_VN_DIGITS[t]} mươi")
        if u == 1:
            parts.append("mốt")
        elif u == 5:
            parts.append("lăm")
        elif u > 0:
            parts.append(_VN_DIGITS[u])
    elif t == 1:
        parts.append("mười")
        if u == 5:
            parts.append("lăm")
        elif u > 0:
            parts.append(_VN_DIGITS[u])
    else:
        if u > 0:
            parts.append(_VN_DIGITS[u])
    return " ".join(parts)


def vnd_to_vietnamese_words(amount: int) -> str:
    """Convert an integer VND amount into formal Vietnamese currency words."""
    if not isinstance(amount, int) or isinstance(amount, bool):
        amount = int(round(float(amount)))
    if amount == 0:
        return "Không đồng"
    neg = amount < 0

    def read_under_billion(num: int, force_leading_zero_hundreds: bool) -> str:
        mil = num // 1_000_000
        tho = (num % 1_000_000) // 1_000
        rem = num % 1_000
        segs: list[str] = []
        started = force_leading_zero_hundreds
        if mil > 0:
            segs.append(f"{_read_triplet(mil, started)} triệu")
            started = True
        if tho > 0:
            segs.append(f"{_read_triplet(tho, started)} nghìn")
            started = True
        if rem > 0:
            segs.append(_read_triplet(rem, started))
        return " ".join(segs)

    num_abs = abs(amount)
    billion_blocks: list[int] = []
    while num_abs > 0:
        billion_blocks.append(num_abs % 1_000_000_000)
        num_abs //= 1_000_000_000

    out_segs: list[str] = []
    top_b = len(billion_blocks) - 1
    for b_idx in range(top_b, -1, -1):
        b_val = billion_blocks[b_idx]
        if b_val == 0:
            continue
        seg = read_under_billion(b_val, force_leading_zero_hundreds=(b_idx < top_b))
        if b_idx > 0:
            ty_str = " ".join(["tỷ"] * b_idx)
            out_segs.append(f"{seg} {ty_str}")
        else:
            out_segs.append(seg)

    sentence = " ".join(out_segs).strip()
    if neg:
        sentence = f"âm {sentence}"
    return sentence[0].upper() + sentence[1:] + " đồng"


# ---------------------------------------------------------------------------
# Numeric, Date & PERT + VAT Financial Calculation Engine
# ---------------------------------------------------------------------------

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
        cleaned = value.strip().replace(",", ".")
        try:
            return float(cleaned)
        except ValueError:
            return default
    return default


def round_vnd(value: float, unit: int) -> int:
    unit_safe = max(1, int(unit))
    return int(round(value / unit_safe) * unit_safe)


def fmt_vnd(amount: int) -> str:
    return f"{int(amount):,}".replace(",", ".")


def fmt_num(val: float, decimals: int = 2) -> str:
    formatted = f"{val:.{decimals}f}"
    if "." in formatted:
        formatted = formatted.rstrip("0").rstrip(".")
        if "." not in formatted and decimals == 1:
            formatted += ".0"
    return formatted.replace(".", ",")


def fmt_days(val: float) -> str:
    if abs(val - round(val)) < 1e-6:
        return f"{val:.1f}".replace(".", ",")
    s = f"{val:.2f}".rstrip("0").rstrip(".")
    return s.replace(".", ",")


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


def fmt_date_short(value: Any, fallback: str = "[CẦN ĐIỀN - NGÀY/THÁNG/NĂM]") -> str:
    d = parse_iso_date(value)
    return d.strftime("%d/%m/%Y") if d else fallback


def fmt_date_vn(value: Any, fallback: str = "ngày ...... tháng ...... năm 2026") -> str:
    d = parse_iso_date(value)
    return f"ngày {d.day:02d} tháng {d.month:02d} năm {d.year}" if d else fallback


def _strip_dot(text: Any) -> str:
    return str(text or "").strip().rstrip(".")


def compute_proposal_metrics(profile: dict[str, Any]) -> dict[str, Any]:
    est = profile.get("estimation") or {}
    srs = profile.get("srs") or {}
    pricing = profile.get("pricingAndVat") or {}
    sched = profile.get("scheduleAndPayment") or {}
    infra_items = profile.get("infrastructureItems") or []

    hours_per_day = safe_float(est.get("hoursPerManDay"), 8.0) or 8.0
    pricing_basis = str(est.get("pricingBasis") or "role_rates").lower()
    contingency_pct = max(0.0, safe_float(est.get("contingencyPercent"), 15.0))
    rounding_unit = max(1, safe_int(est.get("roundingUnitVnd"), 100000))
    role_alloc = est.get("roleAllocation") or []

    # 1. Effective Day Rate
    if pricing_basis == "blended":
        effective_day_rate = float(safe_int(est.get("blendedDayRateVnd"), 0))
    else:
        effective_day_rate = sum(
            safe_float(r.get("weightPercent"), 0.0) / 100.0 * safe_int(r.get("dayRateVnd"), 0)
            for r in role_alloc
        )

    # 2. PERT Computation per Feature & Module
    modules_raw = srs.get("modules") or []
    modules_calc: list[dict[str, Any]] = []
    total_o = 0.0
    total_m = 0.0
    total_p = 0.0
    base_days = 0.0
    total_variance = 0.0

    for m_idx, mod in enumerate(modules_raw, start=1):
        feats_raw = mod.get("features") or []
        feats_calc: list[dict[str, Any]] = []
        m_o = 0.0
        m_m = 0.0
        m_p = 0.0
        m_e = 0.0
        m_var = 0.0
        for f_idx, feat in enumerate(feats_raw, start=1):
            o_d = safe_float(feat.get("optimisticDays"), 0.0)
            m_d = safe_float(feat.get("mostLikelyDays"), 0.0)
            p_d = safe_float(feat.get("pessimisticDays"), 0.0)
            e_d = (o_d + 4.0 * m_d + p_d) / 6.0
            sd = (p_d - o_d) / 6.0
            var = sd * sd
            m_o += o_d
            m_m += m_d
            m_p += p_d
            m_e += e_d
            m_var += var
            feats_calc.append({
                "code": str(feat.get("code") or f"{m_idx}.{f_idx}"),
                "name": str(feat.get("name") or "[CẦN ĐIỀN]"),
                "description": str(feat.get("description") or ""),
                "unit": str(feat.get("unit") or "Nhóm tính năng"),
                "qty": safe_int(feat.get("qty"), 1) or 1,
                "optimisticDays": o_d,
                "mostLikelyDays": m_d,
                "pessimisticDays": p_d,
                "expectedDays": e_d,
                "stdDevDays": sd,
                "notes": str(feat.get("notes") or ""),
            })
        override_vnd = safe_int(mod.get("overrideSubtotalVnd"), 0)
        if override_vnd > 0:
            m_base_vnd = override_vnd
            m_is_override = True
        else:
            m_base_vnd = round_vnd(m_e * effective_day_rate, rounding_unit)
            m_is_override = False
        total_o += m_o
        total_m += m_m
        total_p += m_p
        base_days += m_e
        total_variance += m_var
        modules_calc.append({
            "code": str(mod.get("code") or f"M{m_idx}"),
            "name": str(mod.get("name") or "[CẦN ĐIỀN]"),
            "features": feats_calc,
            "optimisticDays": m_o,
            "mostLikelyDays": m_m,
            "pessimisticDays": m_p,
            "expectedDays": m_e,
            "stdDevDays": math.sqrt(m_var),
            "baseCostVnd": m_base_vnd,
            "isOverride": m_is_override,
        })

    total_sigma = math.sqrt(total_variance)
    p95_days = base_days + 1.645 * total_sigma
    contingency_days = base_days * contingency_pct / 100.0
    total_quoted_days = base_days + contingency_days
    total_quoted_hours = total_quoted_days * hours_per_day

    # 3. Role Breakdown
    roles_calc: list[dict[str, Any]] = []
    role_weight_sum = 0.0
    role_base_cost_sum = 0
    for r in role_alloc:
        w = safe_float(r.get("weightPercent"), 0.0)
        role_weight_sum += w
        r_base_days = base_days * w / 100.0
        r_total_days = total_quoted_days * w / 100.0
        r_rate = int(round(effective_day_rate)) if pricing_basis == "blended" else safe_int(r.get("dayRateVnd"), 0)
        r_base_cost = int(round(r_base_days * r_rate))
        role_base_cost_sum += r_base_cost
        roles_calc.append({
            "code": str(r.get("code") or ""),
            "name": str(r.get("name") or ""),
            "weightPercent": w,
            "baseDays": r_base_days,
            "totalDays": r_total_days,
            "dayRateVnd": r_rate,
            "baseCostVnd": r_base_cost,
        })

    # 4. Software Commercial Totals
    software_base_subtotal = sum(m["baseCostVnd"] for m in modules_calc)
    contingency_vnd = round_vnd(software_base_subtotal * contingency_pct / 100.0, rounding_unit) if contingency_pct > 0 else 0
    discount_vnd = max(0, safe_int(pricing.get("discountVnd"), 0))
    software_net_subtotal = max(0, software_base_subtotal + contingency_vnd - discount_vnd)

    sw_exempt = bool(pricing.get("softwareVatExempt", True))
    sw_vat_rate = 0.0 if sw_exempt else safe_float(pricing.get("softwareVatRatePercent"), 0.0)
    software_vat = int(round(software_net_subtotal * sw_vat_rate / 100.0))
    software_grand = software_net_subtotal + software_vat

    # Allocate software_net_subtotal proportionally across modules for exact Contract Handoff
    contract_module_subtotals: list[int] = []
    if modules_calc:
        if software_base_subtotal > 0:
            allocated_sum = 0
            for idx, m in enumerate(modules_calc):
                if idx == len(modules_calc) - 1:
                    val = software_net_subtotal - allocated_sum
                else:
                    val = round_vnd(software_net_subtotal * (m["baseCostVnd"] / software_base_subtotal), rounding_unit)
                    allocated_sum += val
                contract_module_subtotals.append(val)
        else:
            contract_module_subtotals = [0 for _ in modules_calc]
    for m, c_sub in zip(modules_calc, contract_module_subtotals):
        m["contractAllocatedVnd"] = c_sub

    # 5. Infrastructure Items (Per-Item VAT Rate: 0/8/10%)
    default_infra_rate = safe_float(pricing.get("defaultInfraVatRatePercent"), 8.0)
    infra_calc: list[dict[str, Any]] = []
    infra_subtotal = 0
    infra_vat = 0
    infra_rates_seen: set[float] = set()
    for idx, it in enumerate(infra_items, start=1):
        qty = safe_float(it.get("qty"), 1.0)
        amt = safe_int(it.get("amountVnd"), 0)
        if amt == 0 and it.get("unitPriceVnd") is not None:
            amt = int(round(safe_int(it.get("unitPriceVnd"), 0) * qty))
        rate = (
            safe_float(it.get("vatRatePercent"), default_infra_rate)
            if it.get("vatRatePercent") is not None
            else default_infra_rate
        )
        tax_label = str(it.get("taxLabel") or ("KCT" if rate == 0.0 else fmt_pct(rate)))
        vat_amt = int(round(amt * rate / 100.0))
        line_total = amt + vat_amt
        infra_subtotal += amt
        infra_vat += vat_amt
        if amt > 0:
            infra_rates_seen.add(rate)
        infra_calc.append({
            "code": str(it.get("code") or f"HT{idx}"),
            "name": str(it.get("name") or "[CẦN ĐIỀN]"),
            "description": str(it.get("description") or ""),
            "unit": str(it.get("unit") or "Gói"),
            "qty": qty,
            "vatRatePercent": rate,
            "taxLabel": tax_label,
            "amountVnd": amt,
            "vatVnd": vat_amt,
            "totalVnd": line_total,
        })
    infra_grand = infra_subtotal + infra_vat

    # 6. Grand Totals
    total_pre_tax = software_net_subtotal + infra_subtotal
    total_vat = software_vat + infra_vat
    grand_total = total_pre_tax + total_vat

    # 7. Payment Installments (exact reconciliation on final installment)
    installments = sched.get("installments") or []
    inst_calc: list[dict[str, Any]] = []
    inst_pct_sum = sum(safe_float(x.get("percent"), 0.0) for x in installments)
    run_pre = 0
    run_grand = 0
    for idx, inst in enumerate(installments):
        pct = safe_float(inst.get("percent"), 0.0)
        is_last = idx == len(installments) - 1 and abs(inst_pct_sum - 100.0) < 1e-6
        if is_last:
            amt_pre = total_pre_tax - run_pre
            amt_grand = grand_total - run_grand
        else:
            amt_pre = int(round(total_pre_tax * pct / 100.0))
            amt_grand = int(round(grand_total * pct / 100.0))
        run_pre += amt_pre
        run_grand += amt_grand
        inst_calc.append({
            **inst,
            "percentNum": pct,
            "amountPreTax": amt_pre,
            "amountGrandTotal": amt_grand,
        })

    return {
        "hoursPerManDay": hours_per_day,
        "pricingBasis": pricing_basis,
        "effectiveDayRateVnd": int(round(effective_day_rate)),
        "roundingUnitVnd": rounding_unit,
        "contingencyPercent": contingency_pct,
        "modules": modules_calc,
        "totalOptimisticDays": total_o,
        "totalMostLikelyDays": total_m,
        "totalPessimisticDays": total_p,
        "baseExpectedDays": base_days,
        "totalStdDevDays": total_sigma,
        "p95Days": p95_days,
        "contingencyDays": contingency_days,
        "totalQuotedDays": total_quoted_days,
        "totalQuotedHours": total_quoted_hours,
        "roles": roles_calc,
        "roleWeightSum": role_weight_sum,
        "roleBaseCostSum": role_base_cost_sum,
        "softwareBaseSubtotal": software_base_subtotal,
        "contingencyVnd": contingency_vnd,
        "discountVnd": discount_vnd,
        "softwareNetSubtotal": software_net_subtotal,
        "softwareVatExempt": sw_exempt,
        "softwareVatRate": sw_vat_rate,
        "softwareVat": software_vat,
        "softwareGrand": software_grand,
        "infraItems": infra_calc,
        "infraDefaultVatRate": default_infra_rate,
        "infraRatesSeen": sorted(infra_rates_seen),
        "infraSubtotal": infra_subtotal,
        "infraVat": infra_vat,
        "infraGrand": infra_grand,
        "totalPreTax": total_pre_tax,
        "totalVat": total_vat,
        "grandTotal": grand_total,
        "totalPreTaxWords": vnd_to_vietnamese_words(total_pre_tax),
        "grandTotalWords": vnd_to_vietnamese_words(grand_total),
        "installments": inst_calc,
        "installmentPctSum": inst_pct_sum,
    }


# ---------------------------------------------------------------------------
# Export Contract Draft (schema v2026.1 -> hd-phat-trien-phan-mem)
# ---------------------------------------------------------------------------

def build_contract_draft(profile: dict[str, Any], metrics: dict[str, Any]) -> dict[str, Any]:
    """Generate a valid contract-profile.json (schema v2026.1) matching exact VND totals."""
    meta = profile.get("proposalMeta") or {}
    client = profile.get("client") or {}
    vendor = profile.get("vendor") or {}
    srs = profile.get("srs") or {}
    data_comp = srs.get("dataAndCompliance") or {}
    pricing = profile.get("pricingAndVat") or {}
    sched = profile.get("scheduleAndPayment") or {}
    handoff = profile.get("contractHandoff") or {}

    prop_no = str(meta.get("proposalNo") or "[CẦN ĐIỀN - SỐ BÁO GIÁ]")
    issue_d = parse_iso_date(meta.get("issueDate"))
    issue_d_str = issue_d.strftime("%d/%m/%Y") if issue_d else "[CẦN ĐIỀN - NGÀY BÁO GIÁ]"
    based_ref = f"Đề xuất kỹ thuật, Đặc tả SRS sơ bộ và Bảng báo giá số {prop_no} ngày {issue_d_str} do Bên B phát hành và đã được Bên A phê duyệt"

    def keep_or_placeholder(val: Any, ph: str) -> str:
        s = str(val or "").strip()
        return s if s else ph

    # Modules mapped cleanly to contract schema with exact VND sum == softwareNetSubtotal
    contract_modules = []
    for mod in metrics["modules"]:
        contract_modules.append({
            "code": mod["code"],
            "name": mod["name"],
            "subtotalVnd": mod["contractAllocatedVnd"],
            "features": [
                {
                    "code": f["code"],
                    "name": f["name"],
                    "description": f["description"],
                    "unit": f["unit"],
                    "qty": f["qty"],
                    "amountVnd": 0,
                }
                for f in mod["features"]
            ],
        })

    # Infrastructure items mapped cleanly to contract schema
    contract_infra = [
        {
            "code": it["code"],
            "name": it["name"],
            "description": it["description"],
            "unit": it["unit"],
            "qty": int(it["qty"]) if abs(it["qty"] - round(it["qty"])) < 1e-6 else it["qty"],
            "vatRatePercent": it["vatRatePercent"],
            "amountVnd": it["amountVnd"],
        }
        for it in metrics["infraItems"]
    ]

    residency = str(data_comp.get("dataResidency") or "vietnam_only").lower()
    if residency == "cross_border_approved":
        cb_block = {
            "recipientCountries": list(data_comp.get("crossBorderCountries") or []),
            "services": list(data_comp.get("crossBorderServices") or []),
            "dtiaResponsibility": "[CẦN ĐIỀN - PHÂN ĐỊNH TRÁCH NHIỆM LẬP & NỘP HỒ SƠ DTIA CỤC A05 TRONG 60 NGÀY]",
            "mandatory7ClausesIncluded": True,
            "recipientLawSafeguards": "[CẦN ĐIỀN - BIỆN PHÁP BẢO VỆ TƯƠNG ĐƯƠNG TẠI NƯỚC TIẾP NHẬN]",
        }
    else:
        cb_block = {
            "recipientCountries": [],
            "services": [],
            "dtiaResponsibility": "",
            "mandatory7ClausesIncluded": True,
            "recipientLawSafeguards": "",
        }

    forum = str(handoff.get("disputeForum") or "court").lower()
    court_loc = "" if forum == "viac" else keep_or_placeholder(
        handoff.get("courtLocation"),
        "[CẦN ĐIỀN - TỈNH/THÀNH PHỐ NƠI TÒA ÁN CÓ THẨM QUYỀN GIẢI QUYẾT]",
    )
    viac_detail = (
        keep_or_placeholder(
            handoff.get("viacPlaceAndLanguage"),
            "[CẦN ĐIỀN - ĐỊA ĐIỂM, NGÔN NGỮ VÀ SỐ TRỌNG TÀI VIÊN VIAC]",
        )
        if forum == "viac"
        else ""
    )

    return {
        "schemaVersion": "2026.1",
        "contractMeta": {
            "contractNo": "[CẦN ĐIỀN - SỐ HỢP ĐỒNG, VD: 01/2026/HĐPTPM-AB]",
            "contractTitle": "HỢP ĐỒNG PHÁT TRIỂN PHẦN MỀM",
            "projectName": keep_or_placeholder(meta.get("projectName"), "[CẦN ĐIỀN - TÊN DỰ ÁN / HỆ THỐNG PHẦN MỀM]"),
            "projectPhase": keep_or_placeholder(meta.get("projectPhase"), "[CẦN ĐIỀN - GIAI ĐOẠN DỰ ÁN]"),
            "signingDate": "",
            "signingCity": keep_or_placeholder(meta.get("issueCity"), "[CẦN ĐIỀN - TỈNH/THÀNH PHỐ KÝ HỢP ĐỒNG]"),
            "effectiveDateRule": "Hợp đồng có hiệu lực kể từ ngày đại diện có thẩm quyền của hai Bên ký tên và đóng dấu (hoặc ký số hợp lệ theo Luật Giao dịch điện tử số 20/2023/QH15 và Nghị định số 23/2025/NĐ-CP).",
            "governingRegime": str(handoff.get("governingRegime") or "commercial"),
            "pricingModel": str(meta.get("pricingModel") or "fixed_price"),
            "perspective": str(handoff.get("perspective") or "balanced"),
            "originalCopiesTotal": 4,
            "copiesPartyA": 2,
            "copiesPartyB": 2,
            "basedOnProposalRef": based_ref,
            "tmMonthlyRateCapNote": str(meta.get("tmRateCardNote") or ""),
        },
        "partyA": {
            "entityType": str(client.get("entityType") or "enterprise"),
            "name": keep_or_placeholder(client.get("name"), "[CẦN ĐIỀN - TÊN ĐẦY ĐỦ BÊN A]"),
            "taxOrBudgetCode": keep_or_placeholder(client.get("taxOrBudgetCode"), "[CẦN ĐIỀN - MÃ SỐ THUẾ / MÃ SỐ DOANH NGHIỆP / MÃ ĐVQHNS BÊN A]"),
            "businessLicenseOrIdNo": "",
            "idIssueDate": "",
            "idIssuePlace": "",
            "address": keep_or_placeholder(client.get("address"), "[CẦN ĐIỀN - ĐỊA CHỈ TRỤ SỞ CHÍNH BÊN A]"),
            "representativeName": keep_or_placeholder(client.get("representativeName"), "[CẦN ĐIỀN - HỌ TÊN NGƯỜI ĐẠI DIỆN KÝ BÊN A]"),
            "representativeTitle": keep_or_placeholder(client.get("representativeTitle"), "[CẦN ĐIỀN - CHỨC VỤ NGƯỜI ĐẠI DIỆN BÊN A]"),
            "authorizationRef": "",
            "phone": keep_or_placeholder(client.get("phone"), "[CẦN ĐIỀN - SỐ ĐIỆN THOẠI BÊN A]"),
            "email": keep_or_placeholder(client.get("email"), "[CẦN ĐIỀN - EMAIL CHÍNH THỨC BÊN A]"),
            "bankAccountNo": "[CẦN ĐIỀN - SỐ TÀI KHOẢN NGÂN HÀNG / KHO BẠC BÊN A]",
            "bankName": "[CẦN ĐIỀN - TÊN NGÂN HÀNG & CHI NHÁNH BÊN A]",
            "contactPersonName": str(client.get("contactName") or ""),
            "contactPersonPhone": str(client.get("phone") or ""),
            "contactPersonEmail": str(client.get("email") or ""),
        },
        "partyB": {
            "entityType": str(vendor.get("entityType") or "enterprise"),
            "name": keep_or_placeholder(vendor.get("name"), "[CẦN ĐIỀN - TÊN ĐẦY ĐỦ BÊN B]"),
            "taxOrBudgetCode": keep_or_placeholder(vendor.get("taxOrBudgetCode"), "[CẦN ĐIỀN - MÃ SỐ THUẾ / MÃ SỐ DOANH NGHIỆP BÊN B]"),
            "businessLicenseOrIdNo": "",
            "idIssueDate": "",
            "idIssuePlace": "",
            "address": keep_or_placeholder(vendor.get("address"), "[CẦN ĐIỀN - ĐỊA CHỈ TRỤ SỞ CHÍNH BÊN B]"),
            "representativeName": keep_or_placeholder(vendor.get("representativeName"), "[CẦN ĐIỀN - HỌ TÊN NGƯỜI ĐẠI DIỆN KÝ BÊN B]"),
            "representativeTitle": keep_or_placeholder(vendor.get("representativeTitle"), "[CẦN ĐIỀN - CHỨC VỤ NGƯỜI ĐẠI DIỆN BÊN B]"),
            "authorizationRef": "",
            "phone": keep_or_placeholder(vendor.get("phone"), "[CẦN ĐIỀN - SỐ ĐIỆN THOẠI BÊN B]"),
            "email": keep_or_placeholder(vendor.get("email"), "[CẦN ĐIỀN - EMAIL CHÍNH THỨC BÊN B]"),
            "bankAccountNo": keep_or_placeholder(vendor.get("bankAccountNo"), "[CẦN ĐIỀN - SỐ TÀI KHOẢN NGÂN HÀNG BÊN B]"),
            "bankName": keep_or_placeholder(vendor.get("bankName"), "[CẦN ĐIỀN - TÊN NGÂN HÀNG & CHI NHÁNH BÊN B]"),
            "contactPersonName": str(vendor.get("preparedByName") or ""),
            "contactPersonPhone": str(vendor.get("preparedByPhone") or ""),
            "contactPersonEmail": str(vendor.get("preparedByEmail") or ""),
        },
        "scope": {
            "objective": keep_or_placeholder(srs.get("objective"), "[CẦN ĐIỀN - MỤC TIÊU NGHIỆP VỤ]"),
            "platformTypes": list(srs.get("platformTypes") or []),
            "techStack": list(srs.get("techStack") or []),
            "modules": contract_modules,
            "infrastructureItems": contract_infra,
            "exclusions": list(srs.get("exclusions") or []),
            "deliverables": list(srs.get("deliverables") or []),
            "nonFunctionalRequirements": list(srs.get("nonFunctionalRequirements") or []),
            "acceptanceCriteria": list(srs.get("acceptanceCriteria") or []),
            "infraAccountOwnershipRule": "Tên miền và tài khoản quản trị máy chủ/hạ tầng (nếu Bên B hỗ trợ đăng ký) phải được đăng ký theo thông tin chủ thể của Bên A hoặc chuyển giao toàn quyền quản trị cao nhất (Root/Admin) cho Bên A ngay khi nghiệm thu chính thức; ngay sau khi tiếp nhận, Bên A có trách nhiệm đổi toàn bộ mật khẩu quản trị và tự chịu trách nhiệm quản lý quyền truy cập vận hành.",
            "subcontractingPolicy": "prior_written_consent",
            "thirdPartyDependencies": list(srs.get("thirdPartyDependencies") or []),
        },
        "scheduleAndAcceptance": {
            "totalDurationText": keep_or_placeholder(sched.get("totalDurationText"), "[CẦN ĐIỀN - TỔNG THỜI GIAN THỰC HIỆN]"),
            "startTriggerCondition": str(sched.get("startTriggerCondition") or ""),
            "deliveryLocation": keep_or_placeholder(sched.get("deliveryLocation"), "[CẦN ĐIỀN - ĐỊA ĐIỂM TRIỂN KHAI]"),
            "milestones": list(sched.get("milestones") or []),
            "demoReviewWorkDays": 5,
            "uatReviewWorkDays": 7,
            "criticalBugFixWorkDays": 2,
            "normalBugFixWorkDays": 5,
            "deemedAcceptanceEnabled": True,
            "clientDelayAutoExtension": True,
        },
        "pricingAndPayment": {
            "currency": str(meta.get("currency") or "VND"),
            "softwareVatExempt": bool(pricing.get("softwareVatExempt", True)),
            "softwareVatRatePercent": safe_float(pricing.get("softwareVatRatePercent"), 0.0),
            "infraVatRatePercent": safe_float(pricing.get("defaultInfraVatRatePercent"), 8.0),
            "vatSeparationNote": str(pricing.get("vatPolicyNote") or ""),
            "paymentMethod": "Chuyển khoản ngân hàng bằng Đồng Việt Nam (VNĐ) vào tài khoản của Bên B ghi tại phần đầu Hợp đồng.",
            "installments": list(sched.get("installments") or []),
            "latePaymentGraceWorkDays": 7,
            "latePaymentInterestRule": "",
            "suspensionAfterLateWorkDays": 15,
        },
        "intellectualProperty": {
            "ownershipModel": "full_transfer_on_full_payment",
            "backgroundIpLicenseRule": "Bên B bảo lưu quyền sở hữu đối với các khung phát triển (framework), thư viện nội bộ, công cụ tiện ích và tri thức kỹ thuật chung đã tồn tại trước Hợp đồng hoặc được phát triển độc lập không sử dụng thông tin mật của Bên A (Background IP). Đối với các thành phần này nếu được tích hợp vào Phần mềm, Bên B cấp cho Bên A quyền sử dụng vĩnh viễn, không độc quyền, miễn phí bản quyền và không hủy ngang để vận hành, bảo trì và nâng cấp Phần mềm.",
            "openSourceAllowedLicenses": ["MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC"],
            "copyleftRestrictionRule": "Bên B không được tích hợp bất kỳ thành phần mã nguồn mở nào có giấy phép lây lan/ràng buộc công khai mã nguồn phái sinh (như GPL, AGPL, LGPL liên kết tĩnh) làm ảnh hưởng đến quyền sở hữu độc quyền của Bên A nếu chưa có văn bản chấp thuận trước của Bên A.",
            "aiCodingToolPolicy": "Trường hợp Bên B sử dụng công cụ Trí tuệ nhân tạo (AI) hỗ trợ lập trình, Bên B phải rà soát, kiểm thử và chịu trách nhiệm toàn bộ về chất lượng, tính nguyên gốc và tính hợp pháp của mã nguồn đầu ra theo Luật Sở hữu trí tuệ sửa đổi số 131/2025/QH15 và Luật Công nghiệp công nghệ số số 71/2025/QH15; tuyệt đối cấm nạp dữ liệu cá nhân, thông tin mật, mã nguồn độc quyền hoặc tài liệu nội bộ của Bên A vào các công cụ AI công cộng có cơ chế lưu giữ hoặc huấn luyện mô hình.",
            "sourceCodeAutonomyRule": "Bên B bàn giao đầy đủ mã nguồn, cấu trúc cơ sở dữ liệu và tài liệu hướng dẫn biên dịch/triển khai (build/deploy) để Bên A tự chủ sao lưu dự phòng, bảo trì, sửa chữa và nâng cấp Phần mềm độc lập phù hợp Khoản 1 Điều 22 Luật Sở hữu trí tuệ (được sửa đổi bởi Luật 07/2022/QH15 và Luật 131/2025/QH15).",
        },
        "dataAndSecurity": {
            "ndaSurvivalYears": 3,
            "usesPersonalData": bool(data_comp.get("usesPersonalData", True)),
            "basicPersonalDataCategories": list(data_comp.get("basicPersonalDataCategories") or []),
            "sensitivePersonalDataCategories": list(data_comp.get("sensitivePersonalDataCategories") or []),
            "childrenDataInvolved": bool(data_comp.get("childrenDataInvolved", False)),
            "mockDataInDevUatRule": True,
            "dataResidency": residency,
            "crossBorderDetails": cb_block,
            "incidentNotifyHoursBToA": 24,
            "securityMeasures": [
                "Mã hóa đường truyền HTTPS/TLS 1.2+ và băm mật khẩu một chiều bằng thuật toán an toàn (bcrypt/Argon2).",
                "Phòng chống các lỗ hổng web phổ biến theo chuẩn OWASP (SQL Injection, XSS, CSRF, Brute-force, IDOR).",
                "Phân quyền truy cập theo vai trò tối thiểu (RBAC), bảo vệ tệp nhạy cảm trong vùng lưu trữ riêng tư (Private Storage/Signed URL).",
                "Ghi nhận nhật ký truy cập và thao tác trọng yếu (Audit Log), cấu hình tường lửa và sao lưu dữ liệu tự động định kỳ.",
            ],
            "infoSystemSecurityLevel": str(
                data_comp.get("infoSystemSecurityLevel")
                or "Cấp độ 1 hoặc Cấp độ 2 theo quy mô hệ thống (Nghị định 331/2026/NĐ-CP)"
            ),
            "eInvoiceOrETransactionCompliance": bool(data_comp.get("eInvoiceOrETransactionCompliance", False)),
            "eInvoiceOrETransactionNote": str(data_comp.get("eInvoiceOrETransactionNote") or ""),
            "dataReturnAndDeletionWorkDays": 15,
        },
        "warrantyAndMaintenance": {
            "warrantyMonths": safe_int(sched.get("warrantyMonths"), 6),
            "supportChannels": "Email chính thức và kênh hỗ trợ kỹ thuật đã thống nhất giữa hai Bên",
            "supportHours": "Giờ hành chính (08h00 – 17h00, Thứ Hai đến Thứ Sáu, trừ ngày nghỉ lễ, tết theo quy định pháp luật)",
            "slaInitialResponseHours": 4,
            "slaCriticalFixHours": "08 đến 24 giờ làm việc",
            "slaMediumFixWorkDays": 2,
            "slaLowFixWorkDays": 5,
            "warrantyExclusions": [
                "Bên A hoặc bên thứ ba không do Bên B ủy quyền tự ý chỉnh sửa mã nguồn, cơ sở dữ liệu hoặc cấu hình máy chủ.",
                "Lỗi do sử dụng sai tài liệu hướng dẫn vận hành hoặc do môi trường thiết bị đầu cuối không tương thích ngoài cam kết.",
                "Sự cố gián đoạn phát sinh từ nhà cung cấp hạ tầng bên thứ ba (tên miền, Cloud/VPS, API bên thứ ba, cổng thanh toán/HĐĐT, SMS/Email), đường truyền Internet, mất điện hoặc sự kiện bất khả kháng.",
            ],
            "postWarrantyMaintenanceOption": "Sau khi hết thời hạn bảo hành miễn phí hoặc khi Bên A có nhu cầu phát triển tính năng mới/nâng cấp phiên bản, hai Bên sẽ thỏa thuận ký Phụ lục hoặc Hợp đồng bảo trì/nâng cấp riêng theo đơn giá trọn gói hoặc theo giờ công.",
        },
        "changeRequestAndLiability": {
            "crResponseWorkDays": 3,
            "delayPenaltyPercentPerWeek": 0.5,
            "maxPenaltyCapPercent": 8,
            "liabilityCapPercent": 100,
            "liabilityCapCarveOuts": [
                "Hành vi cố ý gây thiệt hại hoặc gian lận",
                "Vi phạm nghĩa vụ bảo mật thông tin (NDA)",
                "Xâm phạm quyền sở hữu trí tuệ của bên thứ ba do lỗi của Bên B",
                "Vi phạm nghiêm trọng pháp luật về bảo vệ dữ liệu cá nhân và an ninh mạng gây lộ lọt dữ liệu",
            ],
            "nonSolicitationMonths": 12,
            "forceMajeureNotifyWorkDays": 5,
            "forceMajeureTerminateDays": 30,
            "terminationCureDays": 15,
            "terminationForConvenienceNoticeDays": 0,
        },
        "disputeResolution": {
            "negotiationDays": 30,
            "forum": forum,
            "courtLocation": court_loc,
            "viacPlaceAndLanguage": viac_detail,
        },
    }


# ---------------------------------------------------------------------------
# Shared Document IR (Intermediate Representation)
# ---------------------------------------------------------------------------

@dataclass
class DocHeader:
    vendor_name: str
    title: str
    subtitle: str
    proposal_no: str
    date_line: str


@dataclass
class Paragraph:
    text: str
    align: str = "justify"  # left | center | right | justify
    bold: bool = False
    italic: bool = False
    indent: bool = False
    size_pt: float = 13
    space_before: float = 0
    space_after: float = 5
    keep_next: bool = False


@dataclass
class Heading:
    level: int  # 1 = Part title, 2 = Section title, 3 = Sub-heading
    text: str


@dataclass
class Bullet:
    lead: str
    text: str


@dataclass
class TableBlock:
    headers: list[str]
    rows: list[list[str]]
    col_widths_pct: list[int]
    alignments: list[str]
    bold_rows: set[int] = field(default_factory=set)
    shaded_rows: set[int] = field(default_factory=set)
    banner_rows: dict[int, str] = field(default_factory=dict)
    colspan_rows: dict[int, list[tuple[int, str, str]]] = field(default_factory=dict)
    compact: bool = False


@dataclass
class SignatureBlock:
    left_role: str
    left_sub: str
    left_name: str
    right_role: str
    right_sub: str
    right_name: str
    sign_space_pt: int = 56


@dataclass
class PageBreak:
    pass


DocElement = DocHeader | Paragraph | Heading | Bullet | TableBlock | SignatureBlock | PageBreak


# ---------------------------------------------------------------------------
# Build Complete Proposal & Preliminary SRS Document IR
# ---------------------------------------------------------------------------

def build_document_ir(profile: dict[str, Any]) -> tuple[list[DocElement], dict[str, Any]]:
    m = compute_proposal_metrics(profile)
    meta = profile.get("proposalMeta") or {}
    client = profile.get("client") or {}
    vendor = profile.get("vendor") or {}
    est = profile.get("estimation") or {}
    srs = profile.get("srs") or {}
    data_comp = srs.get("dataAndCompliance") or {}
    pricing = profile.get("pricingAndVat") or {}
    sched = profile.get("scheduleAndPayment") or {}
    handoff = profile.get("contractHandoff") or {}

    prop_no = str(meta.get("proposalNo") or "[CẦN ĐIỀN - SỐ BÁO GIÁ]")
    doc_title = str(meta.get("documentTitle") or "ĐỀ XUẤT KỸ THUẬT, ĐẶC TẢ SRS SƠ BỘ VÀ BẢNG BÁO GIÁ PHẦN MỀM").upper()
    project_name = str(meta.get("projectName") or "[CẦN ĐIỀN - TÊN DỰ ÁN]")
    project_phase = str(meta.get("projectPhase") or "").strip()
    issue_city = str(meta.get("issueCity") or "[CẦN ĐIỀN - ĐỊA DANH]")
    issue_date_obj = parse_iso_date(meta.get("issueDate"))
    issue_date_vn = fmt_date_vn(meta.get("issueDate"))
    valid_days = safe_int(meta.get("validDays"), 30)
    if issue_date_obj:
        valid_until_str = (issue_date_obj + dt.timedelta(days=valid_days)).strftime("%d/%m/%Y")
    else:
        valid_until_str = f"{valid_days} ngày kể từ ngày phát hành"

    pricing_model = str(meta.get("pricingModel") or "fixed_price").lower()
    pricing_model_vn = (
        "Trọn gói cố định phạm vi (Fixed-Price)"
        if pricing_model == "fixed_price"
        else "Thời gian & Nguồn lực có trần ngân sách (Time & Material with Cap)"
    )

    subtitle = f"Dự án: {project_name}" + (f" — {project_phase}" if project_phase else "")
    date_line = f"{issue_city}, {issue_date_vn}"

    els: list[DocElement] = []

    # ===== HEADER =====
    els.append(
        DocHeader(
            vendor_name=str(vendor.get("name") or "[CẦN ĐIỀN - TÊN ĐƠN VỊ PHÁT TRIỂN]"),
            title=doc_title,
            subtitle=subtitle,
            proposal_no=prop_no,
            date_line=date_line,
        )
    )

    # ===== PHẦN 1: TÓM TẮT ĐIỀU HÀNH & THÔNG TIN CÁC BÊN =====
    els.append(Heading(2, "PHẦN 1. TÓM TẮT ĐIỀU HÀNH VÀ THÔNG TIN CÁC BÊN"))

    meta_rows = [
        ["Số hiệu Đề xuất / Báo giá", prop_no],
        ["Tên dự án & Giai đoạn", f"{project_name}" + (f" ({project_phase})" if project_phase else "")],
        ["Ngày phát hành / Hiệu lực đến", f"{fmt_date_short(meta.get('issueDate'))} (hiệu lực {valid_days:02d} ngày — đến hết {valid_until_str})"],
        ["Mô hình định giá đề xuất", pricing_model_vn],
        [
            "Tổng công sức PERT dự kiến",
            (
                f"{fmt_days(m['baseExpectedDays'])} ngày công cơ sở + {fmt_pct(m['contingencyPercent'])} dự phòng "
                f"({fmt_days(m['contingencyDays'])} ngày) = {fmt_days(m['totalQuotedDays'])} ngày công "
                f"({fmt_num(m['totalQuotedHours'], 1)} giờ công)"
            ),
        ],
        [
            "Tổng giá trị báo giá (gồm VAT nếu có)",
            f"{fmt_vnd(m['grandTotal'])} VNĐ (Bằng chữ: {m['grandTotalWords']})",
        ],
        ["Thời gian triển khai & Bảo hành", f"{sched.get('totalDurationText', '[CẦN ĐIỀN]')} · Bảo hành miễn phí {safe_int(sched.get('warrantyMonths'), 6):02d} tháng"],
    ]
    els.append(
        TableBlock(
            headers=["Thông số tổng quan", "Nội dung đề xuất"],
            rows=meta_rows,
            col_widths_pct=[34, 66],
            alignments=["left", "left"],
            bold_rows={5},
            shaded_rows={5},
        )
    )

    client_info_lines = [
        f"Tên đơn vị: {client.get('name', '[CẦN ĐIỀN]')}",
        f"Địa chỉ: {client.get('address', '[CẦN ĐIỀN]')}",
        f"Đầu mối tiếp nhận: {client.get('contactName', '[CẦN ĐIỀN]')} — {client.get('contactTitle', '[CẦN ĐIỀN]')}",
        f"Điện thoại: {client.get('phone', '[CẦN ĐIỀN]')} | Email: {client.get('email', '[CẦN ĐIỀN]')}",
    ]
    if str(client.get("taxOrBudgetCode") or "").strip():
        client_info_lines.insert(1, f"Mã số thuế / Mã đơn vị: {client.get('taxOrBudgetCode')}")

    vendor_info_lines = [
        f"Tên đơn vị: {vendor.get('name', '[CẦN ĐIỀN]')}",
        f"Mã số thuế: {vendor.get('taxOrBudgetCode', '[CẦN ĐIỀN]')}",
        f"Địa chỉ: {vendor.get('address', '[CẦN ĐIỀN]')}",
        f"Đại diện: {vendor.get('representativeName', '[CẦN ĐIỀN]')} — {vendor.get('representativeTitle', '[CẦN ĐIỀN]')}",
        f"Điện thoại: {vendor.get('phone', '[CẦN ĐIỀN]')} | Email: {vendor.get('email', '[CẦN ĐIỀN]')}",
    ]
    if str(vendor.get("preparedByName") or "").strip():
        vendor_info_lines.append(
            f"Phụ trách hồ sơ: {vendor.get('preparedByName')} | SĐT: {vendor.get('preparedByPhone', '')} | Email: {vendor.get('preparedByEmail', '')}"
        )

    els.append(
        TableBlock(
            headers=["BÊN NHẬN BÁO GIÁ (KHÁCH HÀNG / BÊN A)", "ĐƠN VỊ PHÁT HÀNH BÁO GIÁ (NHÀ CUNG CẤP / BÊN B)"],
            rows=[["\n".join(client_info_lines), "\n".join(vendor_info_lines)]],
            col_widths_pct=[50, 50],
            alignments=["left", "left"],
        )
    )

    els.append(Heading(3, "1.1. Tóm tắt điều hành (Executive Summary)"))
    els.append(Paragraph(str(meta.get("executiveSummary") or "[CẦN ĐIỀN - TÓM TẮT ĐIỀU HÀNH]"), indent=True))

    # ===== PHẦN 2: PHẠM VI HỆ THỐNG & KIẾN TRÚC TỔNG THỂ =====
    els.append(Heading(2, "PHẦN 2. PHẠM VI HỆ THỐNG, KIẾN TRÚC VÀ SẢN PHẨM BÀN GIAO"))
    els.append(Paragraph(f"2.1. Mục tiêu nghiệp vụ: {srs.get('objective', '[CẦN ĐIỀN - MỤC TIÊU HỆ THỐNG]')}"))
    els.append(Paragraph(f"2.2. Kiến trúc tổng thể và mô hình triển khai: {srs.get('architectureOverview', '[CẦN ĐIỀN - KIẾN TRÚC TỔNG THỂ]')}"))
    platforms_str = ", ".join(str(x) for x in (srs.get("platformTypes") or ["[CẦN ĐIỀN - NỀN TẢNG]"]))
    els.append(Paragraph(f"2.3. Nền tảng triển khai: {platforms_str}."))
    els.append(Paragraph("2.4. Ngăn xếp công nghệ đề xuất (Tech Stack):"))
    for t in (srs.get("techStack") or ["[CẦN ĐIỀN - TECH STACK]"]):
        els.append(Bullet("", str(t)))
    els.append(Paragraph("2.5. Danh mục Sản phẩm bàn giao (Deliverables):"))
    for dlv in (srs.get("deliverables") or ["Hệ thống phần mềm, mã nguồn và tài liệu triển khai/sử dụng."]):
        els.append(Bullet("", str(dlv)))

    # ===== PHẦN 3: CẤU TRÚC WBS & ƯỚC LƯỢNG CÔNG SỨC PERT =====
    els.append(PageBreak())
    els.append(Heading(2, "PHẦN 3. PHÂN RÃ CÔNG VIỆC (WBS) VÀ ƯỚC LƯỢNG CÔNG SỨC PERT 3 ĐIỂM"))
    els.append(
        Paragraph(
            f"Công sức phát triển được ước lượng theo phương pháp PERT 3 điểm (Program Evaluation and Review Technique) "
            f"trên đơn vị ngày công ({fmt_num(m['hoursPerManDay'], 0)} giờ/ngày): "
            "Công sức kỳ vọng E = (O + 4M + P) / 6; Độ lệch chuẩn SD = (P - O) / 6; "
            "Độ lệch chuẩn tổng dự án SD_tổng = căn bậc hai tổng bình phương SD từng tính năng; "
            "Ngưỡng tin cậy 95% E_95 = E_cơ sở + 1,645 x SD_tổng. "
            f"Mức dự phòng rủi ro áp dụng: {fmt_pct(m['contingencyPercent'])} — {_strip_dot(est.get('contingencyReason', ''))}."
        )
    )

    els.append(Heading(3, "3.1. Bảng Phân rã Tính năng (WBS) và Công sức PERT"))
    wbs_rows: list[list[str]] = []
    wbs_bold: set[int] = set()
    wbs_shaded: set[int] = set()
    wbs_banners: dict[int, str] = {}
    wbs_colspan: dict[int, list[tuple[int, str, str]]] = {}

    if m["modules"]:
        for idx, mod in enumerate(m["modules"], start=1):
            b_idx = len(wbs_rows)
            wbs_rows.append(["", "", "", "", "", "", ""])
            wbs_banners[b_idx] = f"{mod['code']}: {mod['name'].upper()} ({len(mod['features']):02d} nhóm tính năng)"
            for f in mod["features"]:
                wbs_rows.append([
                    f["code"],
                    f["name"],
                    fmt_days(f["optimisticDays"]),
                    fmt_days(f["mostLikelyDays"]),
                    fmt_days(f["pessimisticDays"]),
                    fmt_days(f["expectedDays"]),
                    fmt_num(f["stdDevDays"], 2),
                ])
            m_sum_idx = len(wbs_rows)
            wbs_rows.append([
                "",
                f"Cộng {mod['code']} — Chi phí cơ sở: {fmt_vnd(mod['baseCostVnd'])} VNĐ",
                fmt_days(mod["optimisticDays"]),
                fmt_days(mod["mostLikelyDays"]),
                fmt_days(mod["pessimisticDays"]),
                fmt_days(mod["expectedDays"]),
                fmt_num(mod["stdDevDays"], 2),
            ])
            wbs_bold.add(m_sum_idx)
            wbs_shaded.add(m_sum_idx)
    else:
        wbs_rows.append(["-", "[CẦN ĐIỀN - DANH SÁCH PHÂN HỆ VÀ ƯỚC LƯỢNG PERT]", "0", "0", "0", "0", "0"])

    base_row = len(wbs_rows)
    wbs_rows.append([
        "",
        "CỘNG CÔNG SỨC KỲ VỌNG CƠ SỞ (BASE PERT)",
        fmt_days(m["totalOptimisticDays"]),
        fmt_days(m["totalMostLikelyDays"]),
        fmt_days(m["totalPessimisticDays"]),
        fmt_days(m["baseExpectedDays"]),
        fmt_num(m["totalStdDevDays"], 2),
    ])
    wbs_bold.add(base_row)
    wbs_shaded.add(base_row)

    p95_row = len(wbs_rows)
    p95_lbl = "Tham chiếu ngưỡng tin cậy 95% (E_cơ sở + 1,645 x SD_tổng)"
    wbs_rows.append(["", p95_lbl, "", "", "", fmt_days(m["p95Days"]), "—"])
    wbs_colspan[p95_row] = [(5, p95_lbl, "left"), (1, fmt_days(m["p95Days"]), "right"), (1, "—", "center")]

    cont_row = len(wbs_rows)
    cont_lbl = f"Dự phòng rủi ro & quản trị phạm vi ({fmt_pct(m['contingencyPercent'])} × Base PERT)"
    wbs_rows.append(["", cont_lbl, "", "", "", fmt_days(m["contingencyDays"]), "—"])
    wbs_colspan[cont_row] = [(5, cont_lbl, "left"), (1, fmt_days(m["contingencyDays"]), "right"), (1, "—", "center")]

    tot_eff_row = len(wbs_rows)
    tot_eff_lbl = f"TỔNG CÔNG SỨC BÁO GIÁ (QUY ĐỔI {fmt_num(m['totalQuotedHours'], 1)} GIỜ CÔNG)"
    wbs_rows.append(["", tot_eff_lbl, "", "", "", fmt_days(m["totalQuotedDays"]), "—"])
    wbs_colspan[tot_eff_row] = [(5, tot_eff_lbl, "left"), (1, fmt_days(m["totalQuotedDays"]), "right"), (1, "—", "center")]
    wbs_bold.add(tot_eff_row)
    wbs_shaded.add(tot_eff_row)

    els.append(
        TableBlock(
            headers=["Mã", "Phân hệ / Nhóm tính năng", "O (ngày)", "M (ngày)", "P (ngày)", "Kỳ vọng E", "Độ lệch SD"],
            rows=wbs_rows,
            col_widths_pct=[8, 42, 10, 10, 10, 11, 9],
            alignments=["center", "left", "right", "right", "right", "right", "right"],
            bold_rows=wbs_bold,
            shaded_rows=wbs_shaded,
            banner_rows=wbs_banners,
            colspan_rows=wbs_colspan,
            compact=True,
        )
    )

    els.append(Heading(3, "3.2. Phân bổ Công sức và Đơn giá Theo Vai trò Chuyên môn"))
    role_rows: list[list[str]] = []
    for r in m["roles"]:
        role_rows.append([
            r["name"],
            fmt_pct(r["weightPercent"]),
            fmt_days(r["baseDays"]),
            fmt_days(r["totalDays"]),
            fmt_vnd(r["dayRateVnd"]),
            fmt_vnd(r["baseCostVnd"]),
        ])
    role_sum_idx = len(role_rows)
    role_rows.append([
        "TỔNG CỘNG / ĐƠN GIÁ BÌNH QUÂN GIA QUYỀN",
        fmt_pct(m["roleWeightSum"]),
        fmt_days(m["baseExpectedDays"]),
        fmt_days(m["totalQuotedDays"]),
        fmt_vnd(m["effectiveDayRateVnd"]),
        fmt_vnd(m["roleBaseCostSum"]),
    ])
    els.append(
        TableBlock(
            headers=["Vai trò chuyên môn", "Tỷ trọng", "Ngày công cơ sở", "Gồm dự phòng", "Đơn giá/ngày (VNĐ)", "Chi phí cơ sở (VNĐ)"],
            rows=role_rows,
            col_widths_pct=[32, 10, 13, 13, 16, 16],
            alignments=["left", "center", "right", "right", "right", "right"],
            bold_rows={role_sum_idx},
            shaded_rows={role_sum_idx},
            compact=True,
        )
    )
    if m["roundingUnitVnd"] > 1:
        els.append(
            Paragraph(
                f"Ghi chú làm tròn thương mại: Chi phí cơ sở từng phân hệ và khoản dự phòng rủi ro tại Bảng Báo giá (Phần 4) được làm tròn theo bội số {fmt_vnd(m['roundingUnitVnd'])} VNĐ.",
                italic=True,
                size_pt=11.5,
                space_after=6,
            )
        )

    # ===== PHẦN 4: BẢNG BÁO GIÁ THƯƠNG MẠI BÓC TÁCH THUẾ GTGT 2026 =====
    els.append(Heading(2, "PHẦN 4. BẢNG BÁO GIÁ THƯƠNG MẠI BÓC TÁCH THUẾ GTGT (CHUẨN 2026)"))
    q_rows: list[list[str]] = []
    q_bold: set[int] = set()
    q_shaded: set[int] = set()
    q_banners: dict[int, str] = {}
    q_colspan: dict[int, list[tuple[int, str, str]]] = {}

    b_sw = len(q_rows)
    q_rows.append(["", "", "", "", "", "", ""])
    q_banners[b_sw] = (
        "PHẦN I. PHÁT TRIỂN / GIA CÔNG PHẦN MỀM (KHÔNG CHỊU THUẾ GTGT — KCT)"
        if m["softwareVatExempt"]
        else f"PHẦN I. PHÁT TRIỂN / GIA CÔNG PHẦN MỀM (THUẾ SUẤT {fmt_pct(m['softwareVatRate'])})"
    )

    sw_tax_lbl = "KCT" if m["softwareVatExempt"] else fmt_pct(m["softwareVatRate"])
    stt = 1
    for mod in m["modules"]:
        m_vat = 0 if m["softwareVatExempt"] else int(round(mod["baseCostVnd"] * m["softwareVatRate"] / 100.0))
        q_rows.append([
            str(stt),
            f"{mod['code']} – {mod['name']} ({len(mod['features']):02d} nhóm tính năng)",
            f"{fmt_days(mod['expectedDays'])} ngày",
            fmt_vnd(mod["baseCostVnd"]),
            sw_tax_lbl,
            fmt_vnd(m_vat),
            fmt_vnd(mod["baseCostVnd"] + m_vat),
        ])
        stt += 1

    if m["contingencyVnd"] > 0:
        c_vat = 0 if m["softwareVatExempt"] else int(round(m["contingencyVnd"] * m["softwareVatRate"] / 100.0))
        q_rows.append([
            str(stt),
            f"Dự phòng rủi ro kỹ thuật & quản trị phạm vi ({fmt_pct(m['contingencyPercent'])})",
            f"{fmt_days(m['contingencyDays'])} ngày",
            fmt_vnd(m["contingencyVnd"]),
            sw_tax_lbl,
            fmt_vnd(c_vat),
            fmt_vnd(m["contingencyVnd"] + c_vat),
        ])
        stt += 1

    if m["discountVnd"] > 0:
        d_note = str(pricing.get("discountNote") or "Chiết khấu thương mại ưu đãi phần mềm").strip()
        q_rows.append([
            "—",
            d_note,
            "Gói",
            f"-{fmt_vnd(m['discountVnd'])}",
            sw_tax_lbl,
            "0",
            f"-{fmt_vnd(m['discountVnd'])}",
        ])

    sw_tot_row = len(q_rows)
    sw_tot_lbl = "Cộng Phần I – Phát triển Phần mềm" + (" (KCT GTGT)" if m["softwareVatExempt"] else "")
    q_rows.append(["", sw_tot_lbl, "", fmt_vnd(m["softwareNetSubtotal"]), sw_tax_lbl, fmt_vnd(m["softwareVat"]), fmt_vnd(m["softwareGrand"])])
    q_colspan[sw_tot_row] = [
        (3, sw_tot_lbl, "left"),
        (1, fmt_vnd(m["softwareNetSubtotal"]), "right"),
        (1, sw_tax_lbl, "center"),
        (1, fmt_vnd(m["softwareVat"]), "right"),
        (1, fmt_vnd(m["softwareGrand"]), "right"),
    ]
    q_bold.add(sw_tot_row)
    q_shaded.add(sw_tot_row)

    if m["infraItems"]:
        b_inf = len(q_rows)
        q_rows.append(["", "", "", "", "", "", ""])
        q_banners[b_inf] = "PHẦN II. HẠ TẦNG, TÊN MIỀN & TRIỂN KHAI TÁCH RIÊNG (BÓC TÁCH THUẾ SUẤT GTGT)"
        for it in m["infraItems"]:
            qty_str = f"{int(it['qty']) if abs(it['qty'] - round(it['qty'])) < 1e-6 else it['qty']} {it['unit']}".strip()
            q_rows.append([
                str(stt),
                f"{it['code']} – {it['name']}",
                qty_str,
                fmt_vnd(it["amountVnd"]),
                it["taxLabel"],
                fmt_vnd(it["vatVnd"]),
                fmt_vnd(it["totalVnd"]),
            ])
            stt += 1
        inf_tot_row = len(q_rows)
        inf_lbl = "Cộng Phần II – Hạ tầng & Triển khai tách riêng"
        q_rows.append(["", inf_lbl, "", fmt_vnd(m["infraSubtotal"]), "Tách dòng", fmt_vnd(m["infraVat"]), fmt_vnd(m["infraGrand"])])
        q_colspan[inf_tot_row] = [
            (3, inf_lbl, "left"),
            (1, fmt_vnd(m["infraSubtotal"]), "right"),
            (1, "Tách dòng", "center"),
            (1, fmt_vnd(m["infraVat"]), "right"),
            (1, fmt_vnd(m["infraGrand"]), "right"),
        ]
        q_bold.add(inf_tot_row)
        q_shaded.add(inf_tot_row)

    grand_row = len(q_rows)
    grand_lbl = "TỔNG GIÁ TRỊ ĐỀ XUẤT THANH TOÁN (ĐÃ BAO GỒM THUẾ GTGT NẾU CÓ)"
    q_rows.append(["", grand_lbl, "", fmt_vnd(m["totalPreTax"]), "—", fmt_vnd(m["totalVat"]), fmt_vnd(m["grandTotal"])])
    q_colspan[grand_row] = [
        (3, grand_lbl, "left"),
        (1, fmt_vnd(m["totalPreTax"]), "right"),
        (1, "—", "center"),
        (1, fmt_vnd(m["totalVat"]), "right"),
        (1, fmt_vnd(m["grandTotal"]), "right"),
    ]
    q_bold.add(grand_row)
    q_shaded.add(grand_row)

    els.append(
        TableBlock(
            headers=["STT", "Hạng mục công việc / Hạ tầng", "ĐVT / Công", "Trước thuế (VNĐ)", "Thuế suất", "Thuế GTGT (VNĐ)", "Thành tiền (VNĐ)"],
            rows=q_rows,
            col_widths_pct=[6, 33, 11, 14, 9, 12, 15],
            alignments=["center", "left", "center", "right", "center", "right", "right"],
            bold_rows=q_bold,
            shaded_rows=q_shaded,
            banner_rows=q_banners,
            colspan_rows=q_colspan,
            compact=True,
        )
    )

    els.append(
        Paragraph(
            f"Bằng chữ: {m['grandTotalWords']} (trong đó tổng trước thuế là {fmt_vnd(m['totalPreTax'])} VNĐ — {m['totalPreTaxWords']}; tổng thuế GTGT là {fmt_vnd(m['totalVat'])} VNĐ).",
            italic=True,
            space_before=3,
            space_after=5,
        )
    )

    if pricing_model == "tm_with_cap":
        tm_note = _strip_dot(meta.get("tmRateCardNote") or "[CẦN ĐIỀN - GHI CHÚ RATE CARD & TRẦN NGÂN SÁCH T&M]")
        els.append(
            Paragraph(
                f"Cơ chế thanh toán Thời gian & Nguồn lực có trần (T&M with Cap): {tm_note}. Tổng thanh toán thực tế căn cứ Bảng chấm công (Timesheet) đã phê duyệt định kỳ và không vượt quá tổng mức trần trên nếu chưa có Phụ lục điều chỉnh."
            )
        )

    els.append(Paragraph(f"Chính sách thuế GTGT 2026 & Hóa đơn điện tử: {pricing.get('vatPolicyNote', '')}"))

    # ===== PHẦN 5: ĐẶC TẢ YÊU CẦU SƠ BỘ (PRELIMINARY SRS) =====
    els.append(PageBreak())
    els.append(Heading(2, "PHẦN 5. TÀI LIỆU ĐẶC TẢ YÊU CẦU SƠ BỘ (PRELIMINARY SRS)"))

    els.append(Heading(3, "5.1. Danh mục Vai trò Người dùng và Ma trận Phân quyền (RBAC)"))
    user_roles = srs.get("userRoles") or []
    if user_roles:
        ur_rows = [
            [
                str(idx),
                str(r.get("name") or r.get("code") or ""),
                str(r.get("description") or ""),
                str(r.get("permissions") or ""),
            ]
            for idx, r in enumerate(user_roles, start=1)
        ]
    else:
        ur_rows = [["1", "[CẦN ĐIỀN - VAI TRÒ NGƯỜI DÙNG]", "[CẦN ĐIỀN - MÔ TẢ]", "[CẦN ĐIỀN - PHẠM VI QUYỀN]"]]
    els.append(
        TableBlock(
            headers=["STT", "Vai trò (Role)", "Đối tượng sử dụng", "Phạm vi chức năng & Quyền chính"],
            rows=ur_rows,
            col_widths_pct=[7, 22, 24, 47],
            alignments=["center", "left", "left", "left"],
            compact=True,
        )
    )

    els.append(Heading(3, "5.2. Đặc tả Chức năng Sơ bộ theo từng Phân hệ"))
    if m["modules"]:
        for mod in m["modules"]:
            els.append(Paragraph(f"{mod['code']}. {mod['name']}", align="left", bold=True, space_before=4, space_after=2, keep_next=True))
            for f in mod["features"]:
                note_suffix = f" (Ghi chú: {f['notes']})" if f["notes"] else ""
                els.append(Bullet(f"{f['code']} – {f['name']}", f"{f['description']}{note_suffix}"))
    else:
        els.append(Bullet("Phân hệ chức năng", "[CẦN ĐIỀN - CHI TIẾT CHỨC NĂNG TẠI srs.modules]"))

    els.append(Heading(3, "5.3. Yêu cầu Phi chức năng (Non-Functional Requirements — NFR)"))
    for nfr in (srs.get("nonFunctionalRequirements") or ["[CẦN ĐIỀN - YÊU CẦU PHI CHỨC NĂNG]"]):
        els.append(Bullet("", str(nfr)))

    els.append(Heading(3, "5.4. Yêu cầu Tuân thủ Bảo vệ Dữ liệu Cá nhân & An ninh Mạng (2026)"))
    if data_comp.get("usesPersonalData", True):
        basic_cats = "; ".join(str(x) for x in (data_comp.get("basicPersonalDataCategories") or ["[CẦN ĐIỀN]"]))
        sens_cats = "; ".join(str(x) for x in (data_comp.get("sensitivePersonalDataCategories") or []))
        els.append(Bullet("Dữ liệu cá nhân cơ bản (Điều 3 NĐ 356/2025/NĐ-CP)", basic_cats))
        els.append(
            Bullet(
                "Dữ liệu cá nhân nhạy cảm (Khoản 1 Điều 4 NĐ 356/2025/NĐ-CP)",
                sens_cats if sens_cats else "Không phát sinh xử lý dữ liệu cá nhân nhạy cảm.",
            )
        )
        if data_comp.get("childrenDataInvolved", False):
            els.append(
                Bullet(
                    "Dữ liệu trẻ em dưới 16 tuổi (Điều 24 Luật 91/2025/QH15)",
                    "Bắt buộc thiết kế luồng xác minh độ tuổi và thu thập sự đồng ý của cha, mẹ hoặc người đại diện theo pháp luật (và trẻ em từ đủ 07 tuổi trở lên theo luật định).",
                )
            )
        residency = str(data_comp.get("dataResidency") or "vietnam_only").lower()
        if residency == "cross_border_approved":
            c_list = ", ".join(str(x) for x in (data_comp.get("crossBorderCountries") or ["[CẦN ĐIỀN]"]))
            s_list = ", ".join(str(x) for x in (data_comp.get("crossBorderServices") or ["[CẦN ĐIỀN]"]))
            els.append(
                Bullet(
                    "Vị trí lưu trữ & Chuyển dữ liệu xuyên biên giới (Điều 20 Luật 91/2025)",
                    f"Có kết nối/lưu trữ tại {c_list} ({s_list}); hai Bên cần lập Hồ sơ DTIA (Mẫu 01a + Mẫu 09) gửi Cục A05 trong 60 ngày và ký đủ 07 nội dung DPA (K1 Điều 7 & Điều 17 NĐ 356/2025).",
                )
            )
        else:
            els.append(
                Bullet(
                    "Vị trí lưu trữ dữ liệu",
                    "Lưu trữ 100% tại Trung tâm dữ liệu (Datacenter) trong lãnh thổ Việt Nam; không phát sinh chuyển dữ liệu cá nhân xuyên biên giới.",
                )
            )
    else:
        els.append(Bullet("Phạm vi dữ liệu", "Hệ thống chỉ xử lý dữ liệu vận hành phi cá nhân (tuân thủ Luật Dữ liệu số 60/2024/QH15 và NĐ 165/2025/NĐ-CP)."))

    els.append(
        Bullet(
            "An ninh mạng hệ thống thông tin",
            f"Thiết kế phù hợp {data_comp.get('infoSystemSecurityLevel', 'Cấp độ 1 hoặc Cấp độ 2 theo NĐ 331/2026/NĐ-CP')} theo Luật An ninh mạng số 116/2025/QH15.",
        )
    )
    if data_comp.get("eInvoiceOrETransactionCompliance", False):
        els.append(
            Bullet(
                "Giao dịch điện tử / Hóa đơn điện tử",
                str(data_comp.get("eInvoiceOrETransactionNote") or "Tuân thủ Luật Giao dịch điện tử số 20/2023/QH15 và Nghị định 23/2025/NĐ-CP."),
            )
        )

    els.append(Heading(3, "5.5. Tiêu chí Nghiệm thu Tổng thể (Acceptance Criteria)"))
    for ac in (srs.get("acceptanceCriteria") or ["Hoàn tất kiểm thử toàn hệ thống, không còn lỗi nghiêm trọng và bàn giao đầy đủ mã nguồn."]):
        els.append(Bullet("", str(ac)))

    # ===== PHẦN 6: HẠNG MỤC LOẠI TRỪ, GIẢ ĐỊNH & PHỤ THUỘC =====
    els.append(Heading(2, "PHẦN 6. HẠNG MỤC LOẠI TRỪ, GIẢ ĐỊNH VÀ PHỤ THUỘC BÊN THỨ BA"))
    els.append(Heading(3, "6.1. Các hạng mục loại trừ khỏi phạm vi Báo giá (Exclusions)"))
    for ex in (srs.get("exclusions") or ["[CẦN ĐIỀN - HẠNG MỤC LOẠI TRỪ]"]):
        els.append(Bullet("", str(ex)))

    els.append(Heading(3, "6.2. Các giả định và điều kiện phối hợp (Assumptions)"))
    for asmp in (srs.get("assumptions") or ["Khách hàng phối hợp cung cấp thông tin đầu vào và duyệt SRS/UAT đúng tiến độ."]):
        els.append(Bullet("", str(asmp)))

    deps = srs.get("thirdPartyDependencies") or []
    if deps:
        els.append(Heading(3, "6.3. Phụ thuộc dịch vụ và API của bên thứ ba"))
        for dep in deps:
            els.append(Bullet("", str(dep)))

    # ===== PHẦN 7: TIẾN ĐỘ, THANH TOÁN & BẢO HÀNH =====
    els.append(PageBreak())
    els.append(Heading(2, "PHẦN 7. KẾ HOẠCH TIẾN ĐỘ, LỊCH THANH TOÁN VÀ BẢO HÀNH"))
    els.append(
        Paragraph(
            f"7.1. Tổng thời gian triển khai dự kiến: {_strip_dot(sched.get('totalDurationText', '[CẦN ĐIỀN]'))}. "
            f"{_strip_dot(sched.get('startTriggerCondition', 'Tính từ ngày ký Hợp đồng'))}. "
            f"Địa điểm triển khai: {_strip_dot(sched.get('deliveryLocation', '[CẦN ĐIỀN]'))}."
        )
    )

    milestones = sched.get("milestones") or []
    ms_rows: list[list[str]] = []
    ms_weight_sum = 0.0
    if milestones:
        for ms in milestones:
            w = safe_float(ms.get("weightPercent"), 0.0)
            ms_weight_sum += w
            ms_rows.append([
                str(ms.get("phase") or ""),
                str(ms.get("period") or ""),
                str(ms.get("workSummary") or ""),
                str(ms.get("deliverables") or ""),
                fmt_pct(w),
            ])
    else:
        ms_rows.append(["Chặng 1", "[CẦN ĐIỀN]", "[CẦN ĐIỀN - NỘI DUNG CÔNG VIỆC]", "[CẦN ĐIỀN - DELIVERABLES]", "0%"])
    ms_tot_idx = len(ms_rows)
    ms_rows.append(["", "", "TỔNG KHỐI LƯỢNG TRIỂN KHAI", "", fmt_pct(ms_weight_sum)])
    els.append(
        TableBlock(
            headers=["Chặng", "Thời gian", "Nội dung công việc chính", "Sản phẩm bàn giao", "Tỷ trọng"],
            rows=ms_rows,
            col_widths_pct=[11, 13, 35, 31, 10],
            alignments=["center", "center", "left", "left", "center"],
            bold_rows={ms_tot_idx},
            shaded_rows={ms_tot_idx},
            colspan_rows={ms_tot_idx: [(4, "TỔNG KHỐI LƯỢNG TRIỂN KHAI", "left"), (1, fmt_pct(ms_weight_sum), "center")]},
            compact=True,
        )
    )

    els.append(Heading(3, "7.2. Kế hoạch Thanh toán Đề xuất"))
    pay_rows: list[list[str]] = []
    if m["installments"]:
        for inst in m["installments"]:
            due_d = safe_int(inst.get("dueWorkDays"), 5)
            pay_rows.append([
                str(inst.get("stage") or ""),
                f"{inst.get('conditionAndDocs', '')} (Thanh toán trong {due_d:02d} ngày làm việc {_strip_dot(inst.get('dueTrigger', ''))}).",
                fmt_pct(inst["percentNum"]),
                fmt_vnd(inst["amountGrandTotal"]),
            ])
    else:
        pay_rows.append(["Đợt 1", "[CẦN ĐIỀN - LỊCH THANH TOÁN TỔNG = 100%]", "0%", "0"])
    pay_tot_idx = len(pay_rows)
    pay_rows.append(["", "TỔNG GIÁ TRỊ THANH TOÁN", fmt_pct(m["installmentPctSum"]), fmt_vnd(m["grandTotal"])])
    els.append(
        TableBlock(
            headers=["Đợt", "Điều kiện thanh toán & Chứng từ đề xuất", "Tỷ lệ", "Số tiền (VNĐ)"],
            rows=pay_rows,
            col_widths_pct=[10, 62, 10, 18],
            alignments=["center", "left", "center", "right"],
            bold_rows={pay_tot_idx},
            shaded_rows={pay_tot_idx},
            colspan_rows={
                pay_tot_idx: [
                    (2, "TỔNG GIÁ TRỊ THANH TOÁN", "left"),
                    (1, fmt_pct(m["installmentPctSum"]), "center"),
                    (1, fmt_vnd(m["grandTotal"]), "right"),
                ]
            },
            compact=True,
        )
    )

    wm = safe_int(sched.get("warrantyMonths"), 6)
    els.append(Heading(3, "7.3. Chính sách Bảo hành và Hỗ trợ sau Triển khai"))
    els.append(
        Paragraph(
            f"Thời hạn bảo hành miễn phí: {wm:02d} tháng kể từ ngày ký Biên bản nghiệm thu chính thức (Go-live). "
            f"{str(sched.get('warrantySummary') or '')}".strip()
        )
    )

    # ===== PHẦN 8: HIỆU LỰC BÁO GIÁ & XÁC NHẬN PHÊ DUYỆT =====
    els.append(Heading(2, "PHẦN 8. HIỆU LỰC BÁO GIÁ, CHUYỂN TIẾP HỢP ĐỒNG VÀ XÁC NHẬN"))
    els.append(
        Paragraph(
            f"8.1. Hiệu lực báo giá: Đề xuất kỹ thuật và Bảng báo giá này có hiệu lực trong vòng {valid_days:02d} ngày kể từ ngày phát hành "
            f"(đến hết ngày {valid_until_str}). Sau thời hạn trên, đơn vị phát triển có quyền rà soát lại đơn giá hạ tầng và tiến độ bố trí nguồn lực."
        )
    )
    regime_map = {
        "commercial": "Hợp đồng Thương mại (Luật Thương mại 36/2005/QH11 & BLDS 91/2015/QH13)",
        "civil": "Hợp đồng Dân sự (Bộ luật Dân sự 91/2015/QH13)",
        "public_budget": "Hợp đồng dự án ứng dụng CNTT vốn NSNN (Luật Đấu thầu 22/2023 sửa đổi & NĐ 73/2019 sửa đổi)",
    }
    regime_lbl = regime_map.get(str(handoff.get("governingRegime") or "commercial").lower(), "Hợp đồng Thương mại")
    forum_lbl = (
        "Trung tâm Trọng tài Quốc tế Việt Nam (VIAC)"
        if str(handoff.get("disputeForum") or "court").lower() == "viac"
        else f"Tòa án nhân dân có thẩm quyền tại {handoff.get('courtLocation', '[CẦN ĐIỀN]')}"
    )
    els.append(
        Paragraph(
            f"8.2. Căn cứ chuyển tiếp ký Hợp đồng: Sau khi Khách hàng xác nhận phê duyệt Đề xuất này, toàn bộ danh mục phân hệ, "
            f"Bảng giá bóc tách thuế GTGT 2026, Tiến độ và Lịch thanh toán trên sẽ được đưa nguyên trạng vào Phụ lục A và Phụ lục B của Hợp đồng Phát triển Phần mềm; "
            f"dự kiến theo khung {regime_lbl} và giải quyết tranh chấp tại {forum_lbl}."
        )
    )

    rep_v = str(vendor.get("representativeName") or vendor.get("name") or "[CẦN ĐIỀN]")
    rep_c = str(client.get("representativeName") or client.get("contactName") or "[CẦN ĐIỀN]")
    els.append(
        SignatureBlock(
            left_role="ĐẠI DIỆN ĐƠN VỊ PHÁT HÀNH BÁO GIÁ",
            left_sub="(Ký, ghi rõ họ tên và đóng dấu)",
            left_name=rep_v,
            right_role="XÁC NHẬN PHÊ DUYỆT CỦA KHÁCH HÀNG",
            right_sub="(Ký, ghi rõ họ tên và đóng dấu / Xác nhận)",
            right_name=rep_c,
        )
    )

    return els, m


# ---------------------------------------------------------------------------
# HTML Renderer (A4 Decree 30/2020/NĐ-CP)
# ---------------------------------------------------------------------------

_HTML_CSS = """
    @page {
      size: A4 portrait;
      margin: 20mm 15mm 20mm 30mm;
      @bottom-right {
        content: "Trang " counter(page) " / " counter(pages);
        font-family: "Times New Roman", serif;
        font-size: 10.5pt;
        color: #444;
      }
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      padding: 0;
      font-family: "Times New Roman", "Liberation Serif", Times, serif;
      font-size: 13pt;
      line-height: 1.42;
      color: #000;
      background: #eceff1;
    }
    .draft-banner {
      background: #fff8e1;
      border-bottom: 2px solid #f59e0b;
      color: #78350f;
      padding: 9px 16px;
      font-family: Arial, sans-serif;
      font-size: 12px;
      text-align: center;
    }
    .page {
      width: 210mm;
      min-height: 297mm;
      margin: 16px auto;
      padding: 20mm 15mm 20mm 30mm;
      background: #fff;
      box-shadow: 0 2px 12px rgba(0, 0, 0, 0.12);
    }
    @media print {
      body { background: #fff; }
      .draft-banner { display: none !important; }
      .page { width: auto; min-height: auto; margin: 0; padding: 0; box-shadow: none; }
      .page-break { page-break-before: always; break-before: page; border: 0; margin: 0; height: 0; }
    }
    .page-break { border-top: 2px dashed #cbd5e1; margin: 22pt 0; }
    .masthead { width: 100%; border-collapse: collapse; margin-bottom: 10pt; }
    .masthead td { vertical-align: top; text-align: center; width: 50%; padding: 0 4pt; }
    .vendor-top { font-size: 11.5pt; font-weight: bold; text-transform: uppercase; }
    .motto-top { font-size: 11.5pt; font-weight: bold; text-transform: uppercase; }
    .motto-sub { display: inline-block; font-size: 12pt; font-weight: bold; border-bottom: 1px solid #000; padding-bottom: 1.5pt; }
    .doc-no-left { font-size: 11.5pt; margin-top: 4pt; }
    .doc-date-right { font-size: 11.5pt; font-style: italic; margin-top: 4pt; }
    .doc-title { text-align: center; font-size: 14.5pt; font-weight: bold; text-transform: uppercase; margin: 10pt 0 3pt 0; }
    .doc-subtitle { text-align: center; font-size: 12.5pt; font-style: italic; margin: 0 0 10pt 0; }
    h1.part-title { text-align: center; font-size: 14pt; font-weight: bold; text-transform: uppercase; margin: 4pt 0 4pt 0; page-break-after: avoid; }
    h2.section-title { font-size: 13pt; font-weight: bold; text-transform: uppercase; margin: 11pt 0 5pt 0; page-break-after: avoid; border-bottom: 1px solid #cbd5e1; padding-bottom: 2pt; }
    h3.sub-title { font-size: 12.5pt; font-weight: bold; margin: 8pt 0 4pt 0; page-break-after: avoid; }
    p { margin: 0 0 5pt 0; }
    p.align-justify { text-align: justify; }
    p.align-left { text-align: left; }
    p.align-center { text-align: center; }
    p.align-right { text-align: right; }
    p.indent { text-indent: 10mm; }
    p.bold { font-weight: bold; }
    p.italic { font-style: italic; }
    p.keep-next { page-break-after: avoid; }
    p.bullet-item { margin: 0 0 4pt 14pt; text-indent: -8pt; text-align: justify; }
    table.data-table { width: 100%; border-collapse: collapse; margin: 6pt 0 8pt 0; font-size: 11pt; line-height: 1.35; }
    table.data-table.compact { font-size: 10.5pt; line-height: 1.3; }
    table.data-table thead { display: table-header-group; }
    table.data-table tr { page-break-inside: avoid; break-inside: avoid; }
    table.data-table th, table.data-table td { border: 1px solid #444; padding: 4pt 5pt; vertical-align: top; }
    table.data-table th { background: #efefef; font-weight: bold; }
    table.data-table tr.banner-row td { background: #eef2f7; font-weight: bold; text-align: left; }
    table.data-table tr.row-bold td { font-weight: bold; }
    table.data-table tr.row-shaded td { background: #f3f4f6; }
    table.sign-table { width: 100%; border-collapse: collapse; margin-top: 16pt; page-break-inside: avoid; break-inside: avoid; }
    table.sign-table td { width: 50%; vertical-align: top; text-align: center; padding: 4pt 8pt; }
    .sign-role { font-weight: bold; text-transform: uppercase; font-size: 12pt; }
    .sign-note { font-style: italic; font-size: 11pt; margin-bottom: 56pt; }
    .sign-name { font-weight: bold; font-size: 12.5pt; }
    .placeholder-warn { background: #fef08a; color: #991b1b; font-weight: bold; padding: 0 2px; }
"""


def _html_esc(text: str) -> str:
    escaped = html.escape(text, quote=True)
    escaped = escaped.replace("\n", "<br />")
    return PLACEHOLDER_RE.sub(
        lambda match: f'<span class="placeholder-warn">{match.group(0)}</span>',
        escaped,
    )


def render_html(elements: list[DocElement], profile: dict[str, Any]) -> str:
    meta = profile.get("proposalMeta") or {}
    title_str = f"{meta.get('proposalNo', '')} — {meta.get('projectName', 'Đề xuất Báo giá & SRS')}".strip(" —")
    body_parts: list[str] = []

    for el in elements:
        if isinstance(el, DocHeader):
            body_parts.append(
                '<table class="masthead"><tr>'
                f'<td><div class="vendor-top">{_html_esc(el.vendor_name)}</div>'
                f'<div class="doc-no-left">Số: {_html_esc(el.proposal_no)}</div></td>'
                '<td><div class="motto-top">CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM</div>'
                '<div><span class="motto-sub">Độc lập – Tự do – Hạnh phúc</span></div>'
                f'<div class="doc-date-right">{_html_esc(el.date_line)}</div></td>'
                "</tr></table>"
                f'<div class="doc-title">{_html_esc(el.title)}</div>'
                f'<div class="doc-subtitle">{_html_esc(el.subtitle)}</div>'
            )
        elif isinstance(el, Heading):
            if el.level == 1:
                body_parts.append(f'<h1 class="part-title">{_html_esc(el.text)}</h1>')
            elif el.level == 2:
                body_parts.append(f'<h2 class="section-title">{_html_esc(el.text)}</h2>')
            else:
                body_parts.append(f'<h3 class="sub-title">{_html_esc(el.text)}</h3>')
        elif isinstance(el, Paragraph):
            classes = [f"align-{el.align}"]
            if el.indent:
                classes.append("indent")
            if el.bold:
                classes.append("bold")
            if el.italic:
                classes.append("italic")
            if el.keep_next:
                classes.append("keep-next")
            style_bits = []
            if el.size_pt != 13:
                style_bits.append(f"font-size:{el.size_pt}pt")
            if el.space_before:
                style_bits.append(f"margin-top:{el.space_before}pt")
            if el.space_after != 5:
                style_bits.append(f"margin-bottom:{el.space_after}pt")
            style_attr = f' style="{";".join(style_bits)}"' if style_bits else ""
            body_parts.append(f'<p class="{" ".join(classes)}"{style_attr}>{_html_esc(el.text)}</p>')
        elif isinstance(el, Bullet):
            if el.lead:
                body_parts.append(
                    f'<p class="bullet-item">• <strong>{_html_esc(el.lead)}:</strong> {_html_esc(el.text)}</p>'
                )
            else:
                body_parts.append(f'<p class="bullet-item">• {_html_esc(el.text)}</p>')
        elif isinstance(el, TableBlock):
            tbl_cls = "data-table compact" if el.compact else "data-table"
            ths = "".join(
                f'<th style="width:{w}%;text-align:center;">{_html_esc(h)}</th>'
                for h, w in zip(el.headers, el.col_widths_pct)
            )
            row_htmls = []
            for r_idx, row in enumerate(el.rows):
                if r_idx in el.banner_rows:
                    row_htmls.append(
                        f'<tr class="banner-row"><td colspan="{len(el.headers)}">{_html_esc(el.banner_rows[r_idx])}</td></tr>'
                    )
                    continue
                r_cls = []
                if r_idx in el.bold_rows:
                    r_cls.append("row-bold")
                if r_idx in el.shaded_rows:
                    r_cls.append("row-shaded")
                cls_attr = f' class="{" ".join(r_cls)}"' if r_cls else ""
                if r_idx in el.colspan_rows:
                    td_parts = []
                    for span, txt, al in el.colspan_rows[r_idx]:
                        cs = f' colspan="{span}"' if span > 1 else ""
                        td_parts.append(f'<td{cs} style="text-align:{al};">{_html_esc(txt)}</td>')
                    row_htmls.append(f"<tr{cls_attr}>{''.join(td_parts)}</tr>")
                    continue
                tds = "".join(
                    f'<td style="text-align:{al};">{_html_esc(cell)}</td>'
                    for cell, al in zip(row, el.alignments)
                )
                row_htmls.append(f"<tr{cls_attr}>{tds}</tr>")
            body_parts.append(
                f'<table class="{tbl_cls}"><thead><tr>{ths}</tr></thead><tbody>{"".join(row_htmls)}</tbody></table>'
            )
        elif isinstance(el, SignatureBlock):
            body_parts.append(
                '<table class="sign-table"><tr>'
                f'<td><div class="sign-role">{_html_esc(el.left_role)}</div>'
                f'<div class="sign-note">{_html_esc(el.left_sub)}</div>'
                f'<div class="sign-name">{_html_esc(el.left_name)}</div></td>'
                f'<td><div class="sign-role">{_html_esc(el.right_role)}</div>'
                f'<div class="sign-note">{_html_esc(el.right_sub)}</div>'
                f'<div class="sign-name">{_html_esc(el.right_name)}</div></td>'
                "</tr></table>"
            )
        elif isinstance(el, PageBreak):
            body_parts.append('<div class="page-break"></div>')

    return (
        "<!DOCTYPE html>\n"
        '<html lang="vi">\n'
        "<head>\n"
        '  <meta charset="UTF-8" />\n'
        f"  <title>{html.escape(title_str, quote=True)}</title>\n"
        f"  <style>{_HTML_CSS}  </style>\n"
        "</head>\n"
        "<body>\n"
        '  <div class="draft-banner">'
        "ĐỀ XUẤT KỸ THUẬT, ƯỚC LƯỢNG PERT, BÁO GIÁ BÓC TÁCH THUẾ GTGT 2026 &amp; ĐẶC TẢ SRS SƠ BỘ (CHUẨN A4 NĐ 30/2020/NĐ-CP). "
        "Rà soát mọi ô tô vàng (nếu có) trước khi in PDF hoặc gửi khách hàng."
        "</div>\n"
        f'  <div class="page">{"".join(body_parts)}</div>\n'
        "</body>\n"
        "</html>\n"
    )


# ---------------------------------------------------------------------------
# Pure Python Standard Library Native OOXML (.docx) Generator
# ---------------------------------------------------------------------------

_W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_DOC_CONTENT_WIDTH_TWIPS = 9355  # A4 11906 - left 1701 (30mm) - right 850 (15mm)


def _xml_runs_for_text(
    text: str,
    bold: bool = False,
    italic: bool = False,
    size_pt: float = 13,
    underline: bool = False,
    color: str | None = None,
) -> str:
    sz = int(round(size_pt * 2))

    def make_run(seg: str, is_ph: bool) -> str:
        rpr = [
            '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman"/>',
            f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>',
        ]
        if bold or is_ph:
            rpr.append("<w:b/><w:bCs/>")
        if italic and not is_ph:
            rpr.append("<w:i/><w:iCs/>")
        if underline:
            rpr.append('<w:u w:val="single"/>')
        if is_ph:
            rpr.append('<w:color w:val="991B1B"/>')
            rpr.append('<w:highlight w:val="yellow"/>')
        elif color:
            rpr.append(f'<w:color w:val="{color}"/>')

        lines = seg.split("\n")
        inner = []
        for idx, ln in enumerate(lines):
            if idx > 0:
                inner.append("<w:br/>")
            if ln:
                inner.append(f'<w:t xml:space="preserve">{xml_escape(ln)}</w:t>')
        if not inner:
            return ""
        return f"<w:r><w:rPr>{''.join(rpr)}</w:rPr>{''.join(inner)}</w:r>"

    runs: list[str] = []
    pos = 0
    for match in PLACEHOLDER_RE.finditer(text):
        if match.start() > pos:
            runs.append(make_run(text[pos:match.start()], False))
        runs.append(make_run(match.group(0), True))
        pos = match.end()
    if pos < len(text):
        runs.append(make_run(text[pos:], False))
    return "".join(runs)


def _xml_p(
    runs_xml: str,
    align: str = "both",
    space_before_pt: float = 0,
    space_after_pt: float = 5,
    indent_left_twips: int = 0,
    hanging_twips: int = 0,
    first_line_twips: int = 0,
    keep_next: bool = False,
    line_mult: int = 276,
    bottom_border: bool = False,
    page_break_before: bool = False,
) -> str:
    jc_map = {"justify": "both", "both": "both", "left": "left", "center": "center", "right": "right"}
    jc = jc_map.get(align, "both")
    ppr = [
        f'<w:spacing w:before="{int(round(space_before_pt * 20))}" w:after="{int(round(space_after_pt * 20))}" w:line="{line_mult}" w:lineRule="auto"/>',
        f'<w:jc w:val="{jc}"/>',
    ]
    if page_break_before:
        ppr.append("<w:pageBreakBefore/>")
    if bottom_border:
        ppr.append('<w:pBdr><w:bottom w:val="single" w:sz="4" w:space="2" w:color="CBD5E1"/></w:pBdr>')
    if keep_next:
        ppr.append("<w:keepNext/>")
    ind_attrs = []
    if indent_left_twips:
        ind_attrs.append(f'w:left="{indent_left_twips}"')
    if hanging_twips:
        ind_attrs.append(f'w:hanging="{hanging_twips}"')
    if first_line_twips:
        ind_attrs.append(f'w:firstLine="{first_line_twips}"')
    if ind_attrs:
        ppr.append(f'<w:ind {" ".join(ind_attrs)}/>')
    return f"<w:p><w:pPr>{''.join(ppr)}</w:pPr>{runs_xml}</w:p>"


def _table_borders_xml(color: str = "444444", sz: int = 4) -> str:
    return (
        "<w:tblBorders>"
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        "</w:tblBorders>"
    )


def _no_borders_xml() -> str:
    return (
        "<w:tblBorders>"
        '<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        "</w:tblBorders>"
    )


def _compute_col_twips(pcts: list[int], total_width: int = _DOC_CONTENT_WIDTH_TWIPS) -> list[int]:
    tot_p = sum(pcts) or 100
    widths = [int(round(total_width * p / tot_p)) for p in pcts]
    diff = total_width - sum(widths)
    if widths:
        widths[-1] += diff
    return widths


def _render_docx_body_xml(elements: list[DocElement]) -> str:
    blocks: list[str] = []
    pending_page_break = False

    for el in elements:
        if isinstance(el, PageBreak):
            pending_page_break = True
            continue
        if isinstance(el, DocHeader):
            left_w = _DOC_CONTENT_WIDTH_TWIPS // 2
            right_w = _DOC_CONTENT_WIDTH_TWIPS - left_w
            tbl_pr = (
                "<w:tblPr>"
                f'<w:tblW w:w="{_DOC_CONTENT_WIDTH_TWIPS}" w:type="dxa"/>'
                '<w:tblLayout w:type="fixed"/>'
                f"{_no_borders_xml()}"
                "</w:tblPr>"
            )
            l_p1 = _xml_p(_xml_runs_for_text(el.vendor_name.upper(), bold=True, size_pt=11), align="center", space_after_pt=2)
            l_p2 = _xml_p(_xml_runs_for_text(f"Số: {el.proposal_no}", size_pt=11.5), align="center", space_after_pt=2)
            r_p1 = _xml_p(_xml_runs_for_text("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", bold=True, size_pt=11), align="center", space_after_pt=1)
            r_p2 = _xml_p(_xml_runs_for_text("Độc lập – Tự do – Hạnh phúc", bold=True, size_pt=11.5, underline=True), align="center", space_after_pt=2)
            r_p3 = _xml_p(_xml_runs_for_text(el.date_line, italic=True, size_pt=11), align="center", space_after_pt=2)
            blocks.append(
                f"<w:tbl>{tbl_pr}"
                f'<w:tblGrid><w:gridCol w:w="{left_w}"/><w:gridCol w:w="{right_w}"/></w:tblGrid>'
                f"<w:tr><w:trPr><w:cantSplit/></w:trPr>"
                f'<w:tc><w:tcPr><w:tcW w:w="{left_w}" w:type="dxa"/></w:tcPr>{l_p1}{l_p2}</w:tc>'
                f'<w:tc><w:tcPr><w:tcW w:w="{right_w}" w:type="dxa"/></w:tcPr>{r_p1}{r_p2}{r_p3}</w:tc>'
                "</w:tr></w:tbl>"
            )
            blocks.append(_xml_p(_xml_runs_for_text(el.title, bold=True, size_pt=14.5), align="center", space_before_pt=8, space_after_pt=3, keep_next=True))
            blocks.append(_xml_p(_xml_runs_for_text(el.subtitle, italic=True, size_pt=12.5), align="center", space_after_pt=10))
        elif isinstance(el, Heading):
            pb = pending_page_break
            pending_page_break = False
            if el.level == 1:
                blocks.append(_xml_p(_xml_runs_for_text(el.text, bold=True, size_pt=14), align="center", space_before_pt=2, space_after_pt=4, keep_next=True, page_break_before=pb))
            elif el.level == 2:
                blocks.append(_xml_p(_xml_runs_for_text(el.text, bold=True, size_pt=13), align="left", space_before_pt=10, space_after_pt=4, keep_next=True, bottom_border=True, page_break_before=pb))
            else:
                blocks.append(_xml_p(_xml_runs_for_text(el.text, bold=True, size_pt=12.5), align="left", space_before_pt=7, space_after_pt=3, keep_next=True, page_break_before=pb))
        elif isinstance(el, Paragraph):
            pb = pending_page_break
            pending_page_break = False
            blocks.append(
                _xml_p(
                    _xml_runs_for_text(el.text, bold=el.bold, italic=el.italic, size_pt=el.size_pt),
                    align=el.align,
                    space_before_pt=el.space_before,
                    space_after_pt=el.space_after,
                    first_line_twips=567 if el.indent else 0,
                    keep_next=el.keep_next,
                    page_break_before=pb,
                )
            )
        elif isinstance(el, Bullet):
            if el.lead:
                runs = (
                    _xml_runs_for_text("• ", size_pt=13)
                    + _xml_runs_for_text(f"{el.lead}: ", bold=True, size_pt=13)
                    + _xml_runs_for_text(el.text, size_pt=13)
                )
            else:
                runs = _xml_runs_for_text(f"• {el.text}", size_pt=13)
            blocks.append(_xml_p(runs, align="justify", space_after_pt=3.5, indent_left_twips=360, hanging_twips=180))
        elif isinstance(el, TableBlock):
            col_twips = _compute_col_twips(el.col_widths_pct)
            grid_xml = "".join(f'<w:gridCol w:w="{w}"/>' for w in col_twips)
            pad_v = 40 if el.compact else 68
            t_sz = 10.0 if el.compact else 11.0
            t_line = 235 if el.compact else 252
            cell_mar = (
                f'<w:tblCellMar><w:top w:w="{pad_v}" w:type="dxa"/><w:left w:w="85" w:type="dxa"/>'
                f'<w:bottom w:w="{pad_v}" w:type="dxa"/><w:right w:w="85" w:type="dxa"/></w:tblCellMar>'
            )
            tbl_pr = (
                "<w:tblPr>"
                f'<w:tblW w:w="{_DOC_CONTENT_WIDTH_TWIPS}" w:type="dxa"/>'
                '<w:tblLayout w:type="fixed"/>'
                f"{_table_borders_xml()}"
                f"{cell_mar}"
                "</w:tblPr>"
            )

            hdr_cells = []
            for h_text, w in zip(el.headers, col_twips):
                p_xml = _xml_p(_xml_runs_for_text(h_text, bold=True, size_pt=t_sz), align="center", space_after_pt=0, line_mult=t_line)
                hdr_cells.append(
                    "<w:tc><w:tcPr>"
                    f'<w:tcW w:w="{w}" w:type="dxa"/>'
                    '<w:shd w:val="clear" w:color="auto" w:fill="EFEFEF"/>'
                    '<w:vAlign w:val="center"/>'
                    f"</w:tcPr>{p_xml}</w:tc>"
                )
            rows_xml = [f"<w:tr><w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>{''.join(hdr_cells)}</w:tr>"]

            for r_idx, row in enumerate(el.rows):
                if r_idx in el.banner_rows:
                    p_xml = _xml_p(_xml_runs_for_text(el.banner_rows[r_idx], bold=True, size_pt=t_sz), align="left", space_after_pt=0, line_mult=t_line)
                    cell = (
                        "<w:tc><w:tcPr>"
                        f'<w:tcW w:w="{_DOC_CONTENT_WIDTH_TWIPS}" w:type="dxa"/>'
                        f'<w:gridSpan w:val="{len(el.headers)}"/>'
                        '<w:shd w:val="clear" w:color="auto" w:fill="EEF2F7"/>'
                        f"</w:tcPr>{p_xml}</w:tc>"
                    )
                    rows_xml.append(f"<w:tr><w:trPr><w:cantSplit/></w:trPr>{cell}</w:tr>")
                    continue

                is_bold = r_idx in el.bold_rows
                fill_xml = '<w:shd w:val="clear" w:color="auto" w:fill="F3F4F6"/>' if r_idx in el.shaded_rows else ""
                if r_idx in el.colspan_rows:
                    tcs = []
                    col_cursor = 0
                    for span, txt, al in el.colspan_rows[r_idx]:
                        w = sum(col_twips[col_cursor:col_cursor + span])
                        col_cursor += span
                        span_xml = f'<w:gridSpan w:val="{span}"/>' if span > 1 else ""
                        p_xml = _xml_p(_xml_runs_for_text(txt, bold=is_bold, size_pt=t_sz), align=al, space_after_pt=0, line_mult=t_line)
                        tcs.append(
                            "<w:tc><w:tcPr>"
                            f'<w:tcW w:w="{w}" w:type="dxa"/>'
                            f"{span_xml}{fill_xml}"
                            '<w:vAlign w:val="top"/>'
                            f"</w:tcPr>{p_xml}</w:tc>"
                        )
                    rows_xml.append(f"<w:tr><w:trPr><w:cantSplit/></w:trPr>{''.join(tcs)}</w:tr>")
                    continue

                tcs = []
                for cell_val, w, al in zip(row, col_twips, el.alignments):
                    p_xml = _xml_p(_xml_runs_for_text(cell_val, bold=is_bold, size_pt=t_sz), align=al, space_after_pt=0, line_mult=t_line)
                    tcs.append(
                        "<w:tc><w:tcPr>"
                        f'<w:tcW w:w="{w}" w:type="dxa"/>'
                        f"{fill_xml}"
                        '<w:vAlign w:val="top"/>'
                        f"</w:tcPr>{p_xml}</w:tc>"
                    )
                rows_xml.append(f"<w:tr><w:trPr><w:cantSplit/></w:trPr>{''.join(tcs)}</w:tr>")

            blocks.append(f"<w:tbl>{tbl_pr}<w:tblGrid>{grid_xml}</w:tblGrid>{''.join(rows_xml)}</w:tbl>")
            blocks.append(_xml_p("", space_after_pt=3, line_mult=120))
        elif isinstance(el, SignatureBlock):
            half_w = _DOC_CONTENT_WIDTH_TWIPS // 2
            right_w = _DOC_CONTENT_WIDTH_TWIPS - half_w
            tbl_pr = (
                "<w:tblPr>"
                f'<w:tblW w:w="{_DOC_CONTENT_WIDTH_TWIPS}" w:type="dxa"/>'
                '<w:tblLayout w:type="fixed"/>'
                f"{_no_borders_xml()}"
                "</w:tblPr>"
            )

            def sig_cell(role: str, sub: str, name: str, w: int) -> str:
                p1 = _xml_p(_xml_runs_for_text(role, bold=True, size_pt=12), align="center", space_before_pt=10, space_after_pt=2)
                p2 = _xml_p(_xml_runs_for_text(sub, italic=True, size_pt=11), align="center", space_after_pt=el.sign_space_pt)
                p3 = _xml_p(_xml_runs_for_text(name, bold=True, size_pt=12.5), align="center", space_after_pt=2)
                return f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/></w:tcPr>{p1}{p2}{p3}</w:tc>'

            blocks.append(
                f"<w:tbl>{tbl_pr}"
                f'<w:tblGrid><w:gridCol w:w="{half_w}"/><w:gridCol w:w="{right_w}"/></w:tblGrid>'
                f"<w:tr><w:trPr><w:cantSplit/></w:trPr>"
                f"{sig_cell(el.left_role, el.left_sub, el.left_name, half_w)}"
                f"{sig_cell(el.right_role, el.right_sub, el.right_name, right_w)}"
                "</w:tr></w:tbl>"
            )

    return "".join(blocks)


def write_docx(out_path: Path, elements: list[DocElement], profile: dict[str, Any]) -> None:
    meta = profile.get("proposalMeta") or {}
    running_header = f"Đề xuất Báo giá & SRS ({meta.get('proposalNo', '')}) – {meta.get('projectName', '')}".strip(" –")
    body_xml = _render_docx_body_xml(elements)

    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
        '  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
        '  <Default Extension="xml" ContentType="application/xml"/>\n'
        '  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>\n'
        '  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>\n'
        '  <Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>\n'
        '  <Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>\n'
        '  <Override PartName="/word/header2.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>\n'
        '  <Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>\n'
        "</Types>\n"
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        '  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>\n'
        "</Relationships>\n"
    )
    doc_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        '  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>\n'
        '  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>\n'
        '  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>\n'
        '  <Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header2.xml"/>\n'
        '  <Relationship Id="rId5" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>\n'
        "</Relationships>\n"
    )
    styles_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        f'<w:styles xmlns:w="{_W_NS}">\n'
        "  <w:docDefaults>\n"
        "    <w:rPrDefault><w:rPr>\n"
        '      <w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman"/>\n'
        '      <w:sz w:val="26"/><w:szCs w:val="26"/><w:lang w:val="vi-VN"/>\n'
        "    </w:rPr></w:rPrDefault>\n"
        '    <w:pPrDefault><w:pPr><w:spacing w:after="100" w:line="276" w:lineRule="auto"/></w:pPr></w:pPrDefault>\n'
        "  </w:docDefaults>\n"
        '  <w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>\n'
        "</w:styles>\n"
    )
    settings_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        f'<w:settings xmlns:w="{_W_NS}">\n'
        '  <w:defaultTabStop w:val="720"/>\n'
        '  <w:updateFields w:val="true"/>\n'
        "</w:settings>\n"
    )
    header1_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        f'<w:hdr xmlns:w="{_W_NS}">\n'
        "  <w:p><w:pPr>"
        '<w:pBdr><w:bottom w:val="single" w:sz="4" w:space="3" w:color="CCCCCC"/></w:pBdr>'
        '<w:jc w:val="right"/></w:pPr>'
        f'{_xml_runs_for_text(running_header, italic=True, size_pt=9.5, color="555555")}'
        "</w:p>\n"
        "</w:hdr>\n"
    )
    header2_xml = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:hdr xmlns:w="{_W_NS}"><w:p/></w:hdr>\n'
    footer1_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        f'<w:ftr xmlns:w="{_W_NS}">\n'
        "  <w:p><w:pPr>"
        '<w:pBdr><w:top w:val="single" w:sz="4" w:space="3" w:color="CCCCCC"/></w:pBdr>'
        '<w:jc w:val="right"/></w:pPr>'
        '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/><w:sz w:val="20"/><w:color w:val="555555"/></w:rPr><w:t xml:space="preserve">Trang </w:t></w:r>'
        '<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
        '<w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
        '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
        '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/><w:sz w:val="20"/><w:color w:val="555555"/></w:rPr><w:t>1</w:t></w:r>'
        '<w:r><w:fldChar w:fldCharType="end"/></w:r>'
        '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/><w:sz w:val="20"/><w:color w:val="555555"/></w:rPr><w:t xml:space="preserve"> / </w:t></w:r>'
        '<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
        '<w:r><w:instrText xml:space="preserve"> NUMPAGES </w:instrText></w:r>'
        '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
        '<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/><w:sz w:val="20"/><w:color w:val="555555"/></w:rPr><w:t>1</w:t></w:r>'
        '<w:r><w:fldChar w:fldCharType="end"/></w:r>'
        "</w:p>\n"
        "</w:ftr>\n"
    )
    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        f'<w:document xmlns:w="{_W_NS}" xmlns:r="{_R_NS}">\n'
        f"  <w:body>{body_xml}"
        "    <w:sectPr>"
        '      <w:headerReference w:type="default" r:id="rId3"/>'
        '      <w:headerReference w:type="first" r:id="rId4"/>'
        '      <w:footerReference w:type="default" r:id="rId5"/>'
        '      <w:footerReference w:type="first" r:id="rId5"/>'
        '      <w:pgSz w:w="11906" w:h="16838"/>'
        '      <w:pgMar w:top="1134" w:right="850" w:bottom="1134" w:left="1701" w:header="567" w:footer="567" w:gutter="0"/>'
        "      <w:titlePg/>"
        "    </w:sectPr>"
        "  </w:body>\n"
        "</w:document>\n"
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("word/_rels/document.xml.rels", doc_rels)
        zf.writestr("word/styles.xml", styles_xml)
        zf.writestr("word/settings.xml", settings_xml)
        zf.writestr("word/header1.xml", header1_xml)
        zf.writestr("word/header2.xml", header2_xml)
        zf.writestr("word/footer1.xml", footer1_xml)
        zf.writestr("word/document.xml", document_xml)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Render Vietnamese Software Proposal, PERT Effort, 2026 VAT Quote & Preliminary SRS to A4 HTML, native .docx, and optional contract-profile.draft.json."
    )
    parser.add_argument("--profile", required=True, help="Path to proposal-profile.json")
    parser.add_argument("--out", required=True, help="Output directory")
    parser.add_argument(
        "--format",
        choices=["html", "docx", "both"],
        default="both",
        help="Output format: html, docx, or both (default: both)",
    )
    parser.add_argument(
        "--basename",
        default="00-de-xuat-bao-gia-va-srs",
        help="Output file basename without extension",
    )
    parser.add_argument(
        "--export-contract-draft",
        dest="export_contract_draft",
        help="Optional output path for contract-profile.draft.json (v2026.1) compatible with hd-phat-trien-phan-mem",
    )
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

    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    elements, metrics = build_document_ir(profile)

    if args.format in ("html", "both"):
        html_path = out_dir / f"{args.basename}.html"
        html_path.write_text(render_html(elements, profile), encoding="utf-8")
        print(f"[OK] Rendered A4 HTML: {html_path}")

    if args.format in ("docx", "both"):
        docx_path = out_dir / f"{args.basename}.docx"
        write_docx(docx_path, elements, profile)
        print(f"[OK] Rendered native DOCX: {docx_path}")

    if args.export_contract_draft:
        draft_path = Path(args.export_contract_draft).resolve()
        draft_path.parent.mkdir(parents=True, exist_ok=True)
        draft_obj = build_contract_draft(profile, metrics)
        draft_path.write_text(
            json.dumps(draft_obj, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"[OK] Exported contract draft (v2026.1): {draft_path}")

    print(
        f"[SUMMARY] PERT: {fmt_days(metrics['baseExpectedDays'])} base -> {fmt_days(metrics['totalQuotedDays'])} quoted days "
        f"(SD={fmt_num(metrics['totalStdDevDays'], 2)}) | "
        f"Phần mềm: {fmt_vnd(metrics['softwareNetSubtotal'])} VNĐ | "
        f"Hạ tầng: {fmt_vnd(metrics['infraSubtotal'])} VNĐ | "
        f"VAT: {fmt_vnd(metrics['totalVat'])} VNĐ | "
        f"Tổng thanh toán: {fmt_vnd(metrics['grandTotal'])} VNĐ ({metrics['grandTotalWords']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
