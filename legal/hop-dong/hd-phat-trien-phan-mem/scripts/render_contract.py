#!/usr/bin/env python3
"""
Render complete Vietnamese Software Development / Outsourcing Contract
(17 Articles + Appendix A SRS & Pricing, Appendix B Schedule & Payment,
Appendix C Handover/Acceptance Minute, Appendix D Personal Data Processing
Agreement — DPA) from `contract-profile.json` (schema v2026.1) into BOTH:
  1. Print-ready A4 HTML compliant with Decree No. 30/2020/NĐ-CP; AND
  2. Native editable Microsoft Word (.docx) using pure Python 3.10+ stdlib
     (zipfile + OOXML XML, zero third-party dependencies).

Shared IR (Intermediate Representation) guarantees 100% content parity between
HTML and DOCX outputs. Automatic arithmetic computation + exact Vietnamese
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
        # 0 < num < 1_000_000_000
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


def compute_financials(profile: dict[str, Any]) -> dict[str, Any]:
    scope = profile.get("scope") or {}
    pricing = profile.get("pricingAndPayment") or {}
    modules = scope.get("modules") or []
    infra_items = scope.get("infrastructureItems") or []

    software_subtotal = 0
    for m in modules:
        sub = safe_int(m.get("subtotalVnd"), 0)
        if sub == 0:
            feats = m.get("features") or []
            sub = sum(safe_int(f.get("amountVnd"), 0) for f in feats)
        software_subtotal += sub

    sw_exempt = bool(pricing.get("softwareVatExempt", True))
    sw_vat_rate = 0.0 if sw_exempt else safe_float(pricing.get("softwareVatRatePercent"), 0.0)
    software_vat = int(round(software_subtotal * sw_vat_rate / 100.0))

    default_infra_vat_rate = safe_float(pricing.get("infraVatRatePercent"), 8.0)
    infra_subtotal = 0
    infra_vat = 0
    infra_rates_seen: set[float] = set()
    for it in infra_items:
        amt = safe_int(it.get("amountVnd"), 0)
        rate = safe_float(it.get("vatRatePercent"), default_infra_vat_rate) if it.get("vatRatePercent") is not None else default_infra_vat_rate
        infra_subtotal += amt
        infra_vat += int(round(amt * rate / 100.0))
        if amt > 0:
            infra_rates_seen.add(rate)

    total_pre_tax = software_subtotal + infra_subtotal
    total_vat = software_vat + infra_vat
    grand_total = total_pre_tax + total_vat

    # Compute installment amounts ensuring exact sum reconciliation on the last installment
    installments = pricing.get("installments") or []
    inst_computed: list[dict[str, Any]] = []
    running_pre = 0
    running_grand = 0
    total_pct = sum(safe_float(x.get("percent"), 0.0) for x in installments)

    for idx, inst in enumerate(installments):
        pct = safe_float(inst.get("percent"), 0.0)
        is_last = idx == len(installments) - 1 and abs(total_pct - 100.0) < 1e-6
        if is_last:
            amt_pre = total_pre_tax - running_pre
            amt_grand = grand_total - running_grand
        else:
            amt_pre = int(round(total_pre_tax * pct / 100.0))
            amt_grand = int(round(grand_total * pct / 100.0))
        running_pre += amt_pre
        running_grand += amt_grand
        inst_computed.append({
            **inst,
            "percentNum": pct,
            "amountPreTax": amt_pre,
            "amountGrandTotal": amt_grand,
        })

    return {
        "softwareSubtotal": software_subtotal,
        "softwareVatExempt": sw_exempt,
        "softwareVatRate": sw_vat_rate,
        "softwareVat": software_vat,
        "infraSubtotal": infra_subtotal,
        "infraDefaultVatRate": default_infra_vat_rate,
        "infraRatesSeen": sorted(infra_rates_seen),
        "infraVat": infra_vat,
        "totalPreTax": total_pre_tax,
        "totalVat": total_vat,
        "grandTotal": grand_total,
        "totalPreTaxWords": vnd_to_vietnamese_words(total_pre_tax),
        "grandTotalWords": vnd_to_vietnamese_words(grand_total),
        "installments": inst_computed,
        "installmentPctSum": total_pct,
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
    size_pt: int = 13
    space_before: int = 0
    space_after: int = 5
    keep_next: bool = False


@dataclass
class Heading:
    level: int  # 1 = Appendix title, 2 = Article title, 3 = Sub-heading
    text: str


@dataclass
class Bullet:
    lead: str  # bold prefix before colon, or empty
    text: str


@dataclass
class TableBlock:
    headers: list[str]
    rows: list[list[str]]
    col_widths_pct: list[int]
    alignments: list[str]  # left | center | right | justify
    bold_rows: set[int] = field(default_factory=set)
    shaded_rows: set[int] = field(default_factory=set)
    banner_rows: dict[int, str] = field(default_factory=dict)  # row_idx -> full-width text
    colspan_rows: dict[int, list[tuple[int, str, str]]] = field(default_factory=dict)  # row_idx -> [(span, text, align), ...]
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
    einvoice = bool(data_sec.get("eInvoiceOrETransactionCompliance", False))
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
    if fin["infraSubtotal"] > 0 and (8.0 in fin["infraRatesSeen"] or fin["infraDefaultVatRate"] == 8.0):
        vat_clause += (
            "Nghị quyết số 204/2025/QH15 ngày 17/06/2025 của Quốc hội và Nghị định số 174/2025/NĐ-CP ngày 30/06/2025 quy định chính sách giảm thuế giá trị gia tăng (hiệu lực đến hết ngày 31/12/2026); "
        )
    if einvoice or regime in ("commercial", "public_budget"):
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

    proposal_ref = (meta.get("basedOnProposalRef") or "").strip()
    if proposal_ref:
        lines.append(f"Căn cứ {proposal_ref} và nhu cầu, khả năng của hai Bên,")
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
            f"– Đầu mối phối hợp thực hiện dự án: {c_name} | SĐT: {party.get('contactPersonPhone', '')} | Email: {party.get('contactPersonEmail', '')}",
            align="left", space_after=4,
        ))
    return els


# ---------------------------------------------------------------------------
# Build Complete Document IR (Main Contract 17 Articles + Appendices A, B, C, D)
# ---------------------------------------------------------------------------

def build_document_ir(profile: dict[str, Any]) -> tuple[list[DocElement], dict[str, Any]]:
    fin = compute_financials(profile)
    meta = profile.get("contractMeta") or {}
    party_a = profile.get("partyA") or {}
    party_b = profile.get("partyB") or {}
    scope = profile.get("scope") or {}
    sched = profile.get("scheduleAndAcceptance") or {}
    pricing = profile.get("pricingAndPayment") or {}
    ip = profile.get("intellectualProperty") or {}
    data_sec = profile.get("dataAndSecurity") or {}
    warranty = profile.get("warrantyAndMaintenance") or {}
    cr_liab = profile.get("changeRequestAndLiability") or {}
    dispute = profile.get("disputeResolution") or {}

    regime = str(meta.get("governingRegime") or "commercial").lower()
    pricing_model = str(meta.get("pricingModel") or "fixed_price").lower()
    perspective = str(meta.get("perspective") or "balanced").lower()
    contract_no = str(meta.get("contractNo") or "[CẦN ĐIỀN - SỐ HỢP ĐỒNG]")
    contract_title = str(meta.get("contractTitle") or "HỢP ĐỒNG PHÁT TRIỂN PHẦN MỀM").upper()
    project_name = str(meta.get("projectName") or "[CẦN ĐIỀN - TÊN DỰ ÁN]")
    project_phase = str(meta.get("projectPhase") or "").strip()
    signing_date_vn = fmt_date_vn(meta.get("signingDate"))
    signing_city = str(meta.get("signingCity") or "[CẦN ĐIỀN - ĐỊA DANH KÝ]")

    subtitle = f"(V/v: Thiết kế, lập trình, kiểm thử và triển khai {project_name}" + (f" — {project_phase})" if project_phase else ")")

    rep_a_name = str(party_a.get("name") if str(party_a.get("entityType")).lower() == "individual" else (party_a.get("representativeName") or "[CẦN ĐIỀN]"))
    rep_b_name = str(party_b.get("name") if str(party_b.get("entityType")).lower() == "individual" else (party_b.get("representativeName") or "[CẦN ĐIỀN]"))
    sig_note_a = "(Ký, ghi rõ họ tên)" if str(party_a.get("entityType")).lower() == "individual" else "(Ký, ghi rõ họ tên và đóng dấu / Ký số)"
    sig_note_b = "(Ký, ghi rõ họ tên)" if str(party_b.get("entityType")).lower() == "individual" else "(Ký, ghi rõ họ tên và đóng dấu / Ký số)"

    els: list[DocElement] = []

    # ===== HEADER & PREAMBLE =====
    els.append(DocHeader(title=contract_title, subtitle=subtitle, contract_no=contract_no))

    for basis in build_legal_basis_lines(profile, fin):
        els.append(Paragraph(basis, italic=True, indent=True, space_after=3))

    els.append(Paragraph(
        f"Hôm nay, {signing_date_vn}, tại {signing_city}, chúng tôi gồm:",
        indent=True, space_before=6, space_after=4,
    ))

    els.extend(render_party_elements(party_a, "BÊN A – BÊN ĐẶT HÀNG / KHÁCH HÀNG"))
    els.extend(render_party_elements(party_b, "BÊN B – BÊN NHẬN PHÁT TRIỂN / GIA CÔNG PHẦN MỀM"))

    els.append(Paragraph(
        "Sau khi bàn bạc và thống nhất, hai Bên cùng ký kết Hợp đồng phát triển phần mềm này (sau đây gọi tắt là “Hợp đồng”) với các điều khoản và điều kiện sau đây:",
        indent=True, space_before=6, space_after=6,
    ))

    # ===== ĐIỀU 1: GIẢI THÍCH TỪ NGỮ =====
    els.append(Heading(2, "ĐIỀU 1. GIẢI THÍCH TỪ NGỮ"))
    modules = scope.get("modules") or []
    platforms_str = ", ".join(str(x) for x in (scope.get("platformTypes") or [])) or "[CẦN ĐIỀN - NỀN TẢNG]"
    art1_items: list[str] = [
        f"“Phần mềm” là {project_name}" + (f" ({project_phase})" if project_phase else "") +
        f" triển khai trên nền tảng {platforms_str}, gồm {len(modules):02d} phân hệ (module) chính quy định chi tiết tại Phụ lục A, bao gồm chương trình máy tính (mã nguồn và mã thực thi), cơ sở dữ liệu, tài liệu kỹ thuật và tài liệu hướng dẫn sử dụng.",
        "“Sản phẩm bàn giao” (Deliverables) là toàn bộ kết quả công việc, bản dựng phần mềm, mã nguồn, tài liệu kỹ thuật, tài liệu đào tạo và thông tin quản trị mà Bên B có nghĩa vụ bàn giao cho Bên A theo Điều 3 và Phụ lục A.",
        "“Tài liệu đặc tả yêu cầu” (SRS) là tài liệu mô tả chi tiết nghiệp vụ, giao diện, cấu trúc dữ liệu, luồng xử lý và tiêu chí nghiệm thu của Phần mềm được hai Bên thống nhất phê duyệt làm căn cứ phát triển và nghiệm thu.",
        "“Nghiệm thu” là việc Bên A kiểm tra, chạy thử (UAT), đánh giá và xác nhận rằng Sản phẩm bàn giao của từng giai đoạn hoặc toàn hệ thống đáp ứng đầy đủ Tiêu chí nghiệm thu tại Phụ lục A và Phụ lục C.",
        "“Ngày làm việc” và “Giờ hành chính” là các ngày từ Thứ Hai đến Thứ Sáu hằng tuần (trong khung giờ từ 08h00 đến 17h00), không bao gồm Thứ Bảy, Chủ Nhật và các ngày nghỉ lễ, tết theo quy định của Bộ luật Lao động Việt Nam.",
        "“Yêu cầu thay đổi” (Change Request – CR) là đề xuất bằng văn bản của một Bên nhằm bổ sung, lược bỏ hoặc điều chỉnh tính năng, thiết kế, phạm vi công việc ngoài Phụ lục A và Tài liệu đặc tả SRS đã phê duyệt.",
    ]
    if data_sec.get("usesPersonalData", True):
        art1_items.append(
            "“Dữ liệu cá nhân”, “Chủ thể dữ liệu”, “Bên kiểm soát dữ liệu cá nhân” và “Bên xử lý dữ liệu cá nhân” được hiểu theo quy định tại Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 và Nghị định số 356/2025/NĐ-CP."
        )
    art1_items.append(
        "“Dữ liệu”, “An ninh dữ liệu” và “An ninh mạng” được hiểu theo quy định tại Luật Dữ liệu số 60/2024/QH15, Nghị định số 165/2025/NĐ-CP và Luật An ninh mạng số 116/2025/QH15."
    )
    for idx_1, body_1 in enumerate(art1_items, start=1):
        els.append(Paragraph(f"1.{idx_1}. {body_1}"))

    # ===== ĐIỀU 2: PHẠM VI CÔNG VIỆC, HẠ TẦNG, LOẠI TRỪ & THẦU PHỤ =====
    els.append(Heading(2, "ĐIỀU 2. NỘI DUNG, PHẠM VI CÔNG VIỆC, HẠ TẦNG VÀ NHÀ THẦU PHỤ"))
    els.append(Paragraph(
        f"2.1. Phạm vi phát triển Phần mềm: Bên B nhận thiết kế, lập trình, kiểm thử, triển khai và bàn giao cho Bên A {project_name}" +
        (f" ({project_phase})" if project_phase else "") +
        f" gồm {len(modules):02d} phân hệ chính (quy định chi tiết tại Phụ lục A):"
    ))
    if modules:
        for idx, m in enumerate(modules, start=1):
            feats = m.get("features") or []
            feat_names = "; ".join(str(f.get("name", "")) for f in feats if f.get("name"))
            els.append(Bullet(
                f"Module {idx} – {m.get('name', '[CẦN ĐIỀN]')} ({len(feats):02d} nhóm tính năng)",
                feat_names or "[CẦN ĐIỀN - CHI TIẾT TÍNH NĂNG]",
            ))
    else:
        els.append(Bullet("Danh mục phân hệ", "[CẦN ĐIỀN - DANH SÁCH PHÂN HỆ VÀ TÍNH NĂNG TẠI scope.modules]"))

    infra_items = scope.get("infrastructureItems") or []
    if infra_items:
        els.append(Paragraph(
            "2.2. Phạm vi Hạ tầng và Triển khai đi kèm: Bên B thực hiện cung cấp, đăng ký và cấu hình các hạng mục hạ tầng phục vụ triển khai hệ thống như sau:"
        ))
        for it in infra_items:
            els.append(Bullet(
                str(it.get("name", "[CẦN ĐIỀN]")),
                str(it.get("description", "")),
            ))
    else:
        els.append(Paragraph(
            "2.2. Hạ tầng triển khai: Bên A tự trang bị, duy trì và cung cấp môi trường máy chủ, tên miền, chứng chỉ bảo mật SSL và quyền truy cập kỹ thuật cần thiết để Bên B cài đặt, kiểm thử và triển khai Phần mềm lên môi trường vận hành chính thức (Production)."
        ))

    exclusions = scope.get("exclusions") or []
    els.append(Paragraph(
        "2.3. Các hạng mục loại trừ khỏi phạm vi Hợp đồng: Các hạng mục sau đây KHÔNG thuộc phạm vi công việc và giá trị Hợp đồng này, trừ khi hai Bên ký Phụ lục bổ sung:"
    ))
    for ex in exclusions or ["Các yêu cầu phát sinh ngoài danh mục phân hệ tại Phụ lục A sau khi chốt SRS."]:
        els.append(Bullet("", str(ex)))

    deps = scope.get("thirdPartyDependencies") or []
    if deps:
        els.append(Paragraph(
            "2.4. Phụ thuộc dịch vụ và API của bên thứ ba: Việc tích hợp và vận hành một số tính năng của Phần mềm phụ thuộc vào dịch vụ/API do bên thứ ba hoặc Bên A quản lý sau đây; Bên B không chịu trách nhiệm đối với sự cố gián đoạn, thay đổi chính sách giá hoặc thay đổi giao diện lập trình đơn phương từ các bên thứ ba này:"
        ))
        for dep in deps:
            els.append(Bullet("", str(dep)))
        sub_idx = "2.5"
    else:
        sub_idx = "2.4"

    sub_policy = str(scope.get("subcontractingPolicy") or "prior_written_consent").lower()
    if sub_policy == "prohibited":
        sub_text = (
            "Bên B không được chuyển nhượng Hợp đồng hoặc thuê nhà thầu phụ thực hiện bất kỳ phần công việc nào của Hợp đồng này nếu không có văn bản chấp thuận trước của Bên A."
        )
    elif sub_policy == "notify_prior_written":
        sub_text = (
            "Trường hợp Bên B sử dụng nhà thầu phụ hoặc chuyên gia cộng tác thực hiện một phần công việc thì phải thông báo trước bằng văn bản cho Bên A, ràng buộc nhà thầu phụ tuân thủ đầy đủ nghĩa vụ bảo mật, bảo vệ dữ liệu cá nhân và Bên B chịu trách nhiệm toàn bộ trước Bên A về chất lượng, tiến độ của phần công việc đó."
        )
    else:
        sub_text = (
            "Bên B chỉ được sử dụng nhà thầu phụ thực hiện một phần công việc sau khi có văn bản chấp thuận trước của Bên A; trong mọi trường hợp, Bên B phải ký thỏa thuận bảo mật và xử lý dữ liệu tương đương với nhà thầu phụ và chịu trách nhiệm toàn bộ trước Bên A về chất lượng, tiến độ và an toàn bảo mật của phần công việc giao thầu phụ."
        )
    infra_rule = str(scope.get("infraAccountOwnershipRule") or "").strip()
    els.append(Paragraph(f"{sub_idx}. Quản trị tài khoản hạ tầng và nhà thầu phụ: {infra_rule} {sub_text}".strip()))

    # ===== ĐIỀU 3: TIẾN ĐỘ, ĐỊA ĐIỂM VÀ HÌNH THỨC BÀN GIAO =====
    els.append(Heading(2, "ĐIỀU 3. TIẾN ĐỘ, ĐỊA ĐIỂM VÀ HÌNH THỨC BÀN GIAO"))
    milestones = sched.get("milestones") or []
    els.append(Paragraph(
        f"3.1. Tiến độ thực hiện: Tổng thời gian thực hiện dự kiến là {_strip_dot(sched.get('totalDurationText', '[CẦN ĐIỀN]'))}, "
        f"chia thành {len(milestones):02d} chặng công việc quy định chi tiết tại Phụ lục B, "
        f"{_strip_dot(sched.get('startTriggerCondition', 'tính từ ngày Hợp đồng có hiệu lực'))}."
    ))
    els.append(Paragraph(
        f"3.2. Địa điểm triển khai và bàn giao: {_strip_dot(sched.get('deliveryLocation', '[CẦN ĐIỀN - ĐỊA ĐIỂM TRIỂN KHAI]'))}."
    ))
    els.append(Paragraph(
        "3.3. Hình thức và danh mục Sản phẩm bàn giao: Bên B bàn giao Sản phẩm theo từng chặng (Demo/UAT) và bàn giao tổng thể khi đưa hệ thống vào vận hành chính thức (Go-live), bao gồm đầy đủ các hạng mục sau:"
    ))
    for dlv in (scope.get("deliverables") or ["Hệ thống phần mềm, mã nguồn và tài liệu hướng dẫn cài đặt/sử dụng."]):
        els.append(Bullet("", str(dlv)))

    ext_rule = (
        "Trường hợp Bên A chậm cung cấp thông tin nghiệp vụ, chậm bàn giao tài khoản/API tích hợp hoặc chậm phản hồi góp ý/nghiệm thu so với thời hạn cam kết thì thời hạn thực hiện của Bên B được tự động gia hạn tương ứng với số ngày chậm trễ thực tế của Bên A mà Bên B không bị coi là vi phạm tiến độ."
        if sched.get("clientDelayAutoExtension", True)
        else "Mọi điều chỉnh tiến độ do nguyên nhân từ Bên A phải được hai Bên xác nhận bằng Biên bản điều chỉnh tiến độ."
    )
    els.append(Paragraph(
        f"3.4. Biên bản bàn giao và điều chỉnh tiến độ khách quan: Mọi đợt bàn giao phải được lập thành Biên bản bàn giao có xác nhận của đại diện có thẩm quyền của hai Bên. {ext_rule}"
    ))

    # ===== ĐIỀU 4: KIỂM TRA, CHẠY THỬ (UAT) VÀ NGHIỆM THU =====
    els.append(Heading(2, "ĐIỀU 4. KIỂM TRA, CHẠY THỬ (UAT) VÀ NGHIỆM THU"))
    demo_days = safe_int(sched.get("demoReviewWorkDays"), 5)
    uat_days = safe_int(sched.get("uatReviewWorkDays"), 7)
    crit_days = safe_int(sched.get("criticalBugFixWorkDays"), 2)
    norm_days = safe_int(sched.get("normalBugFixWorkDays"), 5)
    els.append(Paragraph(
        f"4.1. Thời hạn kiểm tra, nghiệm thu: Trong thời hạn {demo_days:02d} ngày làm việc đối với từng chặng Demo và {uat_days:02d} ngày làm việc đối với đợt nghiệm thu chạy thử toàn hệ thống (UAT) hoặc nghiệm thu chính thức (Go-live) kể từ ngày nhận Sản phẩm bàn giao, Bên A tiến hành kiểm tra, chạy thử và đối chiếu với Tiêu chí nghiệm thu tại Phụ lục A."
    ))
    vendor_uat_extra = (
        " Mọi yêu cầu điều chỉnh ngoài Tài liệu đặc tả SRS hoặc mang tính chủ quan không phải lỗi kỹ thuật sẽ được chuyển sang Quy trình Yêu cầu thay đổi tại Điều 11."
        if perspective == "vendor_favorable" else ""
    )
    els.append(Paragraph(
        f"4.2. Thông báo và khắc phục lỗi trong nghiệm thu: Nếu phát hiện lỗi hoặc sai lệch so với Tài liệu đặc tả SRS, Bên A thông báo bằng văn bản (hoặc qua email chính thức/hệ thống quản lý lỗi đã thống nhất) kèm mô tả tái hiện lỗi cho Bên B. Bên B có trách nhiệm khắc phục miễn phí tối đa trong {crit_days:02d} ngày làm việc đối với lỗi nghiêm trọng (làm gián đoạn chức năng cốt lõi hoặc sai lệch số liệu tài chính/nghiệp vụ) và tối đa {norm_days:02d} ngày làm việc đối với lỗi thông thường/giao diện.{vendor_uat_extra}"
    ))
    if sched.get("deemedAcceptanceEnabled", True) and perspective != "client_favorable":
        els.append(Paragraph(
            "4.3. Điều kiện nghiệm thu (bao gồm cơ chế nghiệm thu mặc nhiên): Sản phẩm bàn giao được coi là đã nghiệm thu khi xảy ra một trong các trường hợp sau: (i) Hai Bên ký Biên bản bàn giao và nghiệm thu theo mẫu tại Phụ lục C; hoặc (ii) Hết thời hạn kiểm tra quy định tại Khoản 4.1 mà Bên A không gửi thông báo lỗi bằng văn bản cho Bên B mà không có lý do chính đáng; hoặc (iii) Bên A chính thức đưa Phần mềm vào khai thác, sử dụng trong hoạt động thực tế."
        ))
    else:
        els.append(Paragraph(
            "4.3. Điều kiện nghiệm thu: Sản phẩm bàn giao chỉ được coi là hoàn thành nghiệm thu khi đáp ứng đầy đủ Tiêu chí nghiệm thu tại Phụ lục A, không còn lỗi nghiêm trọng ảnh hưởng vận hành và được đại diện có thẩm quyền của hai Bên ký Biên bản bàn giao và nghiệm thu theo mẫu tại Phụ lục C."
        ))
    els.append(Paragraph(
        "4.4. Bảo lưu trách nhiệm bảo hành: Việc nghiệm thu không miễn trừ trách nhiệm bảo hành của Bên B đối với các lỗi ẩn do mã nguồn hoặc lỗi kỹ thuật phát sinh trong thời gian bảo hành quy định tại Điều 10."
    ))

    # ===== ĐIỀU 5: GIÁ TRỊ HỢP ĐỒNG, THUẾ GTGT VÀ THANH TOÁN =====
    els.append(Heading(2, "ĐIỀU 5. GIÁ TRỊ HỢP ĐỒNG, THUẾ GTGT VÀ PHƯƠNG THỨC THANH TOÁN"))
    model_desc = (
        "theo hình thức trọn gói cố định phạm vi (Fixed-Price)"
        if pricing_model == "fixed_price"
        else "theo hình thức Thời gian và Nguồn lực có Trần ngân sách tối đa (Time & Material with Cap)"
    )
    els.append(Paragraph(
        f"5.1. Giá trị Hợp đồng: Tổng giá trị Hợp đồng được xác lập {model_desc}, phân tách rõ phần phát triển Phần mềm và phần Hạ tầng (nếu có) như sau:"
    ))

    summary_rows: list[list[str]] = []
    bold_rows: set[int] = set()
    shaded_rows: set[int] = set()
    summary_colspan: dict[int, list[tuple[int, str, str]]] = {}
    stt = 1
    for m in modules:
        sub = safe_int(m.get("subtotalVnd"), 0) or sum(safe_int(f.get("amountVnd"), 0) for f in (m.get("features") or []))
        f_cnt = len(m.get("features") or [])
        summary_rows.append([str(stt), f"{m.get('name', '[CẦN ĐIỀN]')} ({f_cnt:02d} nhóm tính năng)", fmt_vnd(sub)])
        stt += 1
    sw_total_idx = len(summary_rows)
    sw_lbl = "Cộng Phần I – Phát triển / Gia công Phần mềm (KCT GTGT)" if fin["softwareVatExempt"] else "Cộng Phần I – Phát triển / Gia công Phần mềm"
    summary_rows.append(["", sw_lbl, fmt_vnd(fin["softwareSubtotal"])])
    summary_colspan[sw_total_idx] = [(2, sw_lbl, "left"), (1, fmt_vnd(fin["softwareSubtotal"]), "right")]
    bold_rows.add(sw_total_idx)
    shaded_rows.add(sw_total_idx)

    if infra_items:
        for it in infra_items:
            summary_rows.append([str(stt), str(it.get("name", "[CẦN ĐIỀN]")), fmt_vnd(safe_int(it.get("amountVnd"), 0))])
            stt += 1
        inf_total_idx = len(summary_rows)
        inf_lbl = "Cộng Phần II – Hạ tầng & Triển khai tách riêng"
        summary_rows.append(["", inf_lbl, fmt_vnd(fin["infraSubtotal"])])
        summary_colspan[inf_total_idx] = [(2, inf_lbl, "left"), (1, fmt_vnd(fin["infraSubtotal"]), "right")]
        bold_rows.add(inf_total_idx)
        shaded_rows.add(inf_total_idx)

    pre_idx = len(summary_rows)
    summary_rows.append(["", "TỔNG GIÁ TRỊ TRƯỚC THUẾ GTGT", fmt_vnd(fin["totalPreTax"])])
    summary_colspan[pre_idx] = [(2, "TỔNG GIÁ TRỊ TRƯỚC THUẾ GTGT", "left"), (1, fmt_vnd(fin["totalPreTax"]), "right")]
    bold_rows.add(pre_idx)

    if fin["softwareVatExempt"] and fin["infraSubtotal"] == 0:
        vat_label = "Thuế GTGT (Phần mềm không chịu thuế GTGT — K21 Điều 5 Luật 48/2024/QH15)"
    elif fin["softwareVatExempt"]:
        rates_str = "/".join(fmt_pct(r) for r in (fin["infraRatesSeen"] or [fin["infraDefaultVatRate"]]))
        vat_label = f"Thuế GTGT (Phần mềm: KCT; Phần Hạ tầng tách riêng: {rates_str})"
    else:
        vat_label = f"Thuế GTGT (Phần mềm {fmt_pct(fin['softwareVatRate'])}; Hạ tầng {fmt_pct(fin['infraDefaultVatRate'])})"
    vat_idx = len(summary_rows)
    summary_rows.append(["", vat_label, fmt_vnd(fin["totalVat"])])
    summary_colspan[vat_idx] = [(2, vat_label, "left"), (1, fmt_vnd(fin["totalVat"]), "right")]

    grand_idx = len(summary_rows)
    grand_lbl = "TỔNG GIÁ TRỊ THANH TOÁN (ĐÃ BAO GỒM THUẾ GTGT NẾU CÓ)"
    summary_rows.append(["", grand_lbl, fmt_vnd(fin["grandTotal"])])
    summary_colspan[grand_idx] = [(2, grand_lbl, "left"), (1, fmt_vnd(fin["grandTotal"]), "right")]
    bold_rows.add(grand_idx)
    shaded_rows.add(grand_idx)

    els.append(TableBlock(
        headers=["STT", "Hạng mục công việc", "Thành tiền (VNĐ)"],
        rows=summary_rows,
        col_widths_pct=[8, 68, 24],
        alignments=["center", "left", "right"],
        bold_rows=bold_rows,
        shaded_rows=shaded_rows,
        colspan_rows=summary_colspan,
    ))
    els.append(Paragraph(
        f"Bằng chữ: {fin['grandTotalWords']} (trong đó giá trị trước thuế là {fmt_vnd(fin['totalPreTax'])} VNĐ — {fin['totalPreTaxWords']}; thuế GTGT là {fmt_vnd(fin['totalVat'])} VNĐ).",
        italic=True, bold=False, space_before=4, space_after=5,
    ))
    if pricing_model == "tm_with_cap":
        tm_note = _strip_dot(meta.get("tmMonthlyRateCapNote") or "[CẦN ĐIỀN - BẢNG ĐƠN GIÁ NGÀY CÔNG (RATE CARD) VÀ NGƯỠNG CẢNH BÁO TRẦN NGÂN SÁCH]")
        els.append(Paragraph(
            f"Cơ chế đối soát Thời gian & Nguồn lực có trần (T&M with Cap): {tm_note}. Bên B lập Bảng chấm công (Timesheet) và Báo cáo kết quả Sprint định kỳ để Bên A xác nhận làm căn cứ thanh toán; tổng số tiền thanh toán không vượt quá mức trần ngân sách trên nếu chưa có Phụ lục nâng trần được hai Bên ký duyệt."
        ))

    vat_note = str(pricing.get("vatSeparationNote") or "").strip()
    els.append(Paragraph(f"5.2. Quy định về thuế GTGT và hóa đơn điện tử: {vat_note}"))
    els.append(Paragraph(
        f"5.3. Đồng tiền và phương thức thanh toán: {pricing.get('paymentMethod', 'Chuyển khoản ngân hàng bằng Đồng Việt Nam (VNĐ).')}"
    ))

    inst_list = fin["installments"]
    els.append(Paragraph(
        f"5.4. Tiến độ thanh toán: Việc thanh toán được thực hiện thành {len(inst_list):02d} đợt tương ứng với các mốc triển khai tại Phụ lục B:"
    ))
    if inst_list:
        for inst in inst_list:
            pct_str = fmt_pct(inst["percentNum"])
            due_d = safe_int(inst.get("dueWorkDays"), 5)
            els.append(Bullet(
                f"{inst.get('stage', 'Đợt')} ({pct_str} — {fmt_vnd(inst['amountGrandTotal'])} VNĐ)",
                f"Thanh toán trong vòng {due_d:02d} ngày làm việc {_strip_dot(inst.get('dueTrigger', ''))}. Điều kiện & chứng từ: {inst.get('conditionAndDocs', '')}",
            ))
    else:
        els.append(Bullet("Lịch thanh toán", "[CẦN ĐIỀN - CÁC ĐỢT THANH TOÁN CÓ TỔNG TỶ LỆ = 100%]"))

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
        f"5.5. Xử lý chậm thanh toán và quyền tạm dừng: {interest_body} Nếu việc chậm thanh toán kéo dài quá {susp_d:02d} ngày làm việc sau khi Bên B đã gửi thông báo nhắc bằng văn bản, Bên B có quyền tạm dừng thực hiện công việc và tiến độ Hợp đồng được tự động lùi tương ứng cho đến khi Bên B nhận đủ khoản thanh toán đến hạn."
    ))

    # ===== ĐIỀU 6: QUYỀN VÀ NGHĨA VỤ CỦA CÁC BÊN =====
    els.append(Heading(2, "ĐIỀU 6. QUYỀN VÀ NGHĨA VỤ CỦA CÁC BÊN"))
    wm = safe_int(warranty.get("warrantyMonths"), 6)
    els.append(Paragraph(
        f"6.1. Quyền của Bên A: Yêu cầu Bên B thực hiện đúng phạm vi phân hệ, tiêu chuẩn kỹ thuật, bảo mật và tiến độ tại Phụ lục A và Phụ lục B; kiểm tra, giám sát tiến độ định kỳ; từ chối nghiệm thu nếu Sản phẩm không đạt Tiêu chí nghiệm thu; yêu cầu bảo hành, khắc phục lỗi kỹ thuật miễn phí trong thời hạn {wm:02d} tháng theo Điều 10."
    ))
    els.append(Paragraph(
        "6.2. Nghĩa vụ của Bên A: Cử nhân sự đầu mối có thẩm quyền phối hợp xuyên suốt dự án; cung cấp đầy đủ, kịp thời tài liệu nghiệp vụ, biểu mẫu, thông số kết nối API bên thứ ba và môi trường (nếu thuộc trách nhiệm Bên A); tiến hành kiểm thử, nghiệm thu và thanh toán đúng hạn; chịu trách nhiệm hoàn toàn về tính hợp pháp của dữ liệu, nội dung nghiệp vụ và việc thu thập sự đồng ý hợp lệ của chủ thể dữ liệu cá nhân đưa vào Phần mềm."
    ))
    els.append(Paragraph(
        f"6.3. Quyền của Bên B: Nhận thanh toán đầy đủ, đúng hạn; yêu cầu Bên A phối hợp cung cấp thông tin đầu vào và phản hồi nghiệm thu đúng thời hạn; đề xuất điều chỉnh giá và tiến độ qua quy trình CR khi Bên A thay đổi yêu cầu ngoài Phụ lục A; tạm dừng công việc nếu Bên A chậm thanh toán quá {susp_d:02d} ngày làm việc sau khi đã nhắc bằng văn bản."
    ))
    els.append(Paragraph(
        "6.4. Nghĩa vụ của Bên B: Bố trí đội ngũ nhân sự có năng lực chuyên môn phù hợp; bảo đảm Phần mềm vận hành ổn định, an toàn, tuân thủ quy định pháp luật hiện hành về sở hữu trí tuệ, công nghiệp công nghệ số, dữ liệu, bảo vệ dữ liệu cá nhân, an ninh mạng và giao dịch điện tử; bàn giao đầy đủ mã nguồn, tài liệu và đào tạo chuyển giao; bảo mật tuyệt đối thông tin, dữ liệu của Bên A; kịp thời cảnh báo các rủi ro kỹ thuật, hạ tầng hoặc pháp lý phát sinh trong quá trình thực hiện."
    ))

    # ===== ĐIỀU 7: QUYỀN SỞ HỮU TRÍ TUỆ, OSS VÀ CÔNG CỤ AI =====
    els.append(Heading(2, "ĐIỀU 7. QUYỀN SỞ HỮU TRÍ TUỆ, MÃ NGUỒN MỞ VÀ CÔNG CỤ AI"))
    own_model = str(ip.get("ownershipModel") or "full_transfer_on_full_payment").lower()
    if own_model == "full_transfer_per_milestone":
        ip_main = (
            "Bên A trở thành chủ sở hữu hợp pháp toàn bộ quyền tài sản và quyền công bố tác phẩm đối với phần Sản phẩm bàn giao, mã nguồn và cơ sở dữ liệu thiết kế riêng của từng chặng ngay tại thời điểm Bên A hoàn tất thanh toán 100% giá trị đợt thanh toán tương ứng với chặng đó"
        )
    elif own_model == "co_ownership":
        ip_main = (
            "Hai Bên là đồng chủ sở hữu đối với Phần mềm và mã nguồn phát triển riêng theo Hợp đồng này kể từ thời điểm Bên A hoàn tất thanh toán 100% giá trị Hợp đồng; việc khai thác thương mại cho bên thứ ba đối với Phần mềm đồng sở hữu phải có thỏa thuận riêng bằng văn bản giữa hai Bên"
        )
    elif own_model == "exclusive_license":
        ip_main = (
            "Bên B cấp cho Bên A quyền sử dụng độc quyền, vĩnh viễn, không hủy ngang trong phạm vi lĩnh vực kinh doanh của Bên A đối với Phần mềm và mã nguồn tùy chỉnh được tạo ra theo Hợp đồng này kể từ thời điểm Bên A hoàn tất thanh toán 100% giá trị Hợp đồng"
        )
    else:
        ip_main = (
            "Bên A là chủ sở hữu hợp pháp toàn bộ quyền tài sản và quyền công bố tác phẩm đối với Phần mềm, mã nguồn, cơ sở dữ liệu thiết kế riêng và các Sản phẩm bàn giao được tạo ra theo Hợp đồng này kể từ thời điểm Bên A hoàn tất thanh toán 100% giá trị Hợp đồng"
        )
    els.append(Paragraph(
        f"7.1. Quyền sở hữu đối với Phần mềm và quyền sửa chữa, nâng cấp: Căn cứ Điều 22 và Khoản 2 Điều 39 Luật Sở hữu trí tuệ số 50/2005/QH11 (được sửa đổi, bổ sung đến Luật số 131/2025/QH15), {ip_main}, trừ các thành phần có trước quy định tại Khoản 7.2 và phần mềm mã nguồn mở tại Khoản 7.3. Đồng thời, căn cứ Khoản 1 Điều 22 Luật Sở hữu trí tuệ, hai Bên thống nhất thỏa thuận bằng văn bản rằng kể từ thời điểm nhận chuyển giao quyền nêu trên, Bên A có toàn quyền tự mình hoặc thuê bên thứ ba bảo trì, sửa chữa, chỉnh sửa mã nguồn và nâng cấp Phần mềm mà không bị coi là xâm phạm quyền bảo vệ sự toàn vẹn tác phẩm của tác giả."
    ))
    els.append(Paragraph(f"7.2. Tài sản trí tuệ có trước (Background IP) của Bên B: {ip.get('backgroundIpLicenseRule', '')}"))
    oss_list = ", ".join(str(x) for x in (ip.get("openSourceAllowedLicenses") or ["MIT", "Apache-2.0", "BSD"]))
    els.append(Paragraph(
        f"7.3. Thành phần mã nguồn mở (Open-Source Software): Bên B được phép sử dụng các thư viện, thành phần mã nguồn mở có giấy phép hợp pháp, thông dụng ({oss_list}) và có nghĩa vụ cung cấp danh mục kèm giấy phép tương ứng (SBOM/License list) khi bàn giao. {ip.get('copyleftRestrictionRule', '')}"
    ))
    els.append(Paragraph(f"7.4. Sử dụng công cụ Trí tuệ nhân tạo (AI) trong lập trình: {ip.get('aiCodingToolPolicy', '')}"))
    els.append(Paragraph(
        "7.5. Cam kết không xâm phạm quyền SHTT bên thứ ba: Bên B cam kết Sản phẩm bàn giao là kết quả lao động sáng tạo hợp pháp, không sao chép trái phép và không xâm phạm quyền sở hữu trí tuệ của bất kỳ bên thứ ba nào. Nếu phát sinh khiếu nại hoặc tranh chấp bản quyền do lỗi của Bên B, Bên B chịu trách nhiệm giải quyết bằng chi phí của mình và bồi hoàn toàn bộ thiệt hại trực tiếp, thực tế hợp lý phát sinh cho Bên A."
    ))
    els.append(Paragraph(f"7.6. Bàn giao mã nguồn bảo đảm tự chủ vận hành: {ip.get('sourceCodeAutonomyRule', '')}"))

    # ===== ĐIỀU 8: BẢO MẬT THÔNG TIN, BẢO VỆ DLCN & QUẢN TRỊ DỮ LIỆU =====
    els.append(Heading(2, "ĐIỀU 8. BẢO MẬT THÔNG TIN, BẢO VỆ DỮ LIỆU CÁ NHÂN VÀ QUẢN TRỊ DỮ LIỆU"))
    nda_yrs = safe_int(data_sec.get("ndaSurvivalYears"), 3)
    els.append(Paragraph(
        f"8.1. Bảo mật thông tin (NDA): Mỗi Bên cam kết giữ bí mật tuyệt đối mọi thông tin kinh doanh, tài chính, kỹ thuật, mã nguồn, danh sách khách hàng/đối tác và tài liệu nội bộ của Bên kia tiếp nhận được trong quá trình thực hiện Hợp đồng; không tiết lộ cho bên thứ ba nếu chưa có sự đồng ý trước bằng văn bản của Bên kia, trừ trường hợp theo yêu cầu hợp pháp của cơ quan nhà nước có thẩm quyền. Nghĩa vụ bảo mật tiếp tục có hiệu lực trong thời hạn {nda_yrs:02d} năm kể từ ngày Hợp đồng chấm dứt hoặc thanh lý."
    ))
    uses_pii = bool(data_sec.get("usesPersonalData", True))
    if uses_pii:
        els.append(Paragraph(
            "8.2. Phân định vai trò và tuân thủ pháp luật bảo vệ dữ liệu cá nhân: Hai Bên tuân thủ nghiêm ngặt Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15, Nghị định số 356/2025/NĐ-CP, Nghị định số 330/2026/NĐ-CP và Thỏa thuận xử lý dữ liệu cá nhân tại Phụ lục D. Theo đó, Bên A giữ vai trò là Bên kiểm soát dữ liệu cá nhân (chịu trách nhiệm độc lập về việc thông báo, thu thập sự đồng ý tách từng mục đích của chủ thể dữ liệu và thực hiện thủ tục lập/nộp Hồ sơ đánh giá tác động xử lý dữ liệu cá nhân tới Cục A05 – Bộ Công an nếu thuộc diện bắt buộc); Bên B chỉ đóng vai trò Bên xử lý dữ liệu cá nhân trong phạm vi được Bên A ủy quyền bằng văn bản để kiểm thử, triển khai hoặc hỗ trợ kỹ thuật/bảo hành."
        ))
        if data_sec.get("mockDataInDevUatRule", True):
            els.append(Paragraph(
                "8.3. Nguyên tắc dùng dữ liệu giả (Mock Data) khi phát triển và bàn giao toàn quyền quản trị khi Go-live: (i) Trong toàn bộ giai đoạn phát triển, kiểm thử và chạy thử UAT, hai Bên chỉ sử dụng dữ liệu giả định/dữ liệu mẫu (mock/dummy data); Bên A không gửi và Bên B không lưu trữ dữ liệu cá nhân thật trên thiết bị cá nhân hay môi trường phát triển của Bên B; (ii) Tại thời điểm Go-live, Bên B bàn giao toàn bộ tài khoản quản trị gốc cho Bên A để Bên A tự đổi mật khẩu quản trị và trực tiếp nhập liệu dữ liệu thật; (iii) Trong thời gian bảo hành, nếu cần Bên B truy cập hệ thống để sửa lỗi, Bên A chỉ cấp tài khoản truy cập tạm thời theo đúng phạm vi cần thiết và thu hồi ngay khi hoàn tất."
            ))
        else:
            els.append(Paragraph(
                "8.3. Kiểm soát truy cập dữ liệu trong triển khai: Trường hợp cần sử dụng dữ liệu thật phục vụ di chuyển dữ liệu (data migration) hoặc kiểm thử tích hợp, Bên A ban hành văn bản ủy quyền phạm vi cụ thể, dữ liệu phải được ẩn danh/mã hóa tối đa và Bên B phải xóa hoàn toàn bản sao tạm ngay sau khi hoàn thành tác vụ."
            ))

        sens_list = data_sec.get("sensitivePersonalDataCategories") or []
        child_flag = bool(data_sec.get("childrenDataInvolved", False))
        child_clause = (
            " Do Phần mềm có liên quan đến dữ liệu cá nhân của trẻ em dưới 16 tuổi, hệ thống phải thiết kế cơ chế xác minh độ tuổi và thu thập sự đồng ý của cha, mẹ hoặc người đại diện theo pháp luật (và sự đồng ý của cả trẻ em từ đủ 07 tuổi trở lên khi công bố thông tin đời sống riêng tư) theo đúng Điều 24 Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15."
            if child_flag else ""
        )
        if sens_list:
            sens_desc = "; ".join(str(x) for x in sens_list)
            sens_cite = "" if "Điều 4" in sens_desc else " (theo Khoản 1 Điều 4 Nghị định 356/2025/NĐ-CP)"
            els.append(Paragraph(
                f"8.4. Bảo vệ dữ liệu cá nhân nhạy cảm và nhóm yếu thế: Đối với {sens_desc}{sens_cite}, Bên B triển khai các biện pháp bảo vệ kỹ thuật tăng cường gồm mã hóa đường truyền HTTPS/TLS, băm mật khẩu một chiều, lưu tệp nhạy cảm trong vùng lưu trữ riêng tư (Private Storage/Signed URL), phân quyền tối thiểu (RBAC), lưu nhật ký truy cập (Audit Log) và kiểm soát quyền xuất dữ liệu.{child_clause}"
            ))
        else:
            els.append(Paragraph(
                f"8.4. Bảo vệ dữ liệu định danh và dữ liệu cần bảo vệ tăng cường: Phần mềm không xử lý dữ liệu cá nhân nhạy cảm theo Khoản 1 Điều 4 Nghị định 356/2025/NĐ-CP; đối với dữ liệu cá nhân cơ bản và thông tin tài khoản, Bên B áp dụng các biện pháp bảo vệ kỹ thuật gồm mã hóa đường truyền HTTPS/TLS, băm mật khẩu một chiều, phân quyền tối thiểu (RBAC), lưu nhật ký truy cập (Audit Log) và kiểm soát quyền xuất dữ liệu.{child_clause}"
            ))

        residency = str(data_sec.get("dataResidency") or "vietnam_only").lower()
        if residency == "cross_border_approved":
            cb = data_sec.get("crossBorderDetails") or {}
            countries = ", ".join(str(x) for x in (cb.get("recipientCountries") or ["[CẦN ĐIỀN - QUỐC GIA TIẾP NHẬN]"]))
            services = ", ".join(str(x) for x in (cb.get("services") or ["[CẦN ĐIỀN - DỊCH VỤ NƯỚC NGOÀI]"]))
            dtia_resp = _strip_dot(cb.get("dtiaResponsibility") or "[CẦN ĐIỀN - PHÂN ĐỊNH TRÁCH NHIỆM NỘP DTIA]")
            els.append(Paragraph(
                f"8.5. Chuyển dữ liệu cá nhân xuyên biên giới có kiểm soát (Điều 20 Luật 91/2025 & Điều 17–18 NĐ 356/2025): Hai Bên thống nhất Phần mềm được phép kết nối/lưu trữ có kiểm soát trên các dịch vụ đặt tại {countries} ({services}) theo đúng phạm vi đã được Bên A chấp thuận và thỏa thuận đủ 07 nội dung bắt buộc tại Phụ lục D (theo Khoản 1 Điều 7 và Điều 17 Nghị định 356/2025/NĐ-CP). Trách nhiệm lập Hồ sơ đánh giá tác động chuyển dữ liệu cá nhân xuyên biên giới (DTIA — Mẫu 01a + Mẫu 09 nộp Cục A05 trong 60 ngày): {dtia_resp}. Ngoài danh mục dịch vụ đã được Bên A chấp thuận bằng văn bản, Bên B tuyệt đối không tự ý chuyển dữ liệu cá nhân ra nước ngoài."
            ))
        else:
            els.append(Paragraph(
                "8.5. Lưu trữ dữ liệu 100% tại lãnh thổ Việt Nam (không chuyển dữ liệu xuyên biên giới): Toàn bộ máy chủ ứng dụng, cơ sở dữ liệu, bản sao lưu và kho lưu trữ tệp đính kèm bắt buộc phải đặt tại Trung tâm dữ liệu (Datacenter) trong lãnh thổ nước Cộng hòa xã hội chủ nghĩa Việt Nam. Các Bên cam kết không tự ý chuyển hoặc lưu trữ dữ liệu cá nhân ra máy chủ đặt ngoài lãnh thổ Việt Nam nhằm tuân thủ đồng bộ Luật Dữ liệu số 60/2024/QH15, Luật An ninh mạng số 116/2025/QH15 và tránh phát sinh thủ tục chuyển dữ liệu xuyên biên giới theo Điều 20 Luật 91/2025/QH15 & Điều 17–18 Nghị định 356/2025/NĐ-CP. Trường hợp sau này Bên A chủ động chuyển hạ tầng ra nước ngoài, Bên A tự chịu trách nhiệm lập và nộp Hồ sơ DTIA gửi Cục A05 – Bộ Công an theo đúng quy định pháp luật."
            ))

        els.append(Paragraph(
            "8.6. Quản trị và quyền sở hữu dữ liệu: Căn cứ Luật Dữ liệu số 60/2024/QH15 và Nghị định số 165/2025/NĐ-CP, toàn bộ dữ liệu nghiệp vụ và dữ liệu cá nhân phát sinh trên Phần mềm thuộc quyền sở hữu, quản trị duy nhất của Bên A. Bên B tuyệt đối không sao chép, khai thác thương mại, chia sẻ cho bên thứ ba hoặc sử dụng dữ liệu của Bên A để huấn luyện mô hình AI. Phần mềm hỗ trợ xuất dữ liệu theo định dạng chuẩn (Excel/PDF/API hoặc bản sao CSDL) để Bên A toàn quyền chủ động dữ liệu."
        ))

        notify_hrs = safe_int(data_sec.get("incidentNotifyHoursBToA"), 24)
        els.append(Paragraph(
            f"8.7. Thông báo và ứng phó sự cố vi phạm dữ liệu cá nhân: Khi phát hiện bất kỳ sự cố rò rỉ, mất mát, phá hủy hoặc truy cập trái phép dữ liệu cá nhân thuộc phạm vi quản lý/xử lý của mình, Bên B phải thông báo khẩn cấp cho Bên A trong vòng tối đa {notify_hrs:02d} giờ kể từ thời điểm phát hiện, đồng thời phối hợp khoanh vùng, bảo toàn nhật ký hệ thống và khắc phục hậu quả để Bên A kịp thời gửi Thông báo theo Mẫu số 08 cho Cục A05 – Bộ Công an (và thông báo cho chủ thể dữ liệu nếu liên quan dữ liệu vị trí/sinh trắc học) chậm nhất trong thời hạn 72 (bảy mươi hai) giờ theo Điều 23 Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 và Điều 28–29 Nghị định số 356/2025/NĐ-CP."
        ))
    else:
        els.append(Paragraph(
            "8.2. Quản trị và quyền sở hữu dữ liệu: Căn cứ Luật Dữ liệu số 60/2024/QH15 và Nghị định số 165/2025/NĐ-CP, toàn bộ dữ liệu phát sinh trên Phần mềm thuộc quyền sở hữu duy nhất của Bên A. Hai Bên xác nhận Phần mềm không xử lý dữ liệu cá nhân; trường hợp phát sinh xử lý dữ liệu cá nhân trong quá trình mở rộng sau này, hai Bên sẽ kích hoạt đầy đủ Phụ lục D theo Luật 91/2025/QH15 và Nghị định 356/2025/NĐ-CP."
        ))

    # ===== ĐIỀU 9: AN NINH MẠNG, ATTT VÀ GIAO DỊCH ĐIỆN TỬ =====
    els.append(Heading(2, "ĐIỀU 9. AN NINH MẠNG, AN TOÀN HỆ THỐNG THÔNG TIN VÀ GIAO DỊCH ĐIỆN TỬ"))
    sec_lvl = str(data_sec.get("infoSystemSecurityLevel") or "Cấp độ 1 hoặc Cấp độ 2 theo quy mô hệ thống (Nghị định 331/2026/NĐ-CP)")
    els.append(Paragraph(
        "9.1. Bảo đảm an ninh mạng và an toàn hệ thống thông tin theo cấp độ: Trong quá trình thiết kế, lập trình và cấu hình triển khai, Bên B cam kết đáp ứng yêu cầu kỹ thuật về bảo vệ an ninh mạng theo Luật An ninh mạng số 116/2025/QH15, Nghị định số 331/2026/NĐ-CP và Nghị định số 333/2026/NĐ-CP:"
    ))
    for sm in (data_sec.get("securityMeasures") or ["Áp dụng biện pháp bảo mật ứng dụng web chuẩn OWASP, HTTPS/TLS, tường lửa và sao lưu tự động."]):
        els.append(Bullet("", str(sm)))
    els.append(Bullet("", "Bảo đảm Phần mềm không chứa mã độc, phần mềm gián điệp, cửa hậu (backdoor) hoặc bất kỳ cơ chế thu thập, truyền tải dữ liệu trái phép nào."))
    els.append(Bullet("", f"Phối hợp với Bên A cung cấp thông tin kỹ thuật phục vụ lập hồ sơ đề xuất cấp độ an ninh mạng hệ thống thông tin ({sec_lvl}) và xử lý lỗ hổng bảo mật phát sinh trong thời gian bảo hành."))

    if data_sec.get("eInvoiceOrETransactionCompliance", False):
        etx_note = _strip_dot(data_sec.get("eInvoiceOrETransactionNote") or "")
        if etx_note and "20/2023/QH15" in etx_note:
            els.append(Paragraph(f"9.2. Tuân thủ pháp luật về giao dịch điện tử và chứng từ/hóa đơn điện tử: {etx_note}."))
        elif etx_note:
            els.append(Paragraph(
                f"9.2. Tuân thủ pháp luật về giao dịch điện tử và chứng từ/hóa đơn điện tử: {etx_note}. "
                "Các chứng từ điện tử và nhật ký xác nhận trên Phần mềm bảo đảm tính toàn vẹn, khả năng tra cứu và chống chỉnh sửa trái phép theo Luật Giao dịch điện tử số 20/2023/QH15, Nghị định số 137/2024/NĐ-CP và Nghị định số 23/2025/NĐ-CP."
            ))
        else:
            els.append(Paragraph(
                "9.2. Tuân thủ pháp luật về giao dịch điện tử và chứng từ/hóa đơn điện tử: Các chứng từ điện tử, hóa đơn điện tử và nhật ký xác nhận trên Phần mềm bảo đảm tính toàn vẹn, khả năng tra cứu và chống chỉnh sửa trái phép theo Luật Giao dịch điện tử số 20/2023/QH15, Nghị định số 137/2024/NĐ-CP, Nghị định số 23/2025/NĐ-CP, Nghị định số 123/2020/NĐ-CP (sửa đổi bởi Nghị định 70/2025/NĐ-CP) và Thông tư số 32/2025/TT-BTC."
            ))
    else:
        els.append(Paragraph(
            "9.2. Tuân thủ pháp luật về giao dịch điện tử: Các thông điệp dữ liệu, bản ghi phê duyệt và nhật ký xác nhận điện tử trên Phần mềm bảo đảm tính toàn vẹn, khả năng kiểm chứng và lưu trữ tra cứu theo Luật Giao dịch điện tử số 20/2023/QH15, Nghị định số 137/2024/NĐ-CP và Nghị định số 23/2025/NĐ-CP."
        ))

    # ===== ĐIỀU 10: BẢO HÀNH, HỖ TRỢ KỸ THUẬT (SLA) VÀ NÂNG CẤP =====
    els.append(Heading(2, "ĐIỀU 10. BẢO HÀNH, HỖ TRỢ KỸ THUẬT (SLA) VÀ NÂNG CẤP"))
    els.append(Paragraph(
        f"10.1. Thời gian bảo hành: {wm:02d} tháng miễn phí kể từ ngày hai Bên ký Biên bản bàn giao và nghiệm thu chính thức (Go-live)."
    ))
    els.append(Paragraph(
        "10.2. Phạm vi bảo hành: Trong thời gian bảo hành, Bên B chịu trách nhiệm khắc phục miễn phí các lỗi kỹ thuật phát sinh do lỗi mã nguồn (code), lỗi thiết kế hoặc lỗi cấu hình triển khai của Bên B so với Tài liệu đặc tả SRS đã phê duyệt. Phạm vi bảo hành không bao gồm các yêu cầu thay đổi nghiệp vụ, chỉnh sửa giao diện theo sở thích mới hoặc phát triển tính năng mới."
    ))
    resp_h = safe_int(warranty.get("slaInitialResponseHours"), 4)
    crit_fix = str(warranty.get("slaCriticalFixHours") or "08 đến 24 giờ làm việc")
    med_fix = safe_int(warranty.get("slaMediumFixWorkDays"), 2)
    low_fix = safe_int(warranty.get("slaLowFixWorkDays"), 5)
    els.append(Paragraph(
        f"10.3. Kênh hỗ trợ và Cam kết mức độ dịch vụ (SLA): Bên B tiếp nhận yêu cầu hỗ trợ qua {warranty.get('supportChannels', 'Email chính thức')} trong {warranty.get('supportHours', 'Giờ hành chính')} với các mốc SLA sau:"
    ))
    els.append(TableBlock(
        headers=["Mức độ sự cố", "Mô tả phân loại", "Phản hồi ban đầu", "Thời gian khắc phục mục tiêu"],
        rows=[
            ["Nghiêm trọng (Critical)", "Hệ thống ngừng hoạt động hoàn toàn hoặc lỗi làm sai lệch dữ liệu nghiệp vụ/tài chính cốt lõi", f"≤ {resp_h:02d} giờ làm việc", f"{crit_fix}"],
            ["Trung bình (Medium)", "Ảnh hưởng một phần chức năng nhưng hệ thống vẫn vận hành được hoặc có phương án thay thế tạm", f"≤ {resp_h:02d} giờ làm việc", f"≤ {med_fix:02d} ngày làm việc"],
            ["Thấp (Low)", "Lỗi hiển thị, giao diện, câu chữ hoặc bất tiện nhỏ không ảnh hưởng luồng nghiệp vụ", f"≤ {resp_h:02d} giờ làm việc", f"≤ {low_fix:02d} ngày làm việc"],
        ],
        col_widths_pct=[20, 42, 18, 20],
        alignments=["left", "left", "center", "center"],
    ))
    els.append(Paragraph(
        "10.4. Các trường hợp loại trừ bảo hành miễn phí: Bên B được miễn trách nhiệm bảo hành miễn phí đối với các sự cố phát sinh từ:",
        space_before=5,
    ))
    for wex in (warranty.get("warrantyExclusions") or ["Bên A hoặc bên thứ ba tự ý sửa mã nguồn hoặc cấu hình máy chủ."]):
        els.append(Bullet("", str(wex)))
    els.append(Paragraph(f"10.5. Bảo trì sau bảo hành và nâng cấp: {warranty.get('postWarrantyMaintenanceOption', '')}"))

    # ===== ĐIỀU 11: QUẢN LÝ THAY ĐỔI PHẠM VI (CHANGE REQUEST) =====
    els.append(Heading(2, "ĐIỀU 11. THAY ĐỔI PHẠM VI CÔNG VIỆC (CHANGE REQUEST)"))
    cr_days = safe_int(cr_liab.get("crResponseWorkDays"), 3)
    els.append(Paragraph(
        "11.1. Mọi yêu cầu thay đổi, bổ sung hoặc điều chỉnh tính năng ngoài Tài liệu đặc tả SRS và Phụ lục A phải được lập thành Yêu cầu thay đổi (Change Request – CR) bằng văn bản (hoặc qua email chính thức/hệ thống quản lý dự án đã thống nhất), nêu rõ nội dung, mục tiêu và mức độ ưu tiên."
    ))
    els.append(Paragraph(
        f"11.2. Trong vòng {cr_days:02d} ngày làm việc kể từ khi nhận được Yêu cầu thay đổi hợp lệ, Bên B đánh giá tác động kỹ thuật và gửi Bên A đề xuất điều chỉnh chi phí phát sinh cùng tiến độ thực hiện tương ứng. Thay đổi chỉ được triển khai sau khi hai Bên ký Phụ lục Hợp đồng hoặc Biên bản phê duyệt CR."
    ))

    # ===== ĐIỀU 12: VI PHẠM HỢP ĐỒNG, PHẠT VI PHẠM & GIỚI HẠN TRÁCH NHIỆM =====
    els.append(Heading(2, "ĐIỀU 12. VI PHẠM HỢP ĐỒNG, PHẠT VI PHẠM VÀ GIỚI HẠN TRÁCH NHIỆM"))
    pen_wk = fmt_pct(safe_float(cr_liab.get("delayPenaltyPercentPerWeek"), 0.5))
    pen_cap = fmt_pct(safe_float(cr_liab.get("maxPenaltyCapPercent"), 8))
    liab_cap = fmt_pct(safe_float(cr_liab.get("liabilityCapPercent"), 100))
    carve_outs = "; ".join(_strip_dot(x) for x in (cr_liab.get("liabilityCapCarveOuts") or ["hành vi cố ý", "vi phạm bảo mật", "xâm phạm quyền SHTT bên thứ ba"]))

    if regime in ("commercial", "public_budget"):
        els.append(Paragraph(
            "12.1. Nguyên tắc chịu trách nhiệm: Bên nào vi phạm nghĩa vụ theo Hợp đồng phải chịu trách nhiệm khắc phục, phạt vi phạm và bồi thường thiệt hại theo quy định tại Hợp đồng này, Luật Thương mại số 36/2005/QH11 và Bộ luật Dân sự số 91/2015/QH13."
        ))
        els.append(Paragraph(
            f"12.2. Phạt vi phạm chậm tiến độ: Trường hợp Bên B chậm bàn giao so với tiến độ đã cam kết tại Phụ lục B do lỗi chủ quan của Bên B (không thuộc trường hợp bất khả kháng hoặc chậm trễ từ Bên A), Bên B chịu phạt vi phạm bằng {pen_wk} giá trị phần công việc bị chậm cho mỗi tuần chậm trễ (hoặc tính theo tỷ lệ ngày thực tế), nhưng tổng mức phạt vi phạm không vượt quá {pen_cap} giá trị phần nghĩa vụ Hợp đồng bị vi phạm phù hợp với mức trần tại Điều 301 Luật Thương mại số 36/2005/QH11."
        ))
        liab_base = (
            "tổng giá trị Hợp đồng" if perspective == "client_favorable"
            else "tổng giá trị Hợp đồng mà Bên B đã thực nhận thanh toán"
        )
        vendor_indirect = (
            " Trong mọi trường hợp, trừ các ngoại lệ dưới đây, không Bên nào chịu trách nhiệm đối với các thiệt hại gián tiếp, mất lợi nhuận dự kiến hoặc mất cơ hội kinh doanh."
            if perspective == "vendor_favorable" else ""
        )
        els.append(Paragraph(
            f"12.3. Bồi thường thiệt hại và giới hạn trách nhiệm: Bên vi phạm có trách nhiệm bồi thường thiệt hại trực tiếp, thực tế phát sinh cho Bên bị vi phạm theo Điều 302 và Điều 303 Luật Thương mại số 36/2005/QH11. Tổng mức trách nhiệm bồi thường thiệt hại của Bên B theo Hợp đồng này không vượt quá {liab_cap} {liab_base}, trừ trường hợp thiệt hại phát sinh do: {carve_outs}.{vendor_indirect}"
        ))
        els.append(Paragraph(
            "12.4. Mối quan hệ giữa phạt vi phạm và bồi thường thiệt hại: Căn cứ Khoản 2 Điều 307 Luật Thương mại số 36/2005/QH11, do các Bên có thỏa thuận phạt vi phạm tại Hợp đồng này nên Bên bị vi phạm có quyền áp dụng đồng thời cả chế tài phạt vi phạm và buộc bồi thường thiệt hại thực tế (nếu có)."
        ))
    else:
        # CIVIL REGIME — CRITICAL: Explicitly invoke K3 Điều 418 BLDS 2015 for dual penalty + damages!
        els.append(Paragraph(
            "12.1. Nguyên tắc chịu trách nhiệm: Bên nào vi phạm nghĩa vụ theo Hợp đồng phải chịu trách nhiệm khắc phục, phạt vi phạm và bồi thường thiệt hại theo quy định tại Hợp đồng này và Bộ luật Dân sự số 91/2015/QH13."
        ))
        els.append(Paragraph(
            f"12.2. Phạt vi phạm chậm tiến độ: Trường hợp Bên B chậm bàn giao so với tiến độ đã cam kết tại Phụ lục B do lỗi chủ quan của Bên B (không thuộc sự kiện bất khả kháng hoặc chậm trễ từ Bên A), Bên B chịu phạt vi phạm bằng {pen_wk} giá trị phần công việc bị chậm cho mỗi tuần chậm trễ, tổng mức phạt vi phạm tối đa bằng {pen_cap} giá trị phần nghĩa vụ bị vi phạm theo Điều 418 Bộ luật Dân sự số 91/2015/QH13."
        ))
        els.append(Paragraph(
            f"12.3. Bồi thường thiệt hại và giới hạn trách nhiệm: Bên vi phạm phải bồi thường thiệt hại trực tiếp, thực tế phát sinh cho Bên bị vi phạm theo Điều 360 và Điều 419 Bộ luật Dân sự số 91/2015/QH13. Tổng mức trách nhiệm bồi thường thiệt hại của Bên B không vượt quá {liab_cap} tổng giá trị Hợp đồng mà Bên B đã thực nhận thanh toán, trừ trường hợp thiệt hại phát sinh do: {carve_outs}."
        ))
        els.append(Paragraph(
            "12.4. Thỏa thuận áp dụng đồng thời phạt vi phạm và bồi thường thiệt hại: Căn cứ Khoản 3 Điều 418 Bộ luật Dân sự số 91/2015/QH13, hai Bên thỏa thuận tường minh rằng khi xảy ra vi phạm nghĩa vụ có gây thiệt hại thực tế, Bên vi phạm vừa phải chịu phạt vi phạm theo Khoản 12.2 vừa phải bồi thường thiệt hại thực tế theo Khoản 12.3."
        ))

    # ===== ĐIỀU 13: KHÔNG LÔI KÉO NHÂN SỰ & TUÂN THỦ LIÊM CHÍNH =====
    els.append(Heading(2, "ĐIỀU 13. KHÔNG LÔI KÉO NHÂN SỰ VÀ CAM KẾT TUÂN THỦ LIÊM CHÍNH"))
    ns_months = safe_int(cr_liab.get("nonSolicitationMonths"), 0)
    if ns_months > 0:
        els.append(Paragraph(
            f"13.1. Không lôi kéo nhân sự (Non-solicitation): Trong suốt thời gian thực hiện Hợp đồng và trong thời hạn {ns_months:02d} tháng kể từ ngày Hợp đồng kết thúc hoặc chấm dứt, mỗi Bên cam kết không trực tiếp hoặc gián tiếp mời chào, dụ dỗ, tuyển dụng hoặc ký hợp đồng dịch vụ riêng với bất kỳ nhân sự, lập trình viên hoặc quản lý dự án nào của Bên kia đã tham gia trực tiếp vào việc thực hiện Hợp đồng này nếu không có chấp thuận trước bằng văn bản của Bên kia. Quy định này không áp dụng đối với trường hợp nhân sự tự nguyện nộp đơn ứng tuyển thông qua các tin tuyển dụng công khai đại chúng mà không có sự tiếp cận hay tác động trước từ Bên còn lại."
        ))
    else:
        els.append(Paragraph(
            "13.1. Độc lập nhân sự: Các Bên là những chủ thể độc lập; nhân sự của mỗi Bên tham gia dự án chịu sự quản lý lao động, trả lương và tuân thủ kỷ luật trực tiếp của Bên đó, không làm phát sinh quan hệ lao động với Bên còn lại."
        ))
    els.append(Paragraph(
        "13.2. Cam kết tuân thủ liêm chính và chống hối lộ: Hai Bên cam kết tuân thủ pháp luật phòng, chống tham nhũng và liêm chính kinh doanh; nghiêm cấm mọi hành vi hứa hẹn, tặng quà, chi hoa hồng trái pháp luật hoặc tác động không minh bạch tới đại diện, nhân sự của Bên kia trong quá trình đàm phán, triển khai và nghiệm thu Hợp đồng."
    ))

    # ===== ĐIỀU 14: SỰ KIỆN BẤT KHẢ KHÁNG =====
    els.append(Heading(2, "ĐIỀU 14. SỰ KIỆN BẤT KHẢ KHÁNG"))
    fm_not = safe_int(cr_liab.get("forceMajeureNotifyWorkDays"), 5)
    fm_term = safe_int(cr_liab.get("forceMajeureTerminateDays"), 30)
    els.append(Paragraph(
        "14.1. Sự kiện bất khả kháng là sự kiện xảy ra một cách khách quan, không thể lường trước được và không thể khắc phục được mặc dù đã áp dụng mọi biện pháp cần thiết và khả năng cho phép theo Khoản 1 Điều 156 Bộ luật Dân sự số 91/2015/QH13 (bao gồm nhưng không giới hạn ở thiên tai, hỏa hoạn, dịch bệnh, chiến tranh, sự cố hạ tầng mạng viễn thông quốc gia, thay đổi bắt buộc của pháp luật hoặc quyết định của cơ quan nhà nước có thẩm quyền)."
    ))
    els.append(Paragraph(
        f"14.2. Bên bị ảnh hưởng bởi sự kiện bất khả kháng phải thông báo bằng văn bản cho Bên kia trong vòng {fm_not:02d} ngày làm việc kể từ ngày xảy ra sự kiện kèm tài liệu chứng minh hợp lệ. Thời hạn thực hiện nghĩa vụ được gia hạn tương ứng với thời gian kéo dài của sự kiện bất khả kháng. Nếu sự kiện bất khả kháng kéo dài liên tục quá {fm_term:02d} ngày, hai Bên có quyền thương lượng điều chỉnh hoặc chấm dứt Hợp đồng mà không bị phạt vi phạm."
    ))

    # ===== ĐIỀU 15: CHẤM DỨT HỢP ĐỒNG & SURVIVAL =====
    els.append(Heading(2, "ĐIỀU 15. CHẤM DỨT HỢP ĐỒNG VÀ NGHĨA VỤ TỒN TẠI SAU CHẤM DỨT"))
    cure_d = safe_int(cr_liab.get("terminationCureDays"), 15)
    conv_d = safe_int(cr_liab.get("terminationForConvenienceNoticeDays"), 0)
    conv_clause = (
        f"; hoặc (vi) Một Bên thông báo bằng văn bản chấm dứt Hợp đồng trước hạn vì lý do thuận tiện tối thiểu {conv_d:02d} ngày trước ngày dự kiến chấm dứt, với điều kiện hoàn tất nghĩa vụ đối chiếu quyết toán tại Khoản 15.2"
        if conv_d > 0 else ""
    )
    els.append(Paragraph(
        f"15.1. Các trường hợp chấm dứt Hợp đồng: Hợp đồng chấm dứt khi xảy ra một trong các trường hợp sau: (i) Hai Bên hoàn thành đầy đủ nghĩa vụ theo Hợp đồng; (ii) Hai Bên thỏa thuận chấm dứt bằng văn bản; (iii) Một Bên vi phạm nghiêm trọng nghĩa vụ Hợp đồng (chậm tiến độ hoặc chậm thanh toán nghiêm trọng, vi phạm bảo mật, vi phạm SHTT) và không khắc phục trong thời hạn {cure_d:02d} ngày kể từ ngày nhận được thông báo bằng văn bản của Bên kia; (iv) Một Bên bị giải thể, phá sản hoặc mất khả năng thanh toán; (v) Theo quy định tại Điều 14 về sự kiện bất khả kháng{conv_clause}."
    ))
    del_days = safe_int(data_sec.get("dataReturnAndDeletionWorkDays"), 15)
    els.append(Paragraph(
        f"15.2. Quyết toán, bàn giao và xóa dữ liệu khi chấm dứt trước hạn: Trường hợp chấm dứt Hợp đồng trước thời hạn, hai Bên lập Biên bản đối chiếu khối lượng đã thực hiện: Bên A thanh toán cho Bên B toàn bộ giá trị phần công việc đã hoàn thành đạt chất lượng và chi phí hạ tầng thực tế đã đăng ký cho Bên A tính đến thời điểm chấm dứt; trong vòng {del_days:02d} ngày làm việc kể từ ngày nhận đủ khoản quyết toán tương ứng, Bên B bàn giao đầy đủ mã nguồn, tài liệu, tài khoản quản trị của phần khối lượng đã thanh toán và hoàn trả/xóa bỏ hoàn toàn, không thể khôi phục mọi dữ liệu của Bên A theo Phụ lục D."
    ))
    els.append(Paragraph(
        "15.3. Hiệu lực tồn tại sau chấm dứt (Survival): Các điều khoản về Quyền sở hữu trí tuệ (Điều 7), Bảo mật và Bảo vệ dữ liệu cá nhân (Điều 8 và Phụ lục D), An ninh mạng (Điều 9), Bồi thường thiệt hại (Điều 12), Không lôi kéo nhân sự (Điều 13) và Giải quyết tranh chấp (Điều 16) vẫn tiếp tục có hiệu lực pháp lý sau khi Hợp đồng chấm dứt hoặc thanh lý."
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

    # ===== ĐIỀU 17: ĐIỀU KHOẢN CHUNG, CHỮ KÝ ĐIỆN TỬ & HIỆU LỰC =====
    els.append(Heading(2, "ĐIỀU 17. ĐIỀU KHOẢN CHUNG, CHỮ KÝ ĐIỆN TỬ VÀ HIỆU LỰC HỢP ĐỒNG"))
    app_d_short = (
        "Phụ lục D (Thỏa thuận xử lý dữ liệu cá nhân & Bảo đảm an ninh dữ liệu)"
        if uses_pii
        else "Phụ lục D (Thỏa thuận bảo mật thông tin và quản trị dữ liệu — không phát sinh xử lý dữ liệu cá nhân)"
    )
    els.append(Paragraph(
        f"17.1. Toàn bộ thỏa thuận và Phụ lục đính kèm: Hợp đồng này cùng 04 (bốn) Phụ lục đính kèm — gồm: Phụ lục A (Bản đặc tả yêu cầu phần mềm & Bảng chi phí chi tiết), Phụ lục B (Tiến độ triển khai & Kế hoạch thanh toán), Phụ lục C (Mẫu Biên bản bàn giao và Nghiệm thu) và {app_d_short} — là bộ phận không tách rời, tạo thành toàn bộ thỏa thuận giữa hai Bên và thay thế mọi trao đổi, đề xuất trước đó."
    ))
    els.append(Paragraph(
        "17.2. Sửa đổi Hợp đồng, kênh liên lạc chính thức và chữ ký điện tử: Mọi sửa đổi, bổ sung Hợp đồng chỉ có hiệu lực khi được lập thành văn bản có chữ ký của đại diện có thẩm quyền của hai Bên. Các thông báo, xác nhận kỹ thuật, phê duyệt SRS/CR, biên bản kiểm thử và phụ lục được gửi qua địa chỉ email chính thức ghi tại phần đầu Hợp đồng hoặc ký bằng chữ ký số hợp lệ có giá trị pháp lý và là chứng cứ điện tử theo Luật Giao dịch điện tử số 20/2023/QH15 và Nghị định số 23/2025/NĐ-CP."
    ))
    els.append(Paragraph(
        "17.3. Hiệu lực từng phần và Không từ bỏ quyền: Nếu bất kỳ điều khoản nào của Hợp đồng bị cơ quan có thẩm quyền tuyên vô hiệu hoặc không thể thi hành, các điều khoản còn lại vẫn giữ nguyên hiệu lực pháp lý đầy đủ. Việc một Bên không thực hiện hoặc chậm thực hiện bất kỳ quyền nào theo Hợp đồng không bị coi là từ bỏ quyền đó."
    ))
    tot_c = safe_int(meta.get("originalCopiesTotal"), 4)
    c_a = safe_int(meta.get("copiesPartyA"), 2)
    c_b = safe_int(meta.get("copiesPartyB"), 2)
    eff_rule = str(meta.get("effectiveDateRule") or "Hợp đồng có hiệu lực kể từ ngày đại diện có thẩm quyền của hai Bên ký tên và đóng dấu (hoặc ký số hợp lệ).").strip()
    els.append(Paragraph(
        f"17.4. Số bản gốc và Hiệu lực: Hợp đồng này được lập thành {tot_c:02d} bản gốc bằng tiếng Việt có giá trị pháp lý như nhau, Bên A giữ {c_a:02d} bản, Bên B giữ {c_b:02d} bản (trường hợp ký số bằng hợp đồng điện tử, bản điện tử mang chữ ký số hợp lệ của hai Bên có giá trị như bản gốc). {eff_rule}"
    ))
    els.append(SignatureBlock(
        left_role="ĐẠI DIỆN BÊN A",
        left_sub=sig_note_a,
        left_name=rep_a_name,
        right_role="ĐẠI DIỆN BÊN B",
        right_sub=sig_note_b,
        right_name=rep_b_name,
    ))

    # =========================================================================
    # PHỤ LỤC A: BẢN ĐẶC TẢ YÊU CẦU PHẦN MỀM (SRS) & BẢNG CHI PHÍ CHI TIẾT
    # =========================================================================
    els.append(PageBreak())
    els.append(Heading(1, "PHỤ LỤC A"))
    els.append(Paragraph("BẢN ĐẶC TẢ YÊU CẦU PHẦN MỀM (SRS) VÀ BẢNG CHI PHÍ CHI TIẾT", align="center", bold=True, size_pt=13, space_after=2, keep_next=True))
    els.append(Paragraph(f"(Đính kèm Hợp đồng số {contract_no} ký {signing_date_vn})", align="center", italic=True, size_pt=12, space_after=8))

    els.append(Heading(3, "1. Mục tiêu, nền tảng và ngăn xếp công nghệ"))
    els.append(Paragraph(f"Mục tiêu hệ thống: {scope.get('objective', '[CẦN ĐIỀN - MỤC TIÊU HỆ THỐNG]')}"))
    els.append(Paragraph(f"Nền tảng triển khai: {platforms_str}."))
    tech_str = "; ".join(str(t) for t in (scope.get("techStack") or ["[CẦN ĐIỀN - TECH STACK]"]))
    els.append(Paragraph(f"Ngăn xếp công nghệ dự kiến: {tech_str}."))

    els.append(Heading(3, "2. Danh mục phân hệ, tính năng chi tiết và Bảng giá bóc tách"))
    app_a_rows: list[list[str]] = []
    app_a_bold: set[int] = set()
    app_a_shaded: set[int] = set()
    app_a_banners: dict[int, str] = {}
    app_a_colspan: dict[int, list[tuple[int, str, str]]] = {}

    banner_i = len(app_a_rows)
    app_a_rows.append(["", "", "", "", ""])
    app_a_banners[banner_i] = "I. PHÁT TRIỂN / GIA CÔNG PHẦN MỀM" + (" (ĐỐI TƯỢNG KHÔNG CHỊU THUẾ GTGT)" if fin["softwareVatExempt"] else "")

    for m_idx, m in enumerate(modules, start=1):
        mb = len(app_a_rows)
        app_a_rows.append(["", "", "", "", ""])
        feats = m.get("features") or []
        app_a_banners[mb] = f"MODULE {m_idx}: {str(m.get('name', '[CẦN ĐIỀN]')).upper()} ({len(feats):02d} nhóm tính năng)"
        for f_idx, f in enumerate(feats, start=1):
            f_amt = safe_int(f.get("amountVnd"), 0)
            amt_str = fmt_vnd(f_amt) if f_amt > 0 else "Đã bao gồm"
            unit_qty = f"{f.get('qty', 1)} {f.get('unit', 'tính năng')}".strip()
            app_a_rows.append([
                str(f.get("code") or f"{m_idx}.{f_idx}"),
                str(f.get("name", "")),
                str(f.get("description", "")),
                unit_qty,
                amt_str,
            ])
        m_sub = safe_int(m.get("subtotalVnd"), 0) or sum(safe_int(f.get("amountVnd"), 0) for f in feats)
        r_idx = len(app_a_rows)
        m_lbl = f"Cộng Module {m_idx}: {m.get('name', '')}"
        app_a_rows.append(["", m_lbl, "", "", fmt_vnd(m_sub)])
        app_a_colspan[r_idx] = [(4, m_lbl, "left"), (1, fmt_vnd(m_sub), "right")]
        app_a_bold.add(r_idx)
        app_a_shaded.add(r_idx)

    sw_sum_row = len(app_a_rows)
    app_a_rows.append(["", "TỔNG CHI PHÍ PHẦN I – PHÁT TRIỂN PHẦN MỀM", "", "", fmt_vnd(fin["softwareSubtotal"])])
    app_a_colspan[sw_sum_row] = [(4, "TỔNG CHI PHÍ PHẦN I – PHÁT TRIỂN PHẦN MỀM", "left"), (1, fmt_vnd(fin["softwareSubtotal"]), "right")]
    app_a_bold.add(sw_sum_row)
    app_a_shaded.add(sw_sum_row)

    if infra_items:
        b2 = len(app_a_rows)
        app_a_rows.append(["", "", "", "", ""])
        app_a_banners[b2] = "II. HẠ TẦNG & TRIỂN KHAI TÁCH RIÊNG (CHỊU THUẾ GTGT THEO QUY ĐỊNH)"
        for idx, it in enumerate(infra_items, start=1):
            rate = safe_float(it.get("vatRatePercent"), fin["infraDefaultVatRate"]) if it.get("vatRatePercent") is not None else fin["infraDefaultVatRate"]
            app_a_rows.append([
                str(it.get("code") or f"HT.{idx}"),
                str(it.get("name", "")),
                f"{it.get('description', '')} (Thuế suất GTGT: {fmt_pct(rate)})".strip(),
                f"{it.get('qty', 1)} {it.get('unit', 'gói')}".strip(),
                fmt_vnd(safe_int(it.get("amountVnd"), 0)),
            ])
        inf_sum_row = len(app_a_rows)
        app_a_rows.append(["", "TỔNG CHI PHÍ PHẦN II – HẠ TẦNG & TRIỂN KHAI", "", "", fmt_vnd(fin["infraSubtotal"])])
        app_a_colspan[inf_sum_row] = [(4, "TỔNG CHI PHÍ PHẦN II – HẠ TẦNG & TRIỂN KHAI", "left"), (1, fmt_vnd(fin["infraSubtotal"]), "right")]
        app_a_bold.add(inf_sum_row)
        app_a_shaded.add(inf_sum_row)

    r_pre = len(app_a_rows)
    app_a_rows.append(["", "TỔNG CỘNG TRƯỚC THUẾ GTGT", "", "", fmt_vnd(fin["totalPreTax"])])
    app_a_colspan[r_pre] = [(4, "TỔNG CỘNG TRƯỚC THUẾ GTGT", "left"), (1, fmt_vnd(fin["totalPreTax"]), "right")]
    app_a_bold.add(r_pre)

    r_vat = len(app_a_rows)
    app_a_rows.append(["", "Thuế GTGT (bóc tách theo Khoản 5.2 Điều 5 Hợp đồng)", "", "", fmt_vnd(fin["totalVat"])])
    app_a_colspan[r_vat] = [(4, "Thuế GTGT (bóc tách theo Khoản 5.2 Điều 5 Hợp đồng)", "left"), (1, fmt_vnd(fin["totalVat"]), "right")]

    r_grand = len(app_a_rows)
    app_a_rows.append(["", "TỔNG CỘNG GIÁ TRỊ THANH TOÁN (VNĐ)", "", "", fmt_vnd(fin["grandTotal"])])
    app_a_colspan[r_grand] = [(4, "TỔNG CỘNG GIÁ TRỊ THANH TOÁN (VNĐ)", "left"), (1, fmt_vnd(fin["grandTotal"]), "right")]
    app_a_bold.add(r_grand)
    app_a_shaded.add(r_grand)

    els.append(TableBlock(
        headers=["Mã", "Hạng mục / Tính năng", "Mô tả chức năng & thông số kỹ thuật", "ĐVT / SL", "Thành tiền (VNĐ)"],
        rows=app_a_rows,
        col_widths_pct=[8, 22, 42, 12, 16],
        alignments=["center", "left", "left", "center", "right"],
        bold_rows=app_a_bold,
        shaded_rows=app_a_shaded,
        banner_rows=app_a_banners,
        colspan_rows=app_a_colspan,
    ))
    els.append(Paragraph(f"Bằng chữ: {fin['grandTotalWords']}.", italic=True, space_before=4, space_after=6))

    els.append(Heading(3, "3. Yêu cầu phi chức năng, bảo mật và tuân thủ pháp lý"))
    for nfr in (scope.get("nonFunctionalRequirements") or ["[CẦN ĐIỀN - YÊU CẦU PHI CHỨC NĂNG]"]):
        els.append(Bullet("", str(nfr)))

    els.append(Heading(3, "4. Tiêu chí nghiệm thu hệ thống"))
    for ac in (scope.get("acceptanceCriteria") or ["[CẦN ĐIỀN - TIÊU CHÍ NGHIỆM THU]"]):
        els.append(Bullet("", str(ac)))

    els.append(SignatureBlock(
        left_role="ĐẠI DIỆN BÊN A", left_sub=sig_note_a, left_name=rep_a_name,
        right_role="ĐẠI DIỆN BÊN B", right_sub=sig_note_b, right_name=rep_b_name,
    ))

    # =========================================================================
    # PHỤ LỤC B: TIẾN ĐỘ TRIỂN KHAI & KẾ HOẠCH THANH TOÁN
    # =========================================================================
    els.append(PageBreak())
    els.append(Heading(1, "PHỤ LỤC B"))
    els.append(Paragraph(f"TIẾN ĐỘ TRIỂN KHAI ({sched.get('totalDurationText', '...')}) VÀ KẾ HOẠCH THANH TOÁN", align="center", bold=True, size_pt=13, space_after=2, keep_next=True))
    els.append(Paragraph(f"(Đính kèm Hợp đồng số {contract_no} ký {signing_date_vn})", align="center", italic=True, size_pt=12, space_after=8))

    els.append(Heading(3, "1. Tiến độ triển khai chi tiết theo từng chặng"))
    ms_rows: list[list[str]] = []
    ms_weight_sum = 0.0
    for ms in milestones:
        w = safe_float(ms.get("weightPercent"), 0.0)
        ms_weight_sum += w
        ms_rows.append([
            f"{ms.get('phase', '')}\n({ms.get('period', '')})".strip(),
            str(ms.get("workSummary", "")),
            str(ms.get("deliverables", "")),
            fmt_pct(w),
            str(ms.get("note", "")),
        ])
    if not ms_rows:
        ms_rows.append(["[CẦN ĐIỀN]", "[CẦN ĐIỀN - NỘI DUNG CÔNG VIỆC]", "[CẦN ĐIỀN - SẢN PHẨM ĐẦU RA]", "0%", ""])
    tot_ms_idx = len(ms_rows)
    ms_rows.append([
        f"Tổng: {sched.get('totalDurationText', '')}",
        "Hoàn thiện toàn bộ phạm vi hệ thống theo Phụ lục A",
        "Hệ thống vận hành chính thức, mã nguồn & tài liệu đầy đủ",
        fmt_pct(ms_weight_sum),
        f"Bảo hành {wm:02d} tháng miễn phí",
    ])
    els.append(TableBlock(
        headers=["Giai đoạn", "Nội dung công việc chính", "Sản phẩm đầu ra (Deliverable)", "Tỷ trọng", "Ghi chú"],
        rows=ms_rows,
        col_widths_pct=[15, 33, 28, 10, 14],
        alignments=["center", "left", "left", "center", "left"],
        bold_rows={tot_ms_idx},
        shaded_rows={tot_ms_idx},
    ))

    els.append(Heading(3, "2. Kế hoạch thanh toán chi tiết"))
    pay_rows: list[list[str]] = []
    for inst in inst_list:
        due_d = safe_int(inst.get("dueWorkDays"), 5)
        pay_rows.append([
            str(inst.get("stage", "")),
            str(inst.get("conditionAndDocs", "")),
            fmt_pct(inst["percentNum"]),
            fmt_vnd(inst["amountPreTax"]),
            fmt_vnd(inst["amountGrandTotal"]),
            f"Trong vòng {due_d:02d} ngày làm việc {inst.get('dueTrigger', '')}".strip(),
        ])
    if not pay_rows:
        pay_rows.append(["[CẦN ĐIỀN]", "[CẦN ĐIỀN - ĐIỀU KIỆN THANH TOÁN]", "0%", "0", "0", "[CẦN ĐIỀN]"])
    tot_pay_idx = len(pay_rows)
    pay_rows.append([
        "TỔNG CỘNG",
        "Thanh toán chuyển khoản VNĐ; bóc tách thuế GTGT theo hóa đơn điện tử hợp lệ (Khoản 5.2 Điều 5)",
        fmt_pct(fin["installmentPctSum"]),
        fmt_vnd(fin["totalPreTax"]),
        fmt_vnd(fin["grandTotal"]),
        "Chuyển khoản VNĐ",
    ])
    pay_colspan = {
        tot_pay_idx: [
            (2, "TỔNG CỘNG (bóc tách thuế GTGT theo Khoản 5.2 Điều 5)", "left"),
            (1, fmt_pct(fin["installmentPctSum"]), "center"),
            (1, fmt_vnd(fin["totalPreTax"]), "right"),
            (1, fmt_vnd(fin["grandTotal"]), "right"),
            (1, "Chuyển khoản VNĐ", "left"),
        ]
    }
    els.append(TableBlock(
        headers=["Đợt", "Mốc thanh toán & Điều kiện chứng từ", "Tỷ lệ", "Trước VAT (VNĐ)", "Thanh toán (VNĐ)", "Thời hạn thanh toán"],
        rows=pay_rows,
        col_widths_pct=[10, 30, 10, 15, 16, 19],
        alignments=["center", "left", "center", "right", "right", "left"],
        bold_rows={tot_pay_idx},
        shaded_rows={tot_pay_idx},
        colspan_rows=pay_colspan,
    ))
    els.append(Paragraph(
        f"Ghi chú: Tổng giá trị thanh toán là {fmt_vnd(fin['grandTotal'])} VNĐ ({fin['grandTotalWords']}), đã bóc tách Phần mềm không chịu thuế GTGT ({fmt_vnd(fin['softwareSubtotal'])} VNĐ) và Phần Hạ tầng kèm thuế GTGT ({fmt_vnd(fin['infraSubtotal'] + fin['infraVat'])} VNĐ).",
        italic=True, space_before=4, space_after=6,
    ))
    els.append(SignatureBlock(
        left_role="ĐẠI DIỆN BÊN A", left_sub=sig_note_a, left_name=rep_a_name,
        right_role="ĐẠI DIỆN BÊN B", right_sub=sig_note_b, right_name=rep_b_name,
    ))

    # =========================================================================
    # PHỤ LỤC C: MẪU BIÊN BẢN BÀN GIAO VÀ NGHIỆM THU (Tối ưu gọn 01 trang A4)
    # =========================================================================
    els.append(PageBreak())
    els.append(Heading(1, "PHỤ LỤC C"))
    els.append(Paragraph("MẪU BIÊN BẢN BÀN GIAO VÀ NGHIỆM THU", align="center", bold=True, size_pt=12, space_after=0, keep_next=True))
    els.append(Paragraph(f"(Đính kèm Hợp đồng số {contract_no} ký {signing_date_vn})", align="center", italic=True, size_pt=11, space_after=3))

    els.append(Paragraph("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", align="center", bold=True, size_pt=11, space_after=0))
    els.append(Paragraph("Độc lập – Tự do – Hạnh phúc", align="center", bold=True, size_pt=11.5, space_after=2))
    els.append(Paragraph("BIÊN BẢN BÀN GIAO VÀ NGHIỆM THU", align="center", bold=True, size_pt=12.5, space_after=1))
    els.append(Paragraph("Hạng mục / Giai đoạn: ........................................................................", align="center", italic=True, size_pt=11.5, space_after=2))
    els.append(Paragraph(
        f"Căn cứ Hợp đồng phát triển phần mềm số {contract_no} ký {signing_date_vn} giữa {party_a.get('name', 'Bên A')} và {party_b.get('name', 'Bên B')};",
        indent=True, italic=True, size_pt=11.5, space_after=1,
    ))
    els.append(Paragraph(
        "Hôm nay, ngày ...... tháng ...... năm 202..., tại ................................................, đại diện hai Bên gồm:",
        indent=True, size_pt=11.5, space_after=1,
    ))
    els.append(Paragraph(f"– Đại diện Bên A ({party_a.get('name', 'Bên A')}): Ông/Bà .................................. – Chức vụ: .................", align="left", size_pt=11.5, space_after=1))
    els.append(Paragraph(f"– Đại diện Bên B ({party_b.get('name', 'Bên B')}): Ông/Bà .................................. – Chức vụ: .................", align="left", size_pt=11.5, space_after=2))
    els.append(Paragraph("Cùng tiến hành kiểm tra, chạy thử, bàn giao và nghiệm thu các hạng mục sau đây:", indent=True, size_pt=11.5, space_after=2))

    c_rows: list[list[str]] = []
    deliverables_c = scope.get("deliverables") or [
        "Hệ thống Phần mềm hoạt động ổn định trên môi trường thử nghiệm / Production",
        "Toàn bộ mã nguồn (source code) + tài liệu hướng dẫn biên dịch, triển khai (build/deploy)",
        "Tài liệu đặc tả (SRS), lược đồ CSDL (ERD), tài liệu API & Báo cáo kiểm thử",
        "Tài liệu/video đào tạo hướng dẫn sử dụng & hoàn thành đào tạo nhân sự vận hành",
        "Bàn giao tài khoản quản trị gốc & Bên A xác nhận đã đổi toàn bộ mật khẩu quản trị",
    ]
    for idx, dlv in enumerate(deliverables_c, start=1):
        c_rows.append([str(idx), str(dlv), "☐ Đạt\n☐ Chưa đạt", ""])
    els.append(TableBlock(
        headers=["STT", "Danh mục sản phẩm / Tài liệu bàn giao", "Kết quả", "Ghi chú / Lỗi cần khắc phục"],
        rows=c_rows,
        col_widths_pct=[7, 51, 16, 26],
        alignments=["center", "left", "left", "left"],
        compact=True,
    ))
    els.append(Paragraph("Kết luận nghiệm thu:   ☐ ĐỒNG Ý NGHIỆM THU     ☐ CHƯA ĐẠT (yêu cầu khắc phục)", align="left", bold=True, size_pt=11.5, space_before=1, space_after=1))
    els.append(Paragraph("Các vấn đề / lỗi tồn đọng cần khắc phục (nếu có): ..............................................................................", align="left", size_pt=11.5, space_after=1))
    els.append(Paragraph(f"Thời hạn khắc phục: ...... ngày làm việc. Ngày bắt đầu tính bảo hành ({wm:02d} tháng): ....../....../202....", align="left", size_pt=11.5, space_after=1))
    els.append(Paragraph(
        "Biên bản được lập thành 02 (hai) bản có giá trị như nhau, mỗi Bên giữ 01 (một) bản làm căn cứ thanh toán và bảo hành.",
        indent=True, size_pt=11.5, space_after=1,
    ))
    els.append(SignatureBlock(
        left_role="ĐẠI DIỆN BÊN A", left_sub="(Bên nhận bàn giao — Ký, ghi rõ họ tên)", left_name="........................................",
        right_role="ĐẠI DIỆN BÊN B", right_sub="(Bên bàn giao — Ký, ghi rõ họ tên)", right_name="........................................",
        sign_space_pt=32,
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
            "1. Cơ sở pháp lý, vai trò của các Bên và nguyên tắc cách ly dữ liệu thật: Thỏa thuận này được xác lập trên cơ sở Hợp đồng chính và tuân thủ Điều 17, Điều 20, Điều 21, Điều 23 Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 cùng Khoản 1 Điều 7, Điều 5, Điều 17–18, Điều 28–29 Nghị định số 356/2025/NĐ-CP. "
            "Bên A giữ vai trò là Bên kiểm soát dữ liệu cá nhân (quyết định mục đích, phương tiện xử lý, thu thập sự đồng ý hợp lệ của chủ thể dữ liệu và thực hiện thủ tục hành chính với Cục A05 – Bộ Công an nếu thuộc diện). "
            + (
                "Trong toàn bộ giai đoạn phát triển và kiểm thử UAT, hai Bên chỉ sử dụng dữ liệu giả (Mock Data); Bên B chỉ giữ vai trò Bên xử lý dữ liệu cá nhân khi được Bên A cấp quyền truy cập tạm thời bằng văn bản để hỗ trợ kỹ thuật hoặc bảo hành trên hệ thống vận hành."
                if data_sec.get("mockDataInDevUatRule", True)
                else "Bên B giữ vai trò Bên xử lý dữ liệu cá nhân trong phạm vi được Bên A ủy quyền bằng văn bản theo Hợp đồng này."
            )
        ))

        basic_cats = data_sec.get("basicPersonalDataCategories") or ["Họ tên, số điện thoại, email, tài khoản đăng nhập (Điều 3 NĐ 356/2025)"]
        sens_cats = data_sec.get("sensitivePersonalDataCategories") or []
        els.append(Paragraph("2. Đối tượng chủ thể dữ liệu và phân loại dữ liệu cá nhân được xử lý:"))
        els.append(Bullet("Dữ liệu cá nhân cơ bản (Điều 3 Nghị định 356/2025/NĐ-CP)", "; ".join(str(x) for x in basic_cats)))
        if sens_cats:
            els.append(Bullet("Dữ liệu cá nhân nhạy cảm (Khoản 1 Điều 4 Nghị định 356/2025/NĐ-CP)", "; ".join(str(x) for x in sens_cats)))
        else:
            els.append(Bullet("Dữ liệu cá nhân nhạy cảm (Khoản 1 Điều 4 Nghị định 356/2025/NĐ-CP)", "Không phát sinh xử lý dữ liệu cá nhân nhạy cảm (nếu phát sinh khi mở rộng phải ký phụ lục cập nhật biện pháp bảo vệ tăng cường)."))
        if data_sec.get("childrenDataInvolved", False):
            els.append(Bullet("Dữ liệu trẻ em dưới 16 tuổi (Điều 24 Luật 91/2025/QH15)", "Áp dụng cơ chế xác minh độ tuổi và sự đồng ý bắt buộc của cha, mẹ hoặc người đại diện theo pháp luật (và sự đồng ý của cả trẻ em từ đủ 07 tuổi trở lên khi công bố thông tin đời sống riêng tư)."))

        els.append(Paragraph(
            "3. Mục đích và giới hạn xử lý dữ liệu: Bên B chỉ được truy cập và xử lý dữ liệu cá nhân duy nhất cho mục đích triển khai, khắc phục lỗi, bảo hành và hỗ trợ kỹ thuật Phần mềm theo chỉ thị hợp pháp bằng văn bản của Bên A. Mọi hành vi sao chép trái phép, khai thác thương mại, chuyển giao cho bên thứ ba hoặc sử dụng dữ liệu để huấn luyện mô hình Trí tuệ nhân tạo (AI) đều bị nghiêm cấm tuyệt đối."
        ))
        els.append(Paragraph(
            "4. Trách nhiệm bảo vệ dữ liệu cá nhân của các Bên: Bên B cam kết áp dụng đầy đủ các biện pháp kỹ thuật và tổ chức phù hợp (mã hóa đường truyền HTTPS/TLS, băm mật khẩu, phân quyền tối thiểu RBAC, lưu nhật ký thao tác Audit Log, vùng lưu trữ riêng tư, tường lửa, sao lưu tự động), ràng buộc nghĩa vụ bảo mật bằng văn bản với nhân sự tiếp cận dữ liệu và không chuyển giao cho bên xử lý phụ nếu chưa có chấp thuận trước bằng văn bản của Bên A. Bên A chịu trách nhiệm bảo đảm tính hợp pháp của nguồn dữ liệu, thu thập sự đồng ý tách từng mục đích (Điều 9 Luật 91 & Điều 6 NĐ 356) và đổi toàn bộ mật khẩu quản trị ngay khi nhận bàn giao."
        ))

        residency = str(data_sec.get("dataResidency") or "vietnam_only").lower()
        if residency == "cross_border_approved":
            cb = data_sec.get("crossBorderDetails") or {}
            countries = ", ".join(str(x) for x in (cb.get("recipientCountries") or ["[CẦN ĐIỀN]"]))
            services = ", ".join(str(x) for x in (cb.get("services") or ["[CẦN ĐIỀN]"]))
            safeguards = _strip_dot(cb.get("recipientLawSafeguards") or "[CẦN ĐIỀN - BIỆN PHÁP BẢO VỆ TƯƠNG ĐƯƠNG TẠI NƯỚC TIẾP NHẬN]")
            dtia_resp = _strip_dot(cb.get("dtiaResponsibility") or "[CẦN ĐIỀN - TRÁCH NHIỆM LẬP DTIA]")
            els.append(Paragraph(
                f"5. Quy định chuyển dữ liệu cá nhân xuyên biên giới (Điều 20 Luật 91/2025 & Điều 17–18 NĐ 356/2025): Hai Bên xác nhận việc sử dụng hạ tầng/dịch vụ nước ngoài tại {countries} ({services}) phải tuân thủ đủ 07 nội dung bắt buộc của thỏa thuận chuyển giao theo Khoản 1 Điều 7 và Điều 17 Nghị định 356/2025/NĐ-CP; biện pháp bảo vệ tương đương: {safeguards}. Trách nhiệm lập & nộp Hồ sơ DTIA (Mẫu 01a + Mẫu 09 gửi Cục A05 trong 60 ngày): {dtia_resp}. Hai Bên có nghĩa vụ ngừng ngay hoạt động chuyển dữ liệu nếu có yêu cầu của Cục A05 theo Khoản 2 Điều 17 Nghị định 356/2025/NĐ-CP."
            ))
        else:
            els.append(Paragraph(
                "5. Lưu trữ dữ liệu 100% tại lãnh thổ Việt Nam và cấm chuyển dữ liệu xuyên biên giới trái phép: Toàn bộ máy chủ ứng dụng, cơ sở dữ liệu, tệp đính kèm và bản sao lưu đặt 100% tại Trung tâm dữ liệu trong lãnh thổ Việt Nam. Bên B tuyệt đối không được sao chép, truyền tải hoặc lưu trữ dữ liệu cá nhân của Bên A lên bất kỳ máy chủ hay dịch vụ đám mây nào đặt ngoài lãnh thổ Việt Nam."
            ))

        els.append(Paragraph(
            "6. Trách nhiệm hỗ trợ thực hiện quyền của chủ thể dữ liệu (Điều 4 Luật 91 & Điều 5 NĐ 356/2025): Trong phạm vi khả năng kỹ thuật của Phần mềm, Bên B hỗ trợ Bên A thực hiện kịp thời yêu cầu truy cập, chỉnh sửa, cung cấp, hạn chế xử lý, rút đồng ý và xóa dữ liệu cá nhân của chủ thể dữ liệu để Bên A bảo đảm tuân thủ đúng các mốc thời hạn luật định tại Điều 5 Nghị định 356/2025/NĐ-CP (phản hồi thủ tục trong 02 ngày làm việc; cung cấp/chỉnh sửa trong 10 ngày; hạn chế/rút đồng ý trong 15–20 ngày; xóa dữ liệu trong 20 ngày hoặc tối đa 30 ngày khi phối hợp bên xử lý)."
        ))

        notify_hrs = safe_int(data_sec.get("incidentNotifyHoursBToA"), 24)
        els.append(Paragraph(
            f"7. Trách nhiệm phối hợp và tuân thủ khi phát hiện vi phạm / sự cố dữ liệu: Khi phát hiện hành vi vi phạm quy định bảo vệ dữ liệu cá nhân hoặc sự cố an ninh mạng, Bên B phải thông báo khẩn cấp cho Bên A trong vòng tối đa {notify_hrs:02d} giờ kể từ thời điểm phát hiện, cung cấp đầy đủ thông tin về phạm vi ảnh hưởng, bảo toàn nhật ký hệ thống và phối hợp khắc phục ngay để Bên A kịp thời nộp Thông báo theo Mẫu số 08 cho Cục A05 – Bộ Công an và thông báo cho chủ thể dữ liệu liên quan trong thời hạn tối đa 72 (bảy mươi hai) giờ theo Điều 23 Luật 91/2025/QH15 và Điều 28–29 Nghị định 356/2025/NĐ-CP."
        ))
        els.append(Paragraph(
            f"8. Thời hạn xử lý, hoàn trả và xóa hủy dữ liệu sau khi hoàn thành mục đích: Bên B chỉ được lưu giữ tạm thời dữ liệu của Bên A (nếu có bản sao phục vụ hỗ trợ kỹ thuật/sửa lỗi) trong thời hạn hiệu lực Hợp đồng và thời hạn bảo hành {wm:02d} tháng. Trong vòng {del_days:02d} ngày làm việc kể từ ngày chấm dứt Hợp đồng, hết thời hạn bảo hành hoặc ngay khi nhận được yêu cầu xóa bằng văn bản của Bên A, Bên B có trách nhiệm bàn giao lại toàn bộ dữ liệu theo định dạng chuẩn, xóa bỏ hoàn toàn không thể khôi phục mọi bản sao trên hệ thống/thiết bị do Bên B quản lý và gửi văn bản xác nhận đã hoàn tất việc xóa dữ liệu (trừ trường hợp pháp luật có quy định bắt buộc lưu giữ khác)."
        ))
        els.append(SignatureBlock(
            left_role="ĐẠI DIỆN BÊN A", left_sub="(Bên kiểm soát dữ liệu — Ký, ghi rõ họ tên & đóng dấu)", left_name=rep_a_name,
            right_role="ĐẠI DIỆN BÊN B", right_sub="(Bên xử lý dữ liệu — Ký, ghi rõ họ tên & đóng dấu)", right_name=rep_b_name,
        ))
    else:
        els.append(Paragraph("THỎA THUẬN BẢO MẬT THÔNG TIN VÀ QUẢN TRỊ DỮ LIỆU", align="center", bold=True, size_pt=13, space_after=1, keep_next=True))
        els.append(Paragraph("(KHÔNG PHÁT SINH XỬ LÝ DỮ LIỆU CÁ NHÂN)", align="center", bold=True, size_pt=12, space_after=2, keep_next=True))
        els.append(Paragraph(
            f"(Đính kèm Hợp đồng số {contract_no}; tuân thủ Luật Dữ liệu số 60/2024/QH15, Nghị định số 165/2025/NĐ-CP và Luật An ninh mạng số 116/2025/QH15)",
            align="center", italic=True, size_pt=11.5, space_after=8,
        ))
        els.append(Paragraph(
            "1. Xác nhận phạm vi dữ liệu phi cá nhân: Hai Bên thống nhất và xác nhận rằng trong phạm vi Hợp đồng này, Phần mềm chỉ lưu trữ và xử lý dữ liệu kỹ thuật, dữ liệu vận hành/kinh doanh phi cá nhân và KHÔNG thu thập, lưu trữ hay xử lý dữ liệu cá nhân theo định nghĩa tại Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15."
        ))
        els.append(Paragraph(
            "2. Quyền sở hữu và quản trị dữ liệu: Căn cứ Luật Dữ liệu số 60/2024/QH15 và Nghị định số 165/2025/NĐ-CP, toàn bộ cơ sở dữ liệu, thông số vận hành và dữ liệu nghiệp vụ phát sinh trên Phần mềm thuộc quyền sở hữu, quản trị duy nhất của Bên A. Bên B tuyệt đối không được sao chép, khai thác thương mại, cung cấp cho bên thứ ba hoặc sử dụng dữ liệu của Bên A để huấn luyện mô hình Trí tuệ nhân tạo (AI)."
        ))
        els.append(Paragraph(
            f"3. Bảo mật thông tin và an ninh dữ liệu: Bên B áp dụng đầy đủ các biện pháp bảo mật ứng dụng và hạ tầng tại Điều 9, giới hạn quyền truy cập theo nguyên tắc tối thiểu (RBAC), ràng buộc NDA bằng văn bản với nhân sự tham gia dự án và duy trì nghĩa vụ bảo mật trong {nda_yrs:02d} năm kể từ ngày Hợp đồng chấm dứt."
        ))
        els.append(Paragraph(
            f"4. Ứng phó sự cố và hoàn trả/xóa dữ liệu: Khi phát hiện sự cố an ninh mạng hoặc truy cập trái phép hệ thống, Bên B thông báo khẩn cấp cho Bên A và phối hợp khoanh vùng, khắc phục ngay. Trong vòng {del_days:02d} ngày làm việc kể từ ngày chấm dứt Hợp đồng hoặc hết thời hạn bảo hành {wm:02d} tháng, Bên B hoàn trả toàn bộ dữ liệu theo định dạng chuẩn và xóa bỏ hoàn toàn, không thể khôi phục mọi bản sao tạm thời thuộc quyền quản lý của Bên B."
        ))
        els.append(Paragraph(
            "5. Điều khoản kích hoạt tự động nếu phát sinh dữ liệu cá nhân sau này: Trường hợp trong quá trình mở rộng hoặc vận hành thực tế sau này Bên A bổ sung chức năng có xử lý dữ liệu cá nhân (như hồ sơ khách hàng, nhân sự, người dùng cá nhân), hai Bên bắt buộc ký Phụ lục Thỏa thuận xử lý dữ liệu cá nhân (DPA) đầy đủ theo Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 và Nghị định số 356/2025/NĐ-CP trước khi đưa dữ liệu cá nhân thật vào hệ thống."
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
    title_str = f"{meta.get('contractTitle', 'HỢP ĐỒNG PHÁT TRIỂN PHẦN MỀM')} — {meta.get('projectName', '')}".strip(" —")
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
            body_parts.append(
                '<table class="data-table">'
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
    table.data-table thead {{ display: table-header-group; }}
    table.data-table tr {{ page-break-inside: avoid; break-inside: avoid; }}
    table.data-table th, table.data-table td {{ border: 1px solid #444; padding: 4pt 5.5pt; vertical-align: top; }}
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
    HỢP ĐỒNG PHÁT TRIỂN / GIA CÔNG PHẦN MỀM CHUẨN PHÁP LUẬT VIỆT NAM 2026 (THỂ THỨC A4 NGHỊ ĐỊNH 30/2020/NĐ-CP).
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


def _xml_runs_for_text(text: str, bold: bool = False, italic: bool = False, size_pt: int = 13, underline: bool = False, color: str | None = None) -> str:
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

            # Header row with tblHeader + cantSplit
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
    running_header = f"{meta.get('contractTitle', 'Hợp đồng phát triển phần mềm')} – {meta.get('projectName', '')}".strip(" –")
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

    # Default running header (Pages 2+)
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

    # Empty first-page header (clean Decree 30/2020 cover/first page)
    header2_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:hdr xmlns:w="{_W_NS}">
  <w:p/>
</w:hdr>
"""

    # Footer with dynamic Trang PAGE / NUMPAGES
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
        description="Render complete Vietnamese Software Development Contract (17 Articles + Appendices A/B/C/D) to A4 HTML and native .docx."
    )
    parser.add_argument("--profile", required=True, help="Path to contract-profile.json")
    parser.add_argument("--out", required=True, help="Output directory")
    parser.add_argument(
        "--format",
        choices=["html", "docx", "both"],
        default="both",
        help="Output format: html, docx, or both (default: both)",
    )
    parser.add_argument(
        "--basename",
        default="00-hop-dong-phat-trien-phan-mem-tron-bo",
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
        f"[SUMMARY] Phần mềm: {fmt_vnd(fin['softwareSubtotal'])} VNĐ | "
        f"Hạ tầng: {fmt_vnd(fin['infraSubtotal'])} VNĐ | "
        f"VAT: {fmt_vnd(fin['totalVat'])} VNĐ | "
        f"Tổng thanh toán: {fmt_vnd(fin['grandTotal'])} VNĐ ({fin['grandTotalWords']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
