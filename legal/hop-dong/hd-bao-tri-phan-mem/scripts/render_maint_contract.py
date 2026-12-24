#!/usr/bin/env python3
"""
Render complete Vietnamese Software Maintenance, Operations & Technical Support
(SLA Retainer) Contract (16 Articles + Appendix A System Inventory, Maintenance
Checklist & VAT-Separated Pricing, Appendix B SLA Matrix P1-P4, Escalation &
Backup RPO/RTO, Appendix C Periodic Acceptance Minute & CR Hour-Bank
Reconciliation optimized to 1 A4 page, Appendix D Maintenance Confidentiality &
Personal Data Processing Agreement — DPA) from `maint-profile.json` (v2026.1)
into BOTH:
  1. Print-ready A4 HTML compliant with Decree No. 30/2020/NĐ-CP; AND
  2. Native editable Microsoft Word (.docx) using pure Python 3.10+ stdlib
     (zipfile + OOXML XML, zero third-party dependencies).

Shared IR guarantees 100% content parity between HTML and DOCX outputs.
Automatic arithmetic reconciliation + exact Vietnamese currency-to-words.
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
# Formatting & Financial Calculation Helpers
# ---------------------------------------------------------------------------

CYCLE_LABELS_VI = {
    "monthly": "Tháng",
    "quarterly": "Quý",
    "semiannual": "06 tháng",
    "annual": "Năm",
}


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


def _item_amount(item: dict[str, Any]) -> int:
    amt = safe_int(item.get("amountVnd"), 0)
    if amt > 0:
        return amt
    qty = safe_float(item.get("qty"), 1.0)
    unit_p = safe_int(item.get("unitPriceVnd"), 0)
    return int(round(qty * unit_p))


def compute_financials(profile: dict[str, Any]) -> dict[str, Any]:
    pricing = profile.get("pricingAndPayment") or {}
    maint_items = pricing.get("maintenanceItems") or []
    infra_items = pricing.get("infrastructureRenewalItems") or []
    default_sw_exempt = bool(pricing.get("softwareMaintenanceVatExempt", True))

    maint_rows: list[dict[str, Any]] = []
    maint_subtotal = 0
    maint_vat = 0
    maint_rates_seen: set[float] = set()

    for it in maint_items:
        amt = _item_amount(it)
        exempt = bool(it.get("vatExempt", default_sw_exempt))
        rate = 0.0 if exempt else safe_float(it.get("vatRatePercent"), 0.0)
        vat_amt = int(round(amt * rate / 100.0))
        maint_subtotal += amt
        maint_vat += vat_amt
        if amt > 0 and not exempt:
            maint_rates_seen.add(rate)
        maint_rows.append({
            **it,
            "computedAmount": amt,
            "effectiveVatExempt": exempt,
            "effectiveVatRate": rate,
            "computedVat": vat_amt,
            "computedTotal": amt + vat_amt,
        })

    infra_rows: list[dict[str, Any]] = []
    infra_subtotal = 0
    infra_vat = 0
    infra_rates_seen: set[float] = set()
    has_infra_8 = False
    has_infra_10 = False

    for it in infra_items:
        amt = _item_amount(it)
        exempt = bool(it.get("vatExempt", False))
        rate = 0.0 if exempt else safe_float(it.get("vatRatePercent"), 8.0)
        vat_amt = int(round(amt * rate / 100.0))
        infra_subtotal += amt
        infra_vat += vat_amt
        if amt > 0:
            if not exempt:
                infra_rates_seen.add(rate)
                if abs(rate - 8.0) < 1e-6:
                    has_infra_8 = True
                if abs(rate - 10.0) < 1e-6:
                    has_infra_10 = True
        infra_rows.append({
            **it,
            "computedAmount": amt,
            "effectiveVatExempt": exempt,
            "effectiveVatRate": rate,
            "computedVat": vat_amt,
            "computedTotal": amt + vat_amt,
        })

    total_pre_tax = maint_subtotal + infra_subtotal
    total_vat = maint_vat + infra_vat
    grand_total = total_pre_tax + total_vat

    # Periodic billing breakdown (exact integer reconciliation)
    periods = max(1, safe_int(pricing.get("billingPeriodsCount"), 4))
    cycle_key = str(pricing.get("billingCycle") or "quarterly").lower()
    cycle_label = CYCLE_LABELS_VI.get(cycle_key, "Kỳ")
    infra_mode = str(pricing.get("infraBillingMode") or "upfront_once").lower()

    maint_total_incl = maint_subtotal + maint_vat
    infra_total_incl = infra_subtotal + infra_vat

    period_schedule: list[dict[str, Any]] = []
    run_maint_pre = 0
    run_maint_vat = 0
    run_infra_pre = 0
    run_infra_vat = 0

    for idx in range(periods):
        is_last = idx == periods - 1
        if is_last:
            m_pre = maint_subtotal - run_maint_pre
            m_vat = maint_vat - run_maint_vat
        else:
            m_pre = int(round(maint_subtotal / periods))
            m_vat = int(round(maint_vat / periods))
        run_maint_pre += m_pre
        run_maint_vat += m_vat

        if infra_subtotal == 0:
            i_pre = 0
            i_vat = 0
        elif infra_mode == "split_per_cycle":
            if is_last:
                i_pre = infra_subtotal - run_infra_pre
                i_vat = infra_vat - run_infra_vat
            else:
                i_pre = int(round(infra_subtotal / periods))
                i_vat = int(round(infra_vat / periods))
            run_infra_pre += i_pre
            run_infra_vat += i_vat
        else:
            # upfront_once: full annual infra renewal billed in Period 1
            if idx == 0:
                i_pre = infra_subtotal
                i_vat = infra_vat
                run_infra_pre = i_pre
                run_infra_vat = i_vat
            else:
                i_pre = 0
                i_vat = 0

        p_pre = m_pre + i_pre
        p_vat = m_vat + i_vat
        p_tot = p_pre + p_vat
        period_schedule.append({
            "periodIndex": idx + 1,
            "label": f"Kỳ {idx + 1} ({cycle_label} {idx + 1})" if periods > 1 else f"Kỳ duy nhất ({cycle_label})",
            "maintPreTax": m_pre,
            "maintVat": m_vat,
            "infraPreTax": i_pre,
            "infraVat": i_vat,
            "periodPreTax": p_pre,
            "periodVat": p_vat,
            "periodTotal": p_tot,
        })

    return {
        "maintRows": maint_rows,
        "infraRows": infra_rows,
        "maintSubtotal": maint_subtotal,
        "maintVat": maint_vat,
        "maintTotal": maint_total_incl,
        "maintRatesSeen": sorted(maint_rates_seen),
        "infraSubtotal": infra_subtotal,
        "infraVat": infra_vat,
        "infraTotal": infra_total_incl,
        "infraRatesSeen": sorted(infra_rates_seen),
        "hasInfra8": has_infra_8,
        "hasInfra10": has_infra_10,
        "totalPreTax": total_pre_tax,
        "totalVat": total_vat,
        "grandTotal": grand_total,
        "totalPreTaxWords": vnd_to_vietnamese_words(total_pre_tax),
        "grandTotalWords": vnd_to_vietnamese_words(grand_total),
        "billingPeriodsCount": periods,
        "billingCycleLabel": cycle_label,
        "infraBillingMode": infra_mode,
        "periodSchedule": period_schedule,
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
    space_before: float = 0
    space_after: float = 5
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
            "Nghị định số 73/2019/NĐ-CP ngày 05/09/2019 (được sửa đổi, bổ sung bởi Nghị định số 82/2024/NĐ-CP ngày 10/07/2024) quy định quản lý đầu tư ứng dụng công nghệ thông tin sử dụng nguồn vốn ngân sách nhà nước;"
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
    if fin["hasInfra8"]:
        vat_clause += (
            "Nghị quyết số 204/2025/QH15 ngày 17/06/2025 của Quốc hội và Nghị định số 174/2025/NĐ-CP ngày 30/06/2025 quy định chính sách giảm thuế giá trị gia tăng (hiệu lực đến hết ngày 31/12/2026); "
        )
    if fin["hasInfra10"]:
        vat_clause += (
            "Luật Viễn thông số 24/2023/QH15 ngày 24/11/2023 (phân loại dịch vụ trung tâm dữ liệu, điện toán đám mây); "
        )
    vat_clause += (
        "Nghị định số 123/2020/NĐ-CP ngày 19/10/2020 (được sửa đổi, bổ sung bởi Nghị định số 70/2025/NĐ-CP ngày 20/03/2025) và Thông tư số 32/2025/TT-BTC ngày 31/05/2025 của Bộ Tài chính quy định về hóa đơn, chứng từ;"
    )
    lines.append(vat_clause)

    if forum == "viac":
        lines.append("Căn cứ Luật Trọng tài thương mại số 54/2010/QH12 ngày 17/06/2010;")
    else:
        lines.append("Căn cứ Bộ luật Tố tụng dân sự số 92/2015/QH13 ngày 25/11/2015;")

    orig_ref = str(meta.get("originalContractRef") or "").strip()
    if orig_ref:
        lines.append(f"Căn cứ {orig_ref} và nhu cầu, khả năng của hai Bên,")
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
            f"– Đầu mối phối hợp vận hành: {c_name} | SĐT: {party.get('contactPersonPhone', '')} | Email: {party.get('contactPersonEmail', '')}",
            align="left", space_after=4,
        ))
    return els


# ---------------------------------------------------------------------------
# Build Complete Document IR (16 Main Articles + Appendices A, B, C, D)
# ---------------------------------------------------------------------------

def build_document_ir(profile: dict[str, Any]) -> tuple[list[DocElement], dict[str, Any]]:
    fin = compute_financials(profile)
    meta = profile.get("contractMeta") or {}
    party_a = profile.get("partyA") or {}
    party_b = profile.get("partyB") or {}
    sys_inv = profile.get("systemInventory") or {}
    mscope = profile.get("maintenanceScope") or {}
    cr = profile.get("crHourBank") or {}
    term = profile.get("termAndRenewal") or {}
    pricing = profile.get("pricingAndPayment") or {}
    sla = profile.get("slaAndSupport") or {}
    ip = profile.get("intellectualProperty") or {}
    data_sec = profile.get("dataAndSecurity") or {}
    liab = profile.get("liabilityAndTermination") or {}
    dispute = profile.get("disputeResolution") or {}

    regime = str(meta.get("governingRegime") or "commercial").lower()
    perspective = str(meta.get("perspective") or "balanced").lower()
    contract_no = str(meta.get("contractNo") or "[CẦN ĐIỀN - SỐ HỢP ĐỒNG]")
    contract_title = str(meta.get("contractTitle") or "HỢP ĐỒNG BẢO TRÌ, VẬN HÀNH VÀ HỖ TRỢ KỸ THUẬT PHẦN MỀM").upper()
    system_name = str(meta.get("systemName") or "[CẦN ĐIỀN - TÊN HỆ THỐNG ĐƯỢC BẢO TRÌ]")
    signing_date_vn = fmt_date_vn(meta.get("signingDate"))
    signing_city = str(meta.get("signingCity") or "[CẦN ĐIỀN - ĐỊA DANH KÝ]")

    term_months = safe_int(term.get("termMonths"), 12)
    start_short = fmt_date_short(term.get("startDate"), "[CẦN ĐIỀN - NGÀY BẮT ĐẦU]")
    end_short = fmt_date_short(term.get("endDate"), "[CẦN ĐIỀN - NGÀY KẾT THÚC]")
    subtitle = f"(V/v: Cung cấp dịch vụ bảo trì, vận hành và hỗ trợ kỹ thuật cho {system_name} — Thời hạn {term_months:02d} tháng)"

    rep_a_name = str(party_a.get("name") if str(party_a.get("entityType")).lower() == "individual" else (party_a.get("representativeName") or "[CẦN ĐIỀN]"))
    rep_b_name = str(party_b.get("name") if str(party_b.get("entityType")).lower() == "individual" else (party_b.get("representativeName") or "[CẦN ĐIỀN]"))
    sig_note_a = "(Ký, ghi rõ họ tên)" if str(party_a.get("entityType")).lower() == "individual" else "(Ký, ghi rõ họ tên và đóng dấu / Ký số)"
    sig_note_b = "(Ký, ghi rõ họ tên)" if str(party_b.get("entityType")).lower() == "individual" else "(Ký, ghi rõ họ tên và đóng dấu / Ký số)"

    uses_pii = bool(data_sec.get("usesPersonalData", True))
    residency = str(data_sec.get("dataResidency") or "vietnam_only").lower()
    nda_yrs = safe_int(data_sec.get("ndaSurvivalYears"), 3)
    del_days = safe_int(data_sec.get("dataReturnAndDeletionWorkDays"), 10)
    notify_hrs = safe_int(data_sec.get("incidentNotifyHoursBToA"), 24)

    cr_enabled = bool(cr.get("enabled", True))
    cr_hours = safe_int(cr.get("includedHoursPerCycle"), 0)
    cr_unit = str(cr.get("cycleUnit") or "quý")
    cr_rollover = str(cr.get("rolloverPolicy") or "no_rollover").lower()
    cr_cap_pct = safe_int(cr.get("rolloverCapPercent"), 0)
    cr_overage_rate = safe_int(cr.get("overageHourlyRateVnd"), 0)
    cr_min_inc = safe_int(cr.get("minBillingIncrementMinutes"), 30)
    cr_est_days = safe_int(cr.get("estimationResponseWorkDays"), 3)
    cr_major_h = safe_int(cr.get("majorChangeThresholdHours"), 16)

    acc_cycle_key = str(term.get("acceptanceCycle") or "quarterly").lower()
    acc_cycle_lbl = CYCLE_LABELS_VI.get(acc_cycle_key, "Quý")
    uptime_str = fmt_pct(safe_float(sla.get("uptimeTargetPercent"), 99.5))

    els: list[DocElement] = []

    # ===== HEADER & PREAMBLE =====
    els.append(DocHeader(title=contract_title, subtitle=subtitle, contract_no=contract_no))

    for basis in build_legal_basis_lines(profile, fin):
        els.append(Paragraph(basis, italic=True, indent=True, space_after=3))

    els.append(Paragraph(
        f"Hôm nay, {signing_date_vn}, tại {signing_city}, chúng tôi gồm:",
        indent=True, space_before=6, space_after=4,
    ))

    els.extend(render_party_elements(party_a, "BÊN A – BÊN SỬ DỤNG DỊCH VỤ / CHỦ SỞ HỮU HỆ THỐNG"))
    els.extend(render_party_elements(party_b, "BÊN B – BÊN CUNG CẤP DỊCH VỤ BẢO TRÌ VÀ VẬN HÀNH PHẦN MỀM"))

    els.append(Paragraph(
        "Sau khi bàn bạc và thống nhất, hai Bên cùng ký kết Hợp đồng bảo trì, vận hành và hỗ trợ kỹ thuật phần mềm này (sau đây gọi tắt là “Hợp đồng”) với các điều khoản và điều kiện sau đây:",
        indent=True, space_before=6, space_after=6,
    ))

    # ===== ĐIỀU 1: GIẢI THÍCH TỪ NGỮ =====
    els.append(Heading(2, "ĐIỀU 1. GIẢI THÍCH TỪ NGỮ"))
    mods_in_scope = sys_inv.get("modulesInScope") or []
    platforms_str = ", ".join(str(x) for x in (sys_inv.get("platformTypes") or [])) or "[CẦN ĐIỀN - NỀN TẢNG HỆ THỐNG]"
    art1_items: list[str] = [
        f"“Hệ thống được bảo trì” (sau đây gọi tắt là “Hệ thống”) là {system_name} vận hành trên nền tảng {platforms_str}, gồm {len(mods_in_scope):02d} phân hệ thuộc phạm vi bảo trì mô tả chi tiết tại Phụ lục A.",
        "“Bảo trì khắc phục” (Corrective Maintenance) là hoạt động tiếp nhận, chẩn đoán nguyên nhân gốc (Root Cause Analysis) và sửa chữa các lỗi mã nguồn, lỗi chức năng hoặc lỗi cấu hình ứng dụng phát sinh trong quá trình vận hành Hệ thống.",
        "“Bảo trì phòng ngừa” (Preventive Maintenance) là hoạt động kiểm tra định kỳ, giám sát trạng thái sẵn sàng (Uptime) và tài nguyên máy chủ, rà soát nhật ký lỗi, tối ưu hóa cơ sở dữ liệu, kiểm tra tính toàn vẹn sao lưu và cập nhật bản vá bảo mật nhằm ngăn ngừa sự cố trước khi xảy ra.",
        "“Bảo trì thích ứng” (Adaptive Maintenance) là hoạt động hiệu chỉnh nhẹ để Hệ thống duy trì tương thích ổn định với các bản cập nhật nhỏ của trình duyệt web phổ biến, hệ điều hành máy chủ và hướng dẫn kỹ thuật cho nhân sự đầu mối vận hành của Bên A.",
        "“Gói giờ công nâng cấp nhỏ” (CR Hour-Bank) là định mức giờ công kỹ thuật được phân bổ định kỳ trong Hợp đồng (nếu áp dụng tại Điều 3) để thực hiện các yêu cầu tinh chỉnh báo cáo, bổ sung trường thông tin nhỏ hoặc hỗ trợ trích xuất dữ liệu không làm thay đổi kiến trúc tổng thể Hệ thống.",
        "“Sự cố” (Incident) là bất kỳ sự kiện gián đoạn ngoài kế hoạch hoặc suy giảm chất lượng vận hành nào của Hệ thống, được phân thành 04 cấp độ nghiêm trọng P1 (Khẩn cấp), P2 (Nghiêm trọng), P3 (Trung bình) và P4 (Thấp) tại Phụ lục B.",
        "“Cam kết Mức độ Dịch vụ” (Service Level Agreement – SLA) là các chỉ tiêu định lượng bắt buộc về thời gian phản hồi, thời gian cung cấp phương án tạm thời (Workaround), thời gian khắc phục triệt để và tỷ lệ sẵn sàng (Uptime) của Hệ thống quy định tại Điều 6 và Phụ lục B.",
        "“Thời gian ngừng hệ thống dự kiến” (Planned Maintenance Window) là khung giờ bảo trì định kỳ hoặc nâng cấp bản vá đã được hai Bên thống nhất hoặc Bên B thông báo trước đúng hạn quy định tại Điều 6 và không bị tính vào thời gian gián đoạn (Downtime) khi đánh giá SLA.",
        "“Ngày làm việc” và “Giờ hành chính” là các ngày từ Thứ Hai đến Thứ Sáu hằng tuần (theo khung giờ ghi tại Phụ lục B), không bao gồm Thứ Bảy, Chủ Nhật và các ngày nghỉ lễ, tết theo Bộ luật Lao động Việt Nam.",
    ]
    if uses_pii:
        art1_items.append(
            "“Dữ liệu cá nhân”, “Chủ thể dữ liệu”, “Bên kiểm soát dữ liệu cá nhân” và “Bên xử lý dữ liệu cá nhân” được hiểu theo quy định của Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 và Nghị định số 356/2025/NĐ-CP."
        )
    art1_items.append(
        "“Dữ liệu”, “An ninh dữ liệu” và “An ninh mạng” được hiểu theo quy định tại Luật Dữ liệu số 60/2024/QH15, Nghị định số 165/2025/NĐ-CP và Luật An ninh mạng số 116/2025/QH15."
    )
    for idx_1, body_1 in enumerate(art1_items, start=1):
        els.append(Paragraph(f"1.{idx_1}. {body_1}"))

    # ===== ĐIỀU 2: PHẠM VI DỊCH VỤ BẢO TRÌ, VẬN HÀNH & HỖ TRỢ KỸ THUẬT =====
    els.append(Heading(2, "ĐIỀU 2. PHẠM VI DỊCH VỤ BẢO TRÌ, VẬN HÀNH VÀ HỖ TRỢ KỸ THUẬT"))
    els.append(Paragraph(
        f"2.1. Đối tượng bảo trì: Bên B cung cấp dịch vụ bảo trì, vận hành ứng dụng và hỗ trợ kỹ thuật cho {system_name} (chi tiết thông số, địa chỉ vận hành và {len(mods_in_scope):02d} phân hệ tại Phụ lục A)."
    ))
    els.append(Paragraph("2.2. Các nhóm dịch vụ bảo trì định kỳ nằm trong phạm vi gói cơ bản:"))
    for svc in (mscope.get("correctiveServices") or ["Khắc phục lỗi mã nguồn và sự cố gián đoạn vận hành."]):
        els.append(Bullet("Bảo trì khắc phục (Corrective)", str(svc)))
    for svc in (mscope.get("preventiveServices") or ["Giám sát Uptime, kiểm tra sao lưu và vá lỗi bảo mật định kỳ."]):
        els.append(Bullet("Bảo trì phòng ngừa (Preventive)", str(svc)))
    for svc in (mscope.get("adaptiveServices") or ["Điều chỉnh tương thích nhẹ và hỗ trợ người dùng đầu mối."]):
        els.append(Bullet("Bảo trì thích ứng & Hỗ trợ đầu mối", str(svc)))

    if fin["infraRows"]:
        els.append(Paragraph(
            "2.3. Phạm vi Quản trị gia hạn hạ tầng tách riêng (Năm thứ 2 trở đi): Theo yêu cầu ủy thác của Bên A, Bên B hỗ trợ quản trị, gia hạn và cấu hình các hạng mục hạ tầng được bóc tách thành nhóm riêng tại Phụ lục A (chi phí và thuế GTGT tính riêng theo Điều 5):"
        ))
        for it in fin["infraRows"]:
            els.append(Bullet(str(it.get("name", "[CẦN ĐIỀN]")), str(it.get("description", ""))))
    else:
        els.append(Paragraph(
            "2.3. Hạ tầng vận hành: Bên A trực tiếp sở hữu, duy trì và thanh toán chi phí gia hạn tên miền, máy chủ Cloud/VPS, chứng thư số và dịch vụ bên thứ ba với nhà cung cấp hạ tầng; Bên B thực hiện bảo trì trên phần ứng dụng và phối hợp kỹ thuật trong phạm vi quyền truy cập được Bên A cấp."
        ))

    boundary_extra = (
        " Trong trường hợp có nghi ngờ về phân loại giữa lỗi kỹ thuật và yêu cầu mới, hai Bên căn cứ Tài liệu đặc tả SRS hoặc trạng thái hệ thống đã nghiệm thu tại thời điểm bắt đầu Hợp đồng này."
        if perspective != "client_favorable"
        else " Đối với các cập nhật bảo mật bắt buộc của hệ điều hành, trình duyệt hoặc thư viện phụ thuộc ở phiên bản nhỏ và vừa không làm thay đổi kiến trúc, Bên B có trách nhiệm thực hiện trong phạm vi bảo trì trọn gói mà không thu thêm phí."
    )
    els.append(Paragraph(
        "2.4. Ranh giới phân định giữa Bảo trì trong gói và Phát triển tính năng mới ngoài gói: "
        "Phí bảo trì định kỳ tại Hợp đồng này CHỈ bao gồm các hoạt động Bảo trì khắc phục, Bảo trì phòng ngừa, Bảo trì thích ứng nhẹ theo danh mục Phụ lục A và Gói giờ công nâng cấp nhỏ quy định tại Điều 3 (nếu có). "
        "Mọi yêu cầu xây dựng phân hệ mới, bổ sung luồng nghiệp vụ mới chưa tồn tại trên Hệ thống, thiết kế lại tổng thể giao diện (UI/UX Redesign), chuyển đổi kiến trúc công nghệ hoặc tích hợp hệ thống bên thứ ba mới đều thuộc diện Phát triển tính năng mới NGOÀI GÓI và phải được thực hiện theo Quy trình Yêu cầu thay đổi ngoài gói (CR) tại Điều 11."
        + boundary_extra
    ))

    # ===== ĐIỀU 3: GÓI GIỜ CÔNG NÂNG CẤP NHỎ (CR HOUR-BANK) =====
    els.append(Heading(2, "ĐIỀU 3. GÓI GIỜ CÔNG NÂNG CẤP NHỎ (CR HOUR-BANK)"))
    if cr_enabled:
        els.append(Paragraph(
            f"3.1. Định mức gói giờ công: Trong phạm vi Hợp đồng, Bên B phân bổ cho Bên A định mức {cr_hours:02d} giờ công kỹ thuật mỗi {cr_unit} (CR Hour-Bank) để thực hiện các yêu cầu nâng cấp nhỏ, tinh chỉnh báo cáo hoặc hỗ trợ dữ liệu không phải là lỗi phần mềm. Các công việc khắc phục lỗi (Corrective) và kiểm tra định kỳ (Preventive) tại Điều 2 KHÔNG bị trừ vào gói giờ công này."
        ))
        els.append(Paragraph("3.2. Danh mục tác vụ hợp lệ được khấu trừ vào Gói giờ công CR:"))
        for task in (cr.get("eligibleMinorTasks") or ["Tinh chỉnh biểu mẫu báo cáo, bổ sung trường thông tin nhỏ và hỗ trợ trích xuất dữ liệu."]):
            els.append(Bullet("", str(task)))

        if cr_rollover == "rollover_next_cycle_cap":
            rollover_desc = (
                f"Số giờ công chưa sử dụng hết trong một {cr_unit} được phép cộng dồn sang {cr_unit} kế tiếp tối đa bằng {cr_cap_pct}% định mức của một {cr_unit} (tối đa {int(round(cr_hours * cr_cap_pct / 100.0))} giờ); phần giờ vượt quá trần cộng dồn hoặc chưa sử dụng hết sau kỳ kế tiếp sẽ tự động hết hiệu lực và không quy đổi thành tiền mặt. Toàn bộ giờ công còn dư sẽ hết hiệu lực khi Hợp đồng kết thúc."
            )
        elif cr_rollover == "rollover_within_term":
            rollover_desc = (
                f"Số giờ công chưa sử dụng hết trong một {cr_unit} được phép cộng dồn sử dụng trong suốt thời hạn {term_months:02d} tháng của Hợp đồng; phần giờ chưa sử dụng khi hết thời hạn Hợp đồng sẽ hết hiệu lực và không hoàn lại bằng tiền mặt (trừ khi hai Bên thỏa thuận chuyển tiếp khi ký gia hạn)."
            )
        else:
            rollover_desc = (
                f"Gói giờ công được tính theo từng {cr_unit} độc lập và KHÔNG cộng dồn sang {cr_unit} tiếp theo (no rollover), không quy đổi hoặc khấu trừ hoàn tiền đối với số giờ Bên A không sử dụng hết trong {cr_unit}."
            )
        els.append(Paragraph(f"3.3. Cơ chế cộng dồn và hết hạn giờ công (Rollover): {rollover_desc}"))

        ov_vat_text = (
            "thuộc diện không chịu thuế GTGT (KCT) theo Khoản 21 Điều 5 Luật Thuế GTGT số 48/2024/QH15"
            if bool(cr.get("overageVatExempt", True))
            else f"chưa bao gồm thuế GTGT {fmt_pct(safe_float(cr.get('overageVatRatePercent'), 8))}"
        )
        els.append(Paragraph(
            f"3.4. Đơn giá giờ công vượt gói và quy trình phê duyệt giờ công: Bước tính giờ công tối thiểu là {cr_min_inc:02d} phút cho mỗi yêu cầu đã hoàn thành. "
            f"Trước khi triển khai bất kỳ yêu cầu nâng cấp nhỏ nào, trong vòng {cr_est_days:02d} ngày làm việc kể từ khi nhận yêu cầu hợp lệ, Bên B gửi ước lượng số giờ thực hiện qua cổng Helpdesk/Email để Bên A xác nhận đồng ý trừ giờ. "
            f"Trường hợp tổng số giờ đã sử dụng trong kỳ vượt quá định mức gói (cộng phần giờ cộng dồn hợp lệ nếu có), phần giờ vượt gói được tính theo đơn giá {fmt_vnd(cr_overage_rate)} VNĐ/giờ ({ov_vat_text}) và chỉ thực hiện khi Bên A phê duyệt bằng văn bản/email; khoản phí vượt gói được đối soát trên Biên bản nghiệm thu định kỳ (Phụ lục C). "
            f"Đối với yêu cầu đơn lẻ có khối lượng ước tính vượt quá {cr_major_h:02d} giờ công, hai Bên tách lập Phụ lục CR riêng theo Điều 11."
        ))
    else:
        ov_note = (
            f"đơn giá tham chiếu {fmt_vnd(cr_overage_rate)} VNĐ/giờ (KCT GTGT đối với dịch vụ phần mềm)"
            if cr_overage_rate > 0
            else "báo giá chi tiết được hai Bên thống nhất bằng văn bản trước khi thực hiện"
        )
        els.append(Paragraph(
            f"3.1. Hợp đồng này không bao gồm gói giờ công nâng cấp nhỏ định kỳ (CR Hour-Bank = 0 giờ). Mọi yêu cầu tinh chỉnh báo cáo, bổ sung trường thông tin nhỏ hoặc nâng cấp tính năng ngoài phạm vi bảo trì tại Điều 2 sẽ được Bên B đánh giá khối lượng trong vòng {cr_est_days:02d} ngày làm việc và áp dụng theo {ov_note} (quy trình CR tại Điều 11)."
        ))

    # ===== ĐIỀU 4: THỜI HẠN HỢP ĐỒNG, NGHIỆM THU ĐỊNH KỲ & CƠ CHẾ GIA HẠN =====
    els.append(Heading(2, "ĐIỀU 4. THỜI HẠN HỢP ĐỒNG, NGHIỆM THU ĐỊNH KỲ VÀ CƠ CHẾ GIA HẠN"))
    els.append(Paragraph(
        f"4.1. Thời hạn thực hiện dịch vụ: Thời hạn Hợp đồng là {term_months:02d} tháng, bắt đầu từ ngày {start_short} đến hết ngày {end_short}."
    ))
    rep_days = safe_int(term.get("reportDueWorkDaysAfterCycle"), 5)
    rev_days = safe_int(term.get("acceptanceReviewWorkDays"), 5)
    deemed_ok = bool(term.get("deemedAcceptanceEnabled", True)) and perspective != "client_favorable"
    deemed_sentence = (
        f" Trường hợp hết thời hạn {rev_days:02d} ngày làm việc kể từ ngày nhận đủ Báo cáo bảo trì và dự thảo Biên bản mà Bên A không gửi ý kiến phản hồi hoặc khiếu nại bằng văn bản mà không có lý do chính đáng, công tác bảo trì của kỳ đó mặc nhiên được coi là đã nghiệm thu (Deemed Acceptance) làm căn cứ xuất hóa đơn và thanh toán."
        if deemed_ok
        else f" Công tác bảo trì của mỗi kỳ chỉ được coi là hoàn thành nghiệm thu khi đại diện có thẩm quyền của hai Bên ký Biên bản nghiệm thu bảo trì định kỳ theo mẫu tại Phụ lục C."
    )
    els.append(Paragraph(
        f"4.2. Nghiệm thu bảo trì định kỳ (theo {acc_cycle_lbl}): Trong vòng {rep_days:02d} ngày làm việc sau khi kết thúc mỗi {acc_cycle_lbl}, Bên B gửi Bên A Báo cáo bảo trì định kỳ (thống kê danh sách Ticket sự cố, tỷ lệ Uptime/SLA, kết quả kiểm tra sao lưu/vá lỗi và Bảng đối soát gói giờ công CR) kèm dự thảo Biên bản nghiệm thu theo mẫu tại Phụ lục C. "
        f"Trong vòng {rev_days:02d} ngày làm việc kể từ ngày nhận báo cáo, Bên A rà soát, đối chiếu chỉ số SLA/giờ công CR và ký Biên bản nghiệm thu.{deemed_sentence}"
    ))
    renew_mech = str(term.get("renewalMechanism") or "written_agreement").lower()
    renew_days = safe_int(term.get("renewalNoticeDays"), 30)
    price_cap = safe_int(term.get("priceAdjustmentCapPercent"), 10)
    if renew_mech == "auto_renew_with_notice":
        els.append(Paragraph(
            f"4.3. Cơ chế gia hạn Hợp đồng: Trước ngày hết hạn Hợp đồng tối thiểu {renew_days:02d} ngày, nếu không Bên nào gửi thông báo bằng văn bản về việc chấm dứt hoặc thay đổi điều khoản thì Hợp đồng được tự động gia hạn thêm từng giai đoạn {term_months:02d} tháng tiếp theo với cùng điều kiện (mức điều chỉnh phí bảo trì cho năm gia hạn nếu có không vượt quá {price_cap}% so với năm liền trước và phải được thông báo trước tối thiểu {renew_days:02d} ngày)."
        ))
    else:
        els.append(Paragraph(
            f"4.3. Cơ chế gia hạn Hợp đồng: Hợp đồng không tự động gia hạn. Trước ngày hết hạn tối thiểu {renew_days:02d} ngày, hai Bên trao đổi đánh giá chất lượng dịch vụ và ký Phụ lục gia hạn hoặc Hợp đồng bảo trì mới bằng văn bản nếu có nhu cầu tiếp tục hợp tác; mức điều chỉnh đơn giá bảo trì cho kỳ gia hạn (nếu phạm vi Hệ thống giữ nguyên) dự kiến không vượt quá {price_cap}% so với đơn giá hiện tại."
        ))

    # ===== ĐIỀU 5: PHÍ BẢO TRÌ, BÓC TÁCH THUẾ GTGT 2026 & THANH TOÁN =====
    els.append(Heading(2, "ĐIỀU 5. PHÍ BẢO TRÌ, BÓC TÁCH THUẾ GTGT VÀ PHƯƠNG THỨC THANH TOÁN"))
    els.append(Paragraph(
        f"5.1. Tổng giá trị Hợp đồng ({term_months:02d} tháng): Giá trị Hợp đồng được bóc tách minh bạch giữa Dịch vụ bảo trì phần mềm (không chịu thuế GTGT) và các hạng mục gia hạn hạ tầng tách riêng (nếu có) như sau:"
    ))

    sum_rows: list[list[str]] = []
    sum_bold: set[int] = set()
    sum_shaded: set[int] = set()
    sum_colspan: dict[int, list[tuple[int, str, str]]] = {}
    stt = 1
    for it in fin["maintRows"]:
        vat_lbl = "KCT" if it["effectiveVatExempt"] else fmt_pct(it["effectiveVatRate"])
        sum_rows.append([
            str(stt),
            str(it.get("name", "[CẦN ĐIỀN]")),
            vat_lbl,
            fmt_vnd(it["computedAmount"]),
            fmt_vnd(it["computedVat"]),
            fmt_vnd(it["computedTotal"]),
        ])
        stt += 1
    if not fin["maintRows"]:
        sum_rows.append(["1", "[CẦN ĐIỀN - HẠNG MỤC PHÍ BẢO TRÌ PHẦN MỀM]", "KCT", "0", "0", "0"])

    r_m = len(sum_rows)
    sum_rows.append(["", "Cộng Phần I – Dịch vụ Bảo trì Phần mềm & Gói giờ công CR", "", fmt_vnd(fin["maintSubtotal"]), fmt_vnd(fin["maintVat"]), fmt_vnd(fin["maintTotal"])])
    sum_colspan[r_m] = [
        (3, "Cộng Phần I – Dịch vụ Bảo trì Phần mềm & Gói giờ công CR (KCT GTGT)", "left"),
        (1, fmt_vnd(fin["maintSubtotal"]), "right"),
        (1, fmt_vnd(fin["maintVat"]), "right"),
        (1, fmt_vnd(fin["maintTotal"]), "right"),
    ]
    sum_bold.add(r_m)
    sum_shaded.add(r_m)

    if fin["infraRows"]:
        for it in fin["infraRows"]:
            vat_lbl = "KCT" if it["effectiveVatExempt"] else fmt_pct(it["effectiveVatRate"])
            sum_rows.append([
                str(stt),
                str(it.get("name", "[CẦN ĐIỀN]")),
                vat_lbl,
                fmt_vnd(it["computedAmount"]),
                fmt_vnd(it["computedVat"]),
                fmt_vnd(it["computedTotal"]),
            ])
            stt += 1
        r_i = len(sum_rows)
        sum_rows.append(["", "Cộng Phần II – Quản trị Gia hạn Hạ tầng tách riêng", "", fmt_vnd(fin["infraSubtotal"]), fmt_vnd(fin["infraVat"]), fmt_vnd(fin["infraTotal"])])
        sum_colspan[r_i] = [
            (3, "Cộng Phần II – Quản trị Gia hạn Hạ tầng tách riêng", "left"),
            (1, fmt_vnd(fin["infraSubtotal"]), "right"),
            (1, fmt_vnd(fin["infraVat"]), "right"),
            (1, fmt_vnd(fin["infraTotal"]), "right"),
        ]
        sum_bold.add(r_i)
        sum_shaded.add(r_i)

    r_g = len(sum_rows)
    sum_rows.append(["", "TỔNG GIÁ TRỊ HỢP ĐỒNG (VNĐ)", "", fmt_vnd(fin["totalPreTax"]), fmt_vnd(fin["totalVat"]), fmt_vnd(fin["grandTotal"])])
    sum_colspan[r_g] = [
        (3, "TỔNG CỘNG GIÁ TRỊ HỢP ĐỒNG (VNĐ)", "left"),
        (1, fmt_vnd(fin["totalPreTax"]), "right"),
        (1, fmt_vnd(fin["totalVat"]), "right"),
        (1, fmt_vnd(fin["grandTotal"]), "right"),
    ]
    sum_bold.add(r_g)
    sum_shaded.add(r_g)

    els.append(TableBlock(
        headers=["STT", "Hạng mục dịch vụ", "Thuế suất", "Trước thuế (VNĐ)", "Thuế GTGT (VNĐ)", "Thành tiền (VNĐ)"],
        rows=sum_rows,
        col_widths_pct=[6, 40, 10, 15, 13, 16],
        alignments=["center", "left", "center", "right", "right", "right"],
        bold_rows=sum_bold,
        shaded_rows=sum_shaded,
        colspan_rows=sum_colspan,
    ))
    els.append(Paragraph(
        f"Bằng chữ: {fin['grandTotalWords']} (trong đó giá trị trước thuế là {fmt_vnd(fin['totalPreTax'])} VNĐ — {fin['totalPreTaxWords']}; tổng thuế GTGT là {fmt_vnd(fin['totalVat'])} VNĐ).",
        italic=True, space_before=3, space_after=5,
    ))

    vat_note = str(pricing.get("vatSeparationNote") or "").strip()
    els.append(Paragraph(f"5.2. Quy định bóc tách Thuế GTGT và Hóa đơn điện tử: {vat_note}"))

    pay_timing = str(pricing.get("paymentTiming") or "postpaid").lower()
    pay_due = safe_int(pricing.get("paymentDueWorkDays"), 7)
    timing_txt = (
        f"thanh toán trước đầu mỗi {fin['billingCycleLabel']} trong vòng {pay_due:02d} ngày làm việc kể từ ngày nhận Đề nghị thanh toán và hóa đơn điện tử hợp lệ"
        if pay_timing == "prepaid"
        else f"thanh toán sau khi kết thúc mỗi {fin['billingCycleLabel']} trong vòng {pay_due:02d} ngày làm việc kể từ ngày hai Bên ký Biên bản nghiệm thu bảo trì định kỳ (Phụ lục C) và Bên A nhận đủ hóa đơn điện tử hợp lệ"
    )
    sched_note = str(pricing.get("paymentScheduleNote") or "").strip()
    els.append(Paragraph(
        f"5.3. Chu kỳ, phương thức thanh toán và đối soát kỳ: {pricing.get('paymentMethod', 'Chuyển khoản ngân hàng bằng VNĐ.')} "
        f"Phí Hợp đồng được chia thành {fin['billingPeriodsCount']:02d} kỳ ({fin['billingCycleLabel']}), áp dụng hình thức {timing_txt}. "
        + (sched_note if sched_note else f"Bảng phân bổ chi tiết từng kỳ được quy định tại Mục 3 Phụ lục A; mọi khoản phí giờ công CR vượt gói (nếu có) và giảm trừ phí SLA (nếu có) được đối soát trực tiếp trên Biên bản nghiệm thu của kỳ tương ứng.")
    ))

    grace_d = safe_int(pricing.get("latePaymentGraceWorkDays"), 7)
    susp_d = safe_int(pricing.get("suspensionAfterLateWorkDays"), 15)
    custom_interest = str(pricing.get("latePaymentInterestRule") or "").strip()
    if custom_interest:
        interest_body = custom_interest
    elif regime in ("commercial", "public_budget"):
        interest_body = (
            f"Trường hợp Bên A chậm thanh toán quá {grace_d:02d} ngày làm việc so với thời hạn quy định mà không có lý do chính đáng, "
            "Bên B có quyền yêu cầu trả tiền lãi trên số tiền chậm trả theo mức lãi suất nợ quá hạn trung bình trên thị trường của ít nhất 03 (ba) ngân hàng thương mại tại địa phương tại thời điểm thanh toán theo Điều 306 Luật Thương mại số 36/2005/QH11 và Điều 11 Nghị quyết số 01/2019/NQ-HĐTP (không tính lãi trên tiền phạt vi phạm hoặc tiền bồi thường thiệt hại theo Án lệ số 09/2016/AL)."
        )
    else:
        interest_body = (
            f"Trường hợp Bên A chậm thanh toán quá {grace_d:02d} ngày làm việc so với thời hạn quy định mà không có lý do chính đáng, "
            "Bên A phải trả lãi trên số tiền chậm trả tương ứng với thời gian chậm trả theo mức lãi suất 10%/năm (50% mức lãi suất giới hạn tại Khoản 1 Điều 468 Bộ luật Dân sự) căn cứ Điều 357 và Khoản 2 Điều 468 Bộ luật Dân sự số 91/2015/QH13."
        )
    els.append(Paragraph(
        f"5.4. Xử lý chậm thanh toán và quyền tạm dừng dịch vụ: {interest_body} Nếu việc chậm thanh toán kéo dài quá {susp_d:02d} ngày làm việc sau khi Bên B đã gửi thông báo nhắc nợ bằng văn bản, Bên B có quyền tạm dừng cung cấp dịch vụ hỗ trợ bảo trì (không bao gồm hành vi cản trở Bên A vận hành độc lập trên máy chủ của Bên A) cho đến khi nhận đủ khoản thanh toán quá hạn mà không bị coi là vi phạm SLA."
    ))

    # ===== ĐIỀU 6: CAM KẾT SLA, KÊNH TIẾP NHẬN, KHUNG GIỜ & BÁO CÁO ĐỊNH KỲ =====
    els.append(Heading(2, "ĐIỀU 6. CAM KẾT MỨC ĐỘ DỊCH VỤ (SLA), KÊNH TIẾP NHẬN, KHUNG GIỜ VÀ BÁO CÁO ĐỊNH KỲ"))
    sw_type = str(sla.get("supportWindowType") or "8x5_plus_p1_24x7").lower()
    biz_hrs = str(sla.get("businessHoursText") or "08h00 – 17h00, Thứ Hai đến Thứ Sáu")
    if sw_type == "24x7":
        window_desc = f"Hỗ trợ kỹ thuật liên tục 24x7 (24 giờ/ngày, 07 ngày/tuần, kể cả ngày nghỉ, lễ) cho toàn bộ các mức sự cố ưu tiên; giờ hành chính chuẩn của hai Bên là {biz_hrs}."
    elif sw_type == "8x5":
        window_desc = f"Hỗ trợ kỹ thuật trong khung giờ hành chính 8x5 ({biz_hrs}); hỗ trợ ngoài giờ cho sự cố khẩn cấp P1 theo thỏa thuận riêng hoặc nỗ lực hợp lý."
    else:
        window_desc = f"Hỗ trợ kỹ thuật trong khung giờ hành chính 8x5 ({biz_hrs}) đối với các mức sự cố P2, P3, P4 và trực hỗ trợ khẩn cấp 24x7 (kể cả ngoài giờ hành chính, cuối tuần và ngày lễ) riêng đối với sự cố P1 (Khẩn cấp)."
    els.append(Paragraph(f"6.1. Khung giờ hỗ trợ và Mục tiêu Sẵn sàng (Uptime): {window_desc} Bên B cam kết duy trì tỷ lệ sẵn sàng (Uptime) của ứng dụng trên môi trường Production đạt tối thiểu {uptime_str} trong mỗi {acc_cycle_lbl} (không tính thời gian ngừng hệ thống dự kiến và các trường hợp loại trừ tại Điều 11)."))
    els.append(Paragraph(f"6.2. Thời gian bảo trì dự kiến (Planned Maintenance Window): {sla.get('plannedMaintenanceWindow', '')}"))

    ch = sla.get("supportChannels") or {}
    els.append(Paragraph(
        f"6.3. Kênh tiếp nhận sự cố chính thức: Mọi yêu cầu hỗ trợ phải được ghi nhận mã phiếu (Ticket) qua các kênh sau để làm căn cứ tính thời gian SLA: "
        f"(i) Cổng Helpdesk / Ticket: {ch.get('helpdeskPortal', '[CẦN ĐIỀN]')}; "
        f"(ii) Email tiếp nhận sự cố: {ch.get('email', '[CẦN ĐIỀN]')}; "
        f"(iii) Hotline khẩn cấp P1: {ch.get('hotline', '[CẦN ĐIỀN]')} (mọi cuộc gọi Hotline phải được lập Ticket xác nhận ngay sau đó)."
    ))
    els.append(Paragraph(
        "6.4. Ma trận phân loại sự cố P1–P4, Quy trình leo thang và Báo cáo bảo trì định kỳ: Chi tiết thời gian phản hồi ban đầu, thời gian cung cấp giải pháp tạm (Workaround), thời gian khắc phục triệt để cho từng mức P1–P4 và danh bạ leo thang 03 cấp (L1–L2–L3) được quy định bắt buộc tại Phụ lục B. "
        f"Cuối mỗi {acc_cycle_lbl}, Bên B lập và gửi Báo cáo bảo trì định kỳ phản ánh đầy đủ số lượng sự cố theo cấp độ, tỷ lệ đạt SLA, nguyên nhân gốc (RCA) của sự cố P1/P2 (nếu có), kết quả kiểm tra sao lưu/vá lỗ hổng và bảng đối soát gói giờ công CR."
    ))

    # ===== ĐIỀU 7: QUYỀN VÀ NGHĨA VỤ CỦA CÁC BÊN =====
    els.append(Heading(2, "ĐIỀU 7. QUYỀN VÀ NGHĨA VỤ CỦA CÁC BÊN"))
    els.append(Paragraph(
        "7.1. Quyền của Bên A: Yêu cầu Bên B thực hiện đầy đủ công tác bảo trì định kỳ, khắc phục sự cố đúng cam kết SLA và báo cáo minh bạch tại Điều 6 và Phụ lục B; giám sát toàn bộ thao tác truy cập của Bên B qua nhật ký hệ thống (Audit Log); áp dụng mức giảm trừ phí SLA (Service Credit) khi Bên B vi phạm SLA do lỗi chủ quan; yêu cầu thay đổi nhân sự hỗ trợ của Bên B nếu không đáp ứng yêu cầu chuyên môn hoặc vi phạm kỷ luật bảo mật."
    ))
    els.append(Paragraph(
        "7.2. Nghĩa vụ của Bên A (bao gồm quy tắc không tự ý can thiệp trái quy trình): "
        "Cử nhân sự đầu mối kỹ thuật phối hợp với Bên B; cấp quyền truy cập tạm thời kịp thời để Bên B chẩn đoán và khắc phục sự cố (thời gian chờ Bên A cấp quyền không tính vào thời gian SLA của Bên B); thanh toán đầy đủ, đúng hạn; "
        "KHÔNG tự ý hoặc cho phép bên thứ ba không được thông báo trước can thiệp sửa đổi mã nguồn, cấu trúc cơ sở dữ liệu (chạy lệnh SQL sửa dữ liệu trực tiếp trên Production) hoặc thay đổi cấu hình máy chủ trái quy trình quản lý thay đổi (Change Management) — nếu Bên A tự ý can thiệp gây phát sinh lỗi, sự cố đó không thuộc trách nhiệm bảo trì miễn phí và SLA của Bên B."
    ))
    els.append(Paragraph(
        f"7.3. Quyền của Bên B: Nhận thanh toán phí dịch vụ đầy đủ, đúng hạn; được cấp quyền truy cập tạm thời cần thiết để thực hiện nhiệm vụ bảo trì; được miễn trừ trách nhiệm SLA đối với các trường hợp loại trừ tại Điều 11; tạm dừng dịch vụ nếu Bên A chậm thanh toán quá {susp_d:02d} ngày làm việc sau khi đã gửi thông báo nhắc nợ bằng văn bản."
    ))

    sub_policy = str(mscope.get("subcontractingPolicy") or "prior_written_consent").lower()
    if sub_policy == "prohibited":
        sub_text = "Bên B không được chuyển nhượng Hợp đồng hoặc giao thầu phụ cho bên thứ ba thực hiện bất kỳ phần dịch vụ bảo trì nào nếu chưa có chấp thuận trước bằng văn bản của Bên A."
    elif sub_policy == "notify_prior_written":
        sub_text = "Trường hợp Bên B sử dụng chuyên gia hoặc nhà thầu phụ hỗ trợ, Bên B phải thông báo trước bằng văn bản cho Bên A, ký thỏa thuận bảo mật và xử lý dữ liệu tương đương và chịu trách nhiệm 100% trước Bên A về chất lượng, SLA và an toàn thông tin."
    else:
        sub_text = "Bên B chỉ được sử dụng nhà thầu phụ thực hiện một phần dịch vụ bảo trì khi có chấp thuận trước bằng văn bản của Bên A; trong mọi trường hợp Bên B phải ràng buộc nghĩa vụ bảo mật, bảo vệ dữ liệu cá nhân tương đương và chịu trách nhiệm toàn bộ trước Bên A."
    els.append(Paragraph(
        f"7.4. Nghĩa vụ của Bên B, Nguyên tắc truy cập có kiểm soát và Nhà thầu phụ: Bố trí đội ngũ kỹ sư am hiểu kiến trúc Hệ thống, duy trì ổn định kênh hỗ trợ và tuân thủ nghiêm ngặt quy trình quản lý thay đổi (kiểm thử bản vá trên Staging trước khi triển khai Production, trừ trường hợp vá khẩn cấp có sự đồng ý của Bên A). "
        f"Nguyên tắc cấp quyền truy cập: {mscope.get('controlledAccessRule', '')} "
        f"Kiểm soát nhà thầu phụ: {sub_text}"
    ))

    # ===== ĐIỀU 8: QUYỀN SHTT ĐỐI VỚI BẢN VÁ LỖI, MÃ NGUỒN NÂNG CẤP & AI =====
    els.append(Heading(2, "ĐIỀU 8. QUYỀN SỞ HỮU TRÍ TUỆ ĐỐI VỚI BẢN VÁ LỖI, MÃ NGUỒN NÂNG CẤP VÀ CÔNG CỤ AI"))
    els.append(Paragraph(f"8.1. Quyền sở hữu đối với bản vá lỗi và mã nguồn nâng cấp: {ip.get('patchOwnershipRule', '')}"))
    els.append(Paragraph(f"8.2. Tài sản trí tuệ có trước (Background IP) của Bên B: {ip.get('backgroundIpLicenseRule', '')}"))
    oss_list = ", ".join(str(x) for x in (ip.get("openSourceAllowedLicenses") or ["MIT", "Apache-2.0", "BSD"]))
    els.append(Paragraph(
        f"8.3. Kiểm soát mã nguồn mở (Open-Source Software): Khi cập nhật thư viện hoặc phát triển bản vá, Bên B chỉ sử dụng các thư viện mã nguồn mở có giấy phép thông dụng, hợp pháp ({oss_list}) và cập nhật danh mục thư viện phụ thuộc (SBOM) trong báo cáo bảo trì khi có thay đổi. {ip.get('copyleftRestrictionRule', '')}"
    ))
    els.append(Paragraph(f"8.4. Kiểm soát công cụ Trí tuệ nhân tạo (AI) trong sửa lỗi và bảo trì: {ip.get('aiDebuggingToolPolicy', '')}"))
    els.append(Paragraph(
        "8.5. Cam kết không xâm phạm quyền SHTT bên thứ ba: Bên B cam kết mọi bản vá, mã nguồn nâng cấp và cấu hình do Bên B bàn giao không xâm phạm quyền sở hữu trí tuệ của bất kỳ bên thứ ba nào; trường hợp phát sinh khiếu nại do lỗi của Bên B, Bên B chịu trách nhiệm giải quyết bằng chi phí của mình và bồi hoàn thiệt hại trực tiếp, thực tế hợp lý cho Bên A."
    ))

    # ===== ĐIỀU 9: BẢO MẬT (NDA), BẢO VỆ DỮ LIỆU CÁ NHÂN & QUẢN TRỊ DỮ LIỆU =====
    els.append(Heading(2, "ĐIỀU 9. BẢO MẬT THÔNG TIN (NDA), BẢO VỆ DỮ LIỆU CÁ NHÂN VÀ QUẢN TRỊ DỮ LIỆU"))
    els.append(Paragraph(
        f"9.1. Nghĩa vụ bảo mật thông tin (NDA): Mỗi Bên cam kết bảo mật tuyệt đối mọi thông tin kỹ thuật, mã nguồn, cấu trúc cơ sở dữ liệu, nhật ký hệ thống, thông tin khách hàng, tài chính và bí mật kinh doanh của Bên kia tiếp nhận được trong quá trình bảo trì; không tiết lộ cho bên thứ ba nếu chưa có chấp thuận trước bằng văn bản, trừ trường hợp theo yêu cầu hợp pháp của cơ quan nhà nước có thẩm quyền. Nghĩa vụ bảo mật tiếp tục có hiệu lực {nda_yrs:02d} năm sau khi Hợp đồng chấm dứt."
    ))
    if uses_pii:
        els.append(Paragraph(
            "9.2. Tuân thủ pháp luật Bảo vệ dữ liệu cá nhân trong vận hành: Hai Bên tuân thủ nghiêm ngặt Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15, Nghị định số 356/2025/NĐ-CP, Nghị định số 330/2026/NĐ-CP và Thỏa thuận xử lý dữ liệu cá nhân tại Phụ lục D. "
            "Bên A là Bên kiểm soát dữ liệu cá nhân; Bên B chỉ là Bên xử lý dữ liệu cá nhân trong giới hạn các thao tác kỹ thuật được Bên A ủy quyền qua phiếu yêu cầu (Ticket) cụ thể."
        ))
        no_copy_txt = (
            "Tuyệt đối cấm kỹ sư Bên B sao lưu, tải về hoặc lưu giữ bản sao cơ sở dữ liệu vận hành (Production DB) chứa dữ liệu cá nhân thật trên máy tính cá nhân hay thiết bị lưu trữ ngoài tầm kiểm soát của Bên A; mọi hoạt động tái hiện lỗi trên môi trường Staging phải sử dụng dữ liệu ẩn danh hoặc dữ liệu giả lập (Anonymized/Mock Data)."
            if data_sec.get("prohibitLocalProdDbCopyRule", True)
            else "Mọi thao tác sao chép tạm dữ liệu vận hành phục vụ xử lý sự cố đặc biệt phải được Bên A phê duyệt bằng văn bản, mã hóa đầu cuối và xóa bỏ ngay sau khi đóng Ticket."
        )
        els.append(Paragraph(
            f"9.3. Nguyên tắc truy cập tối thiểu theo Ticket và Cấm sao chép cơ sở dữ liệu thật: Quyền truy cập của Bên B vào môi trường Production chỉ được cấp tạm thời theo từng Ticket sự cố/bảo trì với phạm vi tối thiểu cần thiết (Least Privilege) và thu hồi ngay khi hoàn tất. {no_copy_txt}"
        ))
        sens_list = data_sec.get("sensitivePersonalDataCategories") or []
        child_clause = (
            " Do Hệ thống có lưu trữ dữ liệu trẻ em dưới 16 tuổi, hai Bên áp dụng chặt chẽ quy định bảo vệ trẻ em theo Điều 24 Luật 91/2025/QH15."
            if bool(data_sec.get("childrenDataInvolved", False)) else ""
        )
        if sens_list:
            sens_desc = "; ".join(str(x) for x in sens_list)
            els.append(Paragraph(
                f"9.4. Bảo vệ dữ liệu nhạy cảm và vị trí lưu trữ dữ liệu: Đối với nhóm dữ liệu cá nhân nhạy cảm ({sens_desc}), Bên B duy trì các biện pháp bảo vệ tăng cường (mã hóa, RBAC, Audit Log, ẩn danh log).{child_clause}"
            ))
        else:
            els.append(Paragraph(
                f"9.4. Bảo vệ dữ liệu cá nhân cơ bản và kiểm soát nhật ký: Hệ thống không xử lý dữ liệu cá nhân nhạy cảm theo Khoản 1 Điều 4 Nghị định 356/2025/NĐ-CP; Bên B bảo đảm nhật ký ứng dụng (Application Logs) không ghi lộ mật khẩu, mã xác thực hoặc dữ liệu cá nhân ngoài mức cần thiết.{child_clause}"
            ))
        if residency == "cross_border_approved":
            cb = data_sec.get("crossBorderDetails") or {}
            countries = ", ".join(str(x) for x in (cb.get("recipientCountries") or ["[CẦN ĐIỀN]"]))
            services = ", ".join(str(x) for x in (cb.get("services") or ["[CẦN ĐIỀN]"]))
            dtia_resp = _strip_dot(cb.get("dtiaResponsibility") or "[CẦN ĐIỀN - PHÂN ĐỊNH TRÁCH NHIỆM DTIA]")
            els.append(Paragraph(
                f"9.5. Chuyển dữ liệu cá nhân xuyên biên giới có kiểm soát (Điều 20 Luật 91/2025 & Điều 17–18 NĐ 356/2025): Việc vận hành hoặc sao lưu trên dịch vụ đặt tại {countries} ({services}) phải tuân thủ đủ 07 nội dung bắt buộc tại Phụ lục D (Khoản 1 Điều 7 & Điều 17 NĐ 356/2025). Trách nhiệm lập & nộp Hồ sơ DTIA gửi Cục A05 trong 60 ngày: {dtia_resp}. Ngoài phạm vi đã được Bên A chấp thuận bằng văn bản, Bên B tuyệt đối không tự ý chuyển dữ liệu ra nước ngoài."
            ))
        else:
            els.append(Paragraph(
                "9.5. Lưu trữ dữ liệu 100% tại lãnh thổ Việt Nam: Toàn bộ máy chủ vận hành, cơ sở dữ liệu và bản sao lưu của Hệ thống được duy trì 100% tại Trung tâm dữ liệu trong lãnh thổ nước Cộng hòa xã hội chủ nghĩa Việt Nam; Bên B tuyệt đối không tự ý chuyển, sao lưu hoặc xử lý dữ liệu cá nhân của Bên A sang máy chủ/dịch vụ đặt ngoài lãnh thổ Việt Nam (tránh phát sinh chuyển dữ liệu xuyên biên giới trái Điều 20 Luật 91/2025/QH15 & Điều 17–18 NĐ 356/2025/NĐ-CP)."
            ))
        els.append(Paragraph(
            f"9.6. Thông báo sự cố dữ liệu trong {notify_hrs:02d} giờ và Quản trị dữ liệu: Căn cứ Luật Dữ liệu số 60/2024/QH15 và Nghị định số 165/2025/NĐ-CP, toàn bộ dữ liệu trên Hệ thống thuộc quyền sở hữu duy nhất của Bên A; Bên B cấm sử dụng dữ liệu vào mục đích thương mại hoặc huấn luyện AI. "
            f"Khi phát hiện bất kỳ dấu hiệu xâm nhập trái phép, mất mát, mã hóa tống tiền hoặc rò rỉ dữ liệu cá nhân, Bên B phải thông báo khẩn cấp cho Bên A trong vòng tối đa {notify_hrs:02d} giờ kể từ thời điểm phát hiện, đồng thời khoanh vùng, bảo toàn bằng chứng/nhật ký hệ thống và phối hợp khắc phục để Bên A kịp thời nộp Thông báo theo Mẫu số 08 cho Cục A05 – Bộ Công an chậm nhất trong 72 (bảy mươi hai) giờ theo Điều 23 Luật 91/2025/QH15 và Điều 28–29 Nghị định 356/2025/NĐ-CP."
        ))
    else:
        els.append(Paragraph(
            "9.2. Quản trị dữ liệu phi cá nhân: Căn cứ Luật Dữ liệu số 60/2024/QH15 và Nghị định số 165/2025/NĐ-CP, toàn bộ dữ liệu vận hành thuộc quyền sở hữu duy nhất của Bên A. Hai Bên xác nhận Hệ thống không xử lý dữ liệu cá nhân; trường hợp phát sinh dữ liệu cá nhân trong quá trình vận hành sau này, hai Bên bắt buộc ký Phụ lục DPA đầy đủ theo Luật 91/2025/QH15 và Nghị định 356/2025/NĐ-CP."
        ))

    # ===== ĐIỀU 10: AN NINH MẠNG, VÁ LỖ HỔNG ĐỊNH KỲ, SAO LƯU & DIỄN TẬP KHÔI PHỤC =====
    els.append(Heading(2, "ĐIỀU 10. AN NINH MẠNG, VÁ LỖ HỔNG ĐỊNH KỲ, SAO LƯU VÀ DIỄN TẬP KHÔI PHỤC"))
    sec_lvl = str(data_sec.get("infoSystemSecurityLevel") or "Cấp độ 1 hoặc Cấp độ 2 theo quy mô hệ thống (Nghị định 331/2026/NĐ-CP)")
    els.append(Paragraph(
        f"10.1. Bảo đảm an ninh mạng vận hành và vá lỗ hổng định kỳ: Trong suốt thời hạn bảo trì, Bên B tuân thủ Luật An ninh mạng số 116/2025/QH15, Nghị định số 331/2026/NĐ-CP (hệ thống thông tin {sec_lvl}) và Nghị định số 333/2026/NĐ-CP, bảo đảm không cài cắm mã độc/cửa hậu và duy trì đầy đủ các biện pháp bảo mật sau:"
    ))
    for sm in (data_sec.get("securityMeasures") or ["Duy trì HTTPS/TLS, tường lửa, vá lỗ hổng định kỳ và nhật ký truy cập Audit Log."]):
        els.append(Bullet("", str(sm)))
    els.append(Paragraph(
        f"10.2. Sao lưu dự phòng, Mục tiêu RPO/RTO và Diễn tập khôi phục: Bên B duy trì và kiểm tra tính toàn vẹn lịch sao lưu tự động ({_strip_dot(sla.get('backupSchedule', ''))}), bảo đảm chỉ tiêu khôi phục mục tiêu RPO {_strip_dot(sla.get('rpoTarget', '≤ 24 giờ'))} và RTO {_strip_dot(sla.get('rtoTarget', '≤ 04 giờ'))}. "
        f"Hai Bên phối hợp tổ chức diễn tập khôi phục dữ liệu từ bản sao lưu định kỳ với tần suất {_strip_dot(sla.get('drDrillFrequency', '01 lần/quý'))} theo chi tiết tại Phụ lục B để chứng minh khả năng phục hồi thực tế khi xảy ra sự cố nghiêm trọng."
    ))

    # ===== ĐIỀU 11: LOẠI TRỪ BẢO TRÌ MIỄN PHÍ & QUY TRÌNH CR NGOÀI GÓI =====
    els.append(Heading(2, "ĐIỀU 11. CÁC TRƯỜNG HỢP LOẠI TRỪ BẢO TRÌ MIỄN PHÍ VÀ QUY TRÌNH YÊU CẦU NGOÀI GÓI (CR)"))
    els.append(Paragraph(
        "11.1. Các trường hợp loại trừ trách nhiệm bảo trì miễn phí và loại trừ SLA: Bên B không có nghĩa vụ khắc phục miễn phí trong gói bảo trì và không bị tính vi phạm SLA đối với các sự cố hoặc yêu cầu phát sinh từ:"
    ))
    for ex in (mscope.get("exclusions") or ["Phát triển tính năng mới hoặc sự cố do Bên A tự ý sửa mã nguồn/CSDL."]):
        els.append(Bullet("", str(ex)))
    deps = sys_inv.get("thirdPartyDependencies") or []
    if deps:
        els.append(Bullet(
            "Sự cố phụ thuộc dịch vụ bên thứ ba ngoài tầm kiểm soát của Bên B",
            "; ".join(str(d) for d in deps) + " (hoặc sự cố mất điện, đứt cáp quang, sự kiện bất khả kháng).",
        ))
    els.append(Paragraph(
        f"11.2. Quy trình xử lý Yêu cầu ngoài gói (Change Request – CR): Khi Bên A có nhu cầu phát triển tính năng mới, chỉnh sửa lớn vượt ngưỡng {cr_major_h:02d} giờ công hoặc khắc phục sự cố thuộc diện loại trừ tại Khoản 11.1, Bên A gửi yêu cầu bằng văn bản/Ticket. "
        f"Trong vòng {cr_est_days:02d} ngày làm việc, Bên B gửi bản phân tích tác động kỹ thuật, tiến độ và báo giá bổ sung (bóc tách thuế GTGT đúng quy định). Yêu cầu ngoài gói chỉ được thực hiện sau khi hai Bên ký Phụ lục Hợp đồng hoặc Biên bản phê duyệt CR."
    ))

    # ===== ĐIỀU 12: VI PHẠM, PHẠT / GIẢM TRỪ PHÍ SLA & GIỚI HẠN TRÁCH NHIỆM =====
    els.append(Heading(2, "ĐIỀU 12. VI PHẠM HỢP ĐỒNG, PHẠT VI PHẠM / GIẢM TRỪ PHÍ SLA VÀ GIỚI HẠN TRÁCH NHIỆM"))
    pen_cap = fmt_pct(safe_float(liab.get("maxPenaltyCapPercent"), 8))
    sc_cap = fmt_pct(safe_float(sla.get("maxServiceCreditCapPercent"), 8))
    liab_cap = fmt_pct(safe_float(liab.get("liabilityCapPercent"), 100))
    liab_type = str(liab.get("liabilityCapType") or "annual_fee").lower()
    if liab_type == "contract_value":
        liab_base = "tổng giá trị Hợp đồng"
    elif liab_type == "last_12m_paid":
        liab_base = "tổng phí dịch vụ bảo trì mà Bên B đã thực nhận thanh toán trong 12 (mười hai) tháng liền trước thời điểm phát sinh sự kiện gây thiệt hại"
    else:
        liab_base = "tổng phí dịch vụ bảo trì một năm (12 tháng) của Hợp đồng mà Bên B đã thực nhận"
    if perspective == "client_favorable":
        liab_base = "tổng giá trị Hợp đồng"
    carve_outs = "; ".join(_strip_dot(x) for x in (liab.get("liabilityCapCarveOuts") or ["hành vi cố ý", "vi phạm NDA", "xâm phạm SHTT bên thứ ba", "vi phạm nghiêm trọng BVDLCN"]))

    sc_enabled = bool(sla.get("serviceCreditEnabled", True))
    sc_clause = (
        f"Trường hợp Bên B vi phạm cam kết Uptime hoặc thời gian khắc phục sự cố P1 trong kỳ do lỗi chủ quan của Bên B, Bên A được áp dụng mức giảm trừ phí dịch vụ (Service Credit) theo bậc quy định tại Phụ lục B (được cấn trừ trực tiếp vào phí bảo trì của kỳ tương ứng hoặc kỳ liền kề), nhưng tổng mức giảm trừ phí SLA và phạt vi phạm trong một kỳ không vượt quá {sc_cap} giá trị phí dịch vụ bảo trì của kỳ vi phạm"
        if sc_enabled
        else f"Trường hợp một Bên vi phạm nghĩa vụ cơ bản của Hợp đồng do lỗi chủ quan, Bên vi phạm chịu phạt vi phạm tối đa {pen_cap} giá trị phần nghĩa vụ bị vi phạm"
    )

    if regime in ("commercial", "public_budget"):
        els.append(Paragraph(
            "12.1. Nguyên tắc chịu trách nhiệm: Bên nào vi phạm nghĩa vụ theo Hợp đồng phải chịu trách nhiệm khắc phục, phạt vi phạm / giảm trừ phí SLA và bồi thường thiệt hại theo Hợp đồng này, Luật Thương mại số 36/2005/QH11 và Bộ luật Dân sự số 91/2015/QH13."
        ))
        els.append(Paragraph(
            f"12.2. Giảm trừ phí SLA và Phạt vi phạm (Trần ≤ 8% Điều 301 Luật Thương mại): {sc_clause}, bảo đảm tuân thủ đúng mức trần tối đa 8% giá trị phần nghĩa vụ Hợp đồng bị vi phạm theo Điều 301 Luật Thương mại số 36/2005/QH11 (trần phạt vi phạm chung của Hợp đồng là {pen_cap})."
        ))
        vendor_indirect = (
            " Trong mọi trường hợp, trừ các ngoại lệ không áp trần dưới đây, không Bên nào chịu trách nhiệm đối với thiệt hại gián tiếp, mất lợi nhuận dự kiến hoặc mất cơ hội kinh doanh."
            if perspective == "vendor_favorable" else ""
        )
        els.append(Paragraph(
            f"12.3. Bồi thường thiệt hại và Giới hạn trách nhiệm: Bên vi phạm có trách nhiệm bồi thường thiệt hại trực tiếp, thực tế phát sinh cho Bên bị vi phạm theo Điều 302 và Điều 303 Luật Thương mại số 36/2005/QH11. Tổng mức trách nhiệm bồi thường thiệt hại của Bên B theo Hợp đồng này không vượt quá {liab_cap} {liab_base}, trừ trường hợp thiệt hại phát sinh do: {carve_outs}.{vendor_indirect}"
        ))
        els.append(Paragraph(
            "12.4. Mối quan hệ giữa phạt vi phạm và bồi thường thiệt hại: Căn cứ Khoản 2 Điều 307 Luật Thương mại số 36/2005/QH11, do hai Bên có thỏa thuận phạt vi phạm / giảm trừ phí SLA tại Hợp đồng này nên Bên bị vi phạm có quyền áp dụng đồng thời cả chế tài phạt vi phạm và buộc bồi thường thiệt hại thực tế (nếu có)."
        ))
    else:
        # CIVIL REGIME — CRITICAL: Explicitly invoke K3 Điều 418 BLDS 2015!
        els.append(Paragraph(
            "12.1. Nguyên tắc chịu trách nhiệm: Bên nào vi phạm nghĩa vụ theo Hợp đồng phải chịu trách nhiệm khắc phục, phạt vi phạm / giảm trừ phí SLA và bồi thường thiệt hại theo Hợp đồng này và Bộ luật Dân sự số 91/2015/QH13."
        ))
        els.append(Paragraph(
            f"12.2. Giảm trừ phí SLA và Phạt vi phạm: {sc_clause} theo Điều 418 Bộ luật Dân sự số 91/2015/QH13 (mức phạt vi phạm tối đa đối với các vi phạm nghĩa vụ khác là {pen_cap} giá trị phần nghĩa vụ bị vi phạm)."
        ))
        els.append(Paragraph(
            f"12.3. Bồi thường thiệt hại và Giới hạn trách nhiệm: Bên vi phạm phải bồi thường thiệt hại trực tiếp, thực tế phát sinh cho Bên bị vi phạm theo Điều 360 và Điều 419 Bộ luật Dân sự số 91/2015/QH13. Tổng mức trách nhiệm bồi thường của Bên B không vượt quá {liab_cap} {liab_base}, trừ trường hợp thiệt hại phát sinh do: {carve_outs}."
        ))
        els.append(Paragraph(
            "12.4. Thỏa thuận áp dụng đồng thời phạt vi phạm và bồi thường thiệt hại: Căn cứ Khoản 3 Điều 418 Bộ luật Dân sự số 91/2015/QH13, hai Bên thỏa thuận tường minh rằng khi xảy ra vi phạm nghĩa vụ có gây thiệt hại thực tế, Bên vi phạm vừa phải chịu phạt vi phạm / giảm trừ phí SLA theo Khoản 12.2 vừa phải bồi thường thiệt hại thực tế theo Khoản 12.3."
        ))

    # ===== ĐIỀU 13: KHÔNG LÔI KÉO NHÂN SỰ & TUÂN THỦ LIÊM CHÍNH =====
    els.append(Heading(2, "ĐIỀU 13. KHÔNG LÔI KÉO NHÂN SỰ VÀ CAM KẾT TUÂN THỦ LIÊM CHÍNH"))
    ns_months = safe_int(liab.get("nonSolicitationMonths"), 0)
    if ns_months > 0:
        els.append(Paragraph(
            f"13.1. Không lôi kéo nhân sự (Non-solicitation): Trong suốt thời hạn Hợp đồng và trong vòng {ns_months:02d} tháng kể từ ngày Hợp đồng chấm dứt hoặc không gia hạn, mỗi Bên cam kết không trực tiếp hoặc gián tiếp mời chào, lôi kéo, tuyển dụng hoặc ký hợp đồng dịch vụ riêng với bất kỳ kỹ sư vận hành, lập trình viên hoặc đầu mối dự án nào của Bên kia đã trực tiếp tham gia thực hiện Hợp đồng này nếu chưa có văn bản chấp thuận trước của Bên kia (ngoại trừ trường hợp nhân sự tự nguyện nộp hồ sơ qua tin tuyển dụng công khai đại chúng mà không có tác động trước từ Bên còn lại)."
        ))
    else:
        els.append(Paragraph(
            "13.1. Độc lập nhân sự: Các Bên là các chủ thể độc lập; nhân sự thực hiện bảo trì của mỗi Bên chịu sự quản lý lao động trực tiếp của Bên đó, không làm phát sinh quan hệ lao động với Bên kia."
        ))
    els.append(Paragraph(
        "13.2. Cam kết tuân thủ liêm chính và chống hối lộ: Hai Bên cam kết tuân thủ pháp luật về phòng, chống tham nhũng và liêm chính kinh doanh; nghiêm cấm mọi hành vi tặng quà, chi hoa hồng trái pháp luật hoặc tác động thiếu minh bạch tới nhân sự của Bên kia trong quá trình vận hành, nghiệm thu và thanh toán."
    ))

    # ===== ĐIỀU 14: SỰ KIỆN BẤT KHẢ KHÁNG =====
    els.append(Heading(2, "ĐIỀU 14. SỰ KIỆN BẤT KHẢ KHÁNG"))
    fm_not = safe_int(liab.get("forceMajeureNotifyWorkDays"), 5)
    fm_term = safe_int(liab.get("forceMajeureTerminateDays"), 30)
    els.append(Paragraph(
        "14.1. Sự kiện bất khả kháng là sự kiện xảy ra một cách khách quan, không thể lường trước được và không thể khắc phục được mặc dù đã áp dụng mọi biện pháp cần thiết và khả năng cho phép theo Khoản 1 Điều 156 Bộ luật Dân sự số 91/2015/QH13 (bao gồm thiên tai, hỏa hoạn, dịch bệnh, chiến tranh, sự cố hạ tầng mạng viễn thông quốc gia, tấn công mạng diện rộng vượt ngoài khả năng phòng vệ kỹ thuật chuẩn mực hoặc quyết định bắt buộc của cơ quan nhà nước có thẩm quyền)."
    ))
    els.append(Paragraph(
        f"14.2. Bên bị ảnh hưởng bởi sự kiện bất khả kháng phải thông báo bằng văn bản cho Bên kia trong vòng {fm_not:02d} ngày làm việc kể từ ngày xảy ra sự kiện kèm tài liệu chứng minh hợp lệ. Trong thời gian xảy ra bất khả kháng, Bên bị ảnh hưởng được miễn trách nhiệm SLA và phạt vi phạm tương ứng; nếu sự kiện kéo dài liên tục quá {fm_term:02d} ngày, hai Bên có quyền thương lượng điều chỉnh hoặc chấm dứt Hợp đồng mà không bị phạt vi phạm."
    ))

    # ===== ĐIỀU 15: CHẤM DỨT, BÀN GIAO CHUYỂN TIẾP (HANDOVER), THU HỒI QUYỀN & SURVIVAL =====
    els.append(Heading(2, "ĐIỀU 15. CHẤM DỨT HỢP ĐỒNG, BÀN GIAO CHUYỂN TIẾP, THU HỒI QUYỀN TRUY CẬP VÀ XÓA DỮ LIỆU"))
    cure_d = safe_int(liab.get("terminationCureDays"), 15)
    conv_d = safe_int(liab.get("terminationForConvenienceNoticeDays"), 0)
    ho_days = safe_int(liab.get("handoverTransitionDays"), 15)
    conv_clause = (
        f"; hoặc (vi) Một Bên thông báo bằng văn bản chấm dứt Hợp đồng trước hạn vì lý do thuận tiện trước tối thiểu {conv_d:02d} ngày, kèm nghĩa vụ hoàn tất đối chiếu thanh toán phần dịch vụ thực tế đã cung cấp và chi phí gia hạn hạ tầng thực tế đã thanh toán cho nhà cung cấp bên thứ ba (nếu có)"
        if conv_d > 0 else ""
    )
    els.append(Paragraph(
        f"15.1. Các trường hợp chấm dứt Hợp đồng: Hợp đồng chấm dứt khi xảy ra một trong các trường hợp: (i) Hết thời hạn Hợp đồng mà hai Bên không gia hạn; (ii) Hai Bên thỏa thuận chấm dứt bằng văn bản; (iii) Một Bên vi phạm nghiêm trọng nghĩa vụ Hợp đồng (chậm thanh toán nghiêm trọng, vi phạm SLA nghiêm trọng kéo dài, vi phạm bảo mật/BVDLCN) và không khắc phục trong vòng {cure_d:02d} ngày kể từ ngày nhận thông báo bằng văn bản của Bên kia; (iv) Một Bên bị giải thể, phá sản hoặc chấm dứt hoạt động; (v) Sự kiện bất khả kháng kéo dài theo Điều 14{conv_clause}."
    ))
    els.append(Paragraph(
        f"15.2. Bàn giao chuyển tiếp (Handover & Knowledge Transfer): Trong thời hạn {ho_days:02d} ngày trước ngày Hợp đồng hết hạn hoặc kể từ ngày phát sinh thông báo chấm dứt trước hạn, Bên B có trách nhiệm phối hợp đầy đủ với Bên A (hoặc đơn vị bảo trì kế nhiệm do Bên A chỉ định) để thực hiện bàn giao chuyển tiếp liền mạch, không gây gián đoạn vận hành Hệ thống, gồm tối thiểu các hạng mục sau:"
    ))
    for hdlv in (liab.get("handoverDeliverables") or ["Mã nguồn bản vá mới nhất, tài liệu vận hành Runbook, lịch sử sự cố và biên bản xóa dữ liệu."]):
        els.append(Bullet("", str(hdlv)))
    els.append(Paragraph(
        f"15.3. Thu hồi quyền truy cập, xóa bỏ bản sao dữ liệu và quyết toán: Ngay tại thời điểm hoàn tất bàn giao chuyển tiếp hoặc chấm dứt dịch vụ, Bên A thu hồi 100% tài khoản quản trị, quyền truy cập VPN/máy chủ và kho mã nguồn đã cấp cho Bên B. Trong vòng {del_days:02d} ngày làm việc kể từ ngày chấm dứt Hợp đồng, Bên B hoàn trả mọi tài liệu và xóa bỏ hoàn toàn, không thể khôi phục mọi bản sao tạm thời dữ liệu, nhật ký hoặc mã nguồn của Bên A thuộc phạm vi quản lý của Bên B kèm văn bản xác nhận (Phụ lục D). Hai Bên lập Biên bản thanh lý và quyết toán đầy đủ phí dịch vụ bảo trì theo tỷ lệ thời gian thực tế đã cung cấp (pro-rata), giờ công CR vượt gói (nếu có), giảm trừ SLA (nếu có) và chi phí gia hạn hạ tầng thực tế."
    ))
    els.append(Paragraph(
        "15.4. Hiệu lực tồn tại sau chấm dứt (Survival): Các quy định về Quyền sở hữu trí tuệ đối với bản vá và mã nguồn nâng cấp (Điều 8), Bảo mật thông tin, Bảo vệ dữ liệu cá nhân và Quản trị dữ liệu (Điều 9 và Phụ lục D), Bồi thường thiệt hại và Giới hạn trách nhiệm (Điều 12), Không lôi kéo nhân sự (Điều 13), Bàn giao chuyển tiếp và Xóa dữ liệu (Điều 15) và Giải quyết tranh chấp (Điều 16) tiếp tục có hiệu lực pháp lý sau khi Hợp đồng chấm dứt hoặc thanh lý."
    ))

    # ===== ĐIỀU 16: GIẢI QUYẾT TRANH CHẤP & ĐIỀU KHOẢN CHUNG / CHỮ KÝ ĐIỆN TỬ =====
    els.append(Heading(2, "ĐIỀU 16. GIẢI QUYẾT TRANH CHẤP, ĐIỀU KHOẢN CHUNG VÀ HIỆU LỰC HỢP ĐỒNG"))
    neg_d = safe_int(dispute.get("negotiationDays"), 30)
    els.append(Paragraph(
        f"16.1. Thương lượng, hòa giải: Mọi tranh chấp phát sinh từ hoặc liên quan đến Hợp đồng này trước hết sẽ được hai Bên giải quyết bằng thương lượng thiện chí trong thời hạn {neg_d:02d} ngày kể từ ngày một Bên gửi thông báo tranh chấp bằng văn bản."
    ))
    forum = str(dispute.get("forum") or "court").lower()
    if forum == "viac":
        viac_detail = _strip_dot(dispute.get("viacPlaceAndLanguage") or "[CẦN ĐIỀN - ĐỊA ĐIỂM, NGÔN NGỮ VÀ SỐ TRỌNG TÀI VIÊN VIAC]")
        els.append(Paragraph(
            "16.2. Giải quyết tranh chấp bằng Trọng tài (VIAC) và Luật áp dụng: Nếu hết thời hạn thương lượng tại Khoản 16.1 mà không đạt được thỏa thuận, mọi tranh chấp phát sinh từ hoặc liên quan đến Hợp đồng này sẽ được giải quyết bằng trọng tài tại Trung tâm Trọng tài Quốc tế Việt Nam (VIAC) theo Quy tắc tố tụng trọng tài của Trung tâm này (căn cứ Luật Trọng tài thương mại số 54/2010/QH12). "
            f"Các Bên thỏa thuận bổ sung: {viac_detail}. Phán quyết của Hội đồng Trọng tài là chung thẩm và bắt buộc thi hành. Hợp đồng này được điều chỉnh theo pháp luật nước Cộng hòa xã hội chủ nghĩa Việt Nam."
        ))
    else:
        court_loc = str(dispute.get("courtLocation") or "[CẦN ĐIỀN - TỈNH/THÀNH PHỐ TÒA ÁN CÓ THẨM QUYỀN]").strip()
        els.append(Paragraph(
            f"16.2. Giải quyết tranh chấp bằng Tòa án và Luật áp dụng: Nếu hết thời hạn thương lượng tại Khoản 16.1 mà không đạt được thỏa thuận, mỗi Bên có quyền khởi kiện yêu cầu Tòa án nhân dân có thẩm quyền tại {court_loc} giải quyết theo Bộ luật Tố tụng dân sự số 92/2015/QH13. Bản án, quyết định có hiệu lực pháp luật của Tòa án là căn cứ cuối cùng buộc hai Bên thi hành. Hợp đồng này được điều chỉnh theo pháp luật nước Cộng hòa xã hội chủ nghĩa Việt Nam."
        ))

    app_d_short = (
        "Phụ lục D (Thỏa thuận Bảo mật và Xử lý Dữ liệu Cá nhân trong Bảo trì — DPA)"
        if uses_pii
        else "Phụ lục D (Thỏa thuận Bảo mật Thông tin và Quản trị Dữ liệu — Không phát sinh xử lý DLCN)"
    )
    els.append(Paragraph(
        f"16.3. Toàn bộ thỏa thuận, Phụ lục đính kèm và Chữ ký điện tử: Hợp đồng này cùng 04 (bốn) Phụ lục đính kèm — gồm: Phụ lục A (Thông số Hệ thống, Danh mục Bảo trì & Bảng giá bóc tách VAT), Phụ lục B (Ma trận SLA P1–P4, Kênh tiếp nhận, Leo thang & Sao lưu RPO/RTO), Phụ lục C (Mẫu Biên bản Nghiệm thu Bảo trì Định kỳ & Đối soát Gói giờ công CR) và {app_d_short} — là bộ phận không tách rời của Hợp đồng. "
        "Mọi sửa đổi, bổ sung Hợp đồng phải được lập thành văn bản có chữ ký của đại diện có thẩm quyền của hai Bên. Các phiếu sự cố (Ticket), báo cáo bảo trì định kỳ, email xác nhận giờ công CR và biên bản nghiệm thu gửi qua địa chỉ email chính thức ghi tại phần đầu Hợp đồng hoặc ký bằng chữ ký số hợp lệ có giá trị pháp lý và là chứng cứ điện tử theo Luật Giao dịch điện tử số 20/2023/QH15, Nghị định số 137/2024/NĐ-CP và Nghị định số 23/2025/NĐ-CP."
    ))
    tot_c = safe_int(meta.get("originalCopiesTotal"), 4)
    c_a = safe_int(meta.get("copiesPartyA"), 2)
    c_b = safe_int(meta.get("copiesPartyB"), 2)
    eff_rule = str(meta.get("effectiveDateRule") or "Hợp đồng có hiệu lực kể từ ngày đại diện có thẩm quyền của hai Bên ký tên và đóng dấu.").strip()
    els.append(Paragraph(
        f"16.4. Hiệu lực từng phần, Số bản gốc và Hiệu lực Hợp đồng: Nếu bất kỳ điều khoản nào bị tuyên vô hiệu, các điều khoản còn lại vẫn giữ nguyên hiệu lực thi hành; việc một Bên chậm thực hiện quyền không bị coi là từ bỏ quyền đó. "
        f"Hợp đồng được lập thành {tot_c:02d} bản gốc bằng tiếng Việt có giá trị pháp lý như nhau, Bên A giữ {c_a:02d} bản, Bên B giữ {c_b:02d} bản (nếu ký số, bản hợp đồng điện tử mang chữ ký số hợp lệ của hai Bên có giá trị như bản gốc). {eff_rule}"
    ))
    els.append(SignatureBlock(
        left_role="ĐẠI DIỆN BÊN A", left_sub=sig_note_a, left_name=rep_a_name,
        right_role="ĐẠI DIỆN BÊN B", right_sub=sig_note_b, right_name=rep_b_name,
    ))

    # =========================================================================
    # PHỤ LỤC A: THÔNG SỐ HỆ THỐNG, DANH MỤC BẢO TRÌ VS LOẠI TRỪ & BẢNG GIÁ VAT
    # =========================================================================
    els.append(PageBreak())
    els.append(Heading(1, "PHỤ LỤC A"))
    els.append(Paragraph("THÔNG SỐ HỆ THỐNG ĐƯỢC BẢO TRÌ, DANH MỤC BẢO TRÌ ĐỊNH KỲ & BẢNG GIÁ BÓC TÁCH THUẾ GTGT", align="center", bold=True, size_pt=13, space_after=2, keep_next=True))
    els.append(Paragraph(f"(Đính kèm Hợp đồng số {contract_no} ký {signing_date_vn})", align="center", italic=True, size_pt=12, space_after=8))

    els.append(Heading(3, "1. Thông số kỹ thuật Hệ thống được bảo trì"))
    urls_str = "; ".join(str(u) for u in (sys_inv.get("productionUrls") or ["[CẦN ĐIỀN - URL VẬN HÀNH]"]))
    tech_str = "; ".join(str(t) for t in (sys_inv.get("techStack") or ["[CẦN ĐIỀN - TECH STACK]"]))
    envs_str = "; ".join(str(e) for e in (sys_inv.get("environments") or ["Production", "Staging/UAT"]))
    els.append(Paragraph(f"Mô tả tổng quát: {sys_inv.get('description', '[CẦN ĐIỀN]')}"))
    els.append(Paragraph(f"Địa chỉ vận hành (Production URLs): {urls_str}."))
    els.append(Paragraph(f"Nền tảng & Ngăn xếp công nghệ: {platforms_str} | {tech_str}."))
    els.append(Paragraph(f"Vị trí lưu trữ / Máy chủ: {sys_inv.get('hostingLocation', '[CẦN ĐIỀN]')} | Môi trường: {envs_str}."))
    els.append(Paragraph("Danh sách phân hệ trong phạm vi bảo trì:", bold=True, space_after=2))
    for mod in (mods_in_scope or ["[CẦN ĐIỀN - DANH SÁCH PHÂN HỆ]"]):
        els.append(Bullet("", str(mod)))

    els.append(Heading(3, "2. Danh mục Công tác Bảo trì Định kỳ vs Hạng mục Loại trừ"))
    ck_rows: list[list[str]] = []
    for item in (mscope.get("routineChecklist") or []):
        ck_rows.append([
            str(item.get("code", "")),
            str(item.get("category", "")),
            str(item.get("task", "")),
            str(item.get("frequency", "")),
        ])
    if not ck_rows:
        ck_rows.append(["BT1", "Bảo trì định kỳ", "[CẦN ĐIỀN - DANH MỤC CÔNG TÁC BẢO TRÌ ĐỊNH KỲ]", "Định kỳ"])
    els.append(TableBlock(
        headers=["Mã", "Nhóm công tác", "Nội dung thực hiện định kỳ", "Tần suất"],
        rows=ck_rows,
        col_widths_pct=[8, 22, 48, 22],
        alignments=["center", "left", "left", "center"],
    ))
    els.append(Paragraph("Hạng mục loại trừ khỏi phí bảo trì trọn gói (áp dụng quy trình CR ngoài gói tại Điều 11):", bold=True, space_before=3, space_after=2))
    for ex in (mscope.get("exclusions") or ["[CẦN ĐIỀN - HẠNG MỤC LOẠI TRỪ]"]):
        els.append(Bullet("", str(ex)))

    els.append(Heading(3, "3. Bảng giá chi tiết bóc tách Thuế GTGT và Lịch phân bổ thanh toán theo kỳ"))
    pa_rows: list[list[str]] = []
    pa_bold: set[int] = set()
    pa_shaded: set[int] = set()
    pa_banners: dict[int, str] = {}
    pa_colspan: dict[int, list[tuple[int, str, str]]] = {}

    b1 = len(pa_rows)
    pa_rows.append(["", "", "", "", "", ""])
    pa_banners[b1] = "I. DỊCH VỤ BẢO TRÌ PHẦN MỀM & GÓI GIỜ CÔNG CR (KCT GTGT — K21 ĐIỀU 5 LUẬT 48/2024/QH15)"
    for idx, it in enumerate(fin["maintRows"], start=1):
        vat_txt = "KCT" if it["effectiveVatExempt"] else fmt_pct(it["effectiveVatRate"])
        qty_u = f"{it.get('qty', 1)} {it.get('unit', 'gói')}".strip()
        pa_rows.append([
            str(it.get("code") or f"MT{idx}"),
            f"{it.get('name', '')}\n{it.get('description', '')}".strip(),
            qty_u,
            fmt_vnd(safe_int(it.get("unitPriceVnd"), it["computedAmount"])),
            vat_txt,
            fmt_vnd(it["computedTotal"]),
        ])
    r_m1 = len(pa_rows)
    pa_rows.append(["", "Cộng Phần I (Trước thuế & Tổng cộng)", "", "", "", fmt_vnd(fin["maintTotal"])])
    pa_colspan[r_m1] = [(5, f"Cộng Phần I – Bảo trì Phần mềm (Trước thuế: {fmt_vnd(fin['maintSubtotal'])} VNĐ | VAT: {fmt_vnd(fin['maintVat'])} VNĐ)", "left"), (1, fmt_vnd(fin["maintTotal"]), "right")]
    pa_bold.add(r_m1)
    pa_shaded.add(r_m1)

    if fin["infraRows"]:
        b2 = len(pa_rows)
        pa_rows.append(["", "", "", "", "", ""])
        pa_banners[b2] = "II. QUẢN TRỊ GIA HẠN HẠ TẦNG TÁCH RIÊNG (BÓC TÁCH THUẾ SUẤT GTGT TỪNG DÒNG)"
        for idx, it in enumerate(fin["infraRows"], start=1):
            vat_txt = "KCT" if it["effectiveVatExempt"] else fmt_pct(it["effectiveVatRate"])
            qty_u = f"{it.get('qty', 1)} {it.get('unit', 'gói')}".strip()
            pa_rows.append([
                str(it.get("code") or f"HT{idx}"),
                f"{it.get('name', '')}\n{it.get('description', '')}".strip(),
                qty_u,
                fmt_vnd(safe_int(it.get("unitPriceVnd"), it["computedAmount"])),
                f"{vat_txt}\n({fmt_vnd(it['computedVat'])})",
                fmt_vnd(it["computedTotal"]),
            ])
        r_i2 = len(pa_rows)
        pa_rows.append(["", "Cộng Phần II", "", "", "", fmt_vnd(fin["infraTotal"])])
        pa_colspan[r_i2] = [(5, f"Cộng Phần II – Hạ tầng tách riêng (Trước thuế: {fmt_vnd(fin['infraSubtotal'])} VNĐ | VAT: {fmt_vnd(fin['infraVat'])} VNĐ)", "left"), (1, fmt_vnd(fin["infraTotal"]), "right")]
        pa_bold.add(r_i2)
        pa_shaded.add(r_i2)

    r_tot = len(pa_rows)
    pa_rows.append(["", "TỔNG CỘNG THANH TOÁN", "", "", "", fmt_vnd(fin["grandTotal"])])
    pa_colspan[r_tot] = [(5, f"TỔNG CỘNG GIÁ TRỊ HỢP ĐỒNG (Trước thuế: {fmt_vnd(fin['totalPreTax'])} VNĐ | Tổng VAT: {fmt_vnd(fin['totalVat'])} VNĐ)", "left"), (1, fmt_vnd(fin["grandTotal"]), "right")]
    pa_bold.add(r_tot)
    pa_shaded.add(r_tot)

    els.append(TableBlock(
        headers=["Mã", "Hạng mục & Mô tả chi tiết", "SL / ĐVT", "Đơn giá (VNĐ)", "VAT", "Tổng tiền (VNĐ)"],
        rows=pa_rows,
        col_widths_pct=[8, 42, 11, 13, 10, 16],
        alignments=["center", "left", "center", "right", "center", "right"],
        bold_rows=pa_bold,
        shaded_rows=pa_shaded,
        banner_rows=pa_banners,
        colspan_rows=pa_colspan,
    ))
    els.append(Paragraph(f"Bằng chữ: {fin['grandTotalWords']}.", italic=True, space_before=3, space_after=5))

    # Periodic billing breakdown table
    ps_rows: list[list[str]] = []
    for p in fin["periodSchedule"]:
        ps_rows.append([
            p["label"],
            fmt_vnd(p["maintPreTax"] + p["maintVat"]),
            fmt_vnd(p["infraPreTax"]),
            fmt_vnd(p["infraVat"]),
            fmt_vnd(p["periodTotal"]),
        ])
    r_ps_tot = len(ps_rows)
    ps_rows.append([
        f"TỔNG CỘNG ({fin['billingPeriodsCount']:02d} kỳ)",
        fmt_vnd(fin["maintTotal"]),
        fmt_vnd(fin["infraSubtotal"]),
        fmt_vnd(fin["infraVat"]),
        fmt_vnd(fin["grandTotal"]),
    ])
    els.append(TableBlock(
        headers=["Kỳ thanh toán", "Phí Bảo trì (VNĐ)", "Hạ tầng trước VAT", "Thuế GTGT hạ tầng", "Tổng thanh toán kỳ (VNĐ)"],
        rows=ps_rows,
        col_widths_pct=[24, 19, 19, 17, 21],
        alignments=["left", "right", "right", "right", "right"],
        bold_rows={r_ps_tot},
        shaded_rows={r_ps_tot},
    ))
    els.append(SignatureBlock(
        left_role="ĐẠI DIỆN BÊN A", left_sub=sig_note_a, left_name=rep_a_name,
        right_role="ĐẠI DIỆN BÊN B", right_sub=sig_note_b, right_name=rep_b_name,
    ))

    # =========================================================================
    # PHỤ LỤC B: MA TRẬN SLA (P1–P4), KÊNH TIẾP NHẬN, ESCALATION & SAO LƯU RPO/RTO
    # =========================================================================
    els.append(PageBreak())
    els.append(Heading(1, "PHỤ LỤC B"))
    els.append(Paragraph("MA TRẬN SLA (P1–P4), KÊNH TIẾP NHẬN, QUY TRÌNH LEO THANG & SAO LƯU KHÔI PHỤC (RPO/RTO)", align="center", bold=True, size_pt=13, space_after=2, keep_next=True))
    els.append(Paragraph(f"(Đính kèm Hợp đồng số {contract_no} ký {signing_date_vn})", align="center", italic=True, size_pt=12, space_after=8))

    els.append(Heading(3, "1. Khung giờ hỗ trợ, Mục tiêu Uptime và Kênh tiếp nhận sự cố"))
    els.append(Bullet("Khung giờ hỗ trợ", window_desc))
    pmw = str(sla.get("plannedMaintenanceWindow", "")).strip().rstrip(".")
    els.append(Bullet("Cam kết Sẵn sàng (Uptime)", f"Tối thiểu {uptime_str} trong mỗi {acc_cycle_lbl} (không tính thời gian bảo trì dự kiến: {pmw})."))
    els.append(Bullet("Kênh tiếp nhận chính thức", f"Helpdesk/Ticket: {ch.get('helpdeskPortal', '[CẦN ĐIỀN]')} | Email: {ch.get('email', '[CẦN ĐIỀN]')} | Hotline P1: {ch.get('hotline', '[CẦN ĐIỀN]')}."))

    els.append(Heading(3, "2. Ma trận phân loại Sự cố và Cam kết Thời gian xử lý (SLA P1–P4)"))
    sev_rows: list[list[str]] = []
    for sv in (sla.get("severityMatrix") or []):
        sev_rows.append([
            str(sv.get("level", "")),
            str(sv.get("definition", "")),
            str(sv.get("responseSla", "")),
            str(sv.get("workaroundSla", "")),
            str(sv.get("resolutionSla", "")),
            str(sv.get("coverage", "")),
        ])
    els.append(TableBlock(
        headers=["Mức độ", "Tiêu chí phân loại sự cố", "Phản hồi", "Tạm khắc phục", "Khắc phục triệt để", "Khung giờ"],
        rows=sev_rows,
        col_widths_pct=[15, 35, 11, 12, 13, 14],
        alignments=["left", "left", "center", "center", "center", "center"],
    ))

    els.append(Heading(3, "3. Quy trình Leo thang sự cố (Escalation Matrix L1 – L2 – L3)"))
    esc_rows: list[list[str]] = []
    for esc in (sla.get("escalationMatrix") or []):
        esc_rows.append([
            str(esc.get("tier", "")),
            str(esc.get("contactRole", "")),
            str(esc.get("triggerCondition", "")),
            str(esc.get("contactInfo", "")),
        ])
    els.append(TableBlock(
        headers=["Cấp leo thang", "Vai trò phụ trách", "Điều kiện kích hoạt leo thang", "Thông tin liên hệ đầu mối Bên B"],
        rows=esc_rows,
        col_widths_pct=[19, 20, 29, 32],
        alignments=["left", "left", "left", "left"],
    ))

    els.append(Heading(3, "4. Lịch Sao lưu, Chỉ tiêu Khôi phục (RPO/RTO) và Diễn tập khôi phục"))
    els.append(TableBlock(
        headers=["Chỉ tiêu / Chính sách", "Cam kết chi tiết áp dụng cho Hệ thống"],
        rows=[
            ["Mục tiêu điểm khôi phục (RPO)", str(sla.get("rpoTarget", "≤ 24 giờ"))],
            ["Mục tiêu thời gian khôi phục (RTO)", str(sla.get("rtoTarget", "≤ 04 giờ"))],
            ["Lịch sao lưu tự động (Backup)", str(sla.get("backupSchedule", ""))],
            ["Tần suất diễn tập khôi phục (DR Drill)", str(sla.get("drDrillFrequency", ""))],
        ],
        col_widths_pct=[32, 68],
        alignments=["left", "left"],
    ))

    if sc_enabled:
        els.append(Heading(3, f"5. Bảng bậc Giảm trừ phí dịch vụ SLA (Service Credit — Trần tối đa {sc_cap} phí kỳ)"))
        sc_rows = [
            [str(idx), str(t.get("condition", "")), fmt_pct(safe_float(t.get("creditPercentOfCycleFee"), 0))]
            for idx, t in enumerate(sla.get("serviceCreditTiers") or [], start=1)
        ]
        if sc_rows:
            els.append(TableBlock(
                headers=["Bậc", "Điều kiện áp dụng giảm trừ phí SLA trong kỳ (do lỗi chủ quan của Bên B)", "Mức giảm trừ (% phí bảo trì kỳ)"],
                rows=sc_rows,
                col_widths_pct=[8, 70, 22],
                alignments=["center", "left", "center"],
            ))
    els.append(SignatureBlock(
        left_role="ĐẠI DIỆN BÊN A", left_sub=sig_note_a, left_name=rep_a_name,
        right_role="ĐẠI DIỆN BÊN B", right_sub=sig_note_b, right_name=rep_b_name,
    ))

    # =========================================================================
    # PHỤ LỤC C: MẪU BIÊN BẢN NGHIỆM THU BẢO TRÌ ĐỊNH KỲ & ĐỐI SOÁT GIỜ CÔNG CR
    # (Tối ưu gọn sạch ĐÚNG 01 TRANG A4!)
    # =========================================================================
    els.append(PageBreak())
    els.append(Heading(1, "PHỤ LỤC C"))
    els.append(Paragraph("MẪU BIÊN BẢN NGHIỆM THU BẢO TRÌ ĐỊNH KỲ VÀ BẢNG ĐỐI SOÁT GÓI GIỜ CÔNG CR", align="center", bold=True, size_pt=11.5, space_after=0, keep_next=True))
    els.append(Paragraph(f"(Đính kèm Hợp đồng số {contract_no} ký {signing_date_vn})", align="center", italic=True, size_pt=10.5, space_after=2))

    els.append(Paragraph("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM — Độc lập – Tự do – Hạnh phúc", align="center", bold=True, size_pt=10.5, space_after=2))
    els.append(Paragraph("BIÊN BẢN NGHIỆM THU BẢO TRÌ ĐỊNH KỲ & ĐỐI SOÁT GIỜ CÔNG CR", align="center", bold=True, size_pt=12, space_after=1))
    els.append(Paragraph(f"Kỳ nghiệm thu ({acc_cycle_lbl}): Từ ....../....../202... đến ....../....../202...", align="center", italic=True, size_pt=10.5, space_after=2))
    els.append(Paragraph(
        f"Căn cứ Hợp đồng bảo trì phần mềm số {contract_no} ký {signing_date_vn} giữa {party_a.get('name', 'Bên A')} và {party_b.get('name', 'Bên B')}; "
        "hôm nay, ngày ..../..../202..., đại diện Bên A (Ông/Bà ............................ – Chức vụ: ..............) và đại diện Bên B (Ông/Bà ............................ – Chức vụ: ..............) cùng đối soát và nghiệm thu kết quả kỳ bảo trì như sau:",
        indent=True, size_pt=10.5, space_after=2,
    ))

    els.append(Paragraph("1. Kết quả Bảo trì định kỳ và Đánh giá SLA trong kỳ:", align="left", bold=True, size_pt=10.5, space_after=1))
    els.append(TableBlock(
        headers=["STT", "Nội dung kiểm tra / Chỉ tiêu SLA", "Cam kết HĐ", "Thực tế kỳ", "Đánh giá"],
        rows=[
            ["1", "Công tác giám sát Uptime, kiểm tra log, tối ưu CSDL & vá lỗ hổng bảo mật", "Đủ 05 hạng mục PL A", "....... / 05 mục", "☐ Đạt  ☐ Không"],
            ["2", "Kiểm tra toàn vẹn sao lưu tự động & Diễn tập khôi phục Staging (nếu đến kỳ)", f"RPO {sla.get('rpoTarget', '≤ 24h')}", ".................", "☐ Đạt  ☐ Không"],
            ["3", "Tỷ lệ sẵn sàng ứng dụng (Uptime Production không tính bảo trì dự kiến)", f"≥ {uptime_str}", "........... %", "☐ Đạt  ☐ Không"],
            ["4", "Tổng số sự cố phát sinh & tỷ lệ khắc phục đúng hạn SLA (P1 / P2 / P3 / P4)", "Đúng Phụ lục B", "P1:.. P2:.. P3-4:..", "☐ Đạt  ☐ Không"],
        ],
        col_widths_pct=[6, 44, 18, 17, 15],
        alignments=["center", "left", "center", "center", "center"],
        compact=True,
    ))

    els.append(Paragraph("2. Bảng đối soát Gói giờ công nâng cấp nhỏ (CR Hour-Bank) & Phí thanh toán kỳ:", align="left", bold=True, size_pt=10.5, space_before=2, space_after=1))
    cr_def_txt = f"{cr_hours} giờ" if cr_enabled else "0 giờ (không áp dụng)"
    cr_rate_txt = f"{fmt_vnd(cr_overage_rate)} VNĐ/giờ" if cr_overage_rate > 0 else "Theo phụ lục CR"
    els.append(TableBlock(
        headers=["Chỉ tiêu đối soát giờ công CR & Tài chính kỳ", "Giá trị / Số liệu kỳ", "Ghi chú đối chiếu"],
        rows=[
            ["(a) Định mức giờ CR trong kỳ + (b) Giờ cộng dồn từ kỳ trước (nếu có)", f"{cr_def_txt} + ...... giờ", "Theo Điều 3 Hợp đồng"],
            ["(c) Tổng giờ CR đã thực hiện & phê duyệt trong kỳ (đính kèm danh sách Ticket)", "............ giờ", "(d) Còn dư/cộng dồn kỳ sau: ...... giờ"],
            ["(e) Giờ CR vượt gói tính phí (nếu c > a + b) × Đơn giá vượt gói", f"...... giờ × {cr_rate_txt}", "Thành tiền vượt gói (KCT): ............. VNĐ"],
            ["Phí bảo trì định kỳ + Hạ tầng kỳ (nếu có) – Giảm trừ SLA (nếu có) + Vượt gói CR", "TỔNG PHẢI THANH TOÁN:", "..................................... VNĐ"],
        ],
        col_widths_pct=[47, 25, 28],
        alignments=["left", "center", "left"],
        bold_rows={3},
        shaded_rows={3},
        compact=True,
    ))
    els.append(Paragraph("Kết luận:  ☐ ĐỒNG Ý NGHIỆM THU KỲ BẢO TRÌ     ☐ YÊU CẦU KHẮC PHỤC BỔ SUNG (Hạn: ..../..../202...)", align="left", bold=True, size_pt=10.5, space_before=2, space_after=1))
    els.append(Paragraph("Biên bản lập thành 02 bản có giá trị như nhau, mỗi Bên giữ 01 bản làm căn cứ xuất hóa đơn điện tử và thanh toán.", indent=True, size_pt=10.5, space_after=1))
    els.append(SignatureBlock(
        left_role="ĐẠI DIỆN BÊN A", left_sub="(Ký, ghi rõ họ tên & đóng dấu)", left_name="........................................",
        right_role="ĐẠI DIỆN BÊN B", right_sub="(Ký, ghi rõ họ tên & đóng dấu)", right_name="........................................",
        sign_space_pt=26,
    ))

    # =========================================================================
    # PHỤ LỤC D: THỎA THUẬN BẢO MẬT & XỬ LÝ DỮ LIỆU CÁ NHÂN TRONG BẢO TRÌ (DPA)
    # =========================================================================
    els.append(PageBreak())
    els.append(Heading(1, "PHỤ LỤC D"))
    if uses_pii:
        els.append(Paragraph("THỎA THUẬN BẢO MẬT VÀ XỬ LÝ DỮ LIỆU CÁ NHÂN TRONG BẢO TRÌ (DPA)", align="center", bold=True, size_pt=13, space_after=2, keep_next=True))
        els.append(Paragraph(
            f"(Đính kèm Hợp đồng số {contract_no}; tuân thủ Luật số 91/2025/QH15, Khoản 1 Điều 7 & Điều 17–18 Nghị định số 356/2025/NĐ-CP, Nghị định số 330/2026/NĐ-CP, Luật số 60/2024/QH15 và Luật số 116/2025/QH15)",
            align="center", italic=True, size_pt=11.5, space_after=8,
        ))
        els.append(Paragraph(
            "1. Cơ sở pháp lý và phân định vai trò trong hoạt động bảo trì: Thỏa thuận này thi hành Điều 17, Điều 20, Điều 21 và Điều 23 Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 cùng Khoản 1 Điều 7, Điều 5, Điều 17–18 và Điều 28–29 Nghị định số 356/2025/NĐ-CP. "
            "Bên A là Bên kiểm soát dữ liệu cá nhân (quyết định mục đích, phạm vi lưu trữ, thu thập sự đồng ý tách từng mục đích của chủ thể dữ liệu và thực hiện hồ sơ DPIA/DTIA với Cục A05 – Bộ Công an nếu thuộc diện bắt buộc). "
            "Bên B là Bên xử lý dữ liệu cá nhân chỉ trong phạm vi các thao tác kỹ thuật bảo trì, giám sát, sao lưu và khắc phục sự cố được Bên A ủy quyền qua phiếu yêu cầu (Ticket) cụ thể."
        ))
        basic_cats = data_sec.get("basicPersonalDataCategories") or ["Họ tên, số điện thoại, email, tài khoản người dùng (Điều 3 NĐ 356/2025)"]
        sens_cats = data_sec.get("sensitivePersonalDataCategories") or []
        els.append(Paragraph("2. Phạm vi và phân loại dữ liệu cá nhân trên Hệ thống được bảo trì:"))
        els.append(Bullet("Dữ liệu cá nhân cơ bản (Điều 3 Nghị định 356/2025/NĐ-CP)", "; ".join(str(x) for x in basic_cats)))
        if sens_cats:
            els.append(Bullet("Dữ liệu cá nhân nhạy cảm (Khoản 1 Điều 4 Nghị định 356/2025/NĐ-CP)", "; ".join(str(x) for x in sens_cats)))
        else:
            els.append(Bullet("Dữ liệu cá nhân nhạy cảm (Khoản 1 Điều 4 Nghị định 356/2025/NĐ-CP)", "Không phát sinh xử lý dữ liệu cá nhân nhạy cảm trong phạm vi hiện hành."))
        if bool(data_sec.get("childrenDataInvolved", False)):
            els.append(Bullet("Dữ liệu trẻ em dưới 16 tuổi (Điều 24 Luật 91/2025/QH15)", "Bảo vệ tăng cường theo Điều 24 Luật 91/2025/QH15; chỉ xử lý khi Bên A đã thu thập đầy đủ sự đồng ý của cha, mẹ hoặc người đại diện hợp pháp (và của trẻ em từ đủ 07 tuổi trở lên khi công bố thông tin đời sống riêng tư)."))

        els.append(Paragraph(
            "3. Mục đích xử lý, Quy tắc truy cập tạm thời theo Ticket và Cấm sao chép DB thật: Bên B chỉ tiếp cận dữ liệu cho mục đích duy nhất là khắc phục lỗi, tối ưu hiệu năng, kiểm tra sao lưu và hỗ trợ kỹ thuật theo Ticket được Bên A phê duyệt. "
            "Mọi hành vi tải cơ sở dữ liệu vận hành thật (Production DB) về máy tính cá nhân kỹ sư, xuất dữ liệu trái phép, khai thác thương mại hoặc nạp dữ liệu/nhật ký chứa DLCN vào công cụ Trí tuệ nhân tạo (AI) công cộng đều bị nghiêm cấm tuyệt đối."
        ))
        els.append(Paragraph(
            "4. Biện pháp kỹ thuật và tổ chức bảo vệ dữ liệu: Bên B duy trì kênh truy cập quản trị bảo mật (VPN/Bastion Host, MFA, tài khoản cá nhân định danh không dùng chung), ký cam kết bảo mật bằng văn bản với toàn bộ kỹ sư trực vận hành, không sử dụng bên xử lý phụ nếu chưa có chấp thuận trước bằng văn bản của Bên A và duy trì đầy đủ nhật ký thao tác (Audit Log) cho mọi phiên truy cập bảo trì."
        ))
        if residency == "cross_border_approved":
            cb = data_sec.get("crossBorderDetails") or {}
            countries = ", ".join(str(x) for x in (cb.get("recipientCountries") or ["[CẦN ĐIỀN]"]))
            services = ", ".join(str(x) for x in (cb.get("services") or ["[CẦN ĐIỀN]"]))
            safeguards = _strip_dot(cb.get("recipientLawSafeguards") or "[CẦN ĐIỀN - BIỆN PHÁP BẢO VỆ TƯƠNG ĐƯƠNG]")
            dtia_resp = _strip_dot(cb.get("dtiaResponsibility") or "[CẦN ĐIỀN - TRÁCH NHIỆM LẬP DTIA]")
            els.append(Paragraph(
                f"5. Quy định chuyển dữ liệu cá nhân xuyên biên giới (Điều 20 Luật 91/2025 & Điều 17–18 NĐ 356/2025): Việc kết nối/sao lưu trên hạ tầng đặt tại {countries} ({services}) tuân thủ đủ 07 nội dung bắt buộc theo Khoản 1 Điều 7 và Điều 17 Nghị định 356/2025/NĐ-CP; biện pháp bảo vệ tương đương: {safeguards}. "
                f"Trách nhiệm lập & nộp Hồ sơ DTIA (Mẫu 01a + Mẫu 09 nộp Cục A05 trong 60 ngày): {dtia_resp}. Hai Bên có nghĩa vụ ngừng ngay hoạt động chuyển dữ liệu nếu có yêu cầu của Cục A05 theo Khoản 2 Điều 17 Nghị định 356/2025/NĐ-CP."
            ))
        else:
            els.append(Paragraph(
                "5. Lưu trữ dữ liệu 100% tại lãnh thổ Việt Nam: Toàn bộ máy chủ vận hành, cơ sở dữ liệu và bản sao lưu dự phòng đặt 100% trong lãnh thổ Việt Nam; Bên B cam kết không tự ý chuyển, đồng bộ hoặc sao lưu dữ liệu cá nhân của Bên A sang bất kỳ hạ tầng hay dịch vụ đám mây nào đặt ở nước ngoài."
            ))
        els.append(Paragraph(
            "6. Phối hợp thực hiện quyền của chủ thể dữ liệu (Điều 4 Luật 91 & Điều 5 NĐ 356/2025): Bên B hỗ trợ kỹ thuật kịp thời khi Bên A yêu cầu truy xuất, chỉnh sửa, ẩn danh, hạn chế xử lý hoặc xóa dữ liệu cá nhân để Bên A bảo đảm các mốc SLA luật định tại Điều 5 Nghị định 356/2025/NĐ-CP (02 ngày làm việc phản hồi thủ tục; 10 ngày cung cấp/chỉnh sửa; 15–20 ngày hạn chế/rút đồng ý; 20–30 ngày xóa dữ liệu)."
        ))
        els.append(Paragraph(
            f"7. Thông báo sự cố khẩn cấp trong {notify_hrs:02d} giờ (kịp mốc 72 giờ Mẫu số 08): Khi phát hiện sự cố rò rỉ, xâm nhập trái phép hoặc mất mát dữ liệu cá nhân, Bên B thông báo khẩn cấp cho Bên A trong vòng tối đa {notify_hrs:02d} giờ kể từ khi phát hiện, bảo toàn log truy cập và phối hợp khắc phục ngay để Bên A kịp gửi Thông báo theo Mẫu số 08 tới Cục A05 – Bộ Công an chậm nhất trong 72 (bảy mươi hai) giờ theo Điều 23 Luật 91/2025/QH15 và Điều 28–29 Nghị định 356/2025/NĐ-CP."
        ))
        els.append(Paragraph(
            f"8. Thu hồi quyền truy cập và xóa bỏ bản sao dữ liệu khi chấm dứt bảo trì: Ngay khi chấm dứt Hợp đồng hoặc đóng Ticket sự cố đặc biệt, Bên A thu hồi toàn bộ quyền truy cập của Bên B. Trong vòng {del_days:02d} ngày làm việc kể từ ngày chấm dứt Hợp đồng hoặc khi có yêu cầu bằng văn bản của Bên A, Bên B xóa bỏ hoàn toàn, không thể khôi phục mọi bản sao tạm thời dữ liệu, nhật ký hoặc tệp tin của Bên A thuộc quyền kiểm soát của Bên B và gửi văn bản xác nhận hoàn tất."
        ))
        els.append(SignatureBlock(
            left_role="ĐẠI DIỆN BÊN A", left_sub="(Bên kiểm soát dữ liệu — Ký, ghi rõ họ tên & đóng dấu)", left_name=rep_a_name,
            right_role="ĐẠI DIỆN BÊN B", right_sub="(Bên xử lý dữ liệu — Ký, ghi rõ họ tên & đóng dấu)", right_name=rep_b_name,
        ))
    else:
        els.append(Paragraph("THỎA THUẬN BẢO MẬT THÔNG TIN VÀ QUẢN TRỊ DỮ LIỆU TRONG BẢO TRÌ", align="center", bold=True, size_pt=13, space_after=1, keep_next=True))
        els.append(Paragraph("(KHÔNG PHÁT SINH XỬ LÝ DỮ LIỆU CÁ NHÂN)", align="center", bold=True, size_pt=12, space_after=2, keep_next=True))
        els.append(Paragraph(
            f"(Đính kèm Hợp đồng số {contract_no}; tuân thủ Luật Dữ liệu số 60/2024/QH15, Nghị định số 165/2025/NĐ-CP và Luật An ninh mạng số 116/2025/QH15)",
            align="center", italic=True, size_pt=11.5, space_after=8,
        ))
        els.append(Paragraph(
            "1. Xác nhận phạm vi dữ liệu phi cá nhân: Hai Bên xác nhận Hệ thống được bảo trì chỉ lưu trữ và xử lý dữ liệu kỹ thuật/vận hành phi cá nhân và KHÔNG thu thập hay xử lý dữ liệu cá nhân theo định nghĩa tại Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15."
        ))
        els.append(Paragraph(
            "2. Quyền sở hữu dữ liệu và cấm sử dụng ngoài mục đích: Căn cứ Luật Dữ liệu số 60/2024/QH15 và Nghị định số 165/2025/NĐ-CP, toàn bộ cơ sở dữ liệu và nhật ký vận hành thuộc quyền sở hữu duy nhất của Bên A. Bên B tuyệt đối không sao chép dữ liệu về thiết bị cá nhân, không khai thác thương mại và không nạp vào công cụ AI công cộng."
        ))
        els.append(Paragraph(
            f"3. Bảo mật vận hành, ứng phó sự cố và xóa dữ liệu: Bên B duy trì truy cập tối thiểu qua VPN/MFA theo từng Ticket, bảo mật thông tin trong {nda_yrs:02d} năm sau khi chấm dứt Hợp đồng, thông báo khẩn cấp khi phát hiện sự cố an ninh mạng và xóa bỏ hoàn toàn mọi bản sao tạm thời trong vòng {del_days:02d} ngày làm việc kể từ ngày chấm dứt Hợp đồng."
        ))
        els.append(Paragraph(
            "4. Điều khoản kích hoạt tự động DPA nếu phát sinh dữ liệu cá nhân: Trường hợp Hệ thống mở rộng có phát sinh lưu trữ/xử lý dữ liệu cá nhân sau này, hai Bên bắt buộc ký Phụ lục DPA đầy đủ theo Luật 91/2025/QH15 và Nghị định 356/2025/NĐ-CP trước khi đưa dữ liệu cá nhân thật vào vận hành."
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
    title_str = f"{meta.get('contractTitle', 'HỢP ĐỒNG BẢO TRÌ PHẦN MỀM')} — {meta.get('systemName', '')}".strip(" —")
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
            tbl_cls = "data-table compact-table" if el.compact else "data-table"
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
                f'<table class="{tbl_cls}">'
                f"<thead><tr>{ths}</tr></thead>"
                f"<tbody>{''.join(row_htmls)}</tbody>"
                "</table>"
            )
        elif isinstance(el, SignatureBlock):
            note_style = f' style="margin-bottom:{el.sign_space_pt}pt;"' if el.sign_space_pt != 56 else ""
            tbl_style = ' style="margin-top:6pt;"' if el.sign_space_pt < 40 else ""
            body_parts.append(
                f'<table class="sign-table"{tbl_style}><tr>'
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
    .doc-title {{ text-align: center; font-size: 14.5pt; font-weight: bold; text-transform: uppercase; margin: 8pt 0 3pt 0; }}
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
    table.data-table.compact-table {{ margin: 3pt 0 4pt 0; font-size: 10pt; line-height: 1.22; }}
    table.data-table thead {{ display: table-header-group; }}
    table.data-table tr {{ page-break-inside: avoid; break-inside: avoid; }}
    table.data-table th, table.data-table td {{ border: 1px solid #444; padding: 4pt 5.5pt; vertical-align: top; }}
    table.data-table.compact-table th, table.data-table.compact-table td {{ padding: 2.5pt 4pt; }}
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
    HỢP ĐỒNG BẢO TRÌ, VẬN HÀNH &amp; HỖ TRỢ KỸ THUẬT PHẦN MỀM — SLA RETAINER (CHUẨN PHÁP LUẬT VIỆT NAM 2026 &amp; THỂ THỨC A4 NGHỊ ĐỊNH 30/2020/NĐ-CP).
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
    pending_page_break = False

    for el in elements:
        if isinstance(el, PageBreak):
            pending_page_break = True
            continue
        if isinstance(el, DocHeader):
            blocks.append(_xml_p(_xml_runs_for_text("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", bold=True, size_pt=12.5), align="center", space_after_pt=1))
            blocks.append(_xml_p(_xml_runs_for_text("Độc lập – Tự do – Hạnh phúc", bold=True, size_pt=13, underline=True), align="center", space_after_pt=2))
            blocks.append(_xml_p(_xml_runs_for_text("----- o0o -----", size_pt=11.5), align="center", space_after_pt=8))
            blocks.append(_xml_p(_xml_runs_for_text(el.title, bold=True, size_pt=14), align="center", space_after_pt=3, keep_next=True))
            blocks.append(_xml_p(_xml_runs_for_text(el.subtitle, italic=True, size_pt=12.5), align="center", space_after_pt=3, keep_next=True))
            blocks.append(_xml_p(_xml_runs_for_text(f"Số: {el.contract_no}", bold=True, size_pt=12.5), align="center", space_after_pt=10))
        elif isinstance(el, Heading):
            pb = pending_page_break
            pending_page_break = False
            if el.level == 1:
                blocks.append(_xml_p(_xml_runs_for_text(el.text, bold=True, size_pt=14), align="center", space_before_pt=2, space_after_pt=2, keep_next=True, page_break_before=pb))
            elif el.level == 2:
                blocks.append(_xml_p(_xml_runs_for_text(el.text, bold=True, size_pt=13), align="left", space_before_pt=10, space_after_pt=4, keep_next=True, page_break_before=pb))
            else:
                blocks.append(_xml_p(_xml_runs_for_text(el.text, bold=True, size_pt=13), align="left", space_before_pt=8, space_after_pt=3, keep_next=True, page_break_before=pb))
        elif isinstance(el, Paragraph):
            pb = pending_page_break
            pending_page_break = False
            l_mult = 235 if el.size_pt <= 11 else 276
            blocks.append(_xml_p(
                _xml_runs_for_text(el.text, bold=el.bold, italic=el.italic, size_pt=el.size_pt),
                align=el.align,
                space_before_pt=el.space_before,
                space_after_pt=el.space_after,
                first_line_twips=567 if el.indent else 0,
                keep_next=el.keep_next,
                line_mult=l_mult,
                page_break_before=pb,
            ))
        elif isinstance(el, Bullet):
            pb = pending_page_break
            pending_page_break = False
            if el.lead:
                runs = (
                    _xml_runs_for_text("• ", bold=False, size_pt=13)
                    + _xml_runs_for_text(f"{el.lead}: ", bold=True, size_pt=13)
                    + _xml_runs_for_text(el.text, bold=False, size_pt=13)
                )
            else:
                runs = _xml_runs_for_text(f"• {el.text}", bold=False, size_pt=13)
            b_align = "left" if ("http://" in el.text or "https://" in el.text) else "justify"
            blocks.append(_xml_p(runs, align=b_align, space_after_pt=3.5, indent_left_twips=360, hanging_twips=180, page_break_before=pb))
        elif isinstance(el, TableBlock):
            col_twips = _compute_col_twips(el.col_widths_pct)
            grid_xml = "".join(f'<w:gridCol w:w="{w}"/>' for w in col_twips)
            pad_v = 34 if el.compact else 70
            t_sz = 10.0 if el.compact else 11.5
            t_line = 225 if el.compact else 252
            cell_mar = f'<w:tblCellMar><w:top w:w="{pad_v}" w:type="dxa"/><w:left w:w="90" w:type="dxa"/><w:bottom w:w="{pad_v}" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tblCellMar>'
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
                top_sp = 4 if el.sign_space_pt < 40 else 10
                r_sz = 11.5 if el.sign_space_pt < 40 else 12.5
                s_sz = 10.0 if el.sign_space_pt < 40 else 11.0
                p1 = _xml_p(_xml_runs_for_text(role, bold=True, size_pt=r_sz), align="center", space_before_pt=top_sp, space_after_pt=1)
                p2 = _xml_p(_xml_runs_for_text(sub, italic=True, size_pt=s_sz), align="center", space_after_pt=el.sign_space_pt)
                p3 = _xml_p(_xml_runs_for_text(name, bold=True, size_pt=r_sz), align="center", space_after_pt=1)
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
    meta = profile.get("contractMeta") or {}
    running_header = f"{meta.get('contractTitle', 'Hợp đồng bảo trì phần mềm')} – {meta.get('systemName', '')}".strip(" –")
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
        description="Render complete Vietnamese Software Maintenance & SLA Retainer Contract (16 Articles + Appendices A/B/C/D) to A4 HTML and native .docx."
    )
    parser.add_argument("--profile", required=True, help="Path to maint-profile.json")
    parser.add_argument("--out", required=True, help="Output directory")
    parser.add_argument(
        "--format",
        choices=["html", "docx", "both"],
        default="both",
        help="Output format: html, docx, or both (default: both)",
    )
    parser.add_argument(
        "--basename",
        default="00-hop-dong-bao-tri-phan-mem-tron-bo",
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
        f"[SUMMARY] Bảo trì PM: {fmt_vnd(fin['maintSubtotal'])} VNĐ (VAT {fmt_vnd(fin['maintVat'])}) | "
        f"Hạ tầng: {fmt_vnd(fin['infraSubtotal'])} VNĐ (VAT {fmt_vnd(fin['infraVat'])}) | "
        f"Tổng thanh toán: {fmt_vnd(fin['grandTotal'])} VNĐ ({fin['grandTotalWords']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
