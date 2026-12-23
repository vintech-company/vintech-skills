#!/usr/bin/env python3
"""
Pre-submission compliance validator for Vietnam Cục A05 (Bộ Công an)
Personal Data Protection dossiers (DPIA — Mẫu 02a/10, DTIA — Mẫu 01a/09,
Update — Mẫu 03a, QĐ DPO) under:
  - Law on Personal Data Protection No. 91/2025/QH15 (effective 01/01/2026)
  - Decree No. 356/2025/NĐ-CP (effective 01/01/2026)
  - Decision No. 778/QĐ-BCA-A05 (09/02/2026)
  - Decree No. 30/2020/NĐ-CP (A4 document formatting)

Pure Python 3 standard library. Exits 0 on PASS/WARN, 1 on FAIL.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

PLACEHOLDER_RE = re.compile(
    r"\[(?:CẦN DOANH NGHIỆP ĐIỀN|TÊN |MÃ SỐ|SỐ |ĐỊA CHỈ|HỌ TÊN|SĐT|QUỐC GIA|DỊCH VỤ|HỢP ĐỒNG|CẦN BỔ SUNG|ĐIỀN)[^\]]*\]"
)
UNRESOLVED_TOKEN_RE = re.compile(r"\{\{\{?[^{}]+\}?\}\}")
CCCD_12_RE = re.compile(r"(?<!\d)0\d{11}(?!\d)")

VALID_EDUCATION_TOKENS = (
    "cao đẳng",
    "đại học",
    "cử nhân",
    "kỹ sư",
    "thạc sĩ",
    "tiến sĩ",
    "sau đại học",
    "college",
    "bachelor",
    "master",
    "phd",
)


@dataclass
class CheckResult:
    category: str
    code: str
    status: str  # PASS | WARN | FAIL | INFO
    message: str


def parse_date(value: Any) -> dt.date | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        return dt.date.fromisoformat(value.strip()[:10])
    except ValueError:
        return None


def is_placeholder(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    return bool(PLACEHOLDER_RE.search(value))


def find_placeholders_in_obj(obj: Any, prefix: str = "") -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{prefix}.{k}" if prefix else k
            found.extend(find_placeholders_in_obj(v, p))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            found.extend(find_placeholders_in_obj(item, f"{prefix}[{idx}]"))
    elif isinstance(obj, str):
        for m in PLACEHOLDER_RE.findall(obj):
            found.append((prefix, m))
    return found


def validate_profile(profile: dict[str, Any], dossier_dir: Path | None, today: dt.date) -> list[CheckResult]:
    results: list[CheckResult] = []

    def add(category: str, code: str, status: str, message: str) -> None:
        results.append(CheckResult(category, code, status, message))

    # 1. Legal basis check
    legal = profile.get("legalBasis") or {}
    legal_blob = " ".join(str(v) for v in legal.values())
    if "91/2025" in legal_blob and "356/2025" in legal_blob:
        add("Căn cứ pháp lý", "LEGAL-2026", "PASS", "Căn cứ pháp lý đã cập nhật đúng Luật 91/2025/QH15 và Nghị định 356/2025/NĐ-CP.")
    else:
        add("Căn cứ pháp lý", "LEGAL-2026", "FAIL", "Thiếu căn cứ Luật 91/2025/QH15 hoặc Nghị định 356/2025/NĐ-CP (lưu ý NĐ 13/2023 đã hết hiệu lực từ 01/01/2026).")
    if "13/2023" in legal_blob:
        add("Căn cứ pháp lý", "LEGAL-LEGACY", "WARN", "Phát hiện dẫn chiếu NĐ 13/2023 trong legalBasis — cần gỡ bỏ để tránh nhầm biểu mẫu cũ.")

    # 2. Organization required fields & placeholders
    org = profile.get("organization") or {}
    rep = org.get("legalRepresentative") or {}
    required_org = [
        ("organization.nameVi", org.get("nameVi")),
        ("organization.taxCode", org.get("taxCode")),
        ("organization.businessLicenseNo", org.get("businessLicenseNo")),
        ("organization.businessLicenseDate", org.get("businessLicenseDate")),
        ("organization.businessLicenseIssuer", org.get("businessLicenseIssuer")),
        ("organization.headquartersAddress", org.get("headquartersAddress")),
        ("organization.phone", org.get("phone")),
        ("organization.email", org.get("email")),
        ("organization.legalRepresentative.fullName", rep.get("fullName")),
        ("organization.legalRepresentative.title", rep.get("title")),
    ]
    missing_org = [k for k, v in required_org if not v or not str(v).strip()]
    if missing_org:
        add("Pháp nhân", "ORG-REQ", "FAIL", f"Thiếu trường thông tin pháp nhân bắt buộc: {', '.join(missing_org)}.")
    else:
        add("Pháp nhân", "ORG-REQ", "PASS", "Đủ 10 trường thông tin pháp nhân cơ bản theo ĐKKD.")

    if not (org.get("businessSectors") or []):
        add("Pháp nhân", "ORG-SECTORS", "FAIL", "Thiếu danh mục ngành, nghề kinh doanh chính (organization.businessSectors).")
    else:
        add("Pháp nhân", "ORG-SECTORS", "PASS", f"Đã khai báo {len(org['businessSectors'])} ngành, nghề kinh doanh.")

    placeholders = find_placeholders_in_obj(profile)
    if placeholders:
        sample = "; ".join(f"{p}={m}" for p, m in placeholders[:6])
        extra = f" (+{len(placeholders) - 6} vị trí khác)" if len(placeholders) > 6 else ""
        add("Chống bỏ trống", "NO-PLACEHOLDERS", "FAIL", f"Còn {len(placeholders)} trường chưa điền trong a05-profile.json: {sample}{extra}.")
    else:
        add("Chống bỏ trống", "NO-PLACEHOLDERS", "PASS", "Không còn placeholder [CẦN DOANH NGHIỆP ĐIỀN] nào trong a05-profile.json.")

    # 3. SME / Startup Exemption check (Article 41 Decree 356/2025)
    proc = profile.get("processing") or {}
    ent_size = str(org.get("enterpriseSize") or "").lower()
    is_sme_or_startup = ent_size in ("micro", "small") or bool(org.get("isStartup"))
    sensitive_cats = proc.get("sensitiveDataCategories") or []
    total_subjects = int(proc.get("totalEstimatedSubjects") or 0)
    disqualifiers: list[str] = []
    if proc.get("providesDataProcessingService"):
        disqualifiers.append("kinh doanh dịch vụ xử lý DLCN")
    if sensitive_cats or proc.get("processesChildrenData"):
        disqualifiers.append("trực tiếp xử lý DLCN nhạy cảm / dữ liệu trẻ em")
    if total_subjects >= 100_000:
        disqualifiers.append(f"quy mô >= 100.000 chủ thể ({total_subjects:,})")

    if is_sme_or_startup and not disqualifiers:
        add(
            "Miễn giảm Điều 41",
            "SME-EXEMPT",
            "INFO",
            "DN nhỏ/siêu nhỏ/khởi nghiệp và KHÔNG dính 03 tiêu chí loại trừ → có thể được miễn lập DPIA & chỉ định DPO trong 5 năm (2026–2030) theo Điều 41 NĐ 356/2025.",
        )
    elif is_sme_or_startup and disqualifiers:
        add(
            "Miễn giảm Điều 41",
            "SME-DISQUALIFIED",
            "PASS",
            f"DN nhỏ/khởi nghiệp nhưng KHÔNG thuộc diện miễn giảm do: {', '.join(disqualifiers)} → bắt buộc lập DPIA và chỉ định DPO.",
        )
    else:
        add("Miễn giảm Điều 41", "SME-NA", "PASS", "Không thuộc diện miễn giảm DN nhỏ/khởi nghiệp → bắt buộc lập DPIA và chỉ định DPO.")

    # 4. DPO qualification check (Decree 356/2025)
    dpo = profile.get("dpo") or {}
    dpo_mode = str(dpo.get("mode") or "internal").lower()
    if dpo_mode == "external":
        if dpo.get("externalVendor"):
            add("Năng lực DPO", "DPO-EXT", "PASS", "Sử dụng tổ chức cung cấp dịch vụ bảo vệ DLCN bên ngoài (đã khai báo thông tin đơn vị).")
        else:
            add("Năng lực DPO", "DPO-EXT", "FAIL", "dpo.mode='external' nhưng chưa điền thông tin tổ chức cung cấp dịch vụ (dpo.externalVendor).")
    else:
        edu = str(dpo.get("educationLevel") or "").strip().lower()
        years = dpo.get("yearsOfExperience")
        trained = dpo.get("hasSpecializedTraining")
        dpo_errors: list[str] = []
        if not dpo.get("fullName") or not dpo.get("decisionNo") or not parse_date(dpo.get("decisionDate")):
            dpo_errors.append("thiếu họ tên/số hoặc ngày Quyết định phân công DPO")
        if not any(tok in edu for tok in VALID_EDUCATION_TOKENS):
            dpo_errors.append(f"trình độ học vấn '{dpo.get('educationLevel')}' chưa thể hiện đạt từ Cao đẳng trở lên")
        if not isinstance(years, (int, float)) or years < 2:
            dpo_errors.append(f"thâm niên kinh nghiệm ({years}) chưa đủ tối thiểu 02 năm")
        if trained is not True:
            dpo_errors.append("chưa hoàn thành đào tạo chuyên môn nghiệp vụ bảo vệ DLCN (hasSpecializedTraining != true)")
        if dpo_errors:
            add("Năng lực DPO", "DPO-QUAL", "FAIL", "Nhân sự DPO chưa đáp ứng đủ tiêu chuẩn NĐ 356/2025: " + "; ".join(dpo_errors) + ".")
        else:
            add(
                "Năng lực DPO",
                "DPO-QUAL",
                "PASS",
                f"Nhân sự DPO đạt đủ 03 tiêu chuẩn NĐ 356/2025 ({dpo.get('educationLevel')}, {years} năm kinh nghiệm, đã đào tạo chuyên môn).",
            )

    # 5. DPIA Deadlines & Content (Mẫu 10)
    first_proc = parse_date(proc.get("firstProcessingDate"))
    sub_dpia = parse_date(proc.get("submissionDate")) or parse_date((profile.get("documentMeta") or {}).get("documentDate")) or today
    if not first_proc:
        add("Thời hạn DPIA", "DPIA-DATE", "FAIL", "Thiếu ngày bắt đầu xử lý DLCN (processing.firstProcessingDate, định dạng YYYY-MM-DD).")
    else:
        delta_dpia = (sub_dpia - first_proc).days
        deadline_dpia = first_proc + dt.timedelta(days=60)
        if delta_dpia < 0:
            add("Thời hạn DPIA", "DPIA-60D", "WARN", f"Ngày nộp ({sub_dpia}) sớm hơn ngày bắt đầu xử lý ({first_proc}) — cần kiểm tra lại ngày.")
        elif delta_dpia <= 60:
            add(
                "Thời hạn DPIA",
                "DPIA-60D",
                "PASS",
                f"Đúng hạn 60 ngày: nộp ngày {sub_dpia.strftime('%d/%m/%Y')} (ngày thứ {delta_dpia}/60, hạn chót {deadline_dpia.strftime('%d/%m/%Y')}).",
            )
        else:
            add(
                "Thời hạn DPIA",
                "DPIA-60D",
                "FAIL",
                f"QUÁ HẠN 60 NGÀY: bắt đầu xử lý {first_proc.strftime('%d/%m/%Y')}, hạn chót {deadline_dpia.strftime('%d/%m/%Y')}, ngày nộp {sub_dpia.strftime('%d/%m/%Y')} (trễ {delta_dpia - 60} ngày).",
            )

    trigger = str(proc.get("updateTriggerType") or "initial")
    if trigger == "urgent_10d":
        if not (proc.get("updateReason") or "").strip():
            add("Cập nhật Điều 20", "UPD-10D", "FAIL", "Hồ sơ cập nhật đột xuất 10 ngày (urgent_10d) nhưng thiếu lý do/nội dung thay đổi (processing.updateReason).")
        else:
            add("Cập nhật Điều 20", "UPD-10D", "PASS", "Đã khai báo lý do cập nhật đột xuất 10 ngày theo Điều 20 NĐ 356/2025.")
    elif trigger == "periodic_6m":
        if not (proc.get("updateReason") or "").strip():
            add("Cập nhật Điều 20", "UPD-6M", "FAIL", "Hồ sơ cập nhật định kỳ 6 tháng (periodic_6m) nhưng thiếu nội dung thay đổi (processing.updateReason).")
        last_upd = parse_date(proc.get("lastUpdatedDate"))
        if last_upd and (sub_dpia - last_upd).days > 183:
            add("Cập nhật Điều 20", "UPD-6M-LATE", "WARN", f"Chu kỳ cập nhật đã vượt 06 tháng kể từ {last_upd.strftime('%d/%m/%Y')} ({(sub_dpia - last_upd).days} ngày).")
        else:
            add("Cập nhật Điều 20", "UPD-6M", "PASS", "Hồ sơ cập nhật định kỳ 06 tháng hợp lệ.")

    # DPIA Content depth
    dpia_content_missing = []
    if not (proc.get("purposes") or []):
        dpia_content_missing.append("purposes")
    if not (proc.get("basicDataCategories") or []):
        dpia_content_missing.append("basicDataCategories")
    if not (proc.get("dataFlowDescription") or "").strip():
        dpia_content_missing.append("dataFlowDescription")
    if not (proc.get("consentMechanism") or "").strip():
        dpia_content_missing.append("consentMechanism")
    if not (proc.get("retentionAndDeletionPolicy") or "").strip():
        dpia_content_missing.append("retentionAndDeletionPolicy")
    if not (proc.get("technicalMeasures") or []):
        dpia_content_missing.append("technicalMeasures")
    if not (proc.get("organizationalMeasures") or []):
        dpia_content_missing.append("organizationalMeasures")

    if dpia_content_missing:
        add("Nội dung Mẫu 10", "DPIA-CONTENT", "FAIL", f"Thiếu mục nội dung bắt buộc trong Mẫu 10: {', '.join(dpia_content_missing)}.")
    else:
        add("Nội dung Mẫu 10", "DPIA-CONTENT", "PASS", "Đầy đủ mục đích, danh mục DLCN, luồng dữ liệu, cơ chế đồng ý, lưu trữ/xóa và biện pháp kỹ thuật/tổ chức.")

    if proc.get("processesChildrenData"):
        consent_txt = str(proc.get("consentMechanism") or "").lower()
        if any(kw in consent_txt for kw in ("cha", "mẹ", "phụ huynh", "giám hộ")):
            add("Dữ liệu trẻ em", "CHILD-CONSENT", "PASS", "Cơ chế đồng ý đã nêu rõ xác nhận của cha/mẹ/người giám hộ cho trẻ em dưới 16 tuổi.")
        else:
            add("Dữ liệu trẻ em", "CHILD-CONSENT", "FAIL", "Hệ thống xử lý dữ liệu trẻ em (processesChildrenData=true) nhưng consentMechanism chưa nêu cơ chế đồng ý của cha/mẹ/người giám hộ.")

    risks = proc.get("riskAssessments") or []
    sens_subjects = int(proc.get("totalEstimatedSensitiveSubjects") or (total_subjects if sensitive_cats else 0))
    need_3_aspects = bool(sensitive_cats) or total_subjects >= 100_000 or sens_subjects >= 10_000
    if len(risks) < (3 if need_3_aspects else 2):
        add(
            "Đánh giá rủi ro",
            "DPIA-RISKS",
            "FAIL",
            f"Mục III Mẫu 10 cần đủ {'03 khía cạnh (2.1 Chủ thể, 2.2 ATTT, 2.3 ANQG/TTATXH)' if need_3_aspects else '02 khía cạnh (2.1, 2.2)'}, hiện chỉ có {len(risks)}.",
        )
    else:
        add("Đánh giá rủi ro", "DPIA-RISKS", "PASS", f"Đã đánh giá đầy đủ {len(risks)} khía cạnh tác động và biện pháp giảm thiểu rủi ro.")

    related = proc.get("relatedParties") or {}
    if related and (related.get("controllers") or related.get("processors") or related.get("thirdParties")):
        add("Phần B Mẫu 10", "DPIA-PART-B", "PASS", "Đã khai báo thông tin các bên liên quan (Phần B Mẫu 10).")
    else:
        add("Phần B Mẫu 10", "DPIA-PART-B", "WARN", "Chưa khai báo mảng processing.relatedParties (Phần B Mẫu 10) — renderer sẽ tự điền mặc định Bên kiểm soát, cần kiểm tra bổ sung Bên xử lý/Bên thứ ba nếu có.")

    # 6. Cross-Border Transfer (DTIA) checks
    cb = profile.get("crossBorder") or {}
    has_cb = bool(cb.get("hasCrossBorderTransfer"))
    transfers = cb.get("transfers") or []
    reportable_transfers = [t for t in transfers if not t.get("isEmployeeCloudOnlyExemption")]
    exempt_transfers = [t for t in transfers if t.get("isEmployeeCloudOnlyExemption")]

    if has_cb and reportable_transfers:
        first_tr = parse_date(cb.get("firstTransferDate"))
        sub_dtia = parse_date(cb.get("submissionDate")) or sub_dpia
        if not first_tr:
            add("Thời hạn DTIA", "DTIA-DATE", "FAIL", "Có chuyển DLCN xuyên biên giới nhưng thiếu ngày bắt đầu chuyển (crossBorder.firstTransferDate).")
        else:
            delta_dtia = (sub_dtia - first_tr).days
            deadline_dtia = first_tr + dt.timedelta(days=60)
            if delta_dtia < 0:
                add("Thời hạn DTIA", "DTIA-60D", "WARN", f"Ngày nộp DTIA ({sub_dtia}) sớm hơn ngày bắt đầu chuyển ({first_tr}).")
            elif delta_dtia <= 60:
                add(
                    "Thời hạn DTIA",
                    "DTIA-60D",
                    "PASS",
                    f"DTIA đúng hạn 60 ngày: nộp ngày {sub_dtia.strftime('%d/%m/%Y')} (ngày thứ {delta_dtia}/60, hạn chót {deadline_dtia.strftime('%d/%m/%Y')}).",
                )
            else:
                add(
                    "Thời hạn DTIA",
                    "DTIA-60D",
                    "FAIL",
                    f"DTIA QUÁ HẠN 60 NGÀY: bắt đầu chuyển {first_tr.strftime('%d/%m/%Y')}, hạn chót {deadline_dtia.strftime('%d/%m/%Y')}, ngày nộp {sub_dtia.strftime('%d/%m/%Y')} (trễ {delta_dtia - 60} ngày).",
                )

        dtia_field_issues = []
        for idx, t in enumerate(reportable_transfers, start=1):
            for field in ("recipientName", "recipientCountry", "purpose", "contractReference", "recipientSafeguards", "riskAssessment", "dpoOpinion"):
                if not str(t.get(field) or "").strip():
                    dtia_field_issues.append(f"transfer[{idx}].{field}")
            if not (t.get("dataCategoriesTransferred") or []):
                dtia_field_issues.append(f"transfer[{idx}].dataCategoriesTransferred")
        if dtia_field_issues:
            add("Nội dung Mẫu 09", "DTIA-CONTENT", "FAIL", f"Thiếu trường bắt buộc trong Phần B Mẫu 09: {', '.join(dtia_field_issues)}.")
        else:
            add("Nội dung Mẫu 09", "DTIA-CONTENT", "PASS", f"Đủ thông tin Phần B Mẫu 09 (kèm DPA & ý kiến DPO) cho {len(reportable_transfers)} bên nhận nước ngoài.")
    elif has_cb and not reportable_transfers and exempt_transfers:
        add("Chuyển xuyên biên giới", "DTIA-EXEMPT", "INFO", f"Tất cả {len(exempt_transfers)} dịch vụ nước ngoài đều được đánh dấu miễn trừ lưu trữ cloud nhân viên nội bộ (K6 Điều 20 Luật 91) — cần xác minh chắc chắn KHÔNG có dữ liệu khách hàng/học sinh.")
    elif has_cb and not transfers:
        add("Chuyển xuyên biên giới", "DTIA-EMPTY", "FAIL", "crossBorder.hasCrossBorderTransfer=true nhưng danh sách crossBorder.transfers đang trống.")
    else:
        add("Chuyển xuyên biên giới", "DTIA-NA", "INFO", "Khai báo không có hoạt động chuyển DLCN xuyên biên giới (hasCrossBorderTransfer=false).")

    # 7. Attachments checklist (QĐ 778/QĐ-BCA-A05)
    att = profile.get("attachments") or {}
    if not att.get("hasBusinessLicenseCopy"):
        add("Hồ sơ đính kèm", "ATT-DKKD", "FAIL", "Thiếu bản sao Giấy chứng nhận đăng ký doanh nghiệp / Quyết định thành lập (attachments.hasBusinessLicenseCopy=false).")
    else:
        add("Hồ sơ đính kèm", "ATT-DKKD", "PASS", "Đã xác nhận có bản sao Giấy chứng nhận đăng ký doanh nghiệp.")

    if not att.get("hasDpoDecision"):
        add("Hồ sơ đính kèm", "ATT-DPO", "FAIL", "Thiếu bản sao Quyết định phân công DPO hoặc Hợp đồng dịch vụ DPO (attachments.hasDpoDecision=false).")
    else:
        add("Hồ sơ đính kèm", "ATT-DPO", "PASS", "Đã xác nhận có Quyết định phân công DPO / Hợp đồng dịch vụ DPO.")

    if has_cb and reportable_transfers and not att.get("hasDpaContracts"):
        add("Hồ sơ đính kèm", "ATT-DPA", "FAIL", "Có chuyển DLCN xuyên biên giới nhưng chưa xác nhận đính kèm Hợp đồng/Phụ lục DPA (attachments.hasDpaContracts=false).")
    elif has_cb and reportable_transfers:
        add("Hồ sơ đính kèm", "ATT-DPA", "PASS", "Đã xác nhận có Hợp đồng / Phụ lục DPA với Bên nhận nước ngoài.")

    # 8. Rendered HTML dossier verification (if --dossier is supplied)
    if dossier_dir is not None:
        if not dossier_dir.exists():
            add("Tệp biểu mẫu HTML", "DOSSIER-DIR", "FAIL", f"Thư mục hồ sơ không tồn tại: {dossier_dir}")
        else:
            expected_files = [
                "mau-02a-thong-bao-dpia-to-chuc.html",
                "mau-10-bao-cao-dpia.html",
                "ban-dong-y-xu-ly-dlcn.html",
            ]
            if dpo_mode == "internal":
                expected_files.append("quyet-dinh-phan-cong-dpo.html")
            if trigger != "initial":
                expected_files.append("mau-03a-thong-bao-cap-nhat.html")
            if has_cb and reportable_transfers:
                expected_files.extend([
                    "mau-01a-thong-bao-dtia-to-chuc.html",
                    "mau-09-bao-cao-dtia.html",
                ])

            missing_files = [f for f in expected_files if not (dossier_dir / f).exists()]
            if missing_files:
                add("Tệp biểu mẫu HTML", "DOSSIER-FILES", "FAIL", f"Thiếu biểu mẫu HTML bắt buộc trong {dossier_dir}: {', '.join(missing_files)}.")
            else:
                add("Tệp biểu mẫu HTML", "DOSSIER-FILES", "PASS", f"Đủ {len(expected_files)} biểu mẫu HTML bắt buộc theo QĐ 778/QĐ-BCA-A05 (gồm cả Bản đồng ý xử lý DLCN).")

            html_files = sorted(dossier_dir.glob("*.html"))
            unresolved_hits: list[str] = []
            placeholder_hits: list[str] = []
            margin_warn: list[str] = []
            cccd_hits: list[str] = []
            consistency_mismatches: list[str] = []

            tax_code = str(org.get("taxCode") or "").strip()
            hq_addr = str(org.get("headquartersAddress") or "").strip()
            dpo_email = str(dpo.get("email") or "").strip()

            for hf in html_files:
                text = hf.read_text(encoding="utf-8", errors="ignore")
                u = UNRESOLVED_TOKEN_RE.findall(text)
                if u:
                    unresolved_hits.append(f"{hf.name} ({len(u)})")
                p = PLACEHOLDER_RE.findall(text)
                if p:
                    placeholder_hits.append(f"{hf.name} ({len(p)})")
                if "20mm 15mm 20mm 30mm" not in text:
                    margin_warn.append(hf.name)
                if CCCD_12_RE.search(text):
                    cccd_hits.append(hf.name)
                if hf.name != "quyet-dinh-phan-cong-dpo.html":
                    if tax_code and not is_placeholder(tax_code) and tax_code not in text:
                        consistency_mismatches.append(f"{hf.name} thiếu/lệch MST ({tax_code})")
                    if hq_addr and not is_placeholder(hq_addr) and hq_addr not in text:
                        consistency_mismatches.append(f"{hf.name} thiếu/lệch địa chỉ trụ sở")
                if dpo_email and not is_placeholder(dpo_email) and dpo_email not in text:
                    consistency_mismatches.append(f"{hf.name} thiếu/lệch email DPO ({dpo_email})")

            if consistency_mismatches:
                add("Nhất quán chéo", "CROSS-CONSISTENCY", "FAIL", "Phát hiện sai lệch thông tin pháp nhân/DPO giữa các biểu mẫu: " + "; ".join(consistency_mismatches[:5]) + ".")
            else:
                add("Nhất quán chéo", "CROSS-CONSISTENCY", "PASS", "Thông tin MST, địa chỉ trụ sở và email DPO đồng nhất 100% giữa toàn bộ biểu mẫu HTML.")

            if unresolved_hits:
                add("Tệp biểu mẫu HTML", "HTML-TOKENS", "FAIL", f"Còn biến {{...}} chưa được thay thế trong: {', '.join(unresolved_hits)}.")
            else:
                add("Tệp biểu mẫu HTML", "HTML-TOKENS", "PASS", f"Toàn bộ {len(html_files)} tệp HTML sạch 100% biến {{...}}.")

            if placeholder_hits:
                add("Tệp biểu mẫu HTML", "HTML-PLACEHOLDERS", "FAIL", f"Còn vùng [CẦN DOANH NGHIỆP ĐIỀN] trong tệp xuất: {', '.join(placeholder_hits)}.")
            else:
                add("Tệp biểu mẫu HTML", "HTML-PLACEHOLDERS", "PASS", "Không còn chỗ trống [CẦN DOANH NGHIỆP ĐIỀN] trong các tệp HTML.")

            if margin_warn:
                add("Thể thức NĐ 30/2020", "HTML-MARGINS", "WARN", f"Kiểm tra lại lề A4 chuẩn NĐ 30/2020 (20/15/20/30mm) ở: {', '.join(margin_warn)}.")
            else:
                add("Thể thức NĐ 30/2020", "HTML-MARGINS", "PASS", "Toàn bộ tệp HTML khóa đúng khổ giấy A4 và lề chuẩn Nghị định 30/2020/NĐ-CP (20/15/20/30mm).")

            if cccd_hits:
                add("Bảo mật dữ liệu", "PII-CCCD-HTML", "WARN", f"Phát hiện chuỗi 12 chữ số dạng CCCD trong {', '.join(cccd_hits)} — TUYỆT ĐỐI không commit thư mục hồ sơ lên kho Git công khai.")

    # 9. Privacy leak warning on JSON itself
    raw_json = json.dumps(profile, ensure_ascii=False)
    if CCCD_12_RE.search(raw_json):
        add("Bảo mật dữ liệu", "PII-CCCD-JSON", "WARN", "Phát hiện chuỗi 12 chữ số dạng số CCCD trong a05-profile.json — đảm bảo tệp này nằm trong .gitignore và không đẩy lên Git công khai.")

    return results


def render_markdown(profile_path: Path, dossier_dir: Path | None, results: list[CheckResult], today: dt.date) -> str:
    fails = [r for r in results if r.status == "FAIL"]
    warns = [r for r in results if r.status == "WARN"]
    passes = [r for r in results if r.status == "PASS"]
    verdict = "FAIL — CHƯA ĐỦ ĐIỀU KIỆN NỘP CỤC A05" if fails else ("PASS WITH WARNINGS" if warns else "PASS — SẴN SÀNG KÝ SỐ & NỘP CỤC A05")

    lines = [
        "# Báo cáo Kiểm định Tự động Hồ sơ Cục A05 (Bộ Công an)",
        "",
        f"- **Tệp cấu hình:** `{profile_path}`",
        f"- **Thư mục hồ sơ HTML:** `{dossier_dir}`" if dossier_dir else "- **Thư mục hồ sơ HTML:** *(chưa truyền `--dossier`)*",
        f"- **Ngày kiểm định:** `{today.isoformat()}`",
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
        lines.extend(["", "## Danh sách lỗi chặn cần khắc phục ngay (`FAIL`)"])
        for idx, r in enumerate(fails, start=1):
            lines.append(f"{idx}. **[{r.code}]** {r.message}")

    if warns:
        lines.extend(["", "## Cảnh báo cần DPO/Pháp chế xác nhận (`WARN`)"])
        for idx, r in enumerate(warns, start=1):
            lines.append(f"{idx}. **[{r.code}]** {r.message}")

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate Cục A05 DPIA/DTIA dossier against Law 91/2025/QH15, Decree 356/2025/NĐ-CP & Decision 778/QĐ-BCA-A05."
    )
    parser.add_argument("--profile", required=True, help="Path to a05-profile.json")
    parser.add_argument("--dossier", help="Optional path to rendered HTML dossier directory")
    parser.add_argument("--today", help="Override reference date (YYYY-MM-DD) for deterministic checks")
    parser.add_argument("--out", help="Optional path to write Markdown report")
    parser.add_argument("--json", dest="json_out", help="Optional path to write JSON report")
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

    today = parse_date(args.today) if args.today else dt.date.today()
    if today is None:
        print(f"[ERROR] Invalid --today date: {args.today}", file=sys.stderr)
        return 1

    dossier_dir = Path(args.dossier).resolve() if args.dossier else None
    results = validate_profile(profile, dossier_dir, today)
    fails = [r for r in results if r.status == "FAIL"]
    warns = [r for r in results if r.status == "WARN"]
    passes = [r for r in results if r.status == "PASS"]

    md = render_markdown(profile_path, dossier_dir, results, today)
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
            "dossier": str(dossier_dir) if dossier_dir else None,
            "date": today.isoformat(),
            "passed": len(fails) == 0,
            "counts": {"pass": len(passes), "warn": len(warns), "fail": len(fails)},
            "results": [r.__dict__ for r in results],
        }
        json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[OK] JSON audit report written to {json_path}")

    verdict = "FAIL" if fails else ("WARN" if warns else "PASS")
    print(f"[{verdict}] Summary: {len(passes)} PASS | {len(warns)} WARN | {len(fails)} FAIL")
    for r in results:
        if r.status in ("FAIL", "WARN"):
            print(f"  [{r.status}] ({r.code}) {r.message}")

    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
