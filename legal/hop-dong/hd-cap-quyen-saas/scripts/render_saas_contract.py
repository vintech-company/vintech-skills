#!/usr/bin/env python3
"""
Render complete Vietnamese SaaS / Software Licensing Contract
(17 Articles + Appendix A Plan, Quotas & VAT-Separated Pricing, Appendix B
SLA Uptime, Service Credit, P1-P4 & RPO/RTO, Appendix C Data Portability &
Deletion Certificate, Appendix D Personal Data Processing Agreement — DPA)
from `saas-profile.json` (schema v2026.1) into BOTH:
  1. Print-ready A4 HTML compliant with Decree No. 30/2020/NĐ-CP; AND
  2. Native editable Microsoft Word (.docx) using pure Python 3.10+ stdlib
     (zipfile + OOXML XML, zero third-party dependencies).

Shared IR guarantees 100% content parity between HTML and DOCX outputs.
Automatic SaaS recurring/initial-term arithmetic + exact Vietnamese
currency-to-words conversion (`vnd_to_vietnamese_words`).
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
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
# Formatting & SaaS Financial Calculation Helpers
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


def fmt_vnd(amount: int) -> str:
    return f"{int(amount):,}".replace(",", ".")


def fmt_pct(pct: float | int) -> str:
    val = float(pct)
    if abs(val - round(val)) < 1e-9:
        return f"{int(round(val))}%"
    return f"{val:.3f}".rstrip("0").rstrip(".").replace(".", ",") + "%"


def fmt_num(val: float | int) -> str:
    f = float(val)
    if abs(f - round(f)) < 1e-9:
        return fmt_vnd(int(round(f)))
    return f"{f:.2f}".rstrip("0").rstrip(".").replace(".", ",")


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


def compute_saas_financials(profile: dict[str, Any]) -> dict[str, Any]:
    term = profile.get("subscriptionTerm") or {}
    billing = profile.get("pricingAndBilling") or {}

    term_months = max(1, safe_int(term.get("initialTermMonths"), 12))
    billing_cycle = str(term.get("billingCycle") or "annual").lower()
    cycle_info = {
        "monthly": (1, "Hằng tháng (01 tháng/kỳ)"),
        "quarterly": (3, "Hằng quý (03 tháng/kỳ)"),
        "annual": (12, "Hằng năm (12 tháng/kỳ)"),
        "multi_year": (term_months, f"Trọn gói kỳ hạn đầu ({term_months:02d} tháng/kỳ)"),
    }
    cycle_months, cycle_label_vi = cycle_info.get(billing_cycle, (12, "Hằng năm (12 tháng/kỳ)"))
    cycles_in_term = max(1, term_months // max(1, cycle_months))

    saas_exempt = bool(billing.get("saasVatExempt", True))
    saas_vat_rate = 0.0 if saas_exempt else safe_float(billing.get("saasVatRatePercent"), 0.0)
    default_addon_rate = safe_float(billing.get("defaultAddonVatRatePercent"), 8.0)

    vat_rates_seen: set[float] = set()
    has_10_telecom = False

    sub_lines: list[dict[str, Any]] = []
    saas_monthly_pre = 0
    saas_monthly_vat = 0
    saas_term_pre = 0
    saas_term_vat = 0

    for idx, it in enumerate(billing.get("subscriptionItems") or [], start=1):
        qty = safe_int(it.get("qty"), 1)
        upm = safe_int(it.get("unitPricePerMonthVnd"), 0)
        months = safe_int(it.get("monthsInInitialTerm"), term_months) or term_months
        m_pre = qty * upm
        t_pre = m_pre * months
        rate = 0.0 if saas_exempt else (safe_float(it.get("vatRatePercent"), saas_vat_rate) if it.get("vatRatePercent") is not None else saas_vat_rate)
        m_vat = int(round(m_pre * rate / 100.0))
        t_vat = int(round(t_pre * rate / 100.0))
        if t_pre > 0 and rate > 0:
            vat_rates_seen.add(rate)
        saas_monthly_pre += m_pre
        saas_monthly_vat += m_vat
        saas_term_pre += t_pre
        saas_term_vat += t_vat
        sub_lines.append({
            **it,
            "code": str(it.get("code") or f"SAAS-{idx:02d}"),
            "qtyNum": qty,
            "unitPricePerMonth": upm,
            "months": months,
            "monthlyPre": m_pre,
            "termPre": t_pre,
            "vatRate": rate,
            "termVat": t_vat,
        })

    onb_lines: list[dict[str, Any]] = []
    onb_pre = 0
    onb_vat = 0
    for idx, it in enumerate(billing.get("onboardingItems") or [], start=1):
        qty = safe_int(it.get("qty"), 1)
        up = safe_int(it.get("unitPriceVnd"), 0)
        line_pre = qty * up
        is_sw = bool(it.get("isSoftwareService", True))
        if is_sw and saas_exempt:
            rate = 0.0
        else:
            rate = safe_float(it.get("vatRatePercent"), default_addon_rate) if it.get("vatRatePercent") is not None else default_addon_rate
        line_vat = int(round(line_pre * rate / 100.0))
        if line_pre > 0 and rate > 0:
            vat_rates_seen.add(rate)
            if rate == 10.0:
                has_10_telecom = True
        onb_pre += line_pre
        onb_vat += line_vat
        onb_lines.append({
            **it,
            "code": str(it.get("code") or f"ONB-{idx:02d}"),
            "qtyNum": qty,
            "unitPrice": up,
            "isSoftwareService": is_sw,
            "termPre": line_pre,
            "vatRate": rate,
            "termVat": line_vat,
        })

    addon_lines: list[dict[str, Any]] = []
    addon_monthly_pre = 0
    addon_monthly_vat = 0
    addon_term_pre = 0
    addon_term_vat = 0
    for idx, it in enumerate(billing.get("addonItems") or [], start=1):
        qty = safe_int(it.get("qty"), 1)
        up = safe_int(it.get("unitPriceVnd"), 0)
        freq = str(it.get("billingFrequency") or "monthly").lower()
        is_monthly = freq == "monthly"
        m_pre = qty * up if is_monthly else 0
        t_pre = qty * up * (term_months if is_monthly else 1)
        rate = safe_float(it.get("vatRatePercent"), default_addon_rate) if it.get("vatRatePercent") is not None else default_addon_rate
        m_vat = int(round(m_pre * rate / 100.0))
        t_vat = int(round(t_pre * rate / 100.0))
        if t_pre > 0 and rate > 0:
            vat_rates_seen.add(rate)
            if rate == 10.0:
                has_10_telecom = True
        addon_monthly_pre += m_pre
        addon_monthly_vat += m_vat
        addon_term_pre += t_pre
        addon_term_vat += t_vat
        addon_lines.append({
            **it,
            "code": str(it.get("code") or f"ADD-{idx:02d}"),
            "qtyNum": qty,
            "unitPrice": up,
            "billingFrequency": freq,
            "isMonthly": is_monthly,
            "monthlyPre": m_pre,
            "termPre": t_pre,
            "vatRate": rate,
            "termVat": t_vat,
        })

    total_pre = saas_term_pre + onb_pre + addon_term_pre
    total_vat = saas_term_vat + onb_vat + addon_term_vat
    grand_total = total_pre + total_vat

    rec_monthly_pre = saas_monthly_pre + addon_monthly_pre
    rec_monthly_vat = saas_monthly_vat + addon_monthly_vat
    rec_monthly_grand = rec_monthly_pre + rec_monthly_vat

    rec_cycle_pre = rec_monthly_pre * cycle_months
    rec_cycle_vat = rec_monthly_vat * cycle_months
    rec_cycle_grand = rec_cycle_pre + rec_cycle_vat

    return {
        "termMonths": term_months,
        "billingCycle": billing_cycle,
        "cycleMonths": cycle_months,
        "cycleLabelVi": cycle_label_vi,
        "cyclesInTerm": cycles_in_term,
        "saasVatExempt": saas_exempt,
        "saasVatRate": saas_vat_rate,
        "subLines": sub_lines,
        "onbLines": onb_lines,
        "addonLines": addon_lines,
        "saasMonthlyPre": saas_monthly_pre,
        "saasMonthlyVat": saas_monthly_vat,
        "saasTermPre": saas_term_pre,
        "saasTermVat": saas_term_vat,
        "onbPre": onb_pre,
        "onbVat": onb_vat,
        "addonMonthlyPre": addon_monthly_pre,
        "addonMonthlyVat": addon_monthly_vat,
        "addonTermPre": addon_term_pre,
        "addonTermVat": addon_term_vat,
        "totalPreTax": total_pre,
        "totalVat": total_vat,
        "grandTotal": grand_total,
        "totalPreTaxWords": vnd_to_vietnamese_words(total_pre),
        "grandTotalWords": vnd_to_vietnamese_words(grand_total),
        "recMonthlyPre": rec_monthly_pre,
        "recMonthlyVat": rec_monthly_vat,
        "recMonthlyGrand": rec_monthly_grand,
        "recCyclePre": rec_cycle_pre,
        "recCycleVat": rec_cycle_vat,
        "recCycleGrand": rec_cycle_grand,
        "recCycleGrandWords": vnd_to_vietnamese_words(rec_cycle_grand),
        "vatRatesSeen": sorted(vat_rates_seen),
        "has10Telecom": has_10_telecom,
    }


# ---------------------------------------------------------------------------
# Shared Document IR (Intermediate Representation)
# ---------------------------------------------------------------------------

@dataclass
class DocHeader:
    title: str
    subtitle: str
    contract_no: str


@dataclass
class Paragraph:
    text: str
    align: str = "justify"  # left | center | right | justify
    bold: bool = False
    italic: bool = False
    indent: bool = False
    size_pt: float = 13
    space_before: int = 0
    space_after: int = 5
    keep_next: bool = False


@dataclass
class Heading:
    level: int  # 1 = Appendix title, 2 = Article title, 3 = Sub-heading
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
# Legal Basis Engine (Verified 2026 Vietnamese Law — Strictly Dynamic!)
# ---------------------------------------------------------------------------

def build_legal_basis_lines(profile: dict[str, Any], fin: dict[str, Any]) -> list[str]:
    meta = profile.get("contractMeta") or {}
    party_a = profile.get("partyA") or {}
    data_sec = profile.get("dataAndSecurity") or {}
    dispute = profile.get("disputeResolution") or {}

    regime = str(meta.get("governingRegime") or "commercial").lower()
    ent_a = str(party_a.get("entityType") or "enterprise").lower()
    uses_pii = bool(data_sec.get("usesPersonalData", True))
    etx = bool(data_sec.get("eTransactionOrEInvoiceCompliance", False))
    forum = str(dispute.get("forum") or "court").lower()

    lines = [
        "Căn cứ Bộ luật Dân sự số 91/2015/QH13 ngày 24/11/2015;",
    ]
    if regime in ("commercial", "public_budget"):
        if ent_a in ("public_agency", "individual"):
            lines.append(
                "Căn cứ Luật Thương mại số 36/2005/QH11 ngày 14/06/2005 (các Bên thống nhất lựa chọn áp dụng Luật Thương mại theo Khoản 3 Điều 1);"
            )
        else:
            lines.append("Căn cứ Luật Thương mại số 36/2005/QH11 ngày 14/06/2005;")

    if regime == "public_budget":
        lines.append(
            "Căn cứ Luật Đấu thầu số 22/2023/QH15 ngày 23/06/2023 (được sửa đổi, bổ sung bởi Luật số 57/2024/QH15 và Luật số 90/2025/QH15); "
            "Nghị định số 73/2019/NĐ-CP ngày 05/09/2019 (được sửa đổi, bổ sung bởi Nghị định số 82/2024/NĐ-CP ngày 10/07/2024) quy định quản lý đầu tư và thuê dịch vụ ứng dụng công nghệ thông tin sử dụng nguồn vốn ngân sách nhà nước;"
        )

    lines.append(
        "Căn cứ Luật Sở hữu trí tuệ số 50/2005/QH11 ngày 29/11/2005 (được sửa đổi, bổ sung bởi các Luật số 36/2009/QH12, 42/2019/QH14, 07/2022/QH15 và Luật số 131/2025/QH15 ngày 10/12/2025 có hiệu lực từ ngày 01/04/2026);"
    )
    lines.append(
        "Căn cứ Luật Công nghiệp công nghệ số số 71/2025/QH15 ngày 14/06/2025 và Nghị định số 353/2025/NĐ-CP ngày 31/12/2025 quy định chi tiết một số điều và biện pháp thi hành Luật Công nghiệp công nghệ số (có hiệu lực từ ngày 01/01/2026);"
    )
    lines.append(
        "Căn cứ Luật Chuyển đổi số số 148/2025/QH15 ngày 11/12/2025 (có hiệu lực từ ngày 01/07/2026);"
    )
    lines.append(
        "Căn cứ Luật Giao dịch điện tử số 20/2023/QH15 ngày 22/06/2023; Nghị định số 137/2024/NĐ-CP ngày 23/10/2024 và Nghị định số 23/2025/NĐ-CP ngày 21/02/2025 quy định về chữ ký điện tử và dịch vụ tin cậy;"
    )
    lines.append(
        "Căn cứ Luật Dữ liệu số 60/2024/QH15 ngày 30/11/2024 và Nghị định số 165/2025/NĐ-CP ngày 30/06/2025 quy định chi tiết một số điều và biện pháp thi hành Luật Dữ liệu;"
    )

    if uses_pii:
        lines.append(
            "Căn cứ Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 ngày 26/06/2025; Nghị định số 356/2025/NĐ-CP ngày 31/12/2025 quy định chi tiết thi hành Luật Bảo vệ dữ liệu cá nhân (có hiệu lực từ ngày 01/01/2026) và Nghị định số 330/2026/NĐ-CP ngày 19/08/2026 quy định xử phạt vi phạm hành chính trong lĩnh vực an ninh mạng và bảo vệ dữ liệu cá nhân;"
        )

    lines.append(
        "Căn cứ Luật An ninh mạng số 116/2025/QH15 ngày 10/12/2025 (có hiệu lực từ ngày 01/07/2026); Nghị định số 331/2026/NĐ-CP ngày 19/08/2026 về bảo vệ an ninh mạng đối với hệ thống thông tin và Nghị định số 333/2026/NĐ-CP ngày 19/08/2026 quy định chi tiết thi hành Luật An ninh mạng;"
    )

    vat_clause = (
        "Căn cứ Luật Thuế giá trị gia tăng số 48/2024/QH15 ngày 26/11/2024 và Nghị định số 181/2025/NĐ-CP ngày 01/07/2025 quy định chi tiết thi hành một số điều của Luật Thuế giá trị gia tăng; "
    )
    if fin["has10Telecom"]:
        vat_clause += "Luật Viễn thông số 24/2023/QH15 ngày 24/11/2023 (đối với dịch vụ viễn thông, trung tâm dữ liệu và điện toán đám mây tách riêng); "
    if 8.0 in fin["vatRatesSeen"]:
        vat_clause += (
            "Nghị quyết số 204/2025/QH15 ngày 17/06/2025 của Quốc hội và Nghị định số 174/2025/NĐ-CP ngày 30/06/2025 quy định chính sách giảm thuế giá trị gia tăng (hiệu lực đến hết ngày 31/12/2026); "
        )
    if etx or regime in ("commercial", "public_budget"):
        vat_clause += (
            "Nghị định số 123/2020/NĐ-CP ngày 19/10/2020 (được sửa đổi, bổ sung bởi Nghị định số 70/2025/NĐ-CP ngày 20/03/2025) và Thông tư số 32/2025/TT-BTC ngày 31/05/2025 của Bộ Tài chính quy định về hóa đơn, chứng từ;"
        )
    else:
        vat_clause = vat_clause.rstrip("; ") + ";"
    lines.append(vat_clause)

    if forum == "viac":
        lines.append("Căn cứ Luật Trọng tài thương mại số 54/2010/QH12 ngày 17/06/2010;")
    else:
        lines.append("Căn cứ Bộ luật Tố tụng dân sự số 92/2015/QH13 ngày 25/11/2015;")

    order_ref = str(meta.get("basedOnOrderFormRef") or "").strip()
    if order_ref:
        lines.append(f"Căn cứ {order_ref} và nhu cầu, khả năng của hai Bên,")
    else:
        lines.append("Căn cứ nhu cầu và khả năng thực tế của hai Bên,")
    return lines


def render_party_elements(party: dict[str, Any], heading_label: str) -> list[DocElement]:
    ent = str(party.get("entityType") or "enterprise").lower()
    is_ind = ent == "individual"
    is_pub = ent == "public_agency"
    els: list[DocElement] = [
        Paragraph(heading_label, align="left", bold=True, space_before=8, space_after=3, keep_next=True),
    ]
    if is_ind:
        els.append(Paragraph(f"– Ông/Bà: {party.get('name', '[CẦN ĐIỀN]')}", align="left", bold=True, space_after=2))
        els.append(Paragraph(
            f"– Số CCCD/Hộ chiếu: {party.get('businessLicenseOrIdNo', '[CẦN ĐIỀN]')} | "
            f"Ngày cấp: {fmt_date_short(party.get('idIssueDate'))} | Nơi cấp: {party.get('idIssuePlace', '[CẦN ĐIỀN]')}",
            align="left", space_after=2,
        ))
        if (party.get("taxOrBudgetCode") or "").strip() and not PLACEHOLDER_RE.search(str(party.get("taxOrBudgetCode"))):
            els.append(Paragraph(f"– Mã số thuế cá nhân: {party.get('taxOrBudgetCode')}", align="left", space_after=2))
        els.append(Paragraph(f"– Địa chỉ thường trú / liên hệ: {party.get('address', '[CẦN ĐIỀN]')}", align="left", space_after=2))
    else:
        name_lbl = "Tên cơ quan / đơn vị" if is_pub else "Tên doanh nghiệp / tổ chức"
        code_lbl = "Mã ĐVQHNS / Mã số thuế" if is_pub else "Mã số doanh nghiệp / Mã số thuế"
        els.append(Paragraph(f"– {name_lbl}: {party.get('name', '[CẦN ĐIỀN]')}", align="left", bold=True, space_after=2))
        lic_no = str(party.get("businessLicenseOrIdNo") or "").strip()
        tax_no = str(party.get("taxOrBudgetCode") or "").strip()
        issue_dt = parse_iso_date(party.get("idIssueDate"))
        issue_pl = str(party.get("idIssuePlace") or "").strip()
        issue_suffix = ""
        if issue_dt and issue_pl and not PLACEHOLDER_RE.search(issue_pl):
            issue_suffix = f" (cấp ngày {issue_dt.strftime('%d/%m/%Y')} tại {issue_pl})"
        elif issue_dt:
            issue_suffix = f" (cấp ngày {issue_dt.strftime('%d/%m/%Y')})"
        if lic_no and lic_no != tax_no and not PLACEHOLDER_RE.search(lic_no):
            els.append(Paragraph(
                f"– {code_lbl}: {tax_no} | GCNĐKDN/QĐ thành lập số: {lic_no}{issue_suffix}",
                align="left", space_after=2,
            ))
        else:
            els.append(Paragraph(f"– {code_lbl}: {tax_no}{issue_suffix}", align="left", space_after=2))
        els.append(Paragraph(f"– Địa chỉ trụ sở: {party.get('address', '[CẦN ĐIỀN]')}", align="left", space_after=2))
        els.append(Paragraph(
            f"– Người đại diện ký Hợp đồng: {party.get('representativeName', '[CẦN ĐIỀN]')} — Chức vụ: {party.get('representativeTitle', '[CẦN ĐIỀN]')}",
            align="left", space_after=2,
        ))
        auth_ref = str(party.get("authorizationRef") or "").strip()
        if auth_ref:
            els.append(Paragraph(f"– Văn bản ủy quyền: {auth_ref}", align="left", italic=True, space_after=2))

    els.append(Paragraph(
        f"– Điện thoại: {party.get('phone', '[CẦN ĐIỀN]')} | Email chính thức: {party.get('email', '[CẦN ĐIỀN]')}",
        align="left", space_after=2,
    ))
    els.append(Paragraph(
        f"– Tài khoản ngân hàng{' / Kho bạc' if is_pub else ''}: {party.get('bankAccountNo', '[CẦN ĐIỀN]')} — Tại: {party.get('bankName', '[CẦN ĐIỀN]')}",
        align="left", space_after=2,
    ))
    c_name = str(party.get("contactPersonName") or "").strip()
    if c_name:
        els.append(Paragraph(
            f"– Đầu mối quản trị / phối hợp kỹ thuật: {c_name} | SĐT: {party.get('contactPersonPhone', '')} | Email: {party.get('contactPersonEmail', '')}",
            align="left", space_after=4,
        ))
    return els


# ---------------------------------------------------------------------------
# Build Complete Document IR (17 SaaS Articles + Appendices A, B, C, D)
# ---------------------------------------------------------------------------

def build_document_ir(profile: dict[str, Any]) -> tuple[list[DocElement], dict[str, Any]]:
    fin = compute_saas_financials(profile)
    meta = profile.get("contractMeta") or {}
    party_a = profile.get("partyA") or {}
    party_b = profile.get("partyB") or {}
    scope = profile.get("saasScope") or {}
    quotas = scope.get("quotas") or {}
    onb = scope.get("onboarding") or {}
    term = profile.get("subscriptionTerm") or {}
    billing = profile.get("pricingAndBilling") or {}
    ip_ai = profile.get("ipAndAiPolicy") or {}
    sla = profile.get("slaAndSupport") or {}
    data_sec = profile.get("dataAndSecurity") or {}
    liab = profile.get("liabilityAndTermination") or {}
    dispute = profile.get("disputeResolution") or {}

    regime = str(meta.get("governingRegime") or "commercial").lower()
    perspective = str(meta.get("perspective") or "balanced").lower()
    contract_no = str(meta.get("contractNo") or "[CẦN ĐIỀN - SỐ HỢP ĐỒNG]")
    contract_title = str(meta.get("contractTitle") or "HỢP ĐỒNG CUNG CẤP DỊCH VỤ PHẦN MỀM (SAAS)").upper()
    service_name = str(meta.get("serviceName") or "[CẦN ĐIỀN - TÊN DỊCH VỤ SAAS]")
    plan_name = str(meta.get("planName") or "[CẦN ĐIỀN - TÊN GÓI CƯỚC]")
    signing_date_vn = fmt_date_vn(meta.get("signingDate"))
    signing_city = str(meta.get("signingCity") or "[CẦN ĐIỀN - ĐỊA DANH KÝ]")

    subtitle = f"(V/v: Cấp quyền sử dụng và cung cấp Dịch vụ Phần mềm Đám mây {service_name} — {plan_name})"

    rep_a_name = str(party_a.get("name") if str(party_a.get("entityType")).lower() == "individual" else (party_a.get("representativeName") or "[CẦN ĐIỀN]"))
    rep_b_name = str(party_b.get("name") if str(party_b.get("entityType")).lower() == "individual" else (party_b.get("representativeName") or "[CẦN ĐIỀN]"))
    sig_note_a = "(Ký, ghi rõ họ tên)" if str(party_a.get("entityType")).lower() == "individual" else "(Ký, ghi rõ họ tên và đóng dấu / Ký số)"
    sig_note_b = "(Ký, ghi rõ họ tên)" if str(party_b.get("entityType")).lower() == "individual" else "(Ký, ghi rõ họ tên và đóng dấu / Ký số)"

    uses_pii = bool(data_sec.get("usesPersonalData", True))
    residency = str(data_sec.get("dataResidency") or "vietnam_only").lower()
    uptime_pct = safe_float(sla.get("uptimeCommitmentPercent"), 99.5)
    uptime_str = fmt_pct(uptime_pct)
    export_days = safe_int(data_sec.get("dataExportWindowDays"), 30)
    del_days = safe_int(data_sec.get("dataDeletionAfterExportWorkDays"), 10)
    retention_days = safe_int(billing.get("dataRetentionBeforeDeletionDays"), 30)
    nda_yrs = safe_int(data_sec.get("ndaSurvivalYears"), 3)

    els: list[DocElement] = []

    # ===== HEADER & PREAMBLE =====
    els.append(DocHeader(title=contract_title, subtitle=subtitle, contract_no=contract_no))

    for basis in build_legal_basis_lines(profile, fin):
        els.append(Paragraph(basis, italic=True, indent=True, space_after=3))

    els.append(Paragraph(
        f"Hôm nay, {signing_date_vn}, tại {signing_city}, chúng tôi gồm:",
        indent=True, space_before=6, space_after=4,
    ))

    els.extend(render_party_elements(party_a, "BÊN A – KHÁCH HÀNG (BÊN SỬ DỤNG DỊCH VỤ SAAS)"))
    els.extend(render_party_elements(party_b, "BÊN B – NHÀ CUNG CẤP DỊCH VỤ PHẦN MỀM SAAS"))

    els.append(Paragraph(
        "Sau khi bàn bạc và thống nhất, hai Bên cùng ký kết Hợp đồng cung cấp dịch vụ phần mềm (SaaS) / cấp quyền sử dụng phần mềm này (sau đây gọi tắt là “Hợp đồng”) với các điều khoản và điều kiện sau đây:",
        indent=True, space_before=6, space_after=6,
    ))

    # ===== ĐIỀU 1: GIẢI THÍCH TỪ NGỮ =====
    els.append(Heading(2, "ĐIỀU 1. GIẢI THÍCH TỪ NGỮ"))
    channels_str = ", ".join(str(x) for x in (scope.get("accessChannels") or [])) or "[CẦN ĐIỀN - KÊNH TRUY CẬP]"
    art1_items = [
        f"“Dịch vụ SaaS” (Software-as-a-Service) là nền tảng phần mềm {service_name} do Bên B phát triển, sở hữu hoặc nắm quyền cấp phép hợp pháp, được lưu trữ và vận hành trên hạ tầng điện toán đám mây để cung cấp cho Bên A theo hình thức thuê bao truy cập qua {channels_str}.",
        f"“Tenant / Không gian dữ liệu” là không gian ứng dụng và dữ liệu được khởi tạo, cấu hình và cách ly riêng biệt về mặt logic (hoặc vật lý) dành cho Bên A trên nền tảng Dịch vụ SaaS (định danh: {scope.get('tenantDomainOrId', '[CẦN ĐIỀN - TENANT]')}).",
        "“Người dùng được ủy quyền” (Authorized Users) là cán bộ, nhân viên, quản lý hoặc đối tác trực tiếp được Bên A cấp tài khoản truy cập và sử dụng Dịch vụ SaaS cho hoạt động nội bộ hợp pháp của Bên A trong phạm vi hạn mức tại Phụ lục A.",
        f"“Gói cước và Hạn mức” là gói dịch vụ {plan_name} kèm các thông số giới hạn về số lượng Người dùng được ủy quyền, số chi nhánh/Tenant, dung lượng lưu trữ, số lượt gọi API và các dịch vụ bổ trợ (Add-ons) quy định tại Phụ lục A.",
        f"“Cam kết Mức độ Dịch vụ (SLA Uptime)” là tỷ lệ phần trăm thời gian hệ thống Dịch vụ SaaS sẵn sàng hoạt động ổn định trong mỗi tháng dương lịch (cam kết đạt tối thiểu {uptime_str}), không bao gồm thời gian Bảo trì định kỳ đã thông báo trước và các trường hợp loại trừ hợp lệ tại Phụ lục B.",
        "“Dữ liệu Khách hàng” là toàn bộ dữ liệu điện tử, hồ sơ nghiệp vụ, danh mục, chứng từ, báo cáo, tệp đính kèm và nội dung do Bên A hoặc Người dùng được ủy quyền tải lên, nhập liệu, lưu trữ hoặc tạo lập trên Tenant trong quá trình sử dụng Dịch vụ SaaS (phù hợp Luật Dữ liệu số 60/2024/QH15 và Nghị định số 165/2025/NĐ-CP).",
        "“Bảo trì định kỳ” (Scheduled Maintenance) là hoạt động bảo dưỡng hạ tầng, nâng cấp phiên bản hoặc cập nhật bản vá bảo mật do Bên B thực hiện theo khung giờ thấp điểm và đã thông báo trước cho Bên A theo Điều 8 và Phụ lục B.",
        "“Ngày làm việc” là các ngày từ Thứ Hai đến Thứ Sáu hằng tuần, không bao gồm Thứ Bảy, Chủ Nhật và các ngày nghỉ lễ, tết theo quy định của Bộ luật Lao động Việt Nam.",
    ]
    if uses_pii:
        art1_items.insert(
            6,
            "“Dữ liệu cá nhân”, “Chủ thể dữ liệu”, “Bên kiểm soát dữ liệu cá nhân” và “Bên xử lý dữ liệu cá nhân” được hiểu theo quy định tại Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 và Nghị định số 356/2025/NĐ-CP.",
        )
    for idx_1, body_1 in enumerate(art1_items, start=1):
        els.append(Paragraph(f"1.{idx_1}. {body_1}"))

    # ===== ĐIỀU 2: PHẠM VI CẤP QUYỀN SỬ DỤNG SAAS =====
    els.append(Heading(2, "ĐIỀU 2. PHẠM VI CẤP QUYỀN SỬ DỤNG DỊCH VỤ PHẦN MỀM SAAS"))
    els.append(Paragraph(
        f"2.1. Bản chất cấp quyền sử dụng (KHÔNG chuyển giao quyền sở hữu mã nguồn): Trong suốt Thời hạn thuê bao và với điều kiện Bên A thực hiện đầy đủ nghĩa vụ thanh toán theo Hợp đồng này, Bên B cấp cho Bên A quyền truy cập và sử dụng Dịch vụ SaaS {service_name} ({plan_name}) có thời hạn, không độc quyền (non-exclusive), không được chuyển nhượng, không được cấp phép lại (non-transferable, non-sublicensable) trong phạm vi lãnh thổ {_strip_dot(scope.get('territory', 'Việt Nam'))} và trong giới hạn Tenant, phân hệ, hạn mức quy định tại Phụ lục A. "
        "Hai Bên xác nhận rõ rằng Hợp đồng này là hợp đồng cung cấp dịch vụ phần mềm / cấp quyền sử dụng theo Điều 22 và Điều 47 Luật Sở hữu trí tuệ, KHÔNG phải hợp đồng phát triển gia công phần mềm và KHÔNG chuyển giao quyền sở hữu mã nguồn cho Bên A."
    ))
    inc_mods = scope.get("includedModules") or []
    els.append(Paragraph(
        f"2.2. Phân hệ dịch vụ và Hạn mức gói cước: Dịch vụ SaaS phục vụ mục tiêu {_strip_dot(scope.get('serviceDescription', '[CẦN ĐIỀN]'))}, bao gồm {len(inc_mods):02d} phân hệ chính sau đây (chi tiết hạn mức tại Phụ lục A):"
    ))
    if inc_mods:
        for m in inc_mods:
            els.append(Bullet(
                f"{m.get('code', '')} – {m.get('name', '[CẦN ĐIỀN]')}".strip(" –"),
                str(m.get("description", "")),
            ))
    else:
        els.append(Bullet("Danh mục phân hệ", "[CẦN ĐIỀN - DANH SÁCH PHÂN HỆ SAAS TẠI saasScope.includedModules]"))

    els.append(Paragraph(
        f"2.3. Hạn mức sử dụng: Tối đa {fmt_num(safe_int(quotas.get('maxAuthorizedUsers'), 0))} Người dùng được ủy quyền; "
        f"{fmt_num(safe_int(quotas.get('maxTenantsOrBranches'), 1))} Tenant/Chi nhánh; "
        f"{fmt_num(safe_int(quotas.get('storageLimitGb'), 0))} GB dung lượng lưu trữ"
        + (f"; {fmt_num(safe_int(quotas.get('apiCallsPerMonth'), 0))} lượt gọi API/tháng" if safe_int(quotas.get("apiCallsPerMonth"), 0) > 0 else "")
        + "."
    ))
    els.append(Paragraph(
        "2.4. Các hạng mục loại trừ khỏi phạm vi Dịch vụ: Các hạng mục sau KHÔNG thuộc phạm vi gói dịch vụ và phí thuê bao của Hợp đồng này trừ khi hai Bên ký Phụ lục bổ sung:"
    ))
    for ex in (scope.get("exclusions") or ["Các yêu cầu tùy biến mã nguồn riêng, thiết bị đầu cuối và đường truyền Internet phía Bên A."]):
        els.append(Bullet("", str(ex)))

    sub_pol = str(scope.get("subVendorPolicy") or "notify_prior_written").lower()
    if sub_pol == "prior_written_consent":
        sub_txt = "Bên B chỉ được sử dụng nhà cung cấp hạ tầng hoặc bên xử lý phụ mới sau khi có văn bản chấp thuận trước của Bên A; trong mọi trường hợp Bên B chịu trách nhiệm toàn bộ trước Bên A về chất lượng, SLA và an toàn bảo mật của bên xử lý phụ."
    else:
        sub_txt = "Bên B được phép sử dụng các nhà cung cấp hạ tầng trung tâm dữ liệu và dịch vụ phụ trợ (Sub-processors) phù hợp với cam kết vị trí lưu trữ tại Điều 9 và Phụ lục D, với điều kiện thông báo trước bằng văn bản khi thay đổi bên xử lý phụ trọng yếu, ràng buộc nghĩa vụ bảo mật tương đương và Bên B chịu trách nhiệm 100% trước Bên A."
    els.append(Paragraph(f"2.5. Nhà cung cấp hạ tầng và bên xử lý phụ (Sub-processors): {sub_txt}"))

    # ===== ĐIỀU 3: KHỞI TẠO TÀI KHOẢN, TRIỂN KHAI BAN ĐẦU (ONBOARDING), CẤU HÌNH & ĐÀO TẠO =====
    els.append(Heading(2, "ĐIỀU 3. KHỞI TẠO TÀI KHOẢN, TRIỂN KHAI BAN ĐẦU (ONBOARDING), CẤU HÌNH VÀ ĐÀO TẠO"))
    prov_days = safe_int(onb.get("provisioningWorkDays"), 3)
    els.append(Paragraph(
        f"3.1. Khởi tạo Tenant và bàn giao tài khoản quản trị gốc: Trong vòng {prov_days:02d} ngày làm việc kể từ ngày Hợp đồng có hiệu lực và Bên B nhận được khoản thanh toán kỳ đầu (cùng phí Onboarding nếu có), Bên B tiến hành khởi tạo không gian dữ liệu riêng ({scope.get('tenantDomainOrId', '[CẦN ĐIỀN]')}) và bàn giao thông tin tài khoản Quản trị viên cao nhất (Tenant Admin) qua email chính thức của Bên A. Ngay sau khi tiếp nhận, Bên A đổi mật khẩu quản trị, bật xác thực hai yếu tố (MFA) và quản lý phân quyền người dùng nội bộ."
    ))
    els.append(Paragraph(
        f"3.2. Cấu hình ban đầu và di chuyển dữ liệu: Bên B thực hiện cấu hình hệ thống ban đầu gồm: {_strip_dot(onb.get('configurationScope', '[CẦN ĐIỀN - PHẠM VI CẤU HÌNH BAN ĐẦU]'))}."
        + (
            f" Hỗ trợ di chuyển dữ liệu ban đầu: {_strip_dot(onb.get('dataMigrationNote', ''))}."
            if onb.get("dataMigrationIncluded", False) and str(onb.get("dataMigrationNote") or "").strip()
            else " Việc nhập liệu dữ liệu nghiệp vụ ban đầu do Bên A chủ động thực hiện theo biểu mẫu chuẩn và tài liệu hướng dẫn do Bên B cung cấp."
        )
    ))
    tr_sess = safe_int(onb.get("trainingSessions"), 2)
    els.append(Paragraph(
        f"3.3. Đào tạo hướng dẫn sử dụng và xác nhận đưa vào vận hành: Bên B tổ chức {tr_sess:02d} buổi đào tạo hướng dẫn sử dụng ({_strip_dot(onb.get('trainingFormat', 'trực tuyến kèm tài liệu và video'))}). "
        "Sau khi hoàn tất khởi tạo Tenant, cấu hình và bàn giao tài khoản quản trị hoạt động ổn định, hai Bên ký Biên bản bàn giao tài khoản / xác nhận Onboarding (hoặc xác nhận qua email chính thức) làm cơ sở đối chiếu ngày kích hoạt dịch vụ."
    ))

    # ===== ĐIỀU 4: THỜI HẠN THUÊ BAO, GIA HẠN & THAY ĐỔI GÓI =====
    els.append(Heading(2, "ĐIỀU 4. THỜI HẠN THUÊ BAO, GIA HẠN VÀ THAY ĐỔI GÓI DỊCH VỤ"))
    start_date_str = fmt_date_short(term.get("serviceStartDate"))
    non_ren_days = safe_int(term.get("nonRenewalNoticeDays"), 30)
    down_days = safe_int(term.get("downgradeNoticeDays"), 30)
    els.append(Paragraph(
        f"4.1. Thời hạn thuê bao ban đầu: Thời hạn thuê bao kỳ đầu là {fin['termMonths']:02d} tháng, dự kiến tính từ ngày {start_date_str} (hoặc ngày thực tế bàn giao Tenant theo Khoản 3.1 nếu muộn hơn do nguyên nhân từ Bên B), áp dụng chu kỳ thanh toán: {fin['cycleLabelVi']}."
    ))
    ren_mode = str(term.get("renewalMode") or "manual_renew").lower()
    if ren_mode == "auto_renew" and perspective != "customer_favorable":
        els.append(Paragraph(
            f"4.2. Cơ chế tự động gia hạn (Auto-Renewal): Khi hết Thời hạn thuê bao ban đầu, Hợp đồng sẽ tự động gia hạn cho từng chu kỳ tiếp theo có thời hạn tương đương (12 tháng hoặc theo chu kỳ liền trước), trừ khi một trong hai Bên gửi thông báo bằng văn bản (hoặc qua email chính thức) về việc không gia hạn tối thiểu {non_ren_days:02d} ngày trước ngày hết hạn của kỳ hiện tại. Bên B có trách nhiệm gửi email nhắc lịch gia hạn cho Bên A ít nhất {max(non_ren_days + 15, 45):02d} ngày trước ngày hết hạn."
        ))
    else:
        els.append(Paragraph(
            f"4.2. Cơ chế gia hạn chủ động (Manual Renewal): Hợp đồng KHÔNG tự động gia hạn ngầm. Chậm nhất {non_ren_days:02d} ngày trước ngày hết hạn kỳ thuê bao, Bên B gửi thông báo đề nghị gia hạn kèm bảng giá kỳ mới (tuân thủ trần điều chỉnh giá tại Khoản 5.3); việc gia hạn chỉ có hiệu lực khi hai Bên ký Phụ lục gia hạn hoặc Đơn đặt hàng (Order Form) mới bằng văn bản/điện tử."
        ))
    els.append(Paragraph(
        f"4.3. Nâng cấp gói cước và bổ sung hạn mức (Upgrade): {_strip_dot(term.get('upgradeProrationRule', ''))}."
    ))
    downgrade_extra = (
        " Bên A được quyền điều chỉnh giảm số lượng người dùng mở rộng ngay từ kỳ thanh toán tiếp theo với thông báo trước tối thiểu 15 ngày."
        if perspective == "customer_favorable"
        else f" Việc hạ gói cước hoặc giảm hạn mức người dùng/dung lượng cần được Bên A thông báo bằng văn bản tối thiểu {down_days:02d} ngày trước khi kết thúc kỳ thuê bao hiện hành và có hiệu lực kể từ ngày đầu tiên của kỳ gia hạn kế tiếp (không hoàn phí đã cam kết của kỳ hiện hành đối với phần giảm giữa kỳ)."
    )
    els.append(Paragraph(
        f"4.4. Hạ gói cước hoặc giảm hạn mức (Downgrade):{downgrade_extra} Trước khi hạ gói có dung lượng lưu trữ thấp hơn, Bên A có trách nhiệm sao lưu và tối ưu dung lượng sử dụng về đúng hạn mức gói mới."
    ))

    # ===== ĐIỀU 5: PHÍ DỊCH VỤ SAAS, CHU KỲ THANH TOÁN, BÓC TÁCH THUẾ GTGT 2026 & CHẬM TRẢ =====
    els.append(Heading(2, "ĐIỀU 5. PHÍ DỊCH VỤ SAAS, CHU KỲ THANH TOÁN, BÓC TÁCH THUẾ GTGT VÀ XỬ LÝ CHẬM TRẢ"))
    els.append(Paragraph(
        f"5.1. Tổng phí dịch vụ kỳ hạn đầu ({fin['termMonths']:02d} tháng) và bóc tách thuế GTGT: Tổng giá trị Hợp đồng trong kỳ hạn đầu được phân tách rõ giữa Dịch vụ Phần mềm SaaS (KCT GTGT), Phí triển khai ban đầu và các Dịch vụ bổ trợ ngoài phần mềm (Add-ons chịu thuế GTGT riêng) như sau:"
    ))

    sum_rows: list[list[str]] = []
    sum_bold: set[int] = set()
    sum_shaded: set[int] = set()
    sum_colspan: dict[int, list[tuple[int, str, str]]] = {}
    stt = 1

    # Group I: SaaS Subscriptions
    for ln in fin["subLines"]:
        vat_txt = "KCT" if ln["vatRate"] == 0 else fmt_pct(ln["vatRate"])
        sum_rows.append([str(stt), f"{ln.get('name', '')} ({ln['qtyNum']} x {fmt_vnd(ln['unitPricePerMonth'])}/th x {ln['months']} th)", vat_txt, fmt_vnd(ln["termPre"]), fmt_vnd(ln["termVat"])])
        stt += 1
    if not fin["subLines"]:
        sum_rows.append(["1", "[CẦN ĐIỀN - GÓI THUÊ BAO PHẦN MỀM SAAS]", "KCT", "0", "0"])
    r_saas_tot = len(sum_rows)
    lbl_s = "Cộng Phần I – Phí dịch vụ Phần mềm SaaS (KCT GTGT)" if fin["saasVatExempt"] else "Cộng Phần I – Phí dịch vụ Phần mềm SaaS"
    sum_rows.append(["", lbl_s, "", fmt_vnd(fin["saasTermPre"]), fmt_vnd(fin["saasTermVat"])])
    sum_colspan[r_saas_tot] = [(3, lbl_s, "left"), (1, fmt_vnd(fin["saasTermPre"]), "right"), (1, fmt_vnd(fin["saasTermVat"]), "right")]
    sum_bold.add(r_saas_tot)
    sum_shaded.add(r_saas_tot)

    # Group II: Onboarding
    if fin["onbLines"]:
        for ln in fin["onbLines"]:
            vat_txt = "KCT" if ln["vatRate"] == 0 else fmt_pct(ln["vatRate"])
            sum_rows.append([str(stt), f"{ln.get('name', '')} (01 lần)", vat_txt, fmt_vnd(ln["termPre"]), fmt_vnd(ln["termVat"])])
            stt += 1
        r_onb_tot = len(sum_rows)
        lbl_o = "Cộng Phần II – Triển khai ban đầu (Onboarding & Đào tạo)"
        sum_rows.append(["", lbl_o, "", fmt_vnd(fin["onbPre"]), fmt_vnd(fin["onbVat"])])
        sum_colspan[r_onb_tot] = [(3, lbl_o, "left"), (1, fmt_vnd(fin["onbPre"]), "right"), (1, fmt_vnd(fin["onbVat"]), "right")]
        sum_bold.add(r_onb_tot)
        sum_shaded.add(r_onb_tot)

    # Group III: Add-ons
    if fin["addonLines"]:
        for ln in fin["addonLines"]:
            vat_txt = "KCT" if ln["vatRate"] == 0 else fmt_pct(ln["vatRate"])
            freq_lbl = f"({fin['termMonths']} tháng)" if ln["isMonthly"] else "(trọn kỳ)"
            sum_rows.append([str(stt), f"{ln.get('name', '')} {freq_lbl}", vat_txt, fmt_vnd(ln["termPre"]), fmt_vnd(ln["termVat"])])
            stt += 1
        r_add_tot = len(sum_rows)
        lbl_a = "Cộng Phần III – Dịch vụ bổ trợ ngoài phần mềm (Add-ons bóc tách VAT)"
        sum_rows.append(["", lbl_a, "", fmt_vnd(fin["addonTermPre"]), fmt_vnd(fin["addonTermVat"])])
        sum_colspan[r_add_tot] = [(3, lbl_a, "left"), (1, fmt_vnd(fin["addonTermPre"]), "right"), (1, fmt_vnd(fin["addonTermVat"]), "right")]
        sum_bold.add(r_add_tot)
        sum_shaded.add(r_add_tot)

    r_pre = len(sum_rows)
    sum_rows.append(["", "TỔNG CỘNG TRƯỚC THUẾ & TỔNG THUẾ GTGT KỲ ĐẦU", "", fmt_vnd(fin["totalPreTax"]), fmt_vnd(fin["totalVat"])])
    sum_colspan[r_pre] = [(3, "TỔNG CỘNG TRƯỚC THUẾ & TỔNG THUẾ GTGT KỲ ĐẦU", "left"), (1, fmt_vnd(fin["totalPreTax"]), "right"), (1, fmt_vnd(fin["totalVat"]), "right")]
    sum_bold.add(r_pre)

    r_grand = len(sum_rows)
    grand_lbl = f"TỔNG GIÁ TRỊ THANH TOÁN KỲ ĐẦU ({fin['termMonths']:02d} THÁNG — ĐÃ GỒM VAT NẾU CÓ)"
    sum_rows.append(["", grand_lbl, "", fmt_vnd(fin["grandTotal"]), ""])
    sum_colspan[r_grand] = [(3, grand_lbl, "left"), (2, f"{fmt_vnd(fin['grandTotal'])} VNĐ", "right")]
    sum_bold.add(r_grand)
    sum_shaded.add(r_grand)

    els.append(TableBlock(
        headers=["STT", "Hạng mục dịch vụ", "Thuế suất", "Trước VAT (VNĐ)", "Thuế GTGT (VNĐ)"],
        rows=sum_rows,
        col_widths_pct=[6, 48, 10, 19, 17],
        alignments=["center", "left", "center", "right", "right"],
        bold_rows=sum_bold,
        shaded_rows=sum_shaded,
        colspan_rows=sum_colspan,
    ))
    els.append(Paragraph(
        f"Bằng chữ: {fin['grandTotalWords']} (trong đó tổng giá trị trước thuế là {fmt_vnd(fin['totalPreTax'])} VNĐ — {fin['totalPreTaxWords']}; tổng thuế GTGT là {fmt_vnd(fin['totalVat'])} VNĐ). "
        f"Phí định kỳ theo chu kỳ thanh toán ({fin['cycleLabelVi']}, không gồm phí Onboarding 01 lần): {fmt_vnd(fin['recCycleGrand'])} VNĐ/kỳ ({fin['recCycleGrandWords']}; tương đương {fmt_vnd(fin['recMonthlyGrand'])} VNĐ/tháng).",
        italic=True, space_before=4, space_after=5,
    ))

    els.append(Paragraph(f"5.2. Bóc tách thuế GTGT 2026 và Hóa đơn điện tử: {billing.get('vatSeparationNote', '')}"))

    price_not_d = safe_int(billing.get("priceChangeNoticeDays"), 60)
    price_cap = fmt_pct(safe_float(billing.get("maxRenewalPriceIncreasePercent"), 7))
    els.append(Paragraph(
        f"5.3. Điều chỉnh giá cho kỳ gia hạn (Price Escalation Cap): Đơn giá thuê bao được giữ ổn định trong suốt Thời hạn thuê bao ban đầu. Đối với các kỳ gia hạn tiếp theo, Bên B chỉ được điều chỉnh giá khi thông báo trước bằng văn bản cho Bên A tối thiểu {price_not_d:02d} ngày trước ngày hết hạn kỳ hiện tại và mức tăng tối đa không vượt quá {price_cap} mỗi năm so với đơn giá kỳ liền kề trước đó (trừ phần điều chỉnh giá dịch vụ viễn thông/SMS do nhà mạng bên thứ ba thay đổi có thông báo chứng minh)."
    ))

    pay_due = safe_int(billing.get("paymentDueWorkDays"), 7)
    els.append(Paragraph(
        f"5.4. Phương thức và thời hạn thanh toán: {_strip_dot(billing.get('paymentMethod', 'Chuyển khoản ngân hàng VNĐ'))}. "
        f"Bên A thanh toán phí thuê bao theo chu kỳ {fin['cycleLabelVi']} trong vòng {pay_due:02d} ngày làm việc kể từ ngày nhận được Đề nghị thanh toán và Hóa đơn điện tử bóc tách thuế suất hợp lệ của Bên B."
    ))

    grace_d = safe_int(billing.get("latePaymentGraceWorkDays"), 7)
    susp_d = safe_int(billing.get("suspensionAfterLateDays"), 15)
    custom_interest = str(billing.get("latePaymentInterestRule") or "").strip()
    if custom_interest:
        interest_body = custom_interest
    elif regime in ("commercial", "public_budget"):
        interest_body = (
            f"Trường hợp Bên A chậm thanh toán quá {grace_d:02d} ngày làm việc so với hạn thanh toán mà không có tranh chấp hóa đơn thiện chí, "
            "Bên B có quyền yêu cầu trả tiền lãi trên số tiền chậm trả theo mức lãi suất nợ quá hạn trung bình của ít nhất 03 (ba) ngân hàng thương mại tại địa phương theo Điều 306 Luật Thương mại số 36/2005/QH11 và Điều 11 Nghị quyết số 01/2019/NQ-HĐTP (không tính lãi trên tiền phạt vi phạm hay tiền bồi thường thiệt hại theo Án lệ số 09/2016/AL)."
        )
    else:
        interest_body = (
            f"Trường hợp Bên A chậm thanh toán quá {grace_d:02d} ngày làm việc so với hạn thanh toán mà không có lý do chính đáng, "
            "Bên A phải trả lãi trên số tiền chậm trả tương ứng với thời gian chậm trả theo mức lãi suất 10%/năm căn cứ Điều 357 và Khoản 2 Điều 468 Bộ luật Dân sự số 91/2015/QH13."
        )
    els.append(Paragraph(
        f"5.5. Xử lý chậm thanh toán, tạm khóa dịch vụ và bảo toàn dữ liệu trước khi xóa: {interest_body} "
        f"Nếu quá hạn thanh toán trên {susp_d:02d} ngày kể từ ngày đến hạn sau khi Bên B đã gửi ít nhất 02 thông báo nhắc nợ bằng văn bản/email chính thức, Bên B có quyền tạm khóa quyền truy cập Dịch vụ SaaS cho đến khi nhận đủ phí đến hạn. "
        f"Trong thời gian tạm khóa, Bên B BẮT BUỘC bảo toàn nguyên vẹn Dữ liệu Khách hàng của Bên A tối thiểu {retention_days:02d} ngày liên tục trước khi thực hiện bất kỳ thao tác xóa dữ liệu nào và phải cho phép Bên A xuất toàn bộ dữ liệu định dạng chuẩn theo Phụ lục C."
    ))

    # ===== ĐIỀU 6: QUYỀN VÀ NGHĨA VỤ CỦA BÊN A VÀ BÊN B =====
    els.append(Heading(2, "ĐIỀU 6. QUYỀN VÀ NGHĨA VỤ CỦA KHÁCH HÀNG (BÊN A) VÀ NHÀ CUNG CẤP SAAS (BÊN B)"))
    els.append(Paragraph(
        "6.1. Quyền của Bên A: Được truy cập, sử dụng ổn định Dịch vụ SaaS theo đúng gói cước, hạn mức tại Phụ lục A và cam kết SLA Uptime tại Điều 8 và Phụ lục B; được hưởng các bản cập nhật vá lỗi, bảo mật và nâng cấp tiêu chuẩn định kỳ trong gói cước; được hưởng Tín dụng dịch vụ khi Bên B không đạt SLA; toàn quyền sở hữu, quản trị và xuất toàn bộ Dữ liệu Khách hàng bất kỳ lúc nào."
    ))
    els.append(Paragraph(
        "6.2. Nghĩa vụ của Bên A và Chính sách Sử dụng Hợp lệ (Acceptable Use Policy – AUP): Thanh toán đầy đủ, đúng hạn; bảo mật thông tin đăng nhập, phân quyền và quản lý hoạt động của Người dùng được ủy quyền; bảo đảm tính hợp pháp của nguồn Dữ liệu Khách hàng và thu thập sự đồng ý hợp lệ của chủ thể dữ liệu cá nhân theo Luật 91/2025/QH15; tuân thủ Chính sách Sử dụng Hợp lệ (AUP) gồm: (i) không sử dụng Dịch vụ SaaS cho mục đích trái pháp luật, lừa đảo, phát tán mã độc, thư rác (spam) hoặc xâm phạm quyền của bên thứ ba; (ii) không tìm cách vượt giới hạn kỹ thuật, tấn công từ chối dịch vụ (DDoS) hoặc truy cập trái phép vào không gian dữ liệu của khách hàng khác; (iii) không chia sẻ chung tài khoản định danh trái phép vượt hạn mức Người dùng đã đăng ký."
    ))
    els.append(Paragraph(
        "6.3. Quyền của Bên B: Nhận thanh toán đầy đủ, đúng hạn; thực hiện bảo trì định kỳ có thông báo trước; cập nhật, cải tiến nền tảng SaaS miễn không làm suy giảm các tính năng cốt lõi đã cam kết tại Phụ lục A; tạm ngừng khẩn cấp dịch vụ theo đúng trình tự, điều kiện tại Điều 12 để bảo vệ an toàn hệ thống đa khách hàng."
    ))
    els.append(Paragraph(
        "6.4. Nghĩa vụ của Bên B: Duy trì vận hành liên tục Dịch vụ SaaS đạt chuẩn SLA Uptime, RPO/RTO và hỗ trợ kỹ thuật P1–P4 tại Phụ lục B; thường xuyên cập nhật bản vá lỗi, bản vá bảo mật; bảo đảm cách ly nghiêm ngặt không gian dữ liệu giữa các khách hàng trong kiến trúc đa khách hàng (Multi-tenant Isolation); bảo mật tuyệt đối dữ liệu, tuân thủ pháp luật bảo vệ dữ liệu cá nhân, an ninh mạng, giao dịch điện tử và hỗ trợ đầy đủ việc xuất/xóa dữ liệu theo Phụ lục C và Phụ lục D."
    ))

    # ===== ĐIỀU 7: QUYỀN SHTT, SỞ HỮU DỮ LIỆU KHÁCH HÀNG & CHÍNH SÁCH AI =====
    els.append(Heading(2, "ĐIỀU 7. QUYỀN SỞ HỮU TRÍ TUỆ, QUYỀN SỞ HỮU DỮ LIỆU KHÁCH HÀNG VÀ CHÍNH SÁCH AI"))
    els.append(Paragraph(f"7.1. Quyền sở hữu trí tuệ đối với nền tảng SaaS (thuộc Bên B): {ip_ai.get('saasIpOwnershipStatement', '')}"))
    els.append(Paragraph(f"7.2. Quyền sở hữu tuyệt đối đối với Dữ liệu Khách hàng (thuộc Bên A): {ip_ai.get('customerDataOwnershipStatement', '')} Bên A chỉ cấp cho Bên B quyền truy cập hạn chế, không độc quyền, có thời hạn đúng bằng Thời hạn Hợp đồng để lưu trữ, sao lưu, xử lý kỹ thuật và vận hành Dịch vụ SaaS cho riêng Bên A."))
    els.append(Paragraph(f"7.3. Cấm dịch ngược (Reverse Engineering) và khai thác trái phép: {ip_ai.get('reverseEngineeringProhibition', '')}"))

    ai_enabled = bool(ip_ai.get("aiFeaturesEnabled", False))
    allow_train = bool(ip_ai.get("allowCustomerDataForAiTraining", False))
    ai_note = _strip_dot(ip_ai.get("aiPolicyNote") or "")
    if ai_enabled:
        train_rule = (
            "Bên B chỉ được sử dụng dữ liệu đã ẩn danh hoàn toàn không còn khả năng nhận dạng Bên A hoặc bất kỳ cá nhân nào khi có văn bản đồng ý tách riêng của Bên A."
            if allow_train
            else "Bên B TUYỆT ĐỐI CẤM sử dụng Dữ liệu Khách hàng (bao gồm dữ liệu đầu vào, câu lệnh/prompt, dữ liệu cá nhân và kết quả đầu ra) của Bên A để huấn luyện, tinh chỉnh (fine-tune) hoặc cải thiện mô hình Trí tuệ nhân tạo (AI) dùng chung cho khách hàng khác nếu chưa có văn bản đồng ý tách riêng của Bên A."
        )
        ai_para = (
            f"7.4. Chính sách tính năng Trí tuệ nhân tạo (AI): {ai_note + '. ' if ai_note else ''}"
            f"{train_rule} Các kết quả đầu ra do tính năng AI tạo lập trên Tenant của Bên A thuộc quyền sử dụng hợp pháp của Bên A (trong phạm vi Luật Sở hữu trí tuệ sửa đổi số 131/2025/QH15 và Luật Công nghiệp công nghệ số số 71/2025/QH15); Bên A chịu trách nhiệm rà soát, kiểm duyệt bởi con người trước khi sử dụng đầu ra AI cho các quyết định kinh doanh, tài chính hoặc pháp lý trọng yếu."
        )
    else:
        ai_para = (
            "7.4. Chính sách đối với Trí tuệ nhân tạo (AI): Trong phạm vi gói cước hiện tại, Dịch vụ SaaS không kích hoạt tính năng AI tạo sinh xử lý Dữ liệu Khách hàng. Bên B cam kết tuyệt đối không tự ý nạp, chuyển giao hoặc sử dụng Dữ liệu Khách hàng của Bên A để huấn luyện hay cung cấp cho bất kỳ mô hình Trí tuệ nhân tạo (AI) công cộng hoặc dùng chung nào nếu chưa có thỏa thuận phụ lục bằng văn bản với Bên A."
        )
    els.append(Paragraph(ai_para))
    els.append(Paragraph(
        "7.5. Bồi hoàn xâm phạm quyền SHTT bên thứ ba: Bên B cam kết nền tảng Dịch vụ SaaS không xâm phạm quyền sở hữu trí tuệ hợp pháp của bất kỳ bên thứ ba nào tại Việt Nam. Nếu phát sinh khiếu nại hoặc vụ kiện xâm phạm bản quyền đối với nền tảng SaaS do lỗi của Bên B, Bên B tự chịu chi phí bào chữa, bồi hoàn thiệt hại trực tiếp hợp lý cho Bên A và thực hiện một trong các biện pháp khắc phục: (i) mua bản quyền hợp pháp để Bên A tiếp tục sử dụng; (ii) thay thế/sửa đổi thành phần vi phạm bảo đảm tương đương tính năng; hoặc (iii) chấm dứt phần dịch vụ bị ảnh hưởng và hoàn trả 100% phí thuê bao trả trước chưa sử dụng cho Bên A."
    ))

    # ===== ĐIỀU 8: CAM KẾT SLA UPTIME, BẢO TRÌ ĐỊNH KỲ, HỖ TRỢ KỸ THUẬT & SERVICE CREDIT =====
    els.append(Heading(2, "ĐIỀU 8. CAM KẾT MỨC ĐỘ DỊCH VỤ (SLA UPTIME), BẢO TRÌ ĐỊNH KỲ, HỖ TRỢ KỸ THUẬT VÀ TÍN DỤNG DỊCH VỤ"))
    maint_win = str(sla.get("scheduledMaintenanceWindow") or "Từ 00h00 đến 04h00 sáng Chủ Nhật hằng tuần")
    maint_not = safe_int(sla.get("maintenanceNoticeHours"), 48)
    claim_days = safe_int(sla.get("serviceCreditClaimDays"), 15)
    max_cred = fmt_pct(safe_float(sla.get("maxMonthlyCreditPercent"), 50))
    chronic_m = safe_int(sla.get("slaChronicBreachMonths"), 3)

    els.append(Paragraph(
        f"8.1. Cam kết tỷ lệ sẵn sàng (SLA Uptime): Bên B cam kết duy trì tỷ lệ sẵn sàng của Dịch vụ SaaS đạt tối thiểu {uptime_str} trong mỗi tháng dương lịch (công thức tính Uptime và danh mục loại trừ quy định chi tiết tại Phụ lục B)."
    ))
    els.append(Paragraph(
        f"8.2. Bảo trì định kỳ có báo trước: Khung giờ bảo trì định kỳ tiêu chuẩn là {maint_win}. Mọi lịch bảo trì định kỳ có khả năng ảnh hưởng truy cập phải được Bên B thông báo trước qua email chính thức hoặc thông báo trên hệ thống tối thiểu {maint_not:02d} giờ (trừ trường hợp vá lỗ hổng an ninh mạng khẩn cấp mức độ nghiêm trọng cần xử lý ngay để bảo vệ dữ liệu khách hàng)."
    ))
    els.append(Paragraph(
        f"8.3. Hỗ trợ kỹ thuật và phân loại sự cố P1–P4: Bên B tiếp nhận yêu cầu hỗ trợ qua {sla.get('supportChannels', 'Cổng Ticket & Email')} trong khung thời gian {sla.get('supportHours', 'Giờ hành chính và P1 24/7')} theo đúng bảng phân loại sự cố P1–P4 và thời gian phản hồi/khắc phục tại Phụ lục B."
    ))
    sole_remedy = (
        "Tín dụng dịch vụ là biện pháp khắc phục tài chính duy nhất đối với các gián đoạn dịch vụ đơn thuần dưới ngưỡng SLA, trừ quyền chấm dứt khi vi phạm SLA mãn tính dưới đây."
        if perspective == "vendor_favorable"
        else f"Trường hợp Bên B không đạt cam kết SLA Uptime trong {chronic_m:02d} tháng liên tiếp (hoặc 04 tháng trong 12 tháng), Bên A có quyền chấm dứt Hợp đồng trước hạn không chịu phạt vi phạm và được Bên B hoàn trả 100% phần phí thuê bao trả trước chưa sử dụng tương ứng số ngày còn lại."
    )
    els.append(Paragraph(
        f"8.4. Tín dụng dịch vụ (Service Credit): Trường hợp tỷ lệ Uptime thực tế trong tháng thấp hơn {uptime_str} do lỗi thuộc phạm vi kiểm soát của Bên B, Bên A được hưởng Tín dụng dịch vụ (tối đa {max_cred} phí thuê bao tháng tương ứng) theo bậc thang tại Phụ lục B, cấn trừ trực tiếp vào hóa đơn kỳ kế tiếp (hoặc hoàn tiền nếu là kỳ cuối) khi gửi yêu cầu đối soát trong vòng {claim_days:02d} ngày kể từ ngày kết thúc tháng phát sinh sự cố. {sole_remedy}"
    ))

    # ===== ĐIỀU 9: BẢO MẬT THÔNG TIN (NDA) & BẢO VỆ DỮ LIỆU CÁ NHÂN =====
    els.append(Heading(2, "ĐIỀU 9. BẢO MẬT THÔNG TIN (NDA) VÀ BẢO VỆ DỮ LIỆU CÁ NHÂN"))
    els.append(Paragraph(
        f"9.1. Bảo mật thông tin (NDA): Mỗi Bên cam kết giữ bí mật tuyệt đối mọi thông tin kinh doanh, tài chính, kỹ thuật, đơn giá, kiến trúc hệ thống và Dữ liệu Khách hàng tiếp nhận được từ Bên kia; không tiết lộ cho bên thứ ba nếu chưa có sự đồng ý trước bằng văn bản, trừ trường hợp theo yêu cầu hợp pháp của cơ quan nhà nước có thẩm quyền. Nghĩa vụ bảo mật tiếp tục có hiệu lực trong thời hạn {nda_yrs:02d} năm kể từ ngày Hợp đồng chấm dứt."
    ))

    if uses_pii:
        els.append(Paragraph(
            "9.2. Phân định vai trò Controller / Processor theo Luật 91/2025/QH15: Hai Bên tuân thủ nghiêm ngặt Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15, Nghị định số 356/2025/NĐ-CP, Nghị định số 330/2026/NĐ-CP và Thỏa thuận xử lý dữ liệu cá nhân (DPA) tại Phụ lục D. Theo đó: (i) Bên A là Bên kiểm soát dữ liệu cá nhân (Controller) — quyết định mục đích, phương tiện xử lý, thực hiện thông báo và thu thập sự đồng ý tách từng mục đích của chủ thể dữ liệu (Điều 9 Luật 91 & Điều 6 NĐ 356), thực hiện thủ tục lập/nộp DPIA tới Cục A05 – Bộ Công an nếu thuộc diện; (ii) Bên B là Bên xử lý dữ liệu cá nhân (Processor) — chỉ lưu trữ và xử lý dữ liệu cá nhân theo đúng phạm vi Hợp đồng và chỉ thị hợp pháp của Bên A."
        ))
        sens_list = data_sec.get("sensitivePersonalDataCategories") or []
        child_flag = bool(data_sec.get("childrenDataInvolved", False))
        child_txt = (
            " Do Dịch vụ SaaS có xử lý dữ liệu cá nhân của trẻ em dưới 16 tuổi, hai Bên áp dụng chặt chẽ quy định tại Điều 24 Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15: bắt buộc xác minh độ tuổi và có sự đồng ý của cha, mẹ hoặc người đại diện theo pháp luật (và sự đồng ý của cả trẻ em từ đủ 07 tuổi trở lên khi công bố thông tin đời sống riêng tư)."
            if child_flag else ""
        )
        if sens_list:
            sens_desc = "; ".join(str(x) for x in sens_list)
            sens_cite = "" if "Điều 4" in sens_desc else " (theo Khoản 1 Điều 4 Nghị định 356/2025/NĐ-CP)"
            els.append(Paragraph(
                f"9.3. Bảo vệ dữ liệu cá nhân nhạy cảm và nhóm yếu thế: Đối với {sens_desc}{sens_cite}, Bên B triển khai biện pháp bảo vệ kỹ thuật tăng cường (mã hóa AES-256, TLS 1.3, RBAC, MFA, Audit Log, cách ly Tenant) và chỉ định nhân sự chịu trách nhiệm bảo vệ dữ liệu cá nhân phù hợp Điều 13–16 Nghị định 356/2025/NĐ-CP.{child_txt}"
            ))
        else:
            els.append(Paragraph(
                f"9.3. Phân loại dữ liệu cá nhân: Dịch vụ SaaS chủ yếu xử lý dữ liệu cá nhân cơ bản (Điều 3 NĐ 356/2025/NĐ-CP) và không xử lý dữ liệu cá nhân nhạy cảm theo Khoản 1 Điều 4 Nghị định 356/2025/NĐ-CP (trường hợp phát sinh sau này hai Bên cập nhật Phụ lục D).{child_txt}"
            ))

        host_loc = _strip_dot(data_sec.get("hostingLocationSummary") or "[CẦN ĐIỀN - VỊ TRÍ TRUNG TÂM DỮ LIỆU]")
        if residency == "cross_border_approved":
            cb = data_sec.get("crossBorderDetails") or {}
            countries = ", ".join(str(x) for x in (cb.get("recipientCountries") or ["[CẦN ĐIỀN - QUỐC GIA]"]))
            services = ", ".join(str(x) for x in (cb.get("services") or ["[CẦN ĐIỀN - DỊCH VỤ NƯỚC NGOÀI]"]))
            dtia_resp = _strip_dot(cb.get("dtiaResponsibility") or "[CẦN ĐIỀN - PHÂN ĐỊNH TRÁCH NHIỆM NỘP DTIA]")
            els.append(Paragraph(
                f"9.4. Vị trí lưu trữ và chuyển dữ liệu cá nhân xuyên biên giới có kiểm soát (Điều 20 Luật 91/2025 & Điều 17–18 NĐ 356/2025): Hệ thống sử dụng hạ tầng tại {host_loc} kết hợp dịch vụ đặt tại {countries} ({services}) theo đúng chấp thuận của Bên A và đủ 07 nội dung bắt buộc tại Phụ lục D (Khoản 1 Điều 7 và Điều 17 Nghị định 356/2025/NĐ-CP). Phân định trách nhiệm lập và nộp Hồ sơ DTIA (Mẫu 01a + Mẫu 09 gửi Cục A05 trong 60 ngày): {dtia_resp}. Hai Bên có nghĩa vụ ngừng ngay hoạt động chuyển dữ liệu nếu có yêu cầu của cơ quan có thẩm quyền theo Khoản 2 Điều 17 Nghị định 356/2025/NĐ-CP."
            ))
        else:
            els.append(Paragraph(
                f"9.4. Lưu trữ dữ liệu 100% tại lãnh thổ Việt Nam (không chuyển dữ liệu xuyên biên giới): Toàn bộ máy chủ ứng dụng, cơ sở dữ liệu, tệp đính kèm và bản sao lưu của Dịch vụ SaaS đặt 100% tại {host_loc}. Bên B cam kết không tự ý chuyển, sao chép hoặc lưu trữ dữ liệu cá nhân của Bên A ra máy chủ đặt ngoài lãnh thổ Việt Nam nhằm tuân thủ Luật Dữ liệu số 60/2024/QH15, Luật An ninh mạng số 116/2025/QH15 và tránh phát sinh thủ tục DTIA theo Điều 20 Luật 91/2025/QH15."
            ))

        notify_hrs = safe_int(data_sec.get("incidentNotifyHoursBToA"), 24)
        els.append(Paragraph(
            f"9.5. Thông báo và ứng phó sự cố vi phạm dữ liệu cá nhân (< 72 giờ — Mẫu số 08): Khi phát hiện bất kỳ sự cố lộ lọt, mất mát, phá hủy hoặc truy cập trái phép dữ liệu cá nhân liên quan đến Tenant Bên A, Bên B phải thông báo khẩn cấp cho Bên A chậm nhất trong vòng {notify_hrs:02d} giờ kể từ thời điểm phát hiện, đồng thời phối hợp khoanh vùng, bảo toàn nhật ký hệ thống và cung cấp thông tin kỹ thuật để Bên A kịp thời nộp Thông báo theo Mẫu số 08 cho Cục A05 – Bộ Công an trong thời hạn luật định 72 (bảy mươi hai) giờ theo Điều 23 Luật 91/2025/QH15 và Điều 28–29 Nghị định 356/2025/NĐ-CP."
        ))
    else:
        els.append(Paragraph(
            f"9.2. Xác nhận phạm vi dữ liệu phi cá nhân: Hai Bên xác nhận trong phạm vi Hợp đồng này, Dịch vụ SaaS vận hành tại {_strip_dot(data_sec.get('hostingLocationSummary', '[CẦN ĐIỀN]'))} chỉ xử lý dữ liệu vận hành/kỹ thuật phi cá nhân và không thu thập, lưu trữ dữ liệu cá nhân theo Luật 91/2025/QH15; trường hợp phát sinh xử lý dữ liệu cá nhân sau này, hai Bên bắt buộc ký kích hoạt Phụ lục D (DPA) trước khi đưa dữ liệu cá nhân thật vào hệ thống."
        ))

    # ===== ĐIỀU 10: AN NINH MẠNG, MULTI-TENANT ISOLATION, BACKUP RPO/RTO & GIAO DỊCH ĐIỆN TỬ =====
    els.append(Heading(2, "ĐIỀU 10. AN NINH MẠNG, CÁCH LY DỮ LIỆU ĐA KHÁCH HÀNG, SAO LƯU (RPO/RTO) VÀ GIAO DỊCH ĐIỆN TỬ"))
    sec_lvl = str(data_sec.get("infoSystemSecurityLevel") or "Cấp độ 2 theo Nghị định số 331/2026/NĐ-CP")
    els.append(Paragraph(
        f"10.1. An ninh mạng và Cách ly dữ liệu đa khách hàng (Multi-tenant Isolation): Bên B bảo đảm nền tảng SaaS tuân thủ Luật An ninh mạng số 116/2025/QH15, Nghị định số 331/2026/NĐ-CP ({sec_lvl}) và Nghị định số 333/2026/NĐ-CP, đồng thời duy trì liên tục các biện pháp kỹ thuật cách ly đa khách hàng sau:"
    ))
    for mti in (data_sec.get("multiTenantIsolationMeasures") or ["Cách ly logic dữ liệu theo Tenant ID, mã hóa TLS 1.3 & AES-256, phân quyền RBAC, MFA, tường lửa WAF và lưu Audit Log."]):
        els.append(Bullet("", str(mti)))
    els.append(Bullet("", "Cam kết nền tảng không chứa mã độc, phần mềm gián điệp, cửa hậu (backdoor) hoặc cơ chế thu thập trái phép dữ liệu khách hàng."))

    rpo_h = fmt_num(safe_float(sla.get("rpoHours"), 24))
    rto_h = fmt_num(safe_float(sla.get("rtoHours"), 4))
    els.append(Paragraph(
        f"10.2. Sao lưu (Backup) và Khôi phục thảm họa (DR — RPO/RTO): {_strip_dot(sla.get('backupFrequency', 'Sao lưu tự động hằng ngày'))}. "
        f"Bên B cam kết mục tiêu điểm khôi phục dữ liệu (RPO — mức mất dữ liệu tối đa khi xảy ra sự cố thảm họa) không quá {rpo_h} giờ và mục tiêu thời gian khôi phục hệ thống (RTO) không quá {rto_h} giờ; thực hiện diễn tập kiểm thử khôi phục bản sao lưu định kỳ tối thiểu 01 lần/06 tháng (chi tiết tại Phụ lục B)."
    ))

    if data_sec.get("eTransactionOrEInvoiceCompliance", False):
        etx_note = _strip_dot(data_sec.get("eTransactionOrEInvoiceNote") or "")
        if etx_note and "20/2023/QH15" in etx_note:
            els.append(Paragraph(f"10.3. Tuân thủ pháp luật Giao dịch điện tử và Chứng từ/Hóa đơn điện tử: {etx_note}."))
        else:
            els.append(Paragraph(
                f"10.3. Tuân thủ pháp luật Giao dịch điện tử và Chứng từ/Hóa đơn điện tử: {etx_note + '. ' if etx_note else ''}"
                "Các thông điệp dữ liệu, chứng từ điện tử, nhật ký phê duyệt và kết nối hóa đơn điện tử trên Dịch vụ SaaS bảo đảm tính toàn vẹn, khả năng tra cứu và chống chỉnh sửa trái phép theo Luật Giao dịch điện tử số 20/2023/QH15, Nghị định số 137/2024/NĐ-CP, Nghị định số 23/2025/NĐ-CP, Nghị định số 70/2025/NĐ-CP và Thông tư số 32/2025/TT-BTC."
            ))
    else:
        els.append(Paragraph(
            "10.3. Tuân thủ pháp luật Giao dịch điện tử: Các thông điệp dữ liệu, bản ghi phê duyệt và nhật ký xác nhận điện tử trên Dịch vụ SaaS bảo đảm tính toàn vẹn, khả năng kiểm chứng và lưu trữ tra cứu theo Luật Giao dịch điện tử số 20/2023/QH15, Nghị định số 137/2024/NĐ-CP và Nghị định số 23/2025/NĐ-CP."
        ))

    # ===== ĐIỀU 11: TÍCH HỢP BÊN THỨ BA & GIỚI HẠN TRÁCH NHIỆM API =====
    els.append(Heading(2, "ĐIỀU 11. TÍCH HỢP BÊN THỨ BA VÀ GIỚI HẠN TRÁCH NHIỆM ĐỐI VỚI API"))
    api_dep_d = safe_int(scope.get("apiDeprecationNoticeDays"), 60)
    integrations = scope.get("thirdPartyIntegrations") or []
    if integrations:
        els.append(Paragraph(
            "11.1. Phạm vi tích hợp bên thứ ba: Dịch vụ SaaS hỗ trợ kết nối trao đổi dữ liệu qua API/Webhook với các hệ thống hoặc dịch vụ của bên thứ ba sau:"
        ))
        for itg in integrations:
            els.append(Bullet("", str(itg)))
    else:
        els.append(Paragraph(
            "11.1. Kết nối API và hệ thống bên thứ ba: Bên A có thể kết nối Tenant với các phần mềm bên thứ ba thông qua tài liệu OpenAPI/Webhook công bố chính thức của Bên B trong hạn mức gọi API tại Phụ lục A."
        ))
    els.append(Paragraph(
        f"11.2. Giới hạn trách nhiệm đối với bên thứ ba và Quản lý vòng đời API: Bên B chịu trách nhiệm duy trì ổn định đầu nối (connector) và giao diện API phía nền tảng SaaS, đồng thời thông báo trước bằng văn bản ít nhất {api_dep_d:02d} ngày trước khi ngừng hỗ trợ phiên bản API cũ hoặc thực hiện thay đổi phá vỡ tương thích (breaking change). Bên B không chịu trách nhiệm đối với sự cố gián đoạn, sai lệch dữ liệu, thay đổi chính sách phí hoặc ngừng cung cấp dịch vụ đơn phương từ phía nhà cung cấp dịch vụ bên thứ ba do Bên A tự ký kết/quản lý. Bên B có quyền áp dụng giới hạn tốc độ truy vấn (Rate Limiting) hợp lý nhằm chống quá tải và bảo vệ tính ổn định chung của nền tảng."
    ))

    # ===== ĐIỀU 12: TẠM NGỪNG DỊCH VỤ KHẨN CẤP =====
    els.append(Heading(2, "ĐIỀU 12. TẠM NGỪNG DỊCH VỤ KHẨN CẤP"))
    els.append(Paragraph(
        f"12.1. Các căn cứ tạm ngừng dịch vụ: Bên B chỉ được quyền tạm ngừng một phần hoặc toàn bộ quyền truy cập của Bên A trong 03 trường hợp sau: (i) Phát sinh nguy cơ an ninh mạng khẩn cấp, tấn công mạng hoặc mã độc từ tài khoản/Tenant của Bên A đe dọa trực tiếp tới an toàn hạ tầng đa khách hàng; (ii) Bên A hoặc Người dùng được ủy quyền vi phạm nghiêm trọng Chính sách Sử dụng Hợp lệ (AUP) tại Khoản 6.2 hoặc theo yêu cầu bắt buộc bằng văn bản của cơ quan nhà nước có thẩm quyền; (iii) Bên A chậm thanh toán quá {susp_d:02d} ngày so với hạn thanh toán sau khi đã nhận đủ thông báo nhắc nợ theo Khoản 5.5."
    ))
    els.append(Paragraph(
        f"12.2. Nguyên tắc thông báo, giới hạn phạm vi và bảo toàn dữ liệu: Ngoại trừ trường hợp ứng cứu an ninh khẩn cấp cần cô lập tức thời (nhưng phải thông báo ngay trong vòng 02 giờ sau khi thực hiện), Bên B phải thông báo trước bằng văn bản nêu rõ nguyên nhân và biện pháp khắc phục. Việc tạm ngừng chỉ giới hạn ở mức tối thiểu cần thiết (ưu tiên khóa tài khoản vi phạm thay vì khóa toàn bộ Tenant). Trong suốt thời gian tạm ngừng, Bên B tuyệt đối bảo toàn nguyên vẹn Dữ liệu Khách hàng (tối thiểu {retention_days:02d} ngày đối với trường hợp quá hạn thanh toán) và khôi phục truy cập chậm nhất trong vòng 04 giờ làm việc sau khi nguyên nhân tạm ngừng được giải quyết."
    ))

    # ===== ĐIỀU 13: VI PHẠM HỢP ĐỒNG, PHẠT VI PHẠM, BTTH & GIỚI HẠN TRÁCH NHIỆM =====
    els.append(Heading(2, "ĐIỀU 13. VI PHẠM HỢP ĐỒNG, PHẠT VI PHẠM, BỒI THƯỜNG THIỆT HẠI VÀ GIỚI HẠN TRÁCH NHIỆM"))
    pen_cap = fmt_pct(safe_float(liab.get("maxPenaltyCapPercent"), 8))
    liab_m = safe_int(liab.get("liabilityCapMonths"), 12)
    carve_outs = "; ".join(_strip_dot(x) for x in (liab.get("liabilityCapCarveOuts") or ["hành vi cố ý hoặc gian lận", "vi phạm NDA", "xâm phạm quyền SHTT bên thứ ba", "vi phạm nghiêm trọng BVDLCN/ANM"]))

    if regime in ("commercial", "public_budget"):
        els.append(Paragraph(
            "13.1. Nguyên tắc chịu trách nhiệm: Bên nào vi phạm nghĩa vụ theo Hợp đồng phải chịu trách nhiệm khắc phục, phạt vi phạm và bồi thường thiệt hại theo Hợp đồng này, Luật Thương mại số 36/2005/QH11 và Bộ luật Dân sự số 91/2015/QH13."
        ))
        els.append(Paragraph(
            f"13.2. Phạt vi phạm hợp đồng: Trường hợp một Bên vi phạm nghiêm trọng nghĩa vụ cam kết tại Hợp đồng này (ngoài phạm vi đã được giải quyết bằng Tín dụng dịch vụ SLA tại Điều 8), Bên vi phạm chịu phạt vi phạm tối đa không vượt quá {pen_cap} giá trị phần nghĩa vụ Hợp đồng bị vi phạm phù hợp với mức trần quy định tại Điều 301 Luật Thương mại số 36/2005/QH11."
        ))
        indirect_excl = (
            " Trừ các ngoại lệ dưới đây, không Bên nào chịu trách nhiệm đối với thiệt hại gián tiếp, mất lợi nhuận dự kiến hoặc mất cơ hội kinh doanh."
            if perspective != "customer_favorable"
            else ""
        )
        els.append(Paragraph(
            f"13.3. Bồi thường thiệt hại và Giới hạn trách nhiệm (Liability Cap): Bên vi phạm bồi thường thiệt hại trực tiếp, thực tế phát sinh cho Bên bị vi phạm theo Điều 302 và Điều 303 Luật Thương mại số 36/2005/QH11. Tổng mức trách nhiệm bồi thường cộng dồn của Bên B theo Hợp đồng này không vượt quá tổng phí dịch vụ SaaS mà Bên A đã thực thanh toán cho Bên B trong {liab_m:02d} tháng liền kề trước thời điểm phát sinh sự kiện gây thiệt hại, trừ các trường hợp ngoại lệ không áp dụng giới hạn trần (Carve-outs) gồm: {carve_outs}.{indirect_excl}"
        ))
        els.append(Paragraph(
            "13.4. Mối quan hệ giữa phạt vi phạm và bồi thường thiệt hại: Căn cứ Khoản 2 Điều 307 Luật Thương mại số 36/2005/QH11, do hai Bên có thỏa thuận phạt vi phạm nên Bên bị vi phạm có quyền áp dụng đồng thời cả chế tài phạt vi phạm và buộc bồi thường thiệt hại thực tế (nếu có)."
        ))
    else:
        els.append(Paragraph(
            "13.1. Nguyên tắc chịu trách nhiệm: Bên nào vi phạm nghĩa vụ theo Hợp đồng phải chịu trách nhiệm khắc phục, phạt vi phạm và bồi thường thiệt hại theo Hợp đồng này và Bộ luật Dân sự số 91/2015/QH13."
        ))
        els.append(Paragraph(
            f"13.2. Phạt vi phạm hợp đồng: Trường hợp một Bên vi phạm nghiêm trọng nghĩa vụ Hợp đồng (ngoài cơ chế Tín dụng dịch vụ tại Điều 8), Bên vi phạm chịu mức phạt vi phạm tối đa bằng {pen_cap} giá trị phần nghĩa vụ bị vi phạm theo Điều 418 Bộ luật Dân sự số 91/2015/QH13."
        ))
        els.append(Paragraph(
            f"13.3. Bồi thường thiệt hại và Giới hạn trách nhiệm (Liability Cap): Bên vi phạm phải bồi thường thiệt hại trực tiếp, thực tế phát sinh cho Bên bị vi phạm theo Điều 360 và Điều 419 Bộ luật Dân sự số 91/2015/QH13. Tổng mức trách nhiệm bồi thường cộng dồn của Bên B theo Hợp đồng này không vượt quá tổng phí dịch vụ SaaS mà Bên A đã thực thanh toán trong {liab_m:02d} tháng liền kề trước thời điểm phát sinh sự kiện gây thiệt hại, trừ các trường hợp ngoại lệ không áp dụng giới hạn trần gồm: {carve_outs}."
        ))
        els.append(Paragraph(
            "13.4. Thỏa thuận áp dụng đồng thời phạt vi phạm và bồi thường thiệt hại: Căn cứ Khoản 3 Điều 418 Bộ luật Dân sự số 91/2015/QH13, hai Bên thỏa thuận tường minh rằng khi xảy ra vi phạm nghĩa vụ có gây thiệt hại thực tế, Bên vi phạm vừa phải chịu phạt vi phạm theo Khoản 13.2 vừa phải bồi thường thiệt hại thực tế theo Khoản 13.3."
        ))

    # ===== ĐIỀU 14: SỰ KIỆN BẤT KHẢ KHÁNG =====
    els.append(Heading(2, "ĐIỀU 14. SỰ KIỆN BẤT KHẢ KHÁNG"))
    fm_not = safe_int(liab.get("forceMajeureNotifyWorkDays"), 5)
    fm_term = safe_int(liab.get("forceMajeureTerminateDays"), 30)
    els.append(Paragraph(
        "14.1. Sự kiện bất khả kháng là sự kiện xảy ra một cách khách quan, không thể lường trước được và không thể khắc phục được mặc dù đã áp dụng mọi biện pháp cần thiết và khả năng cho phép theo Khoản 1 Điều 156 Bộ luật Dân sự số 91/2015/QH13 (bao gồm nhưng không giới hạn ở thiên tai, hỏa hoạn, dịch bệnh, chiến tranh, đứt tuyến cáp quang viễn thông quốc tế diện rộng không có tuyến dự phòng, mất điện lưới quốc gia diện rộng, tấn công mạng quy mô quốc gia hoặc quyết định bắt buộc của cơ quan nhà nước có thẩm quyền)."
    ))
    els.append(Paragraph(
        f"14.2. Bên bị ảnh hưởng bởi sự kiện bất khả kháng phải thông báo bằng văn bản cho Bên kia trong vòng {fm_not:02d} ngày làm việc kể từ ngày xảy ra sự kiện kèm tài liệu chứng minh hợp lệ và nỗ lực tối đa hạn chế thiệt hại. Trong thời gian bất khả kháng, Bên bị ảnh hưởng được miễn phạt vi phạm và miễn trừ tính lỗi SLA tương ứng. Nếu sự kiện bất khả kháng kéo dài liên tục quá {fm_term:02d} ngày, mỗi Bên có quyền chấm dứt Hợp đồng không chịu phạt vi phạm và Bên B hoàn trả phần phí thuê bao trả trước chưa sử dụng tương ứng số ngày còn lại."
    ))

    # ===== ĐIỀU 15: CHẤM DỨT HỢP ĐỒNG, DATA EXPORT WINDOW, XÓA HỦY DỮ LIỆU & SURVIVAL =====
    els.append(Heading(2, "ĐIỀU 15. CHẤM DỨT HỢP ĐỒNG, THỜI GIAN XUẤT DỮ LIỆU, XÓA HỦY DỮ LIỆU VÀ NGHĨA VỤ TỒN TẠI"))
    cure_d = safe_int(liab.get("terminationCureDays"), 15)
    conv_d = safe_int(liab.get("terminationForConvenienceNoticeDays"), 0)
    conv_clause = (
        f"; hoặc (vii) Một Bên thông báo bằng văn bản chấm dứt Hợp đồng trước hạn vì lý do thuận tiện tối thiểu {conv_d:02d} ngày trước ngày dự kiến chấm dứt"
        if conv_d > 0 else ""
    )
    els.append(Paragraph(
        f"15.1. Các trường hợp chấm dứt Hợp đồng: Hợp đồng chấm dứt khi xảy ra một trong các trường hợp sau: (i) Hết Thời hạn thuê bao mà hai Bên không gia hạn theo Điều 4; (ii) Hai Bên thỏa thuận chấm dứt bằng văn bản; (iii) Một Bên vi phạm nghiêm trọng nghĩa vụ Hợp đồng và không khắc phục trong vòng {cure_d:02d} ngày kể từ ngày nhận thông báo bằng văn bản của Bên kia; (iv) Bên B vi phạm SLA mãn tính theo Khoản 8.4; (v) Một Bên giải thể, phá sản hoặc mất khả năng thanh toán; (vi) Theo Điều 14 về sự kiện bất khả kháng{conv_clause}."
    ))
    els.append(Paragraph(
        "15.2. Quyết toán phí dịch vụ khi chấm dứt trước hạn: Trường hợp chấm dứt do lỗi vi phạm nghiêm trọng của Bên B, vi phạm SLA mãn tính, xâm phạm SHTT không khắc phục được hoặc sự kiện bất khả kháng, Bên B hoàn trả cho Bên A phần phí thuê bao trả trước chưa sử dụng tính theo tỷ lệ số ngày còn lại trong vòng 15 ngày làm việc. Trường hợp chấm dứt do lỗi của Bên A hoặc Bên A đơn phương chấm dứt không do lỗi Bên B, Bên A thanh toán đầy đủ phí dịch vụ đã sử dụng và các khoản cam kết đến hạn tính đến ngày chấm dứt."
    ))
    formats_str = ", ".join(str(x) for x in (data_sec.get("dataExportFormats") or ["CSV", "Excel (.xlsx)", "JSON", "SQL"]))
    els.append(Paragraph(
        f"15.3. Thời gian xuất dữ liệu (Data Export Window — {export_days:02d} ngày) và Xóa hủy dữ liệu không thể khôi phục: Kể từ ngày chấm dứt Hợp đồng vì bất kỳ lý do nào, Bên B có nghĩa vụ mở chế độ truy cập xuất dữ liệu (Read-only/Export) hoặc hỗ trợ xuất trọn bộ Dữ liệu Khách hàng của Bên A theo định dạng mở chuẩn ({formats_str}) trong thời hạn tối thiểu {export_days:02d} ngày liên tục theo quy trình tại Phụ lục C, tuyệt đối không giữ dữ liệu làm con tin. Trong vòng {del_days:02d} ngày làm việc kể từ ngày kết thúc Thời gian xuất dữ liệu (hoặc sớm hơn theo văn bản yêu cầu xóa ngay của Bên A), Bên B thực hiện xóa vĩnh viễn không thể khôi phục toàn bộ Dữ liệu Khách hàng trên hệ thống chính và bản sao lưu xoay vòng, đồng thời cấp Văn bản xác nhận hoàn tất xóa dữ liệu theo Phụ lục C và Phụ lục D (trừ phần bắt buộc lưu giữ theo quy định pháp luật)."
    ))
    els.append(Paragraph(
        "15.4. Nghĩa vụ tồn tại sau chấm dứt (Survival): Các điều khoản về Quyền sở hữu trí tuệ và Dữ liệu Khách hàng (Điều 7), Bảo mật và Bảo vệ dữ liệu cá nhân (Điều 9 và Phụ lục D), An ninh mạng (Điều 10), Bồi thường thiệt hại và Giới hạn trách nhiệm (Điều 13), Xuất và Xóa hủy dữ liệu (Điều 15 và Phụ lục C), và Giải quyết tranh chấp (Điều 16) tiếp tục có hiệu lực pháp lý sau khi Hợp đồng chấm dứt."
    ))

    # ===== ĐIỀU 16: GIẢI QUYẾT TRANH CHẤP & LUẬT ÁP DỤNG =====
    els.append(Heading(2, "ĐIỀU 16. GIẢI QUYẾT TRANH CHẤP VÀ LUẬT ÁP DỤNG"))
    neg_d = safe_int(dispute.get("negotiationDays"), 30)
    els.append(Paragraph(
        f"16.1. Thương lượng, hòa giải: Mọi tranh chấp phát sinh từ hoặc liên quan đến Hợp đồng này trước hết sẽ được hai Bên giải quyết thông qua thương lượng, hòa giải trên tinh thần thiện chí trong thời hạn {neg_d:02d} ngày kể từ ngày một Bên gửi thông báo tranh chấp bằng văn bản cho Bên kia."
    ))
    forum = str(dispute.get("forum") or "court").lower()
    if forum == "viac":
        viac_detail = _strip_dot(dispute.get("viacPlaceAndLanguage") or "[CẦN ĐIỀN - ĐỊA ĐIỂM, NGÔN NGỮ VÀ SỐ TRỌNG TÀI VIÊN VIAC]")
        els.append(Paragraph(
            "16.2. Giải quyết bằng Trọng tài (VIAC): Nếu hết thời hạn thương lượng tại Khoản 16.1 mà không đạt được thỏa thuận, "
            "mọi tranh chấp phát sinh từ hoặc liên quan đến Hợp đồng này sẽ được giải quyết bằng trọng tài tại Trung tâm Trọng tài Quốc tế Việt Nam (VIAC) theo Quy tắc tố tụng trọng tài của Trung tâm này (căn cứ Luật Trọng tài thương mại số 54/2010/QH12). "
            f"Các Bên thỏa thuận bổ sung: {viac_detail}. Phán quyết của Hội đồng Trọng tài là chung thẩm và có giá trị bắt buộc thi hành đối với cả hai Bên."
        ))
    else:
        court_loc = str(dispute.get("courtLocation") or "[CẦN ĐIỀN - TỈNH/THÀNH PHỐ TÒA ÁN CÓ THẨM QUYỀN]").strip()
        els.append(Paragraph(
            f"16.2. Giải quyết bằng Tòa án: Nếu hết thời hạn thương lượng tại Khoản 16.1 mà không đạt được thỏa thuận, mỗi Bên có quyền khởi kiện yêu cầu Tòa án nhân dân có thẩm quyền tại {court_loc} giải quyết theo quy định của Bộ luật Tố tụng dân sự số 92/2015/QH13. Bản án, quyết định có hiệu lực pháp luật của Tòa án là căn cứ cuối cùng buộc hai Bên thi hành."
        ))
    els.append(Paragraph(
        "16.3. Luật áp dụng: Hợp đồng này được điều chỉnh, giải thích và thực hiện theo pháp luật nước Cộng hòa xã hội chủ nghĩa Việt Nam."
    ))

    # ===== ĐIỀU 17: ĐIỀU KHOẢN CHUNG, CHỮ KÝ ĐIỆN TỬ, CLICKWRAP/ORDER FORM & HIỆU LỰC =====
    els.append(Heading(2, "ĐIỀU 17. ĐIỀU KHOẢN CHUNG, CHỮ KÝ ĐIỆN TỬ, ORDER FORM / CLICKWRAP VÀ HIỆU LỰC"))
    app_d_short = (
        "Phụ lục D (Thỏa thuận xử lý dữ liệu cá nhân & Bảo đảm an ninh dữ liệu — DPA)"
        if uses_pii
        else "Phụ lục D (Thỏa thuận bảo mật thông tin và quản trị dữ liệu — không phát sinh xử lý dữ liệu cá nhân)"
    )
    online_url = str(meta.get("onlineTermsUrl") or "").strip()
    online_ref = f" (công bố tại {online_url})" if online_url else ""
    els.append(Paragraph(
        f"17.1. Toàn bộ thỏa thuận, Phụ lục đính kèm và Thứ tự ưu tiên áp dụng (Order Form / Clickwrap): Hợp đồng này cùng 04 (bốn) Phụ lục đính kèm — gồm: Phụ lục A (Gói cước SaaS, Hạn mức, Add-ons & Bảng giá bóc tách VAT), Phụ lục B (Cam kết SLA Uptime, Tín dụng dịch vụ, Sự cố P1–P4 & Backup RPO/RTO), Phụ lục C (Chính sách Xuất dữ liệu & Mẫu Xác nhận Xóa dữ liệu) và {app_d_short} — là bộ phận không tách rời, tạo thành toàn bộ thỏa thuận giữa hai Bên. "
        f"Trường hợp có sự khác biệt giữa Hợp đồng này với các điều khoản sử dụng trực tuyến/chấp thuận nhấp chuột (Clickwrap / Terms of Service{online_ref}) của Bên B, thứ tự ưu tiên áp dụng từ cao xuống thấp như sau: (1) Phụ lục D đối với các vấn đề bảo vệ dữ liệu cá nhân; (2) Hợp đồng chính này và Đơn đặt hàng (Order Form) được hai Bên ký kết; (3) Phụ lục A, B, C; (4) Điều khoản trực tuyến công khai của Bên B (chỉ áp dụng phần không trái và không làm giảm quyền lợi cốt lõi của Bên A trong Hợp đồng này)."
    ))
    els.append(Paragraph(
        "17.2. Sửa đổi, kênh liên lạc chính thức và Chữ ký điện tử: Mọi sửa đổi, bổ sung Hợp đồng hoặc nâng/hạ gói dịch vụ phải được xác nhận bằng Phụ lục, Đơn đặt hàng (Order Form) hoặc thông điệp dữ liệu qua email chính thức/cổng quản trị có chữ ký số hợp lệ. Hai Bên công nhận giá trị pháp lý và giá trị chứng cứ điện tử của hợp đồng điện tử, Order Form điện tử, chữ ký số và email chính thức ghi tại phần đầu Hợp đồng theo Luật Giao dịch điện tử số 20/2023/QH15, Nghị định số 137/2024/NĐ-CP và Nghị định số 23/2025/NĐ-CP."
    ))
    els.append(Paragraph(
        "17.3. Hiệu lực từng phần và Không từ bỏ quyền: Nếu bất kỳ điều khoản nào bị cơ quan có thẩm quyền tuyên vô hiệu hoặc không thể thi hành, các điều khoản còn lại vẫn giữ nguyên hiệu lực đầy đủ. Việc một Bên chậm thực hiện hoặc không thực hiện một quyền nào đó không bị coi là từ bỏ quyền đó."
    ))
    tot_c = safe_int(meta.get("originalCopiesTotal"), 4)
    c_a = safe_int(meta.get("copiesPartyA"), 2)
    c_b = safe_int(meta.get("copiesPartyB"), 2)
    eff_rule = str(meta.get("effectiveDateRule") or "Hợp đồng có hiệu lực kể từ ngày đại diện có thẩm quyền của hai Bên ký tên và đóng dấu (hoặc ký số hợp lệ).").strip()
    els.append(Paragraph(
        f"17.4. Số bản gốc và Hiệu lực: Hợp đồng này được lập thành {tot_c:02d} bản gốc bằng tiếng Việt có giá trị pháp lý như nhau, Bên A giữ {c_a:02d} bản, Bên B giữ {c_b:02d} bản (trường hợp ký số điện tử, tệp hợp đồng điện tử mang chữ ký số hợp lệ của hai Bên có giá trị như bản gốc). {eff_rule}"
    ))
    els.append(SignatureBlock(
        left_role="ĐẠI DIỆN BÊN A", left_sub=sig_note_a, left_name=rep_a_name,
        right_role="ĐẠI DIỆN BÊN B", right_sub=sig_note_b, right_name=rep_b_name,
    ))

    # =========================================================================
    # PHỤ LỤC A: GÓI CƯỚC SAAS, HẠN MỨC, ADD-ONS & BẢNG GIÁ BÓC TÁCH VAT
    # =========================================================================
    els.append(PageBreak())
    els.append(Heading(1, "PHỤ LỤC A"))
    els.append(Paragraph("GÓI CƯỚC SAAS, HẠN MỨC SỬ DỤNG, ADD-ONS VÀ BẢNG GIÁ THUÊ BAO BÓC TÁCH THUẾ GTGT", align="center", bold=True, size_pt=13, space_after=2, keep_next=True))
    els.append(Paragraph(f"(Đính kèm Hợp đồng số {contract_no} ký {signing_date_vn})", align="center", italic=True, size_pt=12, space_after=8))

    els.append(Heading(3, "1. Thông tin gói cước và Hạn mức sử dụng (Subscription Plan & Quotas)"))
    quota_rows = [
        ["Tên dịch vụ SaaS & Gói cước", f"{service_name} — {plan_name}"],
        ["Kênh truy cập & Kiến trúc", f"{channels_str} | Kiến trúc: {scope.get('deploymentArchitecture', 'multi_tenant_cloud')}"],
        ["Định danh Tenant / Tên miền phụ", str(scope.get("tenantDomainOrId", "[CẦN ĐIỀN]"))],
        ["Số Người dùng được ủy quyền tối đa", f"{fmt_num(safe_int(quotas.get('maxAuthorizedUsers'), 0))} tài khoản định danh (Users/Seats)"],
        ["Số Chi nhánh / Tenant con", f"{fmt_num(safe_int(quotas.get('maxTenantsOrBranches'), 1))} Tenant / Chi nhánh"],
        ["Dung lượng lưu trữ dữ liệu & tệp", f"{fmt_num(safe_int(quotas.get('storageLimitGb'), 0))} GB"],
        ["Hạn mức gọi API (nếu có)", f"{fmt_num(safe_int(quotas.get('apiCallsPerMonth'), 0))} lượt gọi / tháng" if safe_int(quotas.get("apiCallsPerMonth"), 0) > 0 else "Theo cấu hình tiêu chuẩn của gói"],
        ["Thời hạn kỳ đầu & Chu kỳ thanh toán", f"{fin['termMonths']:02d} tháng (từ {start_date_str}) | {fin['cycleLabelVi']}"],
    ]
    if str(quotas.get("additionalQuotaNotes") or "").strip():
        quota_rows.append(["Ghi chú mở rộng hạn mức", str(quotas.get("additionalQuotaNotes"))])
    els.append(TableBlock(
        headers=["Thông số dịch vụ", "Chi tiết cam kết"],
        rows=quota_rows,
        col_widths_pct=[34, 66],
        alignments=["left", "left"],
    ))

    els.append(Heading(3, "2. Danh mục phân hệ SaaS được kích hoạt"))
    mod_rows = [
        [str(m.get("code") or f"S{i}"), str(m.get("name", "")), str(m.get("description", ""))]
        for i, m in enumerate(inc_mods, start=1)
    ] or [["[CẦN ĐIỀN]", "[CẦN ĐIỀN - TÊN PHÂN HỆ]", "[CẦN ĐIỀN - MÔ TẢ TÍNH NĂNG]"]]
    els.append(TableBlock(
        headers=["Mã", "Tên Phân hệ (Module)", "Mô tả chức năng chính được kích hoạt"],
        rows=mod_rows,
        col_widths_pct=[10, 32, 58],
        alignments=["center", "left", "left"],
    ))

    els.append(Heading(3, f"3. Bảng giá thuê bao chi tiết kỳ hạn đầu ({fin['termMonths']:02d} tháng) — Bóc tách Thuế GTGT 2026"))
    pa_rows: list[list[str]] = []
    pa_bold: set[int] = set()
    pa_shaded: set[int] = set()
    pa_banners: dict[int, str] = {}
    pa_colspan: dict[int, list[tuple[int, str, str]]] = {}

    b1 = len(pa_rows)
    pa_rows.append(["", "", "", "", "", ""])
    pa_banners[b1] = "I. PHÍ THUÊ BAO DỊCH VỤ PHẦN MỀM SAAS" + (" (KHÔNG CHỊU THUẾ GTGT — KCT)" if fin["saasVatExempt"] else "")
    for ln in fin["subLines"]:
        vat_s = "KCT" if ln["vatRate"] == 0 else fmt_pct(ln["vatRate"])
        pa_rows.append([
            ln["code"],
            f"{ln.get('name', '')}\n{ln.get('description', '')}".strip(),
            f"{ln['qtyNum']} {ln.get('unit', '')} × {ln['months']} th",
            fmt_vnd(ln["unitPricePerMonth"]),
            vat_s,
            fmt_vnd(ln["termPre"] + ln["termVat"]),
        ])
    r_s = len(pa_rows)
    pa_rows.append(["", "Cộng Phần I – Phí thuê bao Phần mềm SaaS", "", "", "", fmt_vnd(fin["saasTermPre"] + fin["saasTermVat"])])
    pa_colspan[r_s] = [(5, f"Cộng Phần I – Phí SaaS (Trước VAT: {fmt_vnd(fin['saasTermPre'])} | VAT: {fmt_vnd(fin['saasTermVat'])})", "left"), (1, fmt_vnd(fin["saasTermPre"] + fin["saasTermVat"]), "right")]
    pa_bold.add(r_s)
    pa_shaded.add(r_s)

    if fin["onbLines"]:
        b2 = len(pa_rows)
        pa_rows.append(["", "", "", "", "", ""])
        pa_banners[b2] = "II. PHÍ TRIỂN KHAI BAN ĐẦU (ONBOARDING, CẤU HÌNH & ĐÀO TẠO — THANH TOÁN 01 LẦN)"
        for ln in fin["onbLines"]:
            vat_s = "KCT" if ln["vatRate"] == 0 else fmt_pct(ln["vatRate"])
            pa_rows.append([
                ln["code"],
                f"{ln.get('name', '')}\n{ln.get('description', '')}".strip(),
                f"{ln['qtyNum']} {ln.get('unit', '')}".strip(),
                fmt_vnd(ln["unitPrice"]),
                vat_s,
                fmt_vnd(ln["termPre"] + ln["termVat"]),
            ])
        r_o = len(pa_rows)
        pa_rows.append(["", "Cộng Phần II", "", "", "", fmt_vnd(fin["onbPre"] + fin["onbVat"])])
        pa_colspan[r_o] = [(5, f"Cộng Phần II – Onboarding (Trước VAT: {fmt_vnd(fin['onbPre'])} | VAT: {fmt_vnd(fin['onbVat'])})", "left"), (1, fmt_vnd(fin["onbPre"] + fin["onbVat"]), "right")]
        pa_bold.add(r_o)
        pa_shaded.add(r_o)

    if fin["addonLines"]:
        b3 = len(pa_rows)
        pa_rows.append(["", "", "", "", "", ""])
        pa_banners[b3] = "III. DỊCH VỤ BỔ TRỢ NGOÀI PHẦN MỀM (ADD-ONS BÓC TÁCH THUẾ GTGT RIÊNG)"
        for ln in fin["addonLines"]:
            vat_s = "KCT" if ln["vatRate"] == 0 else fmt_pct(ln["vatRate"])
            qty_desc = f"{ln['qtyNum']} {ln.get('unit', '')} × {fin['termMonths']} th" if ln["isMonthly"] else f"{ln['qtyNum']} {ln.get('unit', '')}"
            pa_rows.append([
                ln["code"],
                f"{ln.get('name', '')}\n{ln.get('description', '')}".strip(),
                qty_desc.strip(),
                fmt_vnd(ln["unitPrice"]),
                vat_s,
                fmt_vnd(ln["termPre"] + ln["termVat"]),
            ])
        r_a = len(pa_rows)
        pa_rows.append(["", "Cộng Phần III", "", "", "", fmt_vnd(fin["addonTermPre"] + fin["addonTermVat"])])
        pa_colspan[r_a] = [(5, f"Cộng Phần III – Add-ons (Trước VAT: {fmt_vnd(fin['addonTermPre'])} | VAT: {fmt_vnd(fin['addonTermVat'])})", "left"), (1, fmt_vnd(fin["addonTermPre"] + fin["addonTermVat"]), "right")]
        pa_bold.add(r_a)
        pa_shaded.add(r_a)

    r_pt = len(pa_rows)
    pa_rows.append(["", "", "", "", "", ""])
    pa_colspan[r_pt] = [(5, "TỔNG CỘNG TRƯỚC THUẾ GTGT KỲ ĐẦU", "left"), (1, fmt_vnd(fin["totalPreTax"]), "right")]
    pa_bold.add(r_pt)

    r_vt = len(pa_rows)
    pa_rows.append(["", "", "", "", "", ""])
    pa_colspan[r_vt] = [(5, "Tổng thuế GTGT (bóc tách từng dòng theo Khoản 5.2 Điều 5)", "left"), (1, fmt_vnd(fin["totalVat"]), "right")]

    r_gt = len(pa_rows)
    pa_rows.append(["", "", "", "", "", ""])
    pa_colspan[r_gt] = [(5, f"TỔNG CỘNG THANH TOÁN KỲ ĐẦU ({fin['termMonths']:02d} THÁNG — VNĐ)", "left"), (1, fmt_vnd(fin["grandTotal"]), "right")]
    pa_bold.add(r_gt)
    pa_shaded.add(r_gt)

    els.append(TableBlock(
        headers=["Mã", "Hạng mục dịch vụ & Mô tả", "SL / Kỳ", "Đơn giá (VNĐ)", "VAT", "Thành tiền gồm VAT (VNĐ)"],
        rows=pa_rows,
        col_widths_pct=[11, 35, 14, 14, 8, 18],
        alignments=["center", "left", "center", "right", "center", "right"],
        bold_rows=pa_bold,
        shaded_rows=pa_shaded,
        banner_rows=pa_banners,
        colspan_rows=pa_colspan,
    ))
    els.append(Paragraph(
        f"Bằng chữ: {fin['grandTotalWords']}. (Phí định kỳ mỗi chu kỳ {fin['cycleLabelVi']} sau Onboarding: {fmt_vnd(fin['recCycleGrand'])} VNĐ — {fin['recCycleGrandWords']}).",
        italic=True, space_before=4, space_after=6,
    ))
    els.append(SignatureBlock(
        left_role="ĐẠI DIỆN BÊN A", left_sub=sig_note_a, left_name=rep_a_name,
        right_role="ĐẠI DIỆN BÊN B", right_sub=sig_note_b, right_name=rep_b_name,
    ))

    # =========================================================================
    # PHỤ LỤC B: CAM KẾT SLA UPTIME, SERVICE CREDIT, SỰ CỐ P1–P4 & BACKUP RPO/RTO
    # =========================================================================
    els.append(PageBreak())
    els.append(Heading(1, "PHỤ LỤC B"))
    els.append(Paragraph("CAM KẾT MỨC ĐỘ DỊCH VỤ (SLA UPTIME), TÍN DỤNG DỊCH VỤ, PHÂN LOẠI SỰ CỐ P1–P4 VÀ QUY TRÌNH SAO LƯU (RPO/RTO)", align="center", bold=True, size_pt=12.5, space_after=2, keep_next=True))
    els.append(Paragraph(f"(Đính kèm Hợp đồng số {contract_no} ký {signing_date_vn})", align="center", italic=True, size_pt=11.5, space_after=6))

    els.append(Heading(3, f"1. Công thức tính Tỷ lệ sẵn sàng (SLA Uptime ≥ {uptime_str}/tháng)"))
    els.append(Paragraph(
        "Tỷ lệ Uptime hằng tháng (%) = [(Tổng số phút trong tháng − Số phút gián đoạn ngoài kế hoạch) / Tổng số phút trong tháng] × 100%. "
        "Các trường hợp KHÔNG tính vào thời gian gián đoạn (Downtime): (i) Thời gian Bảo trì định kỳ đã thông báo trước tối thiểu "
        f"{maint_not:02d} giờ trong khung giờ {maint_win}; (ii) Lỗi từ đường truyền Internet, thiết bị đầu cuối hoặc cấu hình sai từ phía Bên A; "
        "(iii) Gián đoạn từ dịch vụ/API bên thứ ba ngoài phạm vi quản lý của Bên B; (iv) Sự kiện bất khả kháng theo Điều 14 hoặc tạm ngừng hợp lệ theo Điều 12."
    ))

    els.append(Heading(3, "2. Bảng Tín dụng Dịch vụ (Service Credit)"))
    credit_rows = [
        [str(t.get("uptimeRange", "")), fmt_pct(safe_float(t.get("creditPercentOfMonthlyFee"), 0))]
        for t in (sla.get("serviceCreditTiers") or [])
    ] or [["Dưới ngưỡng cam kết SLA", "10%"]]
    els.append(TableBlock(
        headers=["Tỷ lệ Uptime thực tế trong tháng dương lịch", "Tỷ lệ Tín dụng Dịch vụ (tính trên phí SaaS tháng tương ứng)"],
        rows=credit_rows,
        col_widths_pct=[58, 42],
        alignments=["left", "center"],
    ))
    els.append(Paragraph(
        f"Thủ tục cấn trừ: Bên A gửi yêu cầu đối soát trong vòng {claim_days:02d} ngày sau tháng phát sinh sự cố kèm nhật ký thời điểm gián đoạn; tổng Tín dụng dịch vụ trong một tháng tối đa là {max_cred} phí thuê bao tháng tương ứng và được cấn trừ trực tiếp vào hóa đơn kỳ tiếp theo. Nếu vi phạm SLA {chronic_m:02d} tháng liên tiếp, Bên A có quyền chấm dứt Hợp đồng không phạt và nhận hoàn phí trả trước chưa sử dụng theo Khoản 8.4 và Điều 15.",
        space_after=5,
    ))

    els.append(Heading(3, "3. Phân loại mức độ sự cố (P1–P4) và Cam kết thời gian phản hồi / khắc phục"))
    p_rows = [
        [str(lv.get("level", "")), str(lv.get("description", "")), str(lv.get("responseTarget", "")), str(lv.get("resolutionTarget", ""))]
        for lv in (sla.get("incidentSlaLevels") or [])
    ]
    els.append(TableBlock(
        headers=["Cấp độ sự cố", "Mô tả phân loại sự cố", "Thời gian phản hồi", "Thời gian khắc phục mục tiêu"],
        rows=p_rows,
        col_widths_pct=[21, 43, 18, 18],
        alignments=["left", "left", "center", "center"],
    ))

    els.append(Heading(3, "4. Quy trình Bảo trì định kỳ, Sao lưu (Backup) và Khôi phục thảm họa (RPO/RTO)"))
    dr_rows = [
        ["Khung giờ bảo trì định kỳ", f"{maint_win} (thông báo trước ≥ {maint_not:02d} giờ)"],
        ["Chính sách sao lưu dữ liệu (Backup)", str(sla.get("backupFrequency", ""))],
        ["Mục tiêu điểm khôi phục (RPO)", f"≤ {rpo_h} giờ (mức mất mát dữ liệu tối đa khi xảy ra thảm họa)"],
        ["Mục tiêu thời gian khôi phục (RTO)", f"≤ {rto_h} giờ (thời gian tối đa đưa dịch vụ hoạt động trở lại)"],
        ["Kênh & Thời gian tiếp nhận hỗ trợ", f"{sla.get('supportChannels', '')} | {sla.get('supportHours', '')}"],
    ]
    els.append(TableBlock(
        headers=["Hạng mục vận hành", "Cam kết chi tiết"],
        rows=dr_rows,
        col_widths_pct=[34, 66],
        alignments=["left", "left"],
    ))
    els.append(SignatureBlock(
        left_role="ĐẠI DIỆN BÊN A", left_sub=sig_note_a, left_name=rep_a_name,
        right_role="ĐẠI DIỆN BÊN B", right_sub=sig_note_b, right_name=rep_b_name,
    ))

    # =========================================================================
    # PHỤ LỤC C: CHÍNH SÁCH XUẤT DỮ LIỆU & MẪU XÁC NHẬN XÓA DỮ LIỆU (Gọn sạch)
    # =========================================================================
    els.append(PageBreak())
    els.append(Heading(1, "PHỤ LỤC C"))
    els.append(Paragraph("CHÍNH SÁCH XUẤT DỮ LIỆU (DATA PORTABILITY), CHUYỂN ĐỔI VÀ MẪU XÁC NHẬN XÓA DỮ LIỆU KHI CHẤM DỨT", align="center", bold=True, size_pt=12, space_after=1, keep_next=True))
    els.append(Paragraph(f"(Đính kèm Hợp đồng số {contract_no} ký {signing_date_vn})", align="center", italic=True, size_pt=11, space_after=4))

    els.append(Paragraph(
        f"1. Quyền xuất dữ liệu và Định dạng mở (Luật Dữ liệu 60/2024/QH15): Trong suốt thời hạn Hợp đồng và trong Thời gian xuất dữ liệu ({export_days:02d} ngày liên tục kể từ ngày chấm dứt hoặc trong thời gian lưu giữ {retention_days:02d} ngày khi tạm khóa), Bên A được quyền tự xuất hoặc yêu cầu Bên B hỗ trợ trích xuất miễn phí cơ bản trọn bộ Dữ liệu Khách hàng (gồm dữ liệu có cấu trúc, nhật ký nghiệp vụ và tệp đính kèm gốc) ở các định dạng mở chuẩn: {formats_str}. Các yêu cầu chuyển đổi sang lược đồ dữ liệu tùy chỉnh đặc thù của phần mềm bên thứ ba (nếu có) sẽ được hai Bên thống nhất phí hỗ trợ kỹ thuật riêng.",
        size_pt=10.2, space_after=1,
    ))
    els.append(Paragraph(
        f"2. Quy trình xóa hủy vĩnh viễn không thể khôi phục: Trong vòng {del_days:02d} ngày làm việc kể từ khi kết thúc Thời gian xuất dữ liệu ({export_days:02d} ngày) hoặc kể từ ngày nhận văn bản yêu cầu xóa sớm của Bên A, Bên B tiến hành hủy khóa mã hóa/xóa vĩnh viễn Tenant trên môi trường sản xuất và đánh dấu xóa trên chu kỳ sao lưu xoay vòng (tối đa 30 ngày theo vòng quay backup), sau đó ký gửi Văn bản xác nhận theo mẫu dưới đây:",
        size_pt=10.2, space_after=2,
    ))

    els.append(Paragraph("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", align="center", bold=True, size_pt=10.5, space_after=0))
    els.append(Paragraph("Độc lập – Tự do – Hạnh phúc", align="center", bold=True, size_pt=10.5, space_after=1))
    els.append(Paragraph("BIÊN BẢN XÁC NHẬN HOÀN TRẢ VÀ XÓA HỦY DỮ LIỆU KHÁCH HÀNG", align="center", bold=True, size_pt=11, space_after=1))
    els.append(Paragraph(
        f"Căn cứ Hợp đồng cung cấp dịch vụ SaaS số {contract_no} ký {signing_date_vn} giữa {party_a.get('name', 'Bên A')} và {party_b.get('name', 'Bên B')};",
        indent=True, italic=True, size_pt=10.2, space_after=1,
    ))
    els.append(Paragraph(
        "Hôm nay, ngày ...... tháng ...... năm 202..., đại diện hai Bên cùng xác nhận kết quả bàn giao/xuất dữ liệu và xóa hủy vĩnh viễn dữ liệu đối với "
        f"Tenant: {scope.get('tenantDomainOrId', '........................')} như sau:",
        indent=True, size_pt=10.2, space_after=1,
    ))
    c_rows = [
        ["1", f"Xuất trọn bộ dữ liệu có cấu trúc (định dạng {formats_str}) & kiểm tra toàn vẹn checksum", "☐ Hoàn tất\n☐ Không yêu cầu", ""],
        ["2", "Xuất toàn bộ tệp đính kèm, chứng từ và báo cáo lưu trữ trên Tenant", "☐ Hoàn tất\n☐ Không yêu cầu", ""],
        ["3", "Xóa vĩnh viễn không thể khôi phục CSDL, tệp đính kèm & khóa mã hóa trên môi trường Production", "☐ Đã xóa xong", "Ngày xóa: ..../..../202..."],
        ["4", "Xóa/ghi đè trên bản sao lưu xoay vòng (Backup/DR) hoặc xác nhận thời điểm hết hạn lưu vòng tối đa", "☐ Đã xóa xong\n☐ Theo chu kỳ DR", "Hạn cuối xóa DR: ..../..../202..."],
    ]
    els.append(TableBlock(
        headers=["STT", "Hạng mục bàn giao xuất dữ liệu & xóa hủy vĩnh viễn", "Trạng thái", "Ghi chú / Mốc thời gian"],
        rows=c_rows,
        col_widths_pct=[8, 50, 18, 24],
        alignments=["center", "left", "left", "left"],
        compact=True,
    ))
    els.append(Paragraph(
        "Bên B cam kết không còn lưu giữ bất kỳ bản sao trái phép nào đối với Dữ liệu Khách hàng của Bên A ngoài phần bắt buộc lưu giữ theo quy định pháp luật (nếu có). Biên bản lập thành 02 (hai) bản có giá trị như nhau, mỗi Bên giữ 01 bản.",
        indent=True, size_pt=10.2, space_before=1, space_after=1,
    ))
    els.append(SignatureBlock(
        left_role="ĐẠI DIỆN BÊN A", left_sub="(Bên nhận dữ liệu & xác nhận — Ký, đóng dấu)", left_name="........................................",
        right_role="ĐẠI DIỆN BÊN B", right_sub="(Bên xuất & xác nhận xóa dữ liệu — Ký, đóng dấu)", right_name="........................................",
        sign_space_pt=20,
    ))

    # =========================================================================
    # PHỤ LỤC D: DPA (khi usesPersonalData=true) HOẶC NDA & QUẢN TRỊ DỮ LIỆU (khi false)
    # =========================================================================
    els.append(PageBreak())
    els.append(Heading(1, "PHỤ LỤC D"))
    if uses_pii:
        els.append(Paragraph("THỎA THUẬN XỬ LÝ DỮ LIỆU CÁ NHÂN VÀ BẢO ĐẢM AN NINH DỮ LIỆU (DPA)", align="center", bold=True, size_pt=13, space_after=2, keep_next=True))
        els.append(Paragraph(
            f"(Đính kèm Hợp đồng số {contract_no}; tuân thủ Luật số 91/2025/QH15, Khoản 1 Điều 7 & Điều 17–18 Nghị định số 356/2025/NĐ-CP, Luật số 60/2024/QH15 và Luật số 116/2025/QH15)",
            align="center", italic=True, size_pt=11.5, space_after=8,
        ))

        els.append(Paragraph(
            "1. Cơ sở pháp lý và phân định vai trò Controller / Processor: Thỏa thuận này được xác lập theo Điều 17, Điều 20, Điều 21, Điều 23 Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 cùng Khoản 1 Điều 7, Điều 5, Điều 17–18, Điều 28–29 Nghị định số 356/2025/NĐ-CP. "
            "Bên A là Bên kiểm soát dữ liệu cá nhân (Controller — quyết định mục đích, thu thập sự đồng ý tách từng mục đích của chủ thể dữ liệu và nộp hồ sơ DPIA/DTIA Cục A05 nếu thuộc diện); Bên B là Bên xử lý dữ liệu cá nhân (Processor — lưu trữ, xử lý và sao lưu dữ liệu trên hạ tầng SaaS theo đúng chỉ thị hợp pháp của Bên A và các điều khoản Hợp đồng này)."
        ))

        basic_cats = data_sec.get("basicPersonalDataCategories") or ["Họ tên, SĐT, Email, Địa chỉ, Tài khoản đăng nhập (Điều 3 NĐ 356/2025)"]
        sens_cats = data_sec.get("sensitivePersonalDataCategories") or []
        els.append(Paragraph("2. Phạm vi chủ thể dữ liệu và phân loại dữ liệu cá nhân được xử lý trên nền tảng SaaS:"))
        els.append(Bullet("Dữ liệu cá nhân cơ bản (Điều 3 Nghị định 356/2025/NĐ-CP)", "; ".join(str(x) for x in basic_cats)))
        if sens_cats:
            els.append(Bullet("Dữ liệu cá nhân nhạy cảm (Khoản 1 Điều 4 Nghị định 356/2025/NĐ-CP)", "; ".join(str(x) for x in sens_cats)))
        else:
            els.append(Bullet("Dữ liệu cá nhân nhạy cảm (Khoản 1 Điều 4 Nghị định 356/2025/NĐ-CP)", "Không phát sinh xử lý dữ liệu cá nhân nhạy cảm (trường hợp phát sinh khi mở rộng phải ký phụ lục cập nhật biện pháp bảo vệ tăng cường)."))
        if data_sec.get("childrenDataInvolved", False):
            els.append(Bullet("Dữ liệu trẻ em dưới 16 tuổi (Điều 24 Luật 91/2025/QH15)", "Bắt buộc xác minh độ tuổi và có sự đồng ý của cha, mẹ hoặc người đại diện theo pháp luật (và sự đồng ý của cả trẻ em từ đủ 07 tuổi trở lên khi công bố thông tin đời sống riêng tư)."))

        els.append(Paragraph(
            "3. Mục đích và giới hạn xử lý dữ liệu: Bên B chỉ xử lý dữ liệu cá nhân duy nhất cho mục đích cung cấp, vận hành, sao lưu, bảo trì và hỗ trợ kỹ thuật Dịch vụ SaaS cho Bên A. Mọi hành vi sao chép trái phép, mua bán, khai thác thương mại, chia sẻ cho bên thứ ba ngoài danh mục được chấp thuận hoặc sử dụng dữ liệu cá nhân của Bên A để huấn luyện mô hình AI dùng chung đều bị nghiêm cấm tuyệt đối."
        ))
        els.append(Paragraph(
            "4. Biện pháp kỹ thuật, tổ chức bảo vệ dữ liệu và bên xử lý phụ: Bên B duy trì liên tục các biện pháp bảo mật và cách ly đa khách hàng tại Điều 10 (tách biệt logic/khóa mã hóa Tenant, TLS 1.3, AES-256, RBAC, MFA, WAF, Audit Log, Backup RPO/RTO), ràng buộc nghĩa vụ bảo mật bằng văn bản đối với nhân sự vận hành và chỉ định bộ phận/nhân sự bảo vệ dữ liệu cá nhân phù hợp Điều 13–16 Nghị định 356/2025/NĐ-CP. Bên B chịu trách nhiệm 100% đối với hoạt động xử lý của các nhà cung cấp hạ tầng/bên xử lý phụ."
        ))

        if residency == "cross_border_approved":
            cb = data_sec.get("crossBorderDetails") or {}
            countries = ", ".join(str(x) for x in (cb.get("recipientCountries") or ["[CẦN ĐIỀN]"]))
            services = ", ".join(str(x) for x in (cb.get("services") or ["[CẦN ĐIỀN]"]))
            safeguards = _strip_dot(cb.get("recipientLawSafeguards") or "[CẦN ĐIỀN - BIỆN PHÁP BẢO VỆ TƯƠNG ĐƯƠNG]")
            dtia_resp = _strip_dot(cb.get("dtiaResponsibility") or "[CẦN ĐIỀN - TRÁCH NHIỆM LẬP DTIA]")
            els.append(Paragraph(
                f"5. Quy định chuyển dữ liệu cá nhân xuyên biên giới (Điều 20 Luật 91/2025 & Điều 17–18 NĐ 356/2025): Hai Bên xác nhận việc vận hành hạ tầng/dịch vụ phụ đặt tại {countries} ({services}) tuân thủ đầy đủ 07 nội dung bắt buộc của thỏa thuận chuyển giao theo Khoản 1 Điều 7 và Điều 17 Nghị định 356/2025/NĐ-CP; biện pháp bảo vệ tương đương tại nước tiếp nhận: {safeguards}. Trách nhiệm lập & nộp Hồ sơ DTIA (Mẫu 01a + Mẫu 09 gửi Cục A05 trong 60 ngày): {dtia_resp}. Hai Bên có nghĩa vụ ngừng ngay hoạt động chuyển dữ liệu nếu có yêu cầu của Cục A05 theo Khoản 2 Điều 17 Nghị định 356/2025/NĐ-CP."
            ))
        else:
            els.append(Paragraph(
                f"5. Lưu trữ dữ liệu 100% tại lãnh thổ Việt Nam và cấm chuyển dữ liệu xuyên biên giới trái phép: Toàn bộ máy chủ ứng dụng, cơ sở dữ liệu, tệp đính kèm và bản sao lưu của Dịch vụ SaaS đặt 100% tại {_strip_dot(data_sec.get('hostingLocationSummary', 'Trung tâm dữ liệu tại Việt Nam'))}. Bên B tuyệt đối không được sao chép, truyền tải hoặc lưu trữ dữ liệu cá nhân của Bên A lên bất kỳ máy chủ hay dịch vụ đám mây nào đặt ngoài lãnh thổ Việt Nam nếu chưa có văn bản chấp thuận của Bên A và hoàn thiện thủ tục DTIA theo Điều 20 Luật 91/2025/QH15."
            ))

        els.append(Paragraph(
            "6. Trách nhiệm hỗ trợ thực hiện quyền của chủ thể dữ liệu (Điều 4 Luật 91 & Điều 5 NĐ 356/2025): Bên B cung cấp công cụ tự phục vụ trên nền tảng SaaS và phối hợp kỹ thuật kịp thời để Bên A thực hiện đầy đủ quyền xem, chỉnh sửa, cung cấp, hạn chế xử lý, rút đồng ý và xóa dữ liệu cá nhân đúng các mốc luật định tại Điều 5 Nghị định 356/2025/NĐ-CP (phản hồi thủ tục trong 02 ngày làm việc; cung cấp/chỉnh sửa trong 10 ngày; hạn chế/rút đồng ý trong 15–20 ngày; xóa dữ liệu trong 20 ngày hoặc tối đa 30 ngày khi phối hợp bên xử lý)."
        ))

        notify_hrs = safe_int(data_sec.get("incidentNotifyHoursBToA"), 24)
        els.append(Paragraph(
            f"7. Trách nhiệm thông báo và phối hợp ứng phó vi phạm / sự cố dữ liệu: Khi phát hiện hành vi vi phạm quy định bảo vệ dữ liệu cá nhân hoặc sự cố an ninh mạng ảnh hưởng đến dữ liệu trên Tenant Bên A, Bên B phải thông báo khẩn cấp cho Bên A chậm nhất trong vòng {notify_hrs:02d} giờ kể từ thời điểm phát hiện, cung cấp đầy đủ nhật ký, phạm vi ảnh hưởng và phối hợp khắc phục để Bên A kịp thời nộp Thông báo theo Mẫu số 08 cho Cục A05 – Bộ Công an và thông báo cho chủ thể dữ liệu liên quan trong thời hạn tối đa 72 (bảy mươi hai) giờ theo Điều 23 Luật 91/2025/QH15 và Điều 28–29 Nghị định 356/2025/NĐ-CP."
        ))
        els.append(Paragraph(
            f"8. Thời hạn lưu trữ, xuất dữ liệu và xóa hủy không thể khôi phục khi chấm dứt: Bên B chỉ lưu trữ dữ liệu cá nhân trong suốt Thời hạn thuê bao, thời gian bảo toàn khi tạm khóa ({retention_days:02d} ngày) và Thời gian xuất dữ liệu ({export_days:02d} ngày). Trong vòng {del_days:02d} ngày làm việc kể từ ngày kết thúc Thời gian xuất dữ liệu hoặc ngay khi nhận yêu cầu xóa bằng văn bản của Bên A, Bên B xóa vĩnh viễn không thể khôi phục mọi bản sao thuộc phạm vi quản lý và cấp Biên bản xác nhận xóa dữ liệu theo Phụ lục C (trừ trường hợp pháp luật có quy định bắt buộc lưu giữ khác)."
        ))
        els.append(SignatureBlock(
            left_role="ĐẠI DIỆN BÊN A", left_sub="(Bên kiểm soát dữ liệu — Ký, ghi rõ họ tên & đóng dấu)", left_name=rep_a_name,
            right_role="ĐẠI DIỆN BÊN B", right_sub="(Bên xử lý dữ liệu — Ký, ghi rõ họ tên & đóng dấu)", right_name=rep_b_name,
        ))
    else:
        els.append(Paragraph("THỎA THUẬN BẢO MẬT THÔNG TIN VÀ QUẢN TRỊ DỮ LIỆU SAAS", align="center", bold=True, size_pt=13, space_after=1, keep_next=True))
        els.append(Paragraph("(KHÔNG PHÁT SINH XỬ LÝ DỮ LIỆU CÁ NHÂN)", align="center", bold=True, size_pt=12, space_after=2, keep_next=True))
        els.append(Paragraph(
            f"(Đính kèm Hợp đồng số {contract_no}; tuân thủ Luật Dữ liệu số 60/2024/QH15, Nghị định số 165/2025/NĐ-CP và Luật An ninh mạng số 116/2025/QH15)",
            align="center", italic=True, size_pt=11.5, space_after=8,
        ))
        els.append(Paragraph(
            "1. Xác nhận phạm vi dữ liệu phi cá nhân: Hai Bên thống nhất và xác nhận rằng trong phạm vi Hợp đồng này, Dịch vụ SaaS chỉ lưu trữ và xử lý dữ liệu kỹ thuật, dữ liệu vận hành/kinh doanh phi cá nhân và KHÔNG thu thập, lưu trữ hay xử lý dữ liệu cá nhân theo định nghĩa tại Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15."
        ))
        els.append(Paragraph(
            "2. Quyền sở hữu và quản trị dữ liệu: Căn cứ Luật Dữ liệu số 60/2024/QH15 và Nghị định số 165/2025/NĐ-CP, toàn bộ cơ sở dữ liệu và dữ liệu nghiệp vụ tạo lập trên Tenant thuộc quyền sở hữu, quản trị duy nhất của Bên A. Bên B tuyệt đối không được sao chép, khai thác thương mại, cung cấp cho bên thứ ba hoặc sử dụng dữ liệu của Bên A để huấn luyện mô hình Trí tuệ nhân tạo (AI) dùng chung."
        ))
        els.append(Paragraph(
            f"3. Cách ly đa khách hàng và bảo mật thông tin: Bên B áp dụng đầy đủ các biện pháp cách ly Tenant, mã hóa TLS 1.3/AES-256, phân quyền RBAC/MFA, tường lửa WAF và Backup RPO/RTO tại Điều 10 và Phụ lục B; duy trì nghĩa vụ bảo mật NDA trong {nda_yrs:02d} năm kể từ ngày Hợp đồng chấm dứt."
        ))
        els.append(Paragraph(
            f"4. Xuất dữ liệu và xóa hủy khi chấm dứt: Khi chấm dứt Hợp đồng, Bên A được quyền xuất trọn bộ dữ liệu định dạng mở trong {export_days:02d} ngày và Bên B xóa bỏ hoàn toàn, không thể khôi phục trong vòng {del_days:02d} ngày làm việc sau đó kèm Văn bản xác nhận theo Phụ lục C."
        ))
        els.append(Paragraph(
            "5. Điều khoản kích hoạt tự động DPA nếu phát sinh dữ liệu cá nhân sau này: Trường hợp trong quá trình sử dụng thực tế sau này Bên A đưa dữ liệu cá nhân (hồ sơ nhân sự, khách hàng cá nhân, dữ liệu định danh) vào Dịch vụ SaaS, hai Bên bắt buộc ký Phụ lục Thỏa thuận xử lý dữ liệu cá nhân (DPA) đầy đủ theo Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 và Nghị định số 356/2025/NĐ-CP trước khi đưa dữ liệu cá nhân thật lên hệ thống."
        ))
        els.append(SignatureBlock(
            left_role="ĐẠI DIỆN BÊN A", left_sub=sig_note_a, left_name=rep_a_name,
            right_role="ĐẠI DIỆN BÊN B", right_sub=sig_note_b, right_name=rep_b_name,
        ))

    return els, fin


# ---------------------------------------------------------------------------
# HTML Renderer (A4 Decree 30/2020/NĐ-CP)
# ---------------------------------------------------------------------------

def _html_esc(text: str) -> str:
    escaped = html.escape(text, quote=True)
    escaped = escaped.replace("\n", "<br />")
    return PLACEHOLDER_RE.sub(lambda m: f'<span class="placeholder-warn">{m.group(0)}</span>', escaped)


def render_html(elements: list[DocElement], profile: dict[str, Any]) -> str:
    meta = profile.get("contractMeta") or {}
    title_str = f"{meta.get('contractTitle', 'HỢP ĐỒNG CUNG CẤP DỊCH VỤ PHẦN MỀM (SAAS)')} — {meta.get('serviceName', '')}".strip(" —")
    body_parts: list[str] = []

    for el in elements:
        if isinstance(el, DocHeader):
            body_parts.append(
                '<div class="motto-block">'
                '<div class="motto-top">CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM</div>'
                '<div><span class="motto-sub">Độc lập – Tự do – Hạnh phúc</span></div>'
                '<div class="motto-sep">----- o0o -----</div>'
                "</div>"
                f'<div class="doc-title">{_html_esc(el.title)}</div>'
                f'<div class="doc-subtitle">{_html_esc(el.subtitle)}</div>'
                f'<div class="doc-no">Số: {_html_esc(el.contract_no)}</div>'
            )
        elif isinstance(el, Heading):
            if el.level == 1:
                body_parts.append(f'<h1 class="app-title">{_html_esc(el.text)}</h1>')
            elif el.level == 2:
                body_parts.append(f'<h2 class="article-title">{_html_esc(el.text)}</h2>')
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
                body_parts.append(f'<p class="bullet-item">• <strong>{_html_esc(el.lead)}:</strong> {_html_esc(el.text)}</p>')
            else:
                body_parts.append(f'<p class="bullet-item">• {_html_esc(el.text)}</p>')
        elif isinstance(el, TableBlock):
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
            tbl_cls = "data-table compact-table" if el.compact else "data-table"
            body_parts.append(
                f'<table class="{tbl_cls}">'
                f"<thead><tr>{ths}</tr></thead>"
                f"<tbody>{''.join(row_htmls)}</tbody>"
                "</table>"
            )
        elif isinstance(el, SignatureBlock):
            note_style = f' style="margin-bottom:{el.sign_space_pt}pt;"' if el.sign_space_pt != 56 else ""
            body_parts.append(
                '<table class="sign-table"><tr>'
                f'<td><div class="sign-role">{_html_esc(el.left_role)}</div>'
                f'<div class="sign-note"{note_style}>{_html_esc(el.left_sub)}</div>'
                f'<div class="sign-name">{_html_esc(el.left_name)}</div></td>'
                f'<td><div class="sign-role">{_html_esc(el.right_role)}</div>'
                f'<div class="sign-note"{note_style}>{_html_esc(el.right_sub)}</div>'
                f'<div class="sign-name">{_html_esc(el.right_name)}</div></td>'
                "</tr></table>"
            )
        elif isinstance(el, PageBreak):
            body_parts.append('<div class="page-break"></div>')

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <title>{html.escape(title_str, quote=True)}</title>
  <style>
    @page {{
      size: A4 portrait;
      margin: 20mm 15mm 20mm 30mm;
      @bottom-right {{
        content: "Trang " counter(page) " / " counter(pages);
        font-family: "Times New Roman", serif;
        font-size: 10.5pt;
        color: #444;
      }}
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 0;
      font-family: "Times New Roman", "Liberation Serif", Times, serif;
      font-size: 13pt;
      line-height: 1.42;
      color: #000;
      background: #eceff1;
    }}
    .draft-banner {{
      background: #fff8e1;
      border-bottom: 2px solid #f59e0b;
      color: #78350f;
      padding: 9px 16px;
      font-family: Arial, sans-serif;
      font-size: 12px;
      text-align: center;
    }}
    .page {{
      width: 210mm;
      min-height: 297mm;
      margin: 16px auto;
      padding: 20mm 15mm 20mm 30mm;
      background: #fff;
      box-shadow: 0 2px 12px rgba(0, 0, 0, 0.12);
    }}
    @media print {{
      body {{ background: #fff; }}
      .draft-banner {{ display: none !important; }}
      .page {{ width: auto; min-height: auto; margin: 0; padding: 0; box-shadow: none; }}
      .page-break {{ page-break-before: always; break-before: page; border: 0; margin: 0; height: 0; }}
    }}
    .page-break {{
      border-top: 2px dashed #cbd5e1;
      margin: 22pt 0;
    }}
    .motto-block {{ text-align: center; margin-bottom: 12pt; }}
    .motto-top {{ font-size: 12.5pt; font-weight: bold; text-transform: uppercase; }}
    .motto-sub {{
      display: inline-block;
      font-size: 13pt;
      font-weight: bold;
      border-bottom: 1px solid #000;
      padding-bottom: 2pt;
    }}
    .motto-sep {{ font-size: 11.5pt; margin-top: 4pt; letter-spacing: 1px; }}
    .doc-title {{ text-align: center; font-size: 15pt; font-weight: bold; text-transform: uppercase; margin: 8pt 0 3pt 0; }}
    .doc-subtitle {{ text-align: center; font-size: 12.5pt; font-style: italic; margin: 0 0 4pt 0; }}
    .doc-no {{ text-align: center; font-size: 12.5pt; font-weight: bold; margin: 0 0 12pt 0; }}
    h1.app-title {{ text-align: center; font-size: 14pt; font-weight: bold; text-transform: uppercase; margin: 4pt 0 4pt 0; page-break-after: avoid; }}
    h2.article-title {{ font-size: 13pt; font-weight: bold; text-transform: uppercase; margin: 11pt 0 5pt 0; page-break-after: avoid; }}
    h3.sub-title {{ font-size: 13pt; font-weight: bold; margin: 9pt 0 4pt 0; page-break-after: avoid; }}
    p {{ margin: 0 0 5pt 0; }}
    p.align-justify {{ text-align: justify; }}
    p.align-left {{ text-align: left; }}
    p.align-center {{ text-align: center; }}
    p.align-right {{ text-align: right; }}
    p.indent {{ text-indent: 10mm; }}
    p.bold {{ font-weight: bold; }}
    p.italic {{ font-style: italic; }}
    p.keep-next {{ page-break-after: avoid; }}
    p.bullet-item {{ margin: 0 0 4pt 14pt; text-indent: -8pt; text-align: justify; }}
    table.data-table {{ width: 100%; border-collapse: collapse; margin: 6pt 0 8pt 0; font-size: 11.5pt; line-height: 1.35; }}
    table.compact-table {{ font-size: 10.5pt; line-height: 1.28; margin: 4pt 0 5pt 0; }}
    table.data-table thead {{ display: table-header-group; }}
    table.data-table tr {{ page-break-inside: avoid; break-inside: avoid; }}
    table.data-table th, table.data-table td {{ border: 1px solid #444; padding: 4pt 5.5pt; vertical-align: top; }}
    table.compact-table th, table.compact-table td {{ padding: 2.5pt 4.5pt; }}
    table.data-table th {{ background: #efefef; font-weight: bold; }}
    table.data-table tr.banner-row td {{ background: #f1f5f9; font-weight: bold; text-align: left; }}
    table.data-table tr.row-bold td {{ font-weight: bold; }}
    table.data-table tr.row-shaded td {{ background: #f3f4f6; }}
    table.sign-table {{ width: 100%; border-collapse: collapse; margin-top: 16pt; page-break-inside: avoid; break-inside: avoid; }}
    table.sign-table td {{ width: 50%; vertical-align: top; text-align: center; padding: 4pt 8pt; }}
    .sign-role {{ font-weight: bold; text-transform: uppercase; font-size: 12.5pt; }}
    .sign-note {{ font-style: italic; font-size: 11pt; margin-bottom: 56pt; }}
    .sign-name {{ font-weight: bold; font-size: 12.5pt; }}
    .placeholder-warn {{ background: #fef08a; color: #991b1b; font-weight: bold; padding: 0 2px; }}
  </style>
</head>
<body>
  <div class="draft-banner">
    HỢP ĐỒNG CUNG CẤP DỊCH VỤ PHẦN MỀM (SAAS) CHUẨN PHÁP LUẬT VIỆT NAM 2026 (THỂ THỨC A4 NGHỊ ĐỊNH 30/2020/NĐ-CP).
    Rà soát mọi ô tô vàng (nếu có) trước khi in PDF (Ctrl+P &rarr; A4, Lề mặc định, tắt Header/Footer trình duyệt).
  </div>
  <div class="page">
    {"".join(body_parts)}
  </div>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Pure Python Standard Library Native OOXML (.docx) Generator
# ---------------------------------------------------------------------------

_W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_DOC_CONTENT_WIDTH_TWIPS = 9355  # A4 11906 - left 1701 (30mm) - right 850 (15mm)


def _xml_runs_for_text(text: str, bold: bool = False, italic: bool = False, size_pt: float = 13, underline: bool = False, color: str | None = None) -> str:
    """Split text into OOXML runs, highlighting any [CẦN ĐIỀN - ...] in yellow and honoring newlines."""
    sz = int(round(size_pt * 2))

    def make_run(seg: str, is_ph: bool) -> str:
        rpr = ['<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman"/>']
        rpr.append(f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>')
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
    for m in PLACEHOLDER_RE.finditer(text):
        if m.start() > pos:
            runs.append(make_run(text[pos:m.start()], False))
        runs.append(make_run(m.group(0), True))
        pos = m.end()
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
    keep_lines: bool = False,
    line_mult: int = 276,
) -> str:
    jc_map = {"justify": "both", "both": "both", "left": "left", "center": "center", "right": "right"}
    jc = jc_map.get(align, "both")
    ppr = [
        f'<w:spacing w:before="{int(round(space_before_pt * 20))}" w:after="{int(round(space_after_pt * 20))}" w:line="{line_mult}" w:lineRule="auto"/>',
        f'<w:jc w:val="{jc}"/>',
    ]
    if keep_next:
        ppr.append("<w:keepNext/>")
    if keep_lines:
        ppr.append("<w:keepLines/>")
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

    for el in elements:
        if isinstance(el, DocHeader):
            blocks.append(_xml_p(_xml_runs_for_text("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", bold=True, size_pt=12.5), align="center", space_after_pt=1))
            blocks.append(_xml_p(_xml_runs_for_text("Độc lập – Tự do – Hạnh phúc", bold=True, size_pt=13, underline=True), align="center", space_after_pt=2))
            blocks.append(_xml_p(_xml_runs_for_text("----- o0o -----", size_pt=11.5), align="center", space_after_pt=8))
            blocks.append(_xml_p(_xml_runs_for_text(el.title, bold=True, size_pt=14.5), align="center", space_after_pt=3, keep_next=True))
            blocks.append(_xml_p(_xml_runs_for_text(el.subtitle, italic=True, size_pt=12.5), align="center", space_after_pt=3, keep_next=True))
            blocks.append(_xml_p(_xml_runs_for_text(f"Số: {el.contract_no}", bold=True, size_pt=12.5), align="center", space_after_pt=10))
        elif isinstance(el, Heading):
            if el.level == 1:
                blocks.append(_xml_p(_xml_runs_for_text(el.text, bold=True, size_pt=14), align="center", space_before_pt=2, space_after_pt=3, keep_next=True))
            elif el.level == 2:
                blocks.append(_xml_p(_xml_runs_for_text(el.text, bold=True, size_pt=13), align="left", space_before_pt=10, space_after_pt=4, keep_next=True))
            else:
                blocks.append(_xml_p(_xml_runs_for_text(el.text, bold=True, size_pt=13), align="left", space_before_pt=8, space_after_pt=3, keep_next=True))
        elif isinstance(el, Paragraph):
            blocks.append(_xml_p(
                _xml_runs_for_text(el.text, bold=el.bold, italic=el.italic, size_pt=el.size_pt),
                align=el.align,
                space_before_pt=el.space_before,
                space_after_pt=el.space_after,
                first_line_twips=567 if el.indent else 0,
                keep_next=el.keep_next,
            ))
        elif isinstance(el, Bullet):
            if el.lead:
                runs = (
                    _xml_runs_for_text("• ", bold=False, size_pt=13)
                    + _xml_runs_for_text(f"{el.lead}: ", bold=True, size_pt=13)
                    + _xml_runs_for_text(el.text, bold=False, size_pt=13)
                )
            else:
                runs = _xml_runs_for_text(f"• {el.text}", bold=False, size_pt=13)
            blocks.append(_xml_p(runs, align="justify", space_after_pt=3.5, indent_left_twips=360, hanging_twips=180))
        elif isinstance(el, TableBlock):
            col_twips = _compute_col_twips(el.col_widths_pct)
            grid_xml = "".join(f'<w:gridCol w:w="{w}"/>' for w in col_twips)
            pad_v = 38 if el.compact else 70
            t_sz = 10.5 if el.compact else 11.5
            t_line = 235 if el.compact else 252
            cell_mar = f'<w:tblCellMar><w:top w:w="{pad_v}" w:type="dxa"/><w:left w:w="100" w:type="dxa"/><w:bottom w:w="{pad_v}" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar>'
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
                    p_xml = _xml_p(_xml_runs_for_text(el.banner_rows[r_idx], bold=True, size_pt=t_sz), align="left", space_after_pt=0, keep_next=True, line_mult=t_line)
                    cell = (
                        "<w:tc><w:tcPr>"
                        f'<w:tcW w:w="{_DOC_CONTENT_WIDTH_TWIPS}" w:type="dxa"/>'
                        f'<w:gridSpan w:val="{len(el.headers)}"/>'
                        '<w:shd w:val="clear" w:color="auto" w:fill="F1F5F9"/>'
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
                            f"{span_xml}"
                            f"{fill_xml}"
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
            if not el.compact:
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
                p1 = _xml_p(_xml_runs_for_text(role, bold=True, size_pt=12.5), align="center", space_before_pt=6 if el.sign_space_pt < 50 else 10, space_after_pt=2)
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
        elif isinstance(el, PageBreak):
            blocks.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')

    return "".join(blocks)


def write_docx(out_path: Path, elements: list[DocElement], profile: dict[str, Any]) -> None:
    meta = profile.get("contractMeta") or {}
    running_header = f"{meta.get('contractTitle', 'Hợp đồng dịch vụ SaaS')} – {meta.get('serviceName', '')}".strip(" –")
    body_xml = _render_docx_body_xml(elements)

    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>
  <Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>
  <Override PartName="/word/header2.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>
  <Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>
</Types>
"""

    root_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>
"""

    doc_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>
  <Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header2.xml"/>
  <Relationship Id="rId5" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>
</Relationships>
"""

    styles_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="{_W_NS}">
  <w:docDefaults>
    <w:rPrDefault>
      <w:rPr>
        <w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman"/>
        <w:sz w:val="26"/><w:szCs w:val="26"/>
        <w:lang w:val="vi-VN"/>
      </w:rPr>
    </w:rPrDefault>
    <w:pPrDefault>
      <w:pPr>
        <w:spacing w:after="100" w:line="276" w:lineRule="auto"/>
      </w:pPr>
    </w:pPrDefault>
  </w:docDefaults>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
    <w:name w:val="Normal"/>
    <w:qFormat/>
  </w:style>
</w:styles>
"""

    settings_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:settings xmlns:w="{_W_NS}">
  <w:defaultTabStop w:val="720"/>
  <w:updateFields w:val="true"/>
</w:settings>
"""

    header1_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:hdr xmlns:w="{_W_NS}">
  <w:p>
    <w:pPr>
      <w:pBdr><w:bottom w:val="single" w:sz="4" w:space="3" w:color="CCCCCC"/></w:pBdr>
      <w:jc w:val="right"/>
    </w:pPr>
    {_xml_runs_for_text(running_header, italic=True, size_pt=9.5, color="555555")}
  </w:p>
</w:hdr>
"""

    header2_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:hdr xmlns:w="{_W_NS}">
  <w:p/>
</w:hdr>
"""

    footer1_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:ftr xmlns:w="{_W_NS}">
  <w:p>
    <w:pPr>
      <w:pBdr><w:top w:val="single" w:sz="4" w:space="3" w:color="CCCCCC"/></w:pBdr>
      <w:jc w:val="right"/>
    </w:pPr>
    <w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/><w:sz w:val="20"/><w:color w:val="555555"/></w:rPr><w:t xml:space="preserve">Trang </w:t></w:r>
    <w:r><w:fldChar w:fldCharType="begin"/></w:r>
    <w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>
    <w:r><w:fldChar w:fldCharType="separate"/></w:r>
    <w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/><w:sz w:val="20"/><w:color w:val="555555"/></w:rPr><w:t>1</w:t></w:r>
    <w:r><w:fldChar w:fldCharType="end"/></w:r>
    <w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/><w:sz w:val="20"/><w:color w:val="555555"/></w:rPr><w:t xml:space="preserve"> / </w:t></w:r>
    <w:r><w:fldChar w:fldCharType="begin"/></w:r>
    <w:r><w:instrText xml:space="preserve"> NUMPAGES </w:instrText></w:r>
    <w:r><w:fldChar w:fldCharType="separate"/></w:r>
    <w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/><w:sz w:val="20"/><w:color w:val="555555"/></w:rPr><w:t>1</w:t></w:r>
    <w:r><w:fldChar w:fldCharType="end"/></w:r>
  </w:p>
</w:ftr>
"""

    document_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="{_W_NS}" xmlns:r="{_R_NS}">
  <w:body>
    {body_xml}
    <w:sectPr>
      <w:headerReference w:type="default" r:id="rId3"/>
      <w:headerReference w:type="first" r:id="rId4"/>
      <w:footerReference w:type="default" r:id="rId5"/>
      <w:footerReference w:type="first" r:id="rId5"/>
      <w:pgSz w:w="11906" w:h="16838"/>
      <w:pgMar w:top="1134" w:right="850" w:bottom="1134" w:left="1701" w:header="567" w:footer="567" w:gutter="0"/>
      <w:titlePg/>
    </w:sectPr>
  </w:body>
</w:document>
"""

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
        description="Render complete Vietnamese SaaS / Software Licensing Contract (17 Articles + Appendices A/B/C/D) to A4 HTML and native .docx."
    )
    parser.add_argument("--profile", required=True, help="Path to saas-profile.json")
    parser.add_argument("--out", required=True, help="Output directory")
    parser.add_argument(
        "--format",
        choices=["html", "docx", "both"],
        default="both",
        help="Output format: html, docx, or both (default: both)",
    )
    parser.add_argument(
        "--basename",
        default="00-hop-dong-cap-quyen-saas-tron-bo",
        help="Output file basename without extension",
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

    elements, fin = build_document_ir(profile)

    if args.format in ("html", "both"):
        html_path = out_dir / f"{args.basename}.html"
        html_str = render_html(elements, profile)
        html_path.write_text(html_str, encoding="utf-8")
        print(f"[OK] Rendered A4 HTML: {html_path}")

    if args.format in ("docx", "both"):
        docx_path = out_dir / f"{args.basename}.docx"
        write_docx(docx_path, elements, profile)
        print(f"[OK] Rendered native DOCX: {docx_path}")

    print(
        f"[SUMMARY] SaaS ({fin['termMonths']} th): {fmt_vnd(fin['saasTermPre'])} VNĐ | "
        f"Onboarding: {fmt_vnd(fin['onbPre'])} VNĐ | "
        f"Add-ons: {fmt_vnd(fin['addonTermPre'])} VNĐ | "
        f"VAT: {fmt_vnd(fin['totalVat'])} VNĐ | "
        f"Tổng kỳ đầu: {fmt_vnd(fin['grandTotal'])} VNĐ ({fin['grandTotalWords']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
