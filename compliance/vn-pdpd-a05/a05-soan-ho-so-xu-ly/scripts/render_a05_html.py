#!/usr/bin/env python3
"""
Render official A4 HTML dossiers (Nghị định 30/2020/NĐ-CP) from a05-profile.json
for both a05-soan-ho-so-xu-ly (Mẫu 02a, Mẫu 10 Phần A & B, QĐ DPO, Bản đồng ý,
Mẫu 03a) and a05-chuyen-du-lieu-nuoc-ngoai (Mẫu 01a, Mẫu 09, Phụ lục DPA —
generating 1 dedicated DPA file per reportable recipient when multiple exist).

Zero-hallucination design: missing required narrative fields produce explicit
[CẦN DOANH NGHIỆP ĐIỀN - ...] markers rather than fabricating compliance claims.
Pure Python 3 standard library.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any

PLACEHOLDER_PATTERN = re.compile(
    r"\[(?:CẦN DOANH NGHIỆP ĐIỀN|TÊN |MÃ SỐ|SỐ |ĐỊA CHỈ|HỌ TÊN|SĐT|ĐIỀN|TODO|TBD|CHƯA RÕ|XXX|\.\.\.|ĐANG CẬP NHẬT|QUỐC GIA|DỊCH VỤ|HỢP ĐỒNG|CẦN BỔ SUNG)[^\]]*\]",
    re.IGNORECASE,
)
UNRESOLVED_TOKEN_PATTERN = re.compile(r"\{\{\{?[^{}]+\}?\}\}")

ENTERPRISE_SIZE_VI = {
    "household": "Hộ kinh doanh (K3 Điều 38 Luật 91)",
    "micro": "Doanh nghiệp siêu nhỏ (K3 Điều 38 Luật 91)",
    "small": "Doanh nghiệp nhỏ (K2 Điều 38 Luật 91)",
    "medium": "Doanh nghiệp vừa",
    "large": "Doanh nghiệp lớn",
}

UPDATE_TRIGGER_VI = {
    "initial": "Nộp hồ sơ lần đầu (trong thời hạn 60 ngày kể từ ngày bắt đầu xử lý)",
    "periodic_6m": "Cập nhật định kỳ 06 tháng (Điều 22 Luật 91 & Khoản 1 Điều 20 NĐ 356/2025)",
    "urgent_10d": "Cập nhật đột xuất trong vòng 10 ngày (Điều 22 Luật 91 & Khoản 2 Điều 20 NĐ 356/2025)",
}

EXEMPTION_BASIS_VI = {
    "none": "Không thuộc diện miễn trừ — bắt buộc lập & nộp DTIA (Mẫu 01a + Mẫu 09)",
    "state_agency": "Miễn trừ — Cơ quan nhà nước thực hiện nhiệm vụ công vụ (K6 Điều 20 Luật 91)",
    "employee_cloud": "Miễn trừ — Chỉ lưu trữ DLCN của chính nhân viên trên dịch vụ cloud (K6 Điều 20 Luật 91)",
    "self_transfer": "Miễn trừ — Chủ thể dữ liệu tự chuyển DLCN của chính mình (K6 Điều 20 Luật 91)",
    "journalism_media": "Miễn trừ — Hoạt động báo chí, truyền thông hợp pháp (K3 Điều 17 NĐ 356)",
    "public_data": "Miễn trừ — DLCN đã được công khai theo quy định pháp luật (K3 Điều 17 NĐ 356)",
    "emergency": "Miễn trừ — Tình huống khẩn cấp bảo vệ tính mạng/sức khỏe/tài sản hoặc nghĩa vụ PL (K3 Điều 17 NĐ 356)",
    "hr_cross_border": "Miễn trừ — Quản lý nhân sự xuyên biên giới theo quy chế lao động/TƯLĐTT (K3 Điều 17 NĐ 356)",
    "travel_logistics_payment_visa": "Miễn trừ — Thủ tục vận chuyển xuyên biên giới, logistics, chuyển tiền, thanh toán, khách sạn, visa, học bổng (K3 Điều 17 NĐ 356)",
}


def safe_int(value: Any, default: int = 0) -> int:
    if isinstance(value, bool):
        return default
    if isinstance(value, (int, float)):
        return int(value)
    if isinstance(value, str):
        cleaned = re.sub(r"[.,_\s]", "", value.strip())
        if cleaned.isdigit():
            return int(cleaned)
    return default


def parse_iso_date(value: Any) -> dt.date | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        return dt.date.fromisoformat(value.strip()[:10])
    except ValueError:
        return None


def fmt_date_short(value: Any, fallback: str = "[CẦN DOANH NGHIỆP ĐIỀN - NGÀY/THÁNG/NĂM]") -> str:
    parsed = parse_iso_date(value)
    if not parsed:
        return fallback
    return parsed.strftime("%d/%m/%Y")


def fmt_date_vn(value: Any, fallback: str = "[CẦN DOANH NGHIỆP ĐIỀN - NGÀY THÁNG NĂM]") -> str:
    parsed = parse_iso_date(value)
    if not parsed:
        return fallback
    return f"ngày {parsed.day:02d} tháng {parsed.month:02d} năm {parsed.year}"


def fmt_int_vn(value: Any) -> str:
    if value is None or (isinstance(value, str) and not value.strip()):
        return "[CẦN DOANH NGHIỆP ĐIỀN - SỐ LƯỢNG]"
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return f"{int(value):,}".replace(",", ".")
    return str(value)


def slugify(text: str) -> str:
    norm = unicodedata.normalize("NFKD", text or "ben-nhan")
    ascii_str = norm.encode("ascii", "ignore").decode("ascii").lower()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_str).strip("-")
    return slug[:36] or "ben-nhan"


def is_transfer_exempt(transfer: dict[str, Any]) -> bool:
    basis = str(transfer.get("exemptionBasis") or "").strip().lower()
    if basis and basis != "none":
        return True
    return bool(transfer.get("isEmployeeCloudOnlyExemption"))


def transfer_exemption_label(transfer: dict[str, Any]) -> str:
    basis = str(transfer.get("exemptionBasis") or "").strip().lower()
    if basis and basis in EXEMPTION_BASIS_VI:
        return EXEMPTION_BASIS_VI[basis]
    if transfer.get("isEmployeeCloudOnlyExemption"):
        return EXEMPTION_BASIS_VI["employee_cloud"]
    return EXEMPTION_BASIS_VI["none"]


def esc(value: Any) -> str:
    text = "" if value is None else str(value)
    escaped = html.escape(text, quote=True)
    return PLACEHOLDER_PATTERN.sub(
        lambda m: f'<span class="placeholder-warn">{m.group(0)}</span>',
        escaped,
    )


def get_by_path(data: dict[str, Any], path: str) -> Any:
    current: Any = data
    for key in path.split("."):
        if isinstance(current, dict) and key in current:
            current = current[key]
        else:
            return None
    return current


def render_list_html(items: list[Any], ordered: bool = False, empty_text: str = "[CẦN DOANH NGHIỆP ĐIỀN]") -> str:
    tag = "ol" if ordered else "ul"
    if not items:
        return f"<{tag}><li>{esc(empty_text)}</li></{tag}>"
    lis = "".join(f"<li>{esc(item)}</li>" for item in items)
    return f"<{tag}>{lis}</{tag}>"


def render_business_sectors_html(sectors: list[dict[str, Any]]) -> str:
    if not sectors:
        return f"<ul><li>{esc('[CẦN DOANH NGHIỆP ĐIỀN - NGÀNH NGHỀ KINH DOANH]')}</li></ul>"
    lis = []
    for item in sectors:
        code = item.get("code", "")
        name = item.get("name", "")
        label = f"Mã {code} — {name}" if code else name
        lis.append(f"<li>{esc(label)}</li>")
    return f"<ul>{''.join(lis)}</ul>"


def render_dpo_section_html(dpo: dict[str, Any]) -> str:
    mode = str(dpo.get("mode") or "internal").lower()
    if mode == "external":
        ext_type = str(dpo.get("externalType") or "organization").lower()
        vendor = dpo.get("externalVendor") or "[CẦN DOANH NGHIỆP ĐIỀN - TÊN TỔ CHỨC / CÁ NHÂN DỊCH VỤ BVDLCN]"
        p_count = dpo.get("externalPersonnelCount")
        if ext_type == "individual":
            qual = (
                f"Cá nhân cung cấp dịch vụ BVDLCN (Điều 15 NĐ 356/2025): "
                f"Trình độ {esc(dpo.get('educationLevel') or '[CẦN DOANH NGHIỆP ĐIỀN]')}, "
                f"{esc(dpo.get('yearsOfExperience') if dpo.get('yearsOfExperience') is not None else '[CẦN DOANH NGHIỆP ĐIỀN]')} năm kinh nghiệm kể từ tốt nghiệp, "
                f"đào tạo chuyên sâu: {esc('Có' if dpo.get('hasSpecializedTraining') else 'Chưa [CẦN BỔ SUNG]')}."
            )
            return (
                f"<strong>8.1. Tổ chức dịch vụ BVDLCN bên ngoài:</strong> Không.<br />"
                f"<strong>8.2. Cá nhân dịch vụ BVDLCN bên ngoài:</strong> {esc(vendor)} (HĐ số {esc(dpo.get('decisionNo') or '[...]')}, ngày {esc(fmt_date_short(dpo.get('decisionDate')))})<br />"
                f"- Đầu mối liên hệ: <strong>{esc(dpo.get('fullName'))}</strong> | ĐT: {esc(dpo.get('phone'))} | Email: {esc(dpo.get('email'))}<br />"
                f"- Năng lực: {qual}<br />"
                f"<strong>8.3. Bộ phận / nhân sự nội bộ:</strong> Không áp dụng (thuê ngoài)."
            )
        return (
            f"<strong>8.1. Tổ chức dịch vụ BVDLCN bên ngoài (Điều 16 NĐ 356/2025):</strong> {esc(vendor)} "
            f"(HĐ số {esc(dpo.get('decisionNo') or '[...]')}, ngày {esc(fmt_date_short(dpo.get('decisionDate')))}; "
            f"số nhân sự đạt chuẩn Điều 15: {esc(p_count if p_count is not None else '[CẦN DOANH NGHIỆP ĐIỀN - >= 3 NHÂN SỰ]')})<br />"
            f"- Người chịu trách nhiệm trực tiếp: <strong>{esc(dpo.get('fullName'))}</strong> ({esc(dpo.get('title'))}) | ĐT: {esc(dpo.get('phone'))} | Email: {esc(dpo.get('email'))}<br />"
            f"<strong>8.2. Cá nhân dịch vụ BVDLCN bên ngoài:</strong> Không.<br />"
            f"<strong>8.3. Bộ phận / nhân sự nội bộ:</strong> Không áp dụng (thuê ngoài)."
        )

    conf_str = "Đã ký Thỏa thuận bảo mật (K5 Điều 13 NĐ 356)" if dpo.get("hasConfidentialityAgreement") else "[CẦN BỔ SUNG - CHƯA KÝ THỎA THUẬN BẢO MẬT K5 ĐIỀU 13]"
    train_str = "Có (đã hoàn thành)" if dpo.get("hasSpecializedTraining") else "Chưa hoàn thành [CẦN BỔ SUNG]"
    years_val = dpo.get("yearsOfExperience")
    years_str = str(years_val) if years_val is not None else "[CẦN DOANH NGHIỆP ĐIỀN]"
    return (
        "<strong>8.1–8.2. Tổ chức / cá nhân cung cấp dịch vụ BVDLCN bên ngoài:</strong> Không (sử dụng lực lượng nội bộ).<br />"
        f"<strong>8.3. Bộ phận / nhân sự nội bộ (Điều 13 NĐ 356/2025):</strong> {esc(dpo.get('departmentName'))} "
        f"(QĐ số {esc(dpo.get('decisionNo'))}, ngày {esc(fmt_date_short(dpo.get('decisionDate')))})<br />"
        f"- Người đứng đầu / DPO: <strong>{esc(dpo.get('fullName'))}</strong> — {esc(dpo.get('title'))} | ĐT: {esc(dpo.get('phone'))} | Email: {esc(dpo.get('email'))}<br />"
        f"- Điều kiện năng lực: Trình độ <strong>{esc(dpo.get('educationLevel'))}</strong>; <strong>{esc(years_str)} năm</strong> kinh nghiệm kể từ tốt nghiệp ({esc(dpo.get('experienceDomain'))}); "
        f"Đào tạo bồi dưỡng: <strong>{esc(train_str)}</strong> ({esc(dpo.get('trainingCertificateNote'))}); Bảo mật: <strong>{esc(conf_str)}</strong>."
    )


def render_dpo_notice_table_html(dpo: dict[str, Any]) -> str:
    mode = str(dpo.get("mode") or "internal").lower()
    if mode == "external":
        label_org = "Tổ chức / Cá nhân cung cấp DV BVDLCN"
        org_val = f"Thuê ngoài — {dpo.get('externalVendor') or '[CẦN DOANH NGHIỆP ĐIỀN]'}"
        ref_label = "Hợp đồng dịch vụ BVDLCN"
    else:
        label_org = "Hình thức tổ chức & Bộ phận"
        org_val = f"Nội bộ — {dpo.get('departmentName')}"
        ref_label = "Quyết định chỉ định DPO"
    return (
        '<table class="info-grid">'
        f'<tr><td class="label">{esc(label_org)}</td><td>{esc(org_val)}</td></tr>'
        f'<tr><td class="label">Nhân sự phụ trách chính</td><td>{esc(dpo.get("fullName"))} ({esc(dpo.get("title"))})</td></tr>'
        f'<tr><td class="label">{esc(ref_label)}</td><td>Số {esc(dpo.get("decisionNo"))}, ngày {esc(fmt_date_short(dpo.get("decisionDate")))}</td></tr>'
        f'<tr><td class="label">Liên hệ trực tiếp</td><td>Điện thoại: {esc(dpo.get("phone"))} | Email: {esc(dpo.get("email"))}</td></tr>'
        "</table>"
    )


def render_roles_checklist_html(proc: dict[str, Any]) -> str:
    flags = proc.get("rolesFlags") or {}
    role_text = str(proc.get("role") or "")
    is_ctrl = flags.get("isControllerOrBoth", "kiểm soát" in role_text.lower())
    is_proc = flags.get("isProcessor", "xử lý" in role_text.lower() and "kiểm soát" not in role_text.lower())
    is_third = flags.get("isPureThirdParty", False)
    proc_note = flags.get("processorScopeNote") or ""
    chk = lambda b: "☑" if b else "☐"
    extra = f" — {esc(proc_note)}" if proc_note else ""
    return (
        '<div class="box">'
        f'<div class="check-row">{chk(is_ctrl)} <strong>1.1. Bên kiểm soát DLCN / Bên kiểm soát và xử lý DLCN (K1 Điều 21 Luật 91)</strong> ({esc(role_text)})</div>'
        f'<div class="check-row">{chk(is_proc)} <strong>1.2. Bên xử lý DLCN — Processor (K3 Điều 21 Luật 91)</strong>{extra}</div>'
        f'<div class="check-row">{chk(is_third)} <strong>1.3. Bên thứ ba thuần túy</strong></div>'
        "</div>"
    )


def render_system_data_flows_html(proc: dict[str, Any]) -> str:
    systems = proc.get("systems") or []
    if not systems:
        return ""
    blocks = []
    for idx, sys_item in enumerate(systems, start=1):
        name = sys_item.get("name", f"Hệ thống {idx}")
        url = sys_item.get("url", "")
        summary = sys_item.get("summary", "")
        header_line = f"<h4>2.{idx}. Luồng dữ liệu — {esc(name)}" + (f" ({esc(url)})" if url else "") + "</h4>"
        summary_p = f"<p>{esc(summary)}</p>" if summary else ""
        flows = sys_item.get("dataFlows") or []
        if flows:
            rows = "".join(
                "<tr>"
                f"<td><strong>{esc(f.get('stage', ''))}</strong></td>"
                f"<td>{esc(f.get('subjects', ''))}</td>"
                f"<td>{esc(f.get('purpose', ''))}</td>"
                f"<td>{esc(f.get('dataTypes', ''))}</td>"
                f"<td>{esc(f.get('targetSystem', ''))}</td>"
                "</tr>"
                for f in flows
            )
            table = (
                '<table class="data-table">'
                "<thead><tr>"
                '<th style="width:14%;">Giai đoạn</th>'
                '<th style="width:18%;">Đối tượng</th>'
                '<th style="width:22%;">Mục đích</th>'
                '<th style="width:24%;">Loại DLCN</th>'
                '<th style="width:22%;">Hệ thống / Bên nhận</th>'
                "</tr></thead>"
                f"<tbody>{rows}</tbody>"
                "</table>"
            )
        else:
            table = ""
        blocks.append(header_line + summary_p + table)
    return "".join(blocks)


def render_subject_groups_table(groups: list[dict[str, Any]]) -> str:
    if not groups:
        return f"<p>{esc('[CẦN DOANH NGHIỆP ĐIỀN - PHÂN NHÓM CHỦ THỂ DỮ LIỆU]')}</p>"
    rows = "".join(
        "<tr>"
        f'<td style="text-align:center;">{idx}</td>'
        f"<td>{esc(g.get('group', ''))}</td>"
        f'<td style="text-align:right;">{esc(fmt_int_vn(g.get("estimatedCount")))}</td>'
        f"<td>{esc(g.get('description', ''))}</td>"
        "</tr>"
        for idx, g in enumerate(groups, start=1)
    )
    return (
        '<table class="data-table">'
        "<thead><tr>"
        '<th style="width:7%;">STT</th>'
        '<th style="width:28%;">Nhóm chủ thể dữ liệu</th>'
        '<th style="width:17%;">Số lượng ước tính</th>'
        "<th>Phạm vi &amp; mô tả vai trò</th>"
        "</tr></thead>"
        f"<tbody>{rows}</tbody>"
        "</table>"
    )


def render_risk_narrative(risks: list[dict[str, Any]]) -> str:
    if not risks:
        return ""
    blocks = []
    for idx, r in enumerate(risks, start=1):
        eff = r.get("effectiveness") or f"Mức rủi ro còn lại: {r.get('residualLevel', '[CẦN DOANH NGHIỆP ĐIỀN]')}."
        rec = r.get("recommendations") or "Rà soát định kỳ 06 tháng/lần theo Điều 20 NĐ 356/2025/NĐ-CP."
        blocks.append(
            f"<p><strong>2.{idx}. {esc(r.get('aspect', ''))}:</strong> "
            f"(1) <em>Nguy cơ/Khía cạnh:</em> {esc(r.get('risk', ''))} "
            f"(2) <em>Mục tiêu:</em> {esc(r.get('objective', ''))} "
            f"(3) <em>Biện pháp hiện có:</em> {esc(r.get('measures', ''))} "
            f"(4) <em>Hiệu quả:</em> {esc(eff)} "
            f"(5) <em>Kiến nghị/Kế hoạch:</em> {esc(rec)}</p>"
        )
    return "".join(blocks)


def render_risk_table(risks: list[dict[str, Any]]) -> str:
    if not risks:
        return f"<p>{esc('[CẦN DOANH NGHIỆP ĐIỀN - MA TRẬN ĐÁNH GIÁ TÁC ĐỘNG VÀ RỦI RO]')}</p>"
    rows = "".join(
        "<tr>"
        f'<td style="text-align:center;"><strong>{esc(r.get("code") or f"R{idx}")}</strong></td>'
        f"<td><strong>{esc(r.get('aspect', ''))}</strong><br />{esc(r.get('risk', ''))}</td>"
        f'<td style="text-align:center;">{esc(r.get("impact", "Cao"))}</td>'
        f'<td style="text-align:center;">{esc(r.get("likelihood", "Trung bình"))}</td>'
        f'<td style="text-align:center;"><strong>{esc(r.get("residualLevel", ""))}</strong></td>'
        f"<td>{esc(r.get('measures', ''))}</td>"
        "</tr>"
        for idx, r in enumerate(risks, start=1)
    )
    return (
        '<table class="data-table">'
        "<thead><tr>"
        '<th style="width:7%;">Mã</th>'
        '<th style="width:31%;">Khía cạnh &amp; Rủi ro tiềm ẩn</th>'
        '<th style="width:10%;">Ảnh hưởng</th>'
        '<th style="width:11%;">Khả năng</th>'
        '<th style="width:10%;">Mức còn lại</th>'
        '<th style="width:31%;">Biện pháp giảm thiểu chính</th>'
        "</tr></thead>"
        f"<tbody>{rows}</tbody>"
        "</table>"
    )


def render_related_party_table(parties: list[dict[str, Any]], empty_text: str) -> str:
    if not parties:
        return f"<p><em>{esc(empty_text)}</em></p>"
    rows = "".join(
        "<tr>"
        f"<td><strong>{esc(p.get('name', ''))}</strong></td>"
        f'<td style="text-align:center;">{esc(p.get("taxCode", ""))}</td>'
        f"<td>{esc(p.get('contactOrDpo', ''))}</td>"
        f"<td>{esc(p.get('contractRef', ''))}</td>"
        f"<td>{esc(p.get('service', ''))}</td>"
        f"<td>{esc(p.get('note', ''))}</td>"
        "</tr>"
        for p in parties
    )
    return (
        '<table class="data-table">'
        "<thead><tr>"
        '<th style="width:22%;">Tên tổ chức / Đơn vị</th>'
        '<th style="width:12%;">MST</th>'
        '<th style="width:18%;">DPO / Liên hệ</th>'
        '<th style="width:16%;">Căn cứ / Hợp đồng</th>'
        '<th style="width:19%;">Dịch vụ / Phạm vi</th>'
        '<th style="width:13%;">Ghi chú</th>'
        "</tr></thead>"
        f"<tbody>{rows}</tbody>"
        "</table>"
    )


def render_abbreviations_table(items: list[dict[str, Any]]) -> str:
    if not items:
        items = [
            {"term": "A05", "meaning": "Cục An ninh mạng và phòng, chống tội phạm sử dụng công nghệ cao — Bộ Công an"},
            {"term": "BVDLCN", "meaning": "Bảo vệ dữ liệu cá nhân (Luật số 91/2025/QH15)"},
            {"term": "DLCN", "meaning": "Dữ liệu cá nhân"},
            {"term": "DPIA", "meaning": "Báo cáo đánh giá tác động xử lý dữ liệu cá nhân (Mẫu số 10)"},
            {"term": "DPO", "meaning": "Bộ phận / Nhân sự bảo vệ dữ liệu cá nhân (Điều 13–16 NĐ 356/2025)"},
            {"term": "NĐ 356", "meaning": "Nghị định số 356/2025/NĐ-CP quy định chi tiết Luật Bảo vệ dữ liệu cá nhân"},
            {"term": "NĐ 330", "meaning": "Nghị định số 330/2026/NĐ-CP xử phạt VPHC lĩnh vực an ninh mạng & BVDLCN"},
        ]
    rows = "".join(
        f'<tr><td style="width:22%;font-weight:bold;">{esc(i.get("term", ""))}</td><td>{esc(i.get("meaning", ""))}</td></tr>'
        for i in items
    )
    return (
        '<table class="data-table">'
        "<thead><tr><th>Viết tắt</th><th>Giải thích nghĩa</th></tr></thead>"
        f"<tbody>{rows}</tbody>"
        "</table>"
    )


def render_update_changes_table(changes: list[dict[str, Any]], reason: str) -> str:
    if not changes:
        return (
            '<table class="data-table">'
            "<thead><tr><th>Mục / Phần thay đổi</th><th>Nội dung đã nộp trước</th><th>Nội dung cập nhật mới</th></tr></thead>"
            f"<tbody><tr><td>Tổng hợp thay đổi</td><td>Theo hồ sơ đã nộp lần trước</td><td>{esc(reason)}</td></tr></tbody>"
            "</table>"
        )
    rows = "".join(
        "<tr>"
        f"<td><strong>{esc(c.get('section', ''))}</strong></td>"
        f"<td>{esc(c.get('oldContent', ''))}</td>"
        f"<td>{esc(c.get('newContent', ''))}</td>"
        "</tr>"
        for c in changes
    )
    return (
        '<table class="data-table">'
        "<thead><tr>"
        '<th style="width:24%;">Mục / Phần thay đổi</th>'
        '<th style="width:38%;">Nội dung đã nộp trước</th>'
        '<th style="width:38%;">Nội dung cập nhật mới</th>'
        "</tr></thead>"
        f"<tbody>{rows}</tbody>"
        "</table>"
    )


def render_consent_checkboxes_html(proc: dict[str, Any]) -> str:
    boxes = proc.get("consentCheckboxes") or []
    if not boxes:
        return f'<ul class="checkbox-list"><li>☐ {esc("[CẦN DOANH NGHIỆP ĐIỀN - DANH SÁCH CHECKBOX TÁCH TỪNG MỤC ĐÍCH ĐỘC LẬP THEO K4 ĐIỀU 9 LUẬT 91]")}</li></ul>'
    lis = "".join(f"<li>☐ {esc(b)}</li>" for b in boxes)
    return f'<ul class="checkbox-list">{lis}</ul>'


def render_consent_recipients_list(profile: dict[str, Any]) -> str:
    org = profile.get("organization") or {}
    proc = profile.get("processing") or {}
    cb = profile.get("crossBorder") or {}
    items = [f"Nhân sự được phân quyền tối thiểu (least-privilege) của {org.get('nameVi', '[CẦN DOANH NGHIỆP ĐIỀN]')} phục vụ vận hành, hỗ trợ và ATTT."]
    for r in (proc.get("dataTransferDomestic") or {}).get("recipients") or []:
        items.append(str(r))
    if cb.get("hasCrossBorderTransfer"):
        for t in cb.get("transfers") or []:
            if not is_transfer_exempt(t):
                items.append(f"{t.get('recipientName', '')} ({t.get('recipientCountry', '')}) — {t.get('serviceUsed', '')}: {t.get('purpose', '')}")
    return render_list_html(items, ordered=False)


def render_attachments_list(profile: dict[str, Any], mode: str) -> str:
    att = profile.get("attachments", {})
    dpo = profile.get("dpo", {})
    items: list[str] = []
    if mode == "dpia":
        items.append("Báo cáo Đánh giá tác động xử lý dữ liệu cá nhân (Mẫu số 10 — 01 bản chính).")
    elif mode == "dtia":
        items.append("Báo cáo Đánh giá tác động chuyển dữ liệu cá nhân xuyên biên giới (Mẫu số 09 — 01 bản chính).")
    elif mode == "update":
        items.append("Báo cáo đánh giá tác động bản cập nhật (Mẫu số 10 và/hoặc Mẫu số 09 — 01 bản chính).")

    if att.get("hasDpoDecision", False):
        if dpo.get("mode") == "external":
            items.append("Bản sao Hợp đồng thuê tổ chức/cá nhân cung cấp dịch vụ bảo vệ dữ liệu cá nhân (Điều 15–16 NĐ 356).")
        else:
            items.append(
                f"Bản sao Quyết định chỉ định Bộ phận/Nhân sự bảo vệ DLCN số {dpo.get('decisionNo', '[...]')} ngày {fmt_date_short(dpo.get('decisionDate'))}."
            )
    if att.get("hasDpoQualificationProofs", False):
        items.append("Bản sao giấy tờ chứng minh năng lực nhân sự/tổ chức DPO (bằng cấp từ Cao đẳng trở lên, xác nhận thâm niên, chứng nhận đào tạo bồi dưỡng & Thỏa thuận bảo mật K5 Điều 13 NĐ 356).")
    if att.get("hasDpaContracts", False):
        if mode == "dtia":
            items.append("Bản sao Hợp đồng / Phụ lục thỏa thuận chuyển giao & xử lý DLCN (DPA) với từng Bên nhận ở nước ngoài (đủ 07 điều khoản theo Điều 17 NĐ 356).")
        else:
            items.append("Bản sao Hợp đồng / Thỏa thuận xử lý DLCN (DPA) với Bên xử lý hoặc Bên thứ ba (nếu có).")
    if att.get("hasBusinessLicenseCopy", False):
        items.append("Bản sao Giấy chứng nhận đăng ký doanh nghiệp / Quyết định thành lập (tài liệu đối chiếu pháp nhân).")
    if att.get("hasConsentProof", False) and mode in ("dpia", "update"):
        items.append("Biểu mẫu Bản đồng ý xử lý dữ liệu cá nhân (Consent Form tách từng mục đích tích hợp giao diện).")
    for extra in att.get("otherDocuments", []) or []:
        if str(extra) not in items:
            items.append(str(extra))
    return render_list_html(items, ordered=True)


def render_cross_border_recipients_table(reportable: list[dict[str, Any]]) -> str:
    if not reportable:
        return "<p>Không phát sinh hoạt động chuyển dữ liệu cá nhân xuyên biên giới thuộc diện lập DTIA.</p>"
    rows = "".join(
        "<tr>"
        f'<td style="text-align:center;">{idx}</td>'
        f"<td><strong>{esc(t.get('recipientName', ''))}</strong><br /><small>{esc(t.get('recipientAddress', ''))}</small></td>"
        f'<td style="text-align:center;">{esc(t.get("recipientCountry", ""))}</td>'
        f"<td>{esc(t.get('serviceUsed', ''))}</td>"
        f'<td style="text-align:right;">{esc(fmt_int_vn(t.get("estimatedSubjectCount")))}</td>'
        f"<td>{esc(t.get('purpose', ''))}</td>"
        "</tr>"
        for idx, t in enumerate(reportable, start=1)
    )
    return (
        '<table class="data-table">'
        "<thead><tr>"
        '<th style="width:6%;">STT</th>'
        '<th style="width:27%;">Bên nhận dữ liệu &amp; Địa chỉ</th>'
        '<th style="width:13%;">Quốc gia</th>'
        '<th style="width:19%;">Dịch vụ / Nền tảng</th>'
        '<th style="width:12%;">Số chủ thể</th>'
        '<th style="width:23%;">Mục đích chuyển giao</th>'
        "</tr></thead>"
        f"<tbody>{rows}</tbody>"
        "</table>"
    )


def render_exempt_transfers_summary(exempt: list[dict[str, Any]]) -> str:
    if not exempt:
        return ""
    lis = "".join(
        f"<li><strong>{esc(t.get('recipientName', ''))}</strong> ({esc(t.get('serviceUsed', ''))}): {esc(transfer_exemption_label(t))}</li>"
        for t in exempt
    )
    return (
        "<p><em>Ghi chú minh bạch — Các luồng lưu trữ/chuyển dữ liệu thuộc diện miễn lập DTIA (Khoản 6 Điều 20 Luật 91/2025 &amp; Khoản 3 Điều 17 NĐ 356/2025, không tính vào số bên nhận phải lập DTIA ở Mẫu 01a):</em></p>"
        f"<ul>{lis}</ul>"
    )


def render_cross_border_details(reportable: list[dict[str, Any]]) -> str:
    if not reportable:
        return "<p>Không có hoạt động chuyển dữ liệu xuyên biên giới cần giải trình chi tiết.</p>"
    blocks = []
    for idx, t in enumerate(reportable, start=1):
        cats_html = render_list_html(t.get("dataCategoriesTransferred", []), ordered=False)
        law_adequacy = t.get("recipientLawAdequacy") or "[CẦN DOANH NGHIỆP ĐIỀN - ĐÁNH GIÁ MỨC ĐỘ BẢO VỆ TƯƠNG ĐƯƠNG CỦA PHÁP LUẬT NƯỚC TIẾP NHẬN]"
        dispute_res = t.get("disputeResolution") or "[CẦN DOANH NGHIỆP ĐIỀN - CƠ CHẾ GIẢI QUYẾT KHIẾU NẠI, TRANH CHẤP & BỒI THƯỜNG CHO CHỦ THỂ DỮ LIỆU]"
        blocks.append(
            '<div class="transfer-block">'
            f"<h3>Bên nhận số {idx}: {esc(t.get('recipientName', ''))} ({esc(t.get('recipientCountry', ''))})</h3>"
            '<table class="data-table">'
            f'<tr><td class="label">Tên tổ chức nhận dữ liệu</td><td>{esc(t.get("recipientName", ""))}</td></tr>'
            f'<tr><td class="label">Quốc gia / Vùng lãnh thổ tiếp nhận</td><td>{esc(t.get("recipientCountry", ""))}</td></tr>'
            f'<tr><td class="label">Địa chỉ trụ sở bên nhận</td><td>{esc(t.get("recipientAddress", ""))}</td></tr>'
            f'<tr><td class="label">Mối quan hệ pháp lý &amp; Dịch vụ sử dụng</td><td>{esc(t.get("relationship", ""))} — <strong>{esc(t.get("serviceUsed", ""))}</strong></td></tr>'
            f'<tr><td class="label">Mục đích chuyển dữ liệu</td><td>{esc(t.get("purpose", ""))}</td></tr>'
            f'<tr><td class="label">Loại dữ liệu cá nhân chuyển đi</td><td>{cats_html}</td></tr>'
            f'<tr><td class="label">Số lượng chủ thể dữ liệu ước tính</td><td>{esc(fmt_int_vn(t.get("estimatedSubjectCount")))} chủ thể dữ liệu</td></tr>'
            f'<tr><td class="label">Phương thức truyền &amp; Lưu trữ tại bên nhận</td><td>{esc(t.get("transferMethod", ""))}<br /><em>Thời hạn lưu trữ/xóa:</em> {esc(t.get("retentionAtRecipient", ""))}</td></tr>'
            f'<tr><td class="label">Hợp đồng / Thỏa thuận ràng buộc (DPA — Điều 17 NĐ 356)</td><td>{esc(t.get("contractReference", ""))}</td></tr>'
            f'<tr><td class="label">Đánh giá mức độ bảo vệ tương đương của pháp luật nước nhận</td><td>{esc(law_adequacy)}</td></tr>'
            f'<tr><td class="label">Biện pháp bảo vệ của Bên nhận</td><td>{esc(t.get("recipientSafeguards", ""))}</td></tr>'
            f'<tr><td class="label">Cơ chế giải quyết khiếu nại, tranh chấp &amp; bồi thường</td><td>{esc(dispute_res)}</td></tr>'
            f'<tr><td class="label">Đánh giá rủi ro &amp; Biện pháp giảm thiểu</td><td>{esc(t.get("riskAssessment", ""))}</td></tr>'
            f'<tr><td class="label">Ý kiến thẩm định của Bộ phận / Nhân sự DPO</td><td>{esc(t.get("dpoOpinion", ""))}</td></tr>'
            "</table>"
            "</div>"
        )
    return "".join(blocks)


def render_single_dpa_scope_table(transfer: dict[str, Any]) -> str:
    cats = "; ".join(str(c) for c in (transfer.get("dataCategoriesTransferred") or [])) or "[CẦN DOANH NGHIỆP ĐIỀN]"
    return (
        '<table class="data-table">'
        "<thead><tr>"
        '<th style="width:22%;">Bên nhận / Bên xử lý</th>'
        '<th style="width:16%;">Dịch vụ</th>'
        '<th style="width:20%;">Mục đích chuyển giao</th>'
        '<th style="width:25%;">Nhóm DLCN &amp; Đối tượng</th>'
        '<th style="width:17%;">Thời hạn lưu trữ / Xóa</th>'
        "</tr></thead>"
        "<tbody><tr>"
        f"<td><strong>{esc(transfer.get('recipientName', ''))}</strong> ({esc(transfer.get('recipientCountry', ''))})</td>"
        f"<td>{esc(transfer.get('serviceUsed', ''))}</td>"
        f"<td>{esc(transfer.get('purpose', ''))}</td>"
        f"<td>{esc(cats)} (ước tính {esc(fmt_int_vn(transfer.get('estimatedSubjectCount')))} chủ thể)</td>"
        f"<td>{esc(transfer.get('retentionAtRecipient', ''))}</td>"
        "</tr></tbody>"
        "</table>"
    )


def build_context(profile: dict[str, Any]) -> tuple[dict[str, Any], dict[str, str], list[dict[str, Any]]]:
    org = profile.get("organization", {})
    rep = org.get("legalRepresentative", {})
    dpo = profile.get("dpo", {})
    proc = profile.get("processing", {})
    cb = profile.get("crossBorder", {})
    meta = profile.get("documentMeta", {})

    first_proc_date = parse_iso_date(proc.get("firstProcessingDate"))
    dpia_deadline = (first_proc_date + dt.timedelta(days=60)).isoformat() if first_proc_date else None

    first_transfer_date = parse_iso_date(cb.get("firstTransferDate"))
    dtia_deadline = (first_transfer_date + dt.timedelta(days=60)).isoformat() if first_transfer_date else None

    transfers = cb.get("transfers") or []
    reportable_transfers = [t for t in transfers if not is_transfer_exempt(t)]
    exempt_transfers = [t for t in transfers if is_transfer_exempt(t)]
    dtia_subject_max = max((safe_int(t.get("estimatedSubjectCount"), 0) for t in reportable_transfers), default=0)

    primary = reportable_transfers[0] if reportable_transfers else {}
    all_recipient_names = ", ".join(str(t.get("recipientName", "")) for t in reportable_transfers) or "[CẦN DOANH NGHIỆP ĐIỀN - TÊN BÊN NHẬN]"
    all_recipient_countries = ", ".join(sorted({str(t.get("recipientCountry", "")) for t in reportable_transfers if t.get("recipientCountry")})) or "[QUỐC GIA BÊN NHẬN]"

    update_reason = (proc.get("updateReason") or "").strip() or "[CẦN DOANH NGHIỆP ĐIỀN - MÔ TẢ CỤ THỂ NỘI DUNG THAY ĐỔI SO VỚI HỒ SƠ ĐÃ NỘP]"
    target_scope = str(proc.get("updateTargetScope") or "dpia").lower()
    chk = lambda b: "☑" if b else "☐"
    update_scope_check = (
        f"{chk(target_scope in ('dpia', 'both'))} Hồ sơ DPIA (Mẫu số 10)   "
        f"{chk(target_scope in ('dtia', 'both'))} Hồ sơ DTIA (Mẫu số 09)"
    )

    dom = proc.get("dataTransferDomestic") or {}
    has_dom = bool(dom.get("hasDomesticTransfer", False))
    paid_dom = bool(dom.get("isPaidTransfer", False))
    has_cb = bool(cb.get("hasCrossBorderTransfer", False))
    related = proc.get("relatedParties") or {}

    default_controllers = [
        {
            "name": org.get("nameVi", "[CẦN DOANH NGHIỆP ĐIỀN]"),
            "taxCode": org.get("taxCode", "[CẦN DOANH NGHIỆP ĐIỀN]"),
            "contactOrDpo": f"{dpo.get('fullName', '')} — {dpo.get('email', '')}",
            "contractRef": "Tự kiểm soát nền tảng / Theo hợp đồng cung cấp dịch vụ",
            "service": proc.get("systemName", ""),
            "note": "Bên kê khai chính",
        }
    ]

    # Zero-hallucination: never fabricate compliance claims when narrative fields are omitted!
    infra_val = (proc.get("infrastructureMeasures") or "").strip() or "[CẦN DOANH NGHIỆP ĐIỀN - HẠ TẦNG LƯU TRỮ/DC THỰC TẾ, KHÔNG KHAI KHỐNG]"
    testing_val = (proc.get("securityTestingAndAudit") or "").strip() or "[CẦN DOANH NGHIỆP ĐIỀN - HOẠT ĐỘNG KIỂM TRA ATTT THỰC TẾ HOẶC KẾ HOẠCH]"
    impact_val = (proc.get("impactOverview") or "").strip() or "[CẦN DOANH NGHIỆP ĐIỀN - ĐÁNH GIÁ TỔNG QUAN SỰ CẦN THIẾT, THUẬN LỢI, RỦI RO]"
    sla_val = (proc.get("subjectRightsSla") or "").strip() or "[CẦN DOANH NGHIỆP ĐIỀN - SLA QUYỀN CHỦ THỂ THEO ĐIỀU 5 NĐ 356: 02 NGÀY LV / 10 NGÀY / 15-20 NGÀY / 20-30 NGÀY]"

    if proc.get("usesAiBigDataCloud"):
        ai_note = (proc.get("aiBigDataCloudNote") or "").strip() or "[CẦN DOANH NGHIỆP ĐIỀN - GIẢI TRÌNH XỬ LÝ AI / BIG DATA / BLOCKCHAIN / CLOUD THEO Đ29 LUẬT 91]"
        ai_resolved = f"☑ Có sử dụng AI / Dữ liệu lớn / Cloud / Blockchain — {ai_note}"
    else:
        ai_note = (proc.get("aiBigDataCloudNote") or "").strip()
        ai_resolved = f"☑ Không sử dụng AI ra quyết định tự động hay xử lý dữ liệu lớn đặc thù ({ai_note})" if ai_note else "☑ Không sử dụng AI ra quyết định tự động hay xử lý dữ liệu lớn đặc thù (Điều 29 Luật 91/2025)"

    sens_count_raw = proc.get("totalEstimatedSensitiveSubjects")
    if sens_count_raw is None:
        sens_count_fmt = fmt_int_vn(proc.get("totalEstimatedSubjects")) if proc.get("sensitiveDataCategories") else "0"
    else:
        sens_count_fmt = fmt_int_vn(sens_count_raw)

    computed = {
        "orgNameUpper": str(org.get("nameVi", "")).upper(),
        "legalRepUpper": str(rep.get("fullName", "")).upper(),
        "legalRepTitleUpper": str(rep.get("title", "GIÁM ĐỐC")).upper(),
        "enterpriseTypeResolved": str(org.get("enterpriseType") or "[CẦN DOANH NGHIỆP ĐIỀN - LOẠI HÌNH DOANH NGHIỆP]"),
        "documentDateVn": fmt_date_vn(meta.get("documentDate")),
        "documentDateShort": fmt_date_short(meta.get("documentDate")),
        "businessLicenseDateShort": fmt_date_short(org.get("businessLicenseDate")),
        "dpoDecisionDateShort": fmt_date_short(dpo.get("decisionDate")),
        "dpoDecisionDateVn": fmt_date_vn(dpo.get("decisionDate")),
        "dpoYearsFmt": str(dpo.get("yearsOfExperience")) if dpo.get("yearsOfExperience") is not None else "[CẦN DOANH NGHIỆP ĐIỀN]",
        "dpoConfidentialityVi": (
            "Đã ký Thỏa thuận trách nhiệm bảo mật DPO (Khoản 5 Điều 13 NĐ 356/2025)"
            if dpo.get("hasConfidentialityAgreement")
            else "[CẦN BỔ SUNG - BẮT BUỘC KÝ THỎA THUẬN BẢO MẬT DPO THEO K5 ĐIỀU 13 NĐ 356]"
        ),
        "firstProcessingDateShort": fmt_date_short(proc.get("firstProcessingDate")),
        "dpiaSubmissionDateShort": fmt_date_short(proc.get("submissionDate") or meta.get("documentDate")),
        "dpiaDeadlineDateShort": fmt_date_short(dpia_deadline),
        "lastUpdatedDateShort": fmt_date_short(proc.get("lastUpdatedDate"), fallback="Chưa có / điền ngày nộp gần nhất"),
        "changeEventDateShort": fmt_date_short(proc.get("changeEventDate"), fallback="Không áp dụng (cập nhật định kỳ 06 tháng)"),
        "previousSubmissionRefResolved": (proc.get("previousSubmissionRef") or "").strip() or "[CẦN DOANH NGHIỆP ĐIỀN - SỐ & NGÀY TIẾP NHẬN HỒ SƠ LẦN TRƯỚC]",
        "updateTargetScopeCheck": update_scope_check,
        "firstTransferDateShort": fmt_date_short(cb.get("firstTransferDate")),
        "dtiaSubmissionDateShort": fmt_date_short(cb.get("submissionDate") or meta.get("documentDate")),
        "dtiaDeadlineDateShort": fmt_date_short(dtia_deadline),
        "totalEstimatedSubjectsFmt": fmt_int_vn(proc.get("totalEstimatedSubjects")),
        "totalSensitiveSubjectsFmt": sens_count_fmt,
        "basicDataCount": str(len(proc.get("basicDataCategories") or [])),
        "sensitiveDataCount": str(len(proc.get("sensitiveDataCategories") or [])),
        "enterpriseSizeVi": ENTERPRISE_SIZE_VI.get(str(org.get("enterpriseSize", "")).lower(), str(org.get("enterpriseSize", ""))),
        "dpoModeVi": (
            "Thuê tổ chức/cá nhân cung cấp dịch vụ bảo vệ DLCN bên ngoài (Điều 15–16 NĐ 356)"
            if dpo.get("mode") == "external"
            else "Bộ phận / Nhân sự bảo vệ DLCN nội bộ (Điều 13–14 NĐ 356)"
        ),
        "dpoTrainingVi": "Có (đã hoàn thành)" if dpo.get("hasSpecializedTraining") else "Chưa hoàn thành [CẦN BỔ SUNG]",
        "processesChildrenVi": (
            "Có — áp dụng Điều 24 Luật 91/2025/QH15 (trẻ em < 16 tuổi; trẻ đủ 7 tuổi trở lên)"
            if proc.get("processesChildrenData")
            else "Không"
        ),
        "providesProcessingServiceCheck": (
            "☑ Có — Kinh doanh / cung cấp dịch vụ xử lý DLCN theo hợp đồng"
            if proc.get("providesDataProcessingService")
            else "☑ Không kinh doanh dịch vụ xử lý DLCN độc lập cho bên thứ ba"
        ),
        "aiBigDataCloudResolved": ai_resolved,
        "dataExchangeStatus": (
            "☑ Có tham gia giao dịch trên sàn dữ liệu"
            if proc.get("participatesDataExchange")
            else "☑ Không tham gia giao dịch trên sàn dữ liệu"
        ),
        "domesticTransferStatus": (
            "☑ Có — chuyển giao có kiểm soát theo nghĩa vụ pháp lý / hợp đồng"
            if has_dom
            else "☑ Không phát sinh chuyển giao DLCN cho bên ngoài"
        ),
        "domesticTransferPaid": "Có thu phí" if paid_dom else "Không thu phí",
        "crossBorderSummaryStatus": (
            f"☑ Có — {len(reportable_transfers)} bên nhận nước ngoài ({all_recipient_names}); lập kèm Hồ sơ DTIA Mẫu 01a + Mẫu 09 theo Điều 20 Luật 91/2025."
            if (has_cb and reportable_transfers)
            else "☑ Không phát sinh chuyển DLCN xuyên biên giới thuộc diện lập DTIA (toàn bộ dữ liệu lưu trữ tại Việt Nam hoặc thuộc diện miễn trừ K6 Điều 20 Luật 91 & K3 Điều 17 NĐ 356)."
        ),
        "infrastructureMeasuresResolved": infra_val,
        "securityTestingResolved": testing_val,
        "impactOverviewResolved": impact_val,
        "subjectRightsSlaResolved": sla_val,
        "updateTriggerVi": UPDATE_TRIGGER_VI.get(str(proc.get("updateTriggerType", "initial")), str(proc.get("updateTriggerType", ""))),
        "updateReasonResolved": update_reason,
        "dtiaTransferCount": str(len(reportable_transfers)),
        "dtiaTotalSubjectsFmt": fmt_int_vn(dtia_subject_max) if reportable_transfers else "0",
        "dtiaPrimaryRecipientName": str(primary.get("recipientName", all_recipient_names)),
        "dtiaPrimaryRecipientCountry": str(primary.get("recipientCountry", all_recipient_countries)),
        "dtiaPrimaryRecipientAddress": str(primary.get("recipientAddress", "[ĐỊA CHỈ BÊN NHẬN Ở NƯỚC NGOÀI]")),
        "dtiaPrimaryRecipientRep": str(
            primary.get("recipientRepresentative")
            or "Đại diện có thẩm quyền theo Hợp đồng dịch vụ chính / DPA điện tử đã chấp thuận"
        ),
        "dtiaPrimaryServiceUsed": str(primary.get("serviceUsed", "[DỊCH VỤ / NỀN TẢNG NƯỚC NGOÀI]")),
        "dtiaPrimaryContractRef": str(primary.get("contractReference", "[HỢP ĐỒNG DỊCH VỤ CHÍNH]")),
        "dtiaAllRecipientsSummary": f"{all_recipient_names} ({all_recipient_countries})",
    }

    html_blocks = {
        "businessSectorsList": render_business_sectors_html(org.get("businessSectors") or []),
        "dpoSectionHtml": render_dpo_section_html(dpo),
        "dpoNoticeTableHtml": render_dpo_notice_table_html(dpo),
        "rolesChecklistHtml": render_roles_checklist_html(proc),
        "systemDataFlowsHtml": render_system_data_flows_html(proc),
        "purposesList": render_list_html(proc.get("purposes") or [], ordered=True, empty_text="[CẦN DOANH NGHIỆP ĐIỀN - MỤC ĐÍCH XỬ LÝ]"),
        "basicDataList": render_list_html(proc.get("basicDataCategories") or [], ordered=False, empty_text="[CẦN DOANH NGHIỆP ĐIỀN - DLCN CƠ BẢN]"),
        "sensitiveDataList": render_list_html(
            proc.get("sensitiveDataCategories") or [],
            ordered=False,
            empty_text="Không xử lý dữ liệu cá nhân nhạy cảm (Khoản 1 Điều 4 NĐ 356/2025)",
        ),
        "dataSubjectGroupsTable": render_subject_groups_table(proc.get("dataSubjectGroups") or []),
        "domesticRecipientsList": render_list_html(
            dom.get("recipients") or [],
            ordered=False,
            empty_text="Không có bên nhận chuyển giao trong nước",
        ),
        "technicalMeasuresList": render_list_html(proc.get("technicalMeasures") or [], ordered=False, empty_text="[CẦN DOANH NGHIỆP ĐIỀN - BIỆN PHÁP KỸ THUẬT THỰC TẾ]"),
        "organizationalMeasuresList": render_list_html(proc.get("organizationalMeasures") or [], ordered=False, empty_text="[CẦN DOANH NGHIỆP ĐIỀN - BIỆN PHÁP TỔ CHỨC THỰC TẾ]"),
        "plannedMeasuresList": render_list_html(
            proc.get("notImplementedYetOrPlanned") or [],
            ordered=False,
            empty_text="Không có hạng mục tồn đọng (đã xác minh toàn bộ biện pháp ở Mục 11.1–11.2 đang vận hành thực tế trên production).",
        ),
        "riskDetailedNarrativeHtml": render_risk_narrative(proc.get("riskAssessments") or []),
        "riskAssessmentsTable": render_risk_table(proc.get("riskAssessments") or []),
        "controllersTable": render_related_party_table(related.get("controllers") or default_controllers, "Chưa khai báo Bên kiểm soát."),
        "processorsTable": render_related_party_table(related.get("processors") or [], "Không thuê Bên xử lý DLCN bên ngoài."),
        "thirdPartiesTable": render_related_party_table(related.get("thirdParties") or [], "Không có Bên thứ ba tiếp nhận dữ liệu ngoài cơ quan nhà nước theo quy định pháp luật."),
        "abbreviationsTable": render_abbreviations_table(proc.get("abbreviations") or []),
        "updateChangesTable": render_update_changes_table(proc.get("updateChanges") or [], update_reason),
        "consentCheckboxesHtml": render_consent_checkboxes_html(proc),
        "consentRecipientsList": render_consent_recipients_list(profile),
        "dpiaAttachmentsList": render_attachments_list(profile, "dpia"),
        "dtiaAttachmentsList": render_attachments_list(profile, "dtia"),
        "updateAttachmentsList": render_attachments_list(profile, "update"),
        "crossBorderRecipientsTable": render_cross_border_recipients_table(reportable_transfers),
        "exemptTransfersSummaryHtml": render_exempt_transfers_summary(exempt_transfers),
        "crossBorderTransferDetails": render_cross_border_details(reportable_transfers),
        "dpaScopeTable": render_single_dpa_scope_table(primary) if primary else f"<p>{esc('[CẦN DOANH NGHIỆP ĐIỀN - PHẠM VI DỮ LIỆU ỦY THÁC]')}</p>",
    }

    merged = dict(profile)
    merged["computed"] = computed
    return merged, html_blocks, reportable_transfers


def render_template(template_text: str, data: dict[str, Any], html_blocks: dict[str, str]) -> tuple[str, list[str], list[str]]:
    def replace_html(match: re.Match[str]) -> str:
        key = match.group(1).strip()
        if key.startswith("html."):
            block_name = key[5:]
            if block_name in html_blocks:
                return html_blocks[block_name]
        return match.group(0)

    def replace_scalar(match: re.Match[str]) -> str:
        key = match.group(1).strip()
        value = get_by_path(data, key)
        if value is None:
            return match.group(0)
        return esc(value)

    rendered = re.sub(r"\{\{\{([^{}]+)\}\}\}", replace_html, template_text)
    rendered = re.sub(r"\{\{([^{}]+)\}\}", replace_scalar, rendered)

    unresolved = sorted(set(UNRESOLVED_TOKEN_PATTERN.findall(rendered)))
    todo_placeholders = sorted(set(PLACEHOLDER_PATTERN.findall(rendered)))
    return rendered, unresolved, todo_placeholders


def resolve_template_files(
    suite: str,
    script_path: Path,
    extra_dirs: list[Path],
    force_dtia: bool,
    include_update: bool,
    profile: dict[str, Any],
) -> tuple[list[Path], Path | None]:
    dpia_templates_dir = script_path.parent.parent / "templates"
    dtia_templates_dir = script_path.parent.parent.parent / "a05-chuyen-du-lieu-nuoc-ngoai" / "templates"

    proc = profile.get("processing") or {}
    dpo = profile.get("dpo") or {}
    trigger_type = str(proc.get("updateTriggerType") or "initial")
    dpia_files = [
        "mau-02a-thong-bao-dpia-to-chuc.html",
        "mau-10-bao-cao-dpia.html",
    ]
    if str(dpo.get("mode") or "internal").lower() != "external":
        dpia_files.append("quyet-dinh-phan-cong-dpo.html")
    if proc.get("requiresConsent", True):
        dpia_files.append("ban-dong-y-xu-ly-dlcn.html")
    if trigger_type != "initial" or include_update:
        dpia_files.append("mau-03a-thong-bao-cap-nhat.html")

    dtia_core_files = [
        "mau-01a-thong-bao-dtia-to-chuc.html",
        "mau-09-bao-cao-dtia.html",
    ]

    selected: list[Path] = []
    if suite in ("dpia", "all"):
        for name in dpia_files:
            candidate = dpia_templates_dir / name
            if candidate.exists():
                selected.append(candidate)

    cb = profile.get("crossBorder") or {}
    transfers = cb.get("transfers") or []
    reportable = [t for t in transfers if not is_transfer_exempt(t)]
    want_dtia = suite == "dtia" or (suite == "all" and (force_dtia or (bool(cb.get("hasCrossBorderTransfer")) and len(reportable) > 0)))

    dpa_template: Path | None = None
    if want_dtia:
        search_dirs = [dtia_templates_dir, *extra_dirs]
        found_dtia = 0
        for name in dtia_core_files:
            for directory in search_dirs:
                candidate = directory / name
                if candidate.exists():
                    selected.append(candidate)
                    found_dtia += 1
                    break
        for directory in search_dirs:
            candidate = directory / "phu-luc-thoa-thuan-dpa.html"
            if candidate.exists():
                dpa_template = candidate
                break
        if found_dtia == 0:
            print(
                f"[WARN] DTIA templates not found in {dtia_templates_dir}. "
                "Install skill 'a05-chuyen-du-lieu-nuoc-ngoai' or pass --template-dir <path>.",
                file=sys.stderr,
            )

    for directory in extra_dirs:
        if directory.exists():
            for candidate in sorted(directory.glob("*.html")):
                if candidate not in selected and candidate != dpa_template:
                    selected.append(candidate)
    return selected, dpa_template


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Render NĐ 30/2020 A4 HTML dossier files for Cục A05 (DPIA & DTIA) from a05-profile.json."
    )
    parser.add_argument("--profile", required=True, help="Path to a05-profile.json")
    parser.add_argument("--out", required=True, help="Output directory for rendered HTML files")
    parser.add_argument("--suite", choices=["all", "dpia", "dtia"], default="all", help="Template group to render")
    parser.add_argument("--template-dir", action="append", default=[], help="Optional extra directory containing .html templates")
    parser.add_argument("--force-dtia", action="store_true", help="Render DTIA templates even if no reportable cross-border transfer")
    parser.add_argument("--include-update", action="store_true", help="Also render Mẫu số 03a even when updateTriggerType is 'initial'")
    args = parser.parse_args()

    profile_path = Path(args.profile).resolve()
    if not profile_path.exists():
        print(f"[ERROR] Profile file not found: {profile_path}", file=sys.stderr)
        return 1

    try:
        profile = json.loads(profile_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"[ERROR] Invalid JSON in {profile_path}: {exc}", file=sys.stderr)
        return 1

    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    script_path = Path(__file__).resolve()
    extra_dirs = [Path(d).resolve() for d in args.template_dir]
    templates, dpa_template = resolve_template_files(
        args.suite, script_path, extra_dirs, args.force_dtia, args.include_update, profile
    )

    if not templates and not dpa_template:
        print("[ERROR] No HTML templates found to render.", file=sys.stderr)
        return 1

    context, html_blocks, reportable_transfers = build_context(profile)
    any_unresolved = False

    render_jobs: list[tuple[Path, str, dict[str, Any], dict[str, str]]] = [
        (tpl, tpl.name, context, html_blocks) for tpl in templates
    ]

    # Generate 1 dedicated DPA file per reportable recipient (prevents mixing multiple recipients into 1 contract!)
    if dpa_template is not None:
        if len(reportable_transfers) <= 1:
            render_jobs.append((dpa_template, "phu-luc-thoa-thuan-dpa.html", context, html_blocks))
        else:
            for idx, transfer in enumerate(reportable_transfers, start=1):
                ctx_copy = dict(context)
                comp_copy = dict(context["computed"])
                comp_copy.update({
                    "dtiaPrimaryRecipientName": str(transfer.get("recipientName", "[CẦN DOANH NGHIỆP ĐIỀN]")),
                    "dtiaPrimaryRecipientCountry": str(transfer.get("recipientCountry", "[QUỐC GIA BÊN NHẬN]")),
                    "dtiaPrimaryRecipientAddress": str(transfer.get("recipientAddress", "[ĐỊA CHỈ BÊN NHẬN]")),
                    "dtiaPrimaryRecipientRep": str(
                        transfer.get("recipientRepresentative")
                        or "Đại diện có thẩm quyền theo Hợp đồng dịch vụ chính / DPA điện tử đã chấp thuận"
                    ),
                    "dtiaPrimaryServiceUsed": str(transfer.get("serviceUsed", "[DỊCH VỤ]")),
                    "dtiaPrimaryContractRef": str(transfer.get("contractReference", "[HỢP ĐỒNG DỊCH VỤ]")),
                })
                ctx_copy["computed"] = comp_copy
                hb_copy = dict(html_blocks)
                hb_copy["dpaScopeTable"] = render_single_dpa_scope_table(transfer)
                out_name = f"phu-luc-thoa-thuan-dpa-{idx:02d}-{slugify(str(transfer.get('recipientName', '')))}.html"
                render_jobs.append((dpa_template, out_name, ctx_copy, hb_copy))

    print(f"[INFO] Rendering {len(render_jobs)} document(s) from {profile_path.name} -> {out_dir}")
    for tpl_path, out_name, ctx, hb in render_jobs:
        raw = tpl_path.read_text(encoding="utf-8")
        rendered, unresolved, todos = render_template(raw, ctx, hb)
        dest = out_dir / out_name
        dest.write_text(rendered, encoding="utf-8")

        status = "OK"
        if unresolved:
            any_unresolved = True
            status = f"UNRESOLVED({len(unresolved)})"
        elif todos:
            status = f"NEEDS_INPUT({len(todos)})"
        print(f"  - {dest.name}: {status}")
        if unresolved:
            print(f"      Unresolved tokens: {', '.join(unresolved)}")
        if todos:
            print(f"      Pending company fields: {', '.join(todos[:5])}{' ...' if len(todos) > 5 else ''}")

    if any_unresolved:
        print("[FAIL] Some {{...}} template tokens were not resolved!", file=sys.stderr)
        return 2

    print("[DONE] All HTML templates rendered cleanly (0 unresolved {{...}} tokens).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
