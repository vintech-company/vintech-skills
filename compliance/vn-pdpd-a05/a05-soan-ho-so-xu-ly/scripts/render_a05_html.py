#!/usr/bin/env python3
"""
Render official A4 HTML dossiers (Nghị định 30/2020/NĐ-CP) from a05-profile.json
for both a05-soan-ho-so-xu-ly (Mẫu 02a, Mẫu 10 Phần A & B, QĐ DPO, Bản đồng ý xử lý
DLCN, Mẫu 03a) and a05-chuyen-du-lieu-nuoc-ngoai (Mẫu 01a, Mẫu 09, Phụ lục DPA).

Pure Python 3 standard library. Does not require any third-party packages.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path
from typing import Any

PLACEHOLDER_PATTERN = re.compile(
    r"\[(?:CẦN DOANH NGHIỆP ĐIỀN|TÊN |MÃ SỐ|SỐ |ĐỊA CHỈ|HỌ TÊN|SĐT|ĐIỀN)[^\]]*\]"
)
UNRESOLVED_TOKEN_PATTERN = re.compile(r"\{\{\{?[^{}]+\}?\}\}")

ENTERPRISE_SIZE_VI = {
    "micro": "Doanh nghiệp siêu nhỏ",
    "small": "Doanh nghiệp nhỏ",
    "medium": "Doanh nghiệp vừa",
    "large": "Doanh nghiệp lớn",
}

UPDATE_TRIGGER_VI = {
    "initial": "Nộp hồ sơ lần đầu (trong thời hạn 60 ngày kể từ ngày bắt đầu xử lý)",
    "periodic_6m": "Cập nhật định kỳ 06 tháng (Điều 22 Luật 91 & Điều 20 NĐ 356/2025)",
    "urgent_10d": "Cập nhật đột xuất trong vòng 10 ngày (Điều 22 Luật 91 & Điều 20 NĐ 356/2025)",
}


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


def fmt_date_vn(value: Any, fallback: str = "ngày ... tháng ... năm ...") -> str:
    parsed = parse_iso_date(value)
    if not parsed:
        return fallback
    return f"ngày {parsed.day:02d} tháng {parsed.month:02d} năm {parsed.year}"


def fmt_int_vn(value: Any) -> str:
    if isinstance(value, (int, float)):
        return f"{int(value):,}".replace(",", ".")
    return str(value or "0")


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


def render_list_html(items: list[Any], ordered: bool = False, empty_text: str = "Không có / Chưa khai báo") -> str:
    tag = "ol" if ordered else "ul"
    if not items:
        return f"<{tag}><li>{esc(empty_text)}</li></{tag}>"
    lis = "".join(f"<li>{esc(item)}</li>" for item in items)
    return f"<{tag}>{lis}</{tag}>"


def render_business_sectors_html(sectors: list[dict[str, Any]]) -> str:
    if not sectors:
        return "<ul><li>[CẦN DOANH NGHIỆP ĐIỀN - NGÀNH NGHỀ KINH DOANH]</li></ul>"
    lis = []
    for item in sectors:
        code = item.get("code", "")
        name = item.get("name", "")
        label = f"Mã {code} — {name}" if code else name
        lis.append(f"<li>{esc(label)}</li>")
    return f"<ul>{''.join(lis)}</ul>"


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
        f'<div class="check-row">{chk(is_ctrl)} <strong>1.1. Bên kiểm soát DLCN / Bên kiểm soát và xử lý DLCN</strong> ({esc(role_text)})</div>'
        f'<div class="check-row">{chk(is_proc)} <strong>1.2. Bên xử lý DLCN (Processor)</strong>{extra}</div>'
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
            rows = []
            for f in flows:
                rows.append(
                    "<tr>"
                    f"<td><strong>{esc(f.get('stage', ''))}</strong></td>"
                    f"<td>{esc(f.get('subjects', ''))}</td>"
                    f"<td>{esc(f.get('purpose', ''))}</td>"
                    f"<td>{esc(f.get('dataTypes', ''))}</td>"
                    f"<td>{esc(f.get('targetSystem', ''))}</td>"
                    "</tr>"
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
                f"<tbody>{''.join(rows)}</tbody>"
                "</table>"
            )
        else:
            table = ""
        blocks.append(header_line + summary_p + table)
    return "".join(blocks)


def render_subject_groups_table(groups: list[dict[str, Any]]) -> str:
    if not groups:
        return "<p>[CẦN DOANH NGHIỆP ĐIỀN - PHÂN NHÓM CHỦ THỂ DỮ LIỆU]</p>"
    rows = []
    for idx, g in enumerate(groups, start=1):
        rows.append(
            "<tr>"
            f'<td style="text-align:center;">{idx}</td>'
            f"<td>{esc(g.get('group', ''))}</td>"
            f'<td style="text-align:right;">{esc(fmt_int_vn(g.get("estimatedCount", 0)))}</td>'
            f"<td>{esc(g.get('description', ''))}</td>"
            "</tr>"
        )
    return (
        '<table class="data-table">'
        "<thead><tr>"
        '<th style="width:7%;">STT</th>'
        '<th style="width:28%;">Nhóm chủ thể dữ liệu</th>'
        '<th style="width:17%;">Số lượng ước tính</th>'
        "<th>Phạm vi &amp; mô tả vai trò</th>"
        "</tr></thead>"
        f"<tbody>{''.join(rows)}</tbody>"
        "</table>"
    )


def render_risk_narrative(risks: list[dict[str, Any]]) -> str:
    if not risks:
        return ""
    blocks = []
    for idx, r in enumerate(risks, start=1):
        eff = r.get("effectiveness") or f"Mức rủi ro còn lại: {r.get('residualLevel', 'Đang theo dõi')}."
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
        return "<p>[CẦN DOANH NGHIỆP ĐIỀN - MA TRẬN ĐÁNH GIÁ TÁC ĐỘNG VÀ RỦI RO]</p>"
    rows = []
    for idx, r in enumerate(risks, start=1):
        code = r.get("code") or f"R{idx}"
        rows.append(
            "<tr>"
            f'<td style="text-align:center;"><strong>{esc(code)}</strong></td>'
            f"<td><strong>{esc(r.get('aspect', ''))}</strong><br />{esc(r.get('risk', ''))}</td>"
            f'<td style="text-align:center;">{esc(r.get("impact", "Cao"))}</td>'
            f'<td style="text-align:center;">{esc(r.get("likelihood", "Trung bình"))}</td>'
            f'<td style="text-align:center;"><strong>{esc(r.get("residualLevel", ""))}</strong></td>'
            f"<td>{esc(r.get('measures', ''))}</td>"
            "</tr>"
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
        f"<tbody>{''.join(rows)}</tbody>"
        "</table>"
    )


def render_related_party_table(parties: list[dict[str, Any]], empty_text: str) -> str:
    if not parties:
        return f"<p><em>{esc(empty_text)}</em></p>"
    rows = []
    for p in parties:
        rows.append(
            "<tr>"
            f"<td><strong>{esc(p.get('name', ''))}</strong></td>"
            f'<td style="text-align:center;">{esc(p.get("taxCode", ""))}</td>'
            f"<td>{esc(p.get('contactOrDpo', ''))}</td>"
            f"<td>{esc(p.get('contractRef', ''))}</td>"
            f"<td>{esc(p.get('service', ''))}</td>"
            f"<td>{esc(p.get('note', ''))}</td>"
            "</tr>"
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
        f"<tbody>{''.join(rows)}</tbody>"
        "</table>"
    )


def render_abbreviations_table(items: list[dict[str, Any]]) -> str:
    if not items:
        items = [
            {"term": "A05", "meaning": "Cục An ninh mạng và phòng, chống tội phạm sử dụng công nghệ cao — Bộ Công an"},
            {"term": "BVDLCN", "meaning": "Bảo vệ dữ liệu cá nhân (Luật số 91/2025/QH15)"},
            {"term": "DLCN", "meaning": "Dữ liệu cá nhân"},
            {"term": "DPIA", "meaning": "Đánh giá tác động xử lý dữ liệu cá nhân"},
            {"term": "DPO", "meaning": "Bộ phận / Nhân sự bảo vệ dữ liệu cá nhân"},
            {"term": "NĐ 356", "meaning": "Nghị định số 356/2025/NĐ-CP quy định chi tiết Luật Bảo vệ dữ liệu cá nhân"},
        ]
    rows = "".join(
        f"<tr><td style=\"width:22%;font-weight:bold;\">{esc(i.get('term', ''))}</td><td>{esc(i.get('meaning', ''))}</td></tr>"
        for i in items
    )
    return (
        '<table class="data-table">'
        "<thead><tr><th>Viết tắt</th><th>Giải thích nghĩa</th></tr></thead>"
        f"<tbody>{rows}</tbody>"
        "</table>"
    )


def render_consent_checkboxes_html(proc: dict[str, Any]) -> str:
    boxes = proc.get("consentCheckboxes") or [
        "Tôi đồng ý cho phép thu thập và xử lý Dữ liệu cá nhân cơ bản đúng mục đích đã thông báo.",
        "Tôi đồng ý cho phép xử lý Dữ liệu cá nhân nhạy cảm (nếu áp dụng) theo phạm vi công bố.",
        "Tôi đã đọc, hiểu rõ quyền và nghĩa vụ của chủ thể dữ liệu theo Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15.",
    ]
    lis = "".join(f"<li>☐ {esc(b)}</li>" for b in boxes)
    return f'<ul class="checkbox-list">{lis}</ul>'


def render_consent_recipients_list(profile: dict[str, Any]) -> str:
    org = profile.get("organization") or {}
    proc = profile.get("processing") or {}
    cb = profile.get("crossBorder") or {}
    items = [f"Nhân sự được phân quyền tối thiểu (least-privilege) của {org.get('nameVi', 'Doanh nghiệp')} phục vụ vận hành, hỗ trợ và ATTT."]
    for r in (proc.get("dataTransferDomestic") or {}).get("recipients") or []:
        items.append(str(r))
    if cb.get("hasCrossBorderTransfer"):
        for t in cb.get("transfers") or []:
            if not t.get("isEmployeeCloudOnlyExemption"):
                items.append(f"{t.get('recipientName', '')} ({t.get('recipientCountry', '')}) — {t.get('serviceUsed', '')}: {t.get('purpose', '')}")
    return render_list_html(items, ordered=False)


def render_attachments_list(profile: dict[str, Any], mode: str) -> str:
    att = profile.get("attachments", {})
    dpo = profile.get("dpo", {})
    items: list[str] = []
    if mode == "dpia":
        items.append("Báo cáo / Hồ sơ Đánh giá tác động xử lý dữ liệu cá nhân (Mẫu số 10 — 01 bản chính).")
    elif mode == "dtia":
        items.append("Báo cáo Đánh giá tác động chuyển dữ liệu cá nhân xuyên biên giới (Mẫu số 09 — 01 bản chính).")
    elif mode == "update":
        items.append("Báo cáo đánh giá tác động bản cập nhật (Mẫu số 10 và/hoặc Mẫu số 09 — 01 bản chính).")

    if att.get("hasBusinessLicenseCopy", True):
        items.append("Bản sao Giấy chứng nhận đăng ký doanh nghiệp / Quyết định thành lập.")
    if att.get("hasDpoDecision", True):
        if dpo.get("mode") == "external":
            items.append("Bản sao Hợp đồng thuê tổ chức cung cấp dịch vụ bảo vệ dữ liệu cá nhân.")
        else:
            items.append(
                f"Bản sao Quyết định chỉ định Bộ phận/Nhân sự bảo vệ DLCN số {dpo.get('decisionNo', '[...]')} ngày {fmt_date_short(dpo.get('decisionDate'))}."
            )
    if att.get("hasConsentProof", False) and mode in ("dpia", "update"):
        items.append("Biểu mẫu Bản đồng ý xử lý dữ liệu cá nhân (Consent Form tích hợp giao diện).")
    if att.get("hasDpaContracts", False):
        if mode == "dtia":
            items.append("Bản sao Hợp đồng / Phụ lục thỏa thuận chuyển giao & xử lý dữ liệu cá nhân (DPA) với Bên nhận ở nước ngoài.")
        else:
            items.append("Bản sao Hợp đồng / Thỏa thuận xử lý dữ liệu cá nhân (DPA) với Bên xử lý hoặc Bên thứ ba (nếu có).")
    for extra in att.get("otherDocuments", []) or []:
        if str(extra) not in items:
            items.append(str(extra))
    return render_list_html(items, ordered=True)


def render_cross_border_recipients_table(transfers: list[dict[str, Any]]) -> str:
    if not transfers:
        return "<p>Không phát sinh hoạt động chuyển dữ liệu cá nhân xuyên biên giới thuộc diện lập DTIA.</p>"
    rows = []
    for idx, t in enumerate(transfers, start=1):
        exempt_note = "Miễn trừ (Cloud nhân sự nội bộ - K6 Đ20)" if t.get("isEmployeeCloudOnlyExemption") else "Thuộc diện lập DTIA"
        rows.append(
            "<tr>"
            f'<td style="text-align:center;">{idx}</td>'
            f"<td><strong>{esc(t.get('recipientName', ''))}</strong><br /><small>{esc(t.get('recipientAddress', ''))}</small></td>"
            f'<td style="text-align:center;">{esc(t.get("recipientCountry", ""))}</td>'
            f"<td>{esc(t.get('serviceUsed', ''))}</td>"
            f'<td style="text-align:right;">{esc(fmt_int_vn(t.get("estimatedSubjectCount", 0)))}</td>'
            f"<td>{esc(exempt_note)}</td>"
            "</tr>"
        )
    return (
        '<table class="data-table">'
        "<thead><tr>"
        '<th style="width:6%;">STT</th>'
        '<th style="width:28%;">Bên nhận dữ liệu &amp; Địa chỉ</th>'
        '<th style="width:13%;">Quốc gia</th>'
        '<th style="width:21%;">Dịch vụ / Nền tảng</th>'
        '<th style="width:13%;">Số chủ thể</th>'
        '<th style="width:19%;">Phân loại pháp lý</th>'
        "</tr></thead>"
        f"<tbody>{''.join(rows)}</tbody>"
        "</table>"
    )


def render_cross_border_details(transfers: list[dict[str, Any]]) -> str:
    if not transfers:
        return "<p>Không có hoạt động chuyển dữ liệu xuyên biên giới cần giải trình chi tiết.</p>"
    blocks = []
    for idx, t in enumerate(transfers, start=1):
        cats_html = render_list_html(t.get("dataCategoriesTransferred", []), ordered=False)
        exempt_text = (
            "Có — chỉ lưu trữ dữ liệu nhân viên nội bộ trên cloud (thuộc diện miễn trừ K6 Điều 20 Luật 91/2025/QH15)"
            if t.get("isEmployeeCloudOnlyExemption")
            else "Không — bắt buộc lập và nộp Hồ sơ DTIA (Mẫu 01a + Mẫu 09)"
        )
        blocks.append(
            '<div class="transfer-block">'
            f"<h3>Bên nhận số {idx}: {esc(t.get('recipientName', ''))} ({esc(t.get('recipientCountry', ''))})</h3>"
            '<table class="data-table">'
            f'<tr><td class="label">Tên tổ chức nhận dữ liệu</td><td>{esc(t.get("recipientName", ""))}</td></tr>'
            f'<tr><td class="label">Quốc gia / Vùng lãnh thổ tiếp nhận</td><td>{esc(t.get("recipientCountry", ""))}</td></tr>'
            f'<tr><td class="label">Địa chỉ trụ sở bên nhận</td><td>{esc(t.get("recipientAddress", ""))}</td></tr>'
            f'<tr><td class="label">Mối quan hệ pháp lý &amp; Dịch vụ sử dụng</td><td>{esc(t.get("relationship", ""))} — <strong>{esc(t.get("serviceUsed", ""))}</strong></td></tr>'
            f'<tr><td class="label">Kiểm tra miễn trừ K6 Điều 20 Luật 91</td><td>{esc(exempt_text)}</td></tr>'
            f'<tr><td class="label">Mục đích chuyển dữ liệu</td><td>{esc(t.get("purpose", ""))}</td></tr>'
            f'<tr><td class="label">Loại dữ liệu cá nhân chuyển đi</td><td>{cats_html}</td></tr>'
            f'<tr><td class="label">Số lượng chủ thể dữ liệu ước tính</td><td>{esc(fmt_int_vn(t.get("estimatedSubjectCount", 0)))} chủ thể dữ liệu</td></tr>'
            f'<tr><td class="label">Phương thức truyền &amp; Lưu trữ tại bên nhận</td><td>{esc(t.get("transferMethod", ""))}<br /><em>Thời hạn lưu trữ:</em> {esc(t.get("retentionAtRecipient", ""))}</td></tr>'
            f'<tr><td class="label">Hợp đồng / Văn bản ràng buộc (DPA)</td><td>{esc(t.get("contractReference", ""))}</td></tr>'
            f'<tr><td class="label">Biện pháp bảo vệ của Bên nhận</td><td>{esc(t.get("recipientSafeguards", ""))}</td></tr>'
            f'<tr><td class="label">Đánh giá rủi ro &amp; Biện pháp giảm thiểu</td><td>{esc(t.get("riskAssessment", ""))}</td></tr>'
            f'<tr><td class="label">Ý kiến Bộ phận / Nhân sự DPO</td><td>{esc(t.get("dpoOpinion", ""))}</td></tr>'
            "</table>"
            "</div>"
        )
    return "".join(blocks)


def render_dpa_scope_table(transfers: list[dict[str, Any]]) -> str:
    if not transfers:
        return "<p>[CẦN DOANH NGHIỆP ĐIỀN - PHẠM VI DỮ LIỆU ỦY THÁC XỬ LÝ]</p>"
    rows = []
    for idx, t in enumerate(transfers, start=1):
        cats = "; ".join(str(c) for c in (t.get("dataCategoriesTransferred") or []))
        rows.append(
            "<tr>"
            f'<td style="text-align:center;">{idx}</td>'
            f"<td><strong>{esc(t.get('recipientName', ''))}</strong> ({esc(t.get('recipientCountry', ''))})</td>"
            f"<td>{esc(t.get('serviceUsed', ''))}</td>"
            f"<td>{esc(t.get('purpose', ''))}</td>"
            f"<td>{esc(cats)}</td>"
            f"<td>{esc(t.get('retentionAtRecipient', ''))}</td>"
            "</tr>"
        )
    return (
        '<table class="data-table">'
        "<thead><tr>"
        '<th style="width:5%;">STT</th>'
        '<th style="width:20%;">Bên xử lý / Bên nhận</th>'
        '<th style="width:15%;">Dịch vụ</th>'
        '<th style="width:20%;">Mục đích ủy thác</th>'
        '<th style="width:24%;">Nhóm DLCN được xử lý</th>'
        '<th style="width:16%;">Thời hạn lưu trữ / Xóa</th>'
        "</tr></thead>"
        f"<tbody>{''.join(rows)}</tbody>"
        "</table>"
    )


def build_context(profile: dict[str, Any]) -> tuple[dict[str, Any], dict[str, str]]:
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
    reportable_transfers = [t for t in transfers if not t.get("isEmployeeCloudOnlyExemption")]
    dtia_subject_max = max((int(t.get("estimatedSubjectCount") or 0) for t in reportable_transfers), default=0)

    primary = reportable_transfers[0] if reportable_transfers else (transfers[0] if transfers else {})
    all_recipient_names = ", ".join(str(t.get("recipientName", "")) for t in reportable_transfers) or "[CẦN DOANH NGHIỆP ĐIỀN - TÊN BÊN NHẬN]"
    all_recipient_countries = ", ".join(sorted({str(t.get("recipientCountry", "")) for t in reportable_transfers if t.get("recipientCountry")})) or "[QUỐC GIA BÊN NHẬN]"

    update_reason = (proc.get("updateReason") or "").strip()
    if not update_reason:
        update_reason = "[CẦN DOANH NGHIỆP ĐIỀN - MÔ TẢ CỤ THỂ NỘI DUNG THAY ĐỔI SO VỚI HỒ SƠ ĐÃ NỘP]"

    dom = proc.get("dataTransferDomestic") or {}
    has_dom = bool(dom.get("hasDomesticTransfer", False))
    paid_dom = bool(dom.get("isPaidTransfer", False))
    has_cb = bool(cb.get("hasCrossBorderTransfer", False))
    related = proc.get("relatedParties") or {}

    default_controllers = [
        {
            "name": org.get("nameVi", ""),
            "taxCode": org.get("taxCode", ""),
            "contactOrDpo": f"{dpo.get('fullName', '')} — {dpo.get('email', '')}",
            "contractRef": "Tự kiểm soát nền tảng / Theo hợp đồng cung cấp dịch vụ",
            "service": proc.get("systemName", ""),
            "note": "Bên kê khai chính",
        }
    ]

    computed = {
        "orgNameUpper": str(org.get("nameVi", "")).upper(),
        "legalRepUpper": str(rep.get("fullName", "")).upper(),
        "legalRepTitleUpper": str(rep.get("title", "GIÁM ĐỐC")).upper(),
        "enterpriseTypeResolved": str(org.get("enterpriseType") or "Doanh nghiệp trong nước"),
        "documentDateVn": fmt_date_vn(meta.get("documentDate")),
        "documentDateShort": fmt_date_short(meta.get("documentDate")),
        "businessLicenseDateShort": fmt_date_short(org.get("businessLicenseDate")),
        "dpoDecisionDateShort": fmt_date_short(dpo.get("decisionDate")),
        "dpoDecisionDateVn": fmt_date_vn(dpo.get("decisionDate")),
        "firstProcessingDateShort": fmt_date_short(proc.get("firstProcessingDate")),
        "dpiaSubmissionDateShort": fmt_date_short(proc.get("submissionDate") or meta.get("documentDate")),
        "dpiaDeadlineDateShort": fmt_date_short(dpia_deadline),
        "lastUpdatedDateShort": fmt_date_short(proc.get("lastUpdatedDate"), fallback="Chưa có (nộp lần đầu / điền ngày nộp gần nhất)"),
        "firstTransferDateShort": fmt_date_short(cb.get("firstTransferDate")),
        "dtiaSubmissionDateShort": fmt_date_short(cb.get("submissionDate") or meta.get("documentDate")),
        "dtiaDeadlineDateShort": fmt_date_short(dtia_deadline),
        "totalEstimatedSubjectsFmt": fmt_int_vn(proc.get("totalEstimatedSubjects", 0)),
        "totalSensitiveSubjectsFmt": fmt_int_vn(
            proc.get("totalEstimatedSensitiveSubjects", proc.get("totalEstimatedSubjects", 0) if proc.get("sensitiveDataCategories") else 0)
        ),
        "basicDataCount": str(len(proc.get("basicDataCategories") or [])),
        "sensitiveDataCount": str(len(proc.get("sensitiveDataCategories") or [])),
        "enterpriseSizeVi": ENTERPRISE_SIZE_VI.get(str(org.get("enterpriseSize", "")).lower(), str(org.get("enterpriseSize", ""))),
        "dpoModeVi": (
            "Thuê tổ chức cung cấp dịch vụ bảo vệ DLCN bên ngoài"
            if dpo.get("mode") == "external"
            else "Bộ phận / Nhân sự bảo vệ DLCN nội bộ"
        ),
        "dpoExternalSummary": (
            str(dpo.get("externalVendor"))
            if dpo.get("mode") == "external" and dpo.get("externalVendor")
            else "Không (sử dụng Bộ phận / Nhân sự bảo vệ DLCN nội bộ)"
        ),
        "dpoTrainingVi": "Có (đã hoàn thành)" if dpo.get("hasSpecializedTraining") else "Chưa hoàn thành [CẦN BỔ SUNG]",
        "processesChildrenVi": (
            "Có — áp dụng chế độ bảo vệ dữ liệu trẻ em dưới 16 tuổi"
            if proc.get("processesChildrenData")
            else "Không"
        ),
        "providesProcessingServiceVi": "Có" if proc.get("providesDataProcessingService") else "Không",
        "providesProcessingServiceCheck": (
            "☑ Có — Cung cấp/vận hành phần mềm hoặc dịch vụ xử lý DLCN theo hợp đồng"
            if proc.get("providesDataProcessingService")
            else "☑ Không kinh doanh dịch vụ xử lý DLCN độc lập cho bên thứ ba"
        ),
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
            else "☑ Không phát sinh chuyển DLCN xuyên biên giới thuộc diện lập DTIA (toàn bộ dữ liệu lưu trữ tại Việt Nam; nếu phát sinh sau này sẽ lập Hồ sơ DTIA riêng trước khi thực hiện)."
        ),
        "infrastructureMeasuresResolved": str(
            proc.get("infrastructureMeasures")
            or "Lưu trữ trên hạ tầng máy chủ đặt tại lãnh thổ Việt Nam theo hợp đồng thuê trung tâm dữ liệu và cam kết bảo mật NDA."
        ),
        "securityTestingResolved": str(
            proc.get("securityTestingAndAudit")
            or "Kiểm tra, đánh giá ATTT định kỳ theo kế hoạch nội bộ; giám sát nhật ký truy cập và rà soát DPIA định kỳ 06 tháng/lần."
        ),
        "impactOverviewResolved": str(
            proc.get("impactOverview")
            or "Hoạt động xử lý DLCN là cần thiết để cung cấp dịch vụ và thực hiện nghĩa vụ hợp đồng/pháp lý; các rủi ro chính đã được nhận diện và kiểm soát bằng các biện pháp kỹ thuật và tổ chức nêu tại Mục II.11."
        ),
        "updateTriggerVi": UPDATE_TRIGGER_VI.get(
            str(proc.get("updateTriggerType", "initial")),
            str(proc.get("updateTriggerType", "")),
        ),
        "updateReasonResolved": update_reason,
        "dtiaTransferCount": str(len(reportable_transfers)),
        "dtiaTotalSubjectsFmt": fmt_int_vn(dtia_subject_max),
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
        "rolesChecklistHtml": render_roles_checklist_html(proc),
        "systemDataFlowsHtml": render_system_data_flows_html(proc),
        "purposesList": render_list_html(proc.get("purposes") or [], ordered=True),
        "basicDataList": render_list_html(proc.get("basicDataCategories") or [], ordered=False),
        "sensitiveDataList": render_list_html(
            proc.get("sensitiveDataCategories") or [],
            ordered=False,
            empty_text="Không xử lý dữ liệu cá nhân nhạy cảm",
        ),
        "dataSubjectGroupsTable": render_subject_groups_table(proc.get("dataSubjectGroups") or []),
        "domesticRecipientsList": render_list_html(
            dom.get("recipients") or [],
            ordered=False,
            empty_text="Không có bên nhận chuyển giao trong nước",
        ),
        "technicalMeasuresList": render_list_html(proc.get("technicalMeasures") or [], ordered=False),
        "organizationalMeasuresList": render_list_html(proc.get("organizationalMeasures") or [], ordered=False),
        "plannedMeasuresList": render_list_html(
            proc.get("notImplementedYetOrPlanned") or [],
            ordered=False,
            empty_text="Tiếp tục duy trì, rà soát định kỳ 06 tháng/lần và nâng cấp kiểm soát ATTT theo quy mô vận hành.",
        ),
        "riskDetailedNarrativeHtml": render_risk_narrative(proc.get("riskAssessments") or []),
        "riskAssessmentsTable": render_risk_table(proc.get("riskAssessments") or []),
        "controllersTable": render_related_party_table(
            related.get("controllers") or default_controllers,
            "Chưa khai báo Bên kiểm soát.",
        ),
        "processorsTable": render_related_party_table(
            related.get("processors") or [],
            "Không thuê Bên xử lý DLCN bên ngoài (tự vận hành nội bộ).",
        ),
        "thirdPartiesTable": render_related_party_table(
            related.get("thirdParties") or [],
            "Không có Bên thứ ba tiếp nhận dữ liệu ngoài cơ quan nhà nước theo quy định pháp luật.",
        ),
        "abbreviationsTable": render_abbreviations_table(proc.get("abbreviations") or []),
        "consentCheckboxesHtml": render_consent_checkboxes_html(proc),
        "consentRecipientsList": render_consent_recipients_list(profile),
        "dpiaAttachmentsList": render_attachments_list(profile, "dpia"),
        "dtiaAttachmentsList": render_attachments_list(profile, "dtia"),
        "updateAttachmentsList": render_attachments_list(profile, "update"),
        "crossBorderRecipientsTable": render_cross_border_recipients_table(transfers),
        "crossBorderTransferDetails": render_cross_border_details(transfers),
        "dpaScopeTable": render_dpa_scope_table(reportable_transfers or transfers),
    }

    merged = dict(profile)
    merged["computed"] = computed
    return merged, html_blocks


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
) -> list[Path]:
    dpia_templates_dir = script_path.parent.parent / "templates"
    dtia_templates_dir = script_path.parent.parent.parent / "a05-chuyen-du-lieu-nuoc-ngoai" / "templates"

    trigger_type = str((profile.get("processing") or {}).get("updateTriggerType") or "initial")
    dpia_files = [
        "mau-02a-thong-bao-dpia-to-chuc.html",
        "mau-10-bao-cao-dpia.html",
        "quyet-dinh-phan-cong-dpo.html",
        "ban-dong-y-xu-ly-dlcn.html",
    ]
    if trigger_type != "initial" or include_update:
        dpia_files.append("mau-03a-thong-bao-cap-nhat.html")
    dtia_files = [
        "mau-01a-thong-bao-dtia-to-chuc.html",
        "mau-09-bao-cao-dtia.html",
        "phu-luc-thoa-thuan-dpa.html",
    ]

    selected: list[Path] = []
    if suite in ("dpia", "all"):
        for name in dpia_files:
            candidate = dpia_templates_dir / name
            if candidate.exists():
                selected.append(candidate)

    has_cb = bool((profile.get("crossBorder") or {}).get("hasCrossBorderTransfer"))
    if suite == "dtia" or (suite == "all" and (has_cb or force_dtia)):
        search_dirs = [dtia_templates_dir, *extra_dirs]
        for name in dtia_files:
            for directory in search_dirs:
                candidate = directory / name
                if candidate.exists():
                    selected.append(candidate)
                    break

    for directory in extra_dirs:
        if directory.exists():
            for candidate in sorted(directory.glob("*.html")):
                if candidate not in selected:
                    selected.append(candidate)
    return selected


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Render NĐ 30/2020 A4 HTML dossier files for Cục A05 (DPIA & DTIA) from a05-profile.json."
    )
    parser.add_argument("--profile", required=True, help="Path to a05-profile.json")
    parser.add_argument("--out", required=True, help="Output directory for rendered HTML files")
    parser.add_argument(
        "--suite",
        choices=["all", "dpia", "dtia"],
        default="all",
        help="Which template group to render (default: all)",
    )
    parser.add_argument(
        "--template-dir",
        action="append",
        default=[],
        help="Optional extra directory containing custom .html templates",
    )
    parser.add_argument(
        "--force-dtia",
        action="store_true",
        help="Render DTIA templates even if crossBorder.hasCrossBorderTransfer is false",
    )
    parser.add_argument(
        "--include-update",
        action="store_true",
        help="Also render Mẫu số 03a even when processing.updateTriggerType is 'initial'",
    )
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
    templates = resolve_template_files(
        args.suite, script_path, extra_dirs, args.force_dtia, args.include_update, profile
    )

    if not templates:
        print("[ERROR] No HTML templates found to render.", file=sys.stderr)
        return 1

    context, html_blocks = build_context(profile)
    any_unresolved = False

    print(f"[INFO] Rendering {len(templates)} template(s) from {profile_path.name} -> {out_dir}")
    for tpl_path in templates:
        raw = tpl_path.read_text(encoding="utf-8")
        rendered, unresolved, todos = render_template(raw, context, html_blocks)
        dest = out_dir / tpl_path.name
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
