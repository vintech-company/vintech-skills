#!/usr/bin/env python3
"""
Pre-submission compliance validator for Vietnam Cục A05 (Bộ Công an)
Personal Data Protection dossiers (DPIA — Mẫu 02a/02b & 10, DTIA — Mẫu 01a/01b
& 09, Update — Mẫu 03a/03b, QĐ DPO, Bản đồng ý, Phụ lục DPA) under:
  - Law on Personal Data Protection No. 91/2025/QH15 (effective 01/01/2026)
  - Decree No. 356/2025/NĐ-CP (effective 01/01/2026)
  - Decision No. 778/QĐ-BCA-A05 (09/02/2026)
  - Decree No. 330/2026/NĐ-CP (19/08/2026 — administrative sanctions)
  - Decree No. 30/2020/NĐ-CP (A4 document formatting)

Pure Python 3 standard library. Exits 0 on PASS/WARN, 1 on FAIL.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

PLACEHOLDER_RE = re.compile(
    r"\[(?:CẦN DOANH NGHIỆP ĐIỀN|TÊN |MÃ SỐ|SỐ |ĐỊA CHỈ|HỌ TÊN|SĐT|QUỐC GIA|DỊCH VỤ|HỢP ĐỒNG|CẦN BỔ SUNG|ĐIỀN|TODO|TBD|CHƯA RÕ|XXX|\.\.\.|ĐANG CẬP NHẬT)[^\]]*\]",
    re.IGNORECASE,
)
UNRESOLVED_TOKEN_RE = re.compile(r"\{\{\{?[^{}]+\}?\}\}")
CCCD_12_RE = re.compile(r"(?<!\d)0\d{11}(?!\d)")
SAMPLE_DOMAIN_RE = re.compile(r"(?:@|https?://)(?:www\.)?example\.(?:vn|com)\b", re.IGNORECASE)

VALID_EDUCATION_TOKENS = (
    "cao đẳng", "đại học", "cử nhân", "kỹ sư", "thạc sĩ", "tiến sĩ",
    "sau đại học", "college", "bachelor", "master", "phd",
)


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
        return int(value)
    if isinstance(value, str):
        cleaned = re.sub(r"[.,_\s]", "", value.strip())
        if cleaned.isdigit():
            return int(cleaned)
    return default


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


def is_transfer_exempt(transfer: dict[str, Any]) -> bool:
    basis = str(transfer.get("exemptionBasis") or "").strip().lower()
    if basis and basis != "none":
        return True
    return bool(transfer.get("isEmployeeCloudOnlyExemption"))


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
        add("Căn cứ pháp lý", "LEGAL-2026", "PASS", "Căn cứ pháp lý cập nhật đúng Luật 91/2025/QH15 và Nghị định 356/2025/NĐ-CP.")
    else:
        add("Căn cứ pháp lý", "LEGAL-2026", "FAIL", "Thiếu căn cứ Luật 91/2025/QH15 hoặc Nghị định 356/2025/NĐ-CP (NĐ 13/2023 đã hết hiệu lực từ 01/01/2026).")
    if "13/2023" in legal_blob:
        add("Căn cứ pháp lý", "LEGAL-LEGACY", "WARN", "Phát hiện dẫn chiếu NĐ 13/2023 trong legalBasis — cần gỡ bỏ để tránh nhầm biểu mẫu cũ.")

    # 2. Organization required fields, placeholders & sample-leftover guard
    org = profile.get("organization") or {}
    rep = org.get("legalRepresentative") or {}
    submitter_type = str(org.get("submitterType") or "organization").lower()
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
        add("Pháp nhân", "ORG-REQ", "PASS", "Đủ 10 trường thông tin pháp nhân cơ bản.")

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
        add("Chống bỏ trống", "NO-PLACEHOLDERS", "PASS", "Không còn placeholder chưa điền nào trong a05-profile.json.")

    raw_json = json.dumps(profile, ensure_ascii=False)
    sample_hits = sorted(set(SAMPLE_DOMAIN_RE.findall(raw_json)))
    if sample_hits:
        add(
            "Chống sót dữ liệu mẫu",
            "SAMPLE-LEFTOVER",
            "FAIL",
            f"Phát hiện tên miền ví dụ từ file sample ({', '.join(sample_hits)}) còn sót trong a05-profile.json — cần khởi tạo từ a05-profile.blank.json và thay bằng thông tin thật (tránh phạt 50–100tr Đ55 NĐ 330/2026).",
        )
    else:
        add("Chống sót dữ liệu mẫu", "SAMPLE-LEFTOVER", "PASS", "Không phát hiện tên miền ví dụ (example.vn/example.com) còn sót.")

    # 3. SME / Startup / Micro / Household Exemption check (Art 38 Law 91 & Art 41 Decree 356)
    proc = profile.get("processing") or {}
    cb = profile.get("crossBorder") or {}
    ent_size = str(org.get("enterpriseSize") or "").lower()
    is_k3_unlimited = ent_size in ("micro", "household")
    is_k2_5yr = (ent_size == "small") or bool(org.get("isStartup"))
    sensitive_cats = proc.get("sensitiveDataCategories") or []
    total_subjects = safe_int(proc.get("totalEstimatedSubjects"), 0)
    disqualifiers: list[str] = []
    if proc.get("providesDataProcessingService"):
        disqualifiers.append("kinh doanh dịch vụ xử lý DLCN")
    if sensitive_cats:
        disqualifiers.append("trực tiếp xử lý DLCN nhạy cảm (Khoản 1 Điều 4 NĐ 356)")
    if total_subjects >= 100_000:
        disqualifiers.append(f"quy mô >= 100.000 chủ thể ({total_subjects:,})")

    has_cb = bool(cb.get("hasCrossBorderTransfer"))
    transfers = cb.get("transfers") or []
    reportable_transfers = [t for t in transfers if not is_transfer_exempt(t)]
    exempt_transfers = [t for t in transfers if is_transfer_exempt(t)]

    if is_k3_unlimited and not disqualifiers:
        extra_cb = " LƯU Ý: Có chuyển DLCN xuyên biên giới nên VẪN BẮT BUỘC nộp DTIA (Điều 20 Luật 91 không được miễn)!" if (has_cb and reportable_transfers) else " (Lưu ý: Điều 38 KHÔNG miễn DTIA Điều 20 nếu có chuyển dữ liệu ra nước ngoài.)"
        add("Miễn trừ Điều 38", "SME-K3-EXEMPT", "INFO", "Hộ kinh doanh / DN siêu nhỏ KHÔNG dính 03 tiêu chí loại trừ → không phải thực hiện DPIA & DPO theo Khoản 3 Điều 38 Luật 91 (không giới hạn 5 năm)." + extra_cb)
    elif is_k2_5yr and not disqualifiers:
        extra_cb = " LƯU Ý: Có chuyển DLCN xuyên biên giới nên VẪN BẮT BUỘC nộp DTIA (Điều 20 Luật 91 không được miễn)!" if (has_cb and reportable_transfers) else " (Lưu ý: Điều 38 KHÔNG miễn DTIA Điều 20 nếu có chuyển dữ liệu ra nước ngoài.)"
        add("Miễn trừ Điều 38", "SME-K2-EXEMPT", "INFO", "DN nhỏ / khởi nghiệp KHÔNG dính 03 tiêu chí loại trừ → được lựa chọn miễn DPIA & DPO trong 05 năm (2026–2030) theo Khoản 2 Điều 38 Luật 91 & Điều 41 NĐ 356." + extra_cb)
    elif (is_k2_5yr or is_k3_unlimited) and disqualifiers:
        add("Miễn trừ Điều 38", "SME-DISQUALIFIED", "PASS", f"Thuộc nhóm DN nhỏ/siêu nhỏ/HKD/khởi nghiệp nhưng KHÔNG được miễn do: {', '.join(disqualifiers)} → bắt buộc lập DPIA & chỉ định DPO.")
    else:
        add("Miễn trừ Điều 38", "SME-NA", "PASS", "Không thuộc nhóm miễn trừ Điều 38 → bắt buộc lập DPIA & chỉ định DPO.")

    # 4. DPO qualification check (Articles 13–16 Decree 356/2025 & Art 57 Decree 330/2026)
    dpo = profile.get("dpo") or {}
    dpo_mode = str(dpo.get("mode") or "internal").lower()
    if dpo_mode == "external":
        ext_type = str(dpo.get("externalType") or "organization").lower()
        ext_errors: list[str] = []
        if not dpo.get("externalVendor"):
            ext_errors.append("thiếu tên tổ chức/cá nhân cung cấp dịch vụ (dpo.externalVendor)")
        if ext_type == "individual":
            edu = str(dpo.get("educationLevel") or "").strip().lower()
            years = dpo.get("yearsOfExperience")
            if not any(tok in edu for tok in VALID_EDUCATION_TOKENS):
                ext_errors.append("trình độ cá nhân dịch vụ BVDLCN chưa đạt Cao đẳng+ (Điều 15)")
            if not isinstance(years, (int, float)) or years < 3:
                ext_errors.append(f"cá nhân dịch vụ BVDLCN cần >= 03 năm kinh nghiệm từ tốt nghiệp theo Điều 15 NĐ 356 (hiện tại: {years})")
            if dpo.get("hasSpecializedTraining") is not True:
                ext_errors.append("chưa hoàn thành đào tạo chuyên sâu BVDLCN theo Điều 15 NĐ 356")
        else:
            p_count = safe_int(dpo.get("externalPersonnelCount"), 0)
            if p_count < 3:
                ext_errors.append(f"tổ chức dịch vụ BVDLCN cần tối thiểu 03 nhân sự đạt chuẩn Điều 15 theo Điều 16 NĐ 356 (dpo.externalPersonnelCount={dpo.get('externalPersonnelCount')})")
        if ext_errors:
            add("Năng lực DPO", "DPO-EXT-QUAL", "FAIL", "DPO thuê ngoài chưa đáp ứng Điều 15–16 NĐ 356/2025: " + "; ".join(ext_errors) + ".")
        else:
            add("Năng lực DPO", "DPO-EXT-QUAL", "PASS", f"DPO thuê ngoài ({ext_type}) đáp ứng Điều 15–16 NĐ 356/2025.")
    else:
        edu = str(dpo.get("educationLevel") or "").strip().lower()
        years = dpo.get("yearsOfExperience")
        trained = dpo.get("hasSpecializedTraining")
        dpo_errors: list[str] = []
        if not dpo.get("fullName") or not dpo.get("decisionNo") or not parse_date(dpo.get("decisionDate")):
            dpo_errors.append("thiếu họ tên/số hoặc ngày Quyết định chỉ định DPO")
        if not any(tok in edu for tok in VALID_EDUCATION_TOKENS):
            dpo_errors.append(f"trình độ học vấn '{dpo.get('educationLevel')}' chưa đạt Cao đẳng trở lên (K2 Điều 13)")
        if not isinstance(years, (int, float)) or years < 2:
            dpo_errors.append(f"thâm niên kinh nghiệm kể từ tốt nghiệp ({years}) chưa đủ tối thiểu 02 năm (K2 Điều 13)")
        if trained is not True:
            dpo_errors.append("chưa hoàn thành đào tạo bồi dưỡng BVDLCN (K2 Điều 13)")
        if dpo_errors:
            add("Năng lực DPO", "DPO-QUAL", "FAIL", "Nhân sự DPO nội bộ chưa đáp ứng Điều 13 NĐ 356/2025: " + "; ".join(dpo_errors) + ".")
        else:
            add("Năng lực DPO", "DPO-QUAL", "PASS", f"Nhân sự DPO nội bộ đáp ứng đủ chuẩn Khoản 2 Điều 13 NĐ 356/2025 ({dpo.get('educationLevel')}, {years} năm, đã đào tạo).")

        if dpo.get("hasConfidentialityAgreement") is not True:
            add(
                "Bảo mật DPO",
                "DPO-NDA-K5",
                "FAIL",
                "Chưa xác nhận ký Thỏa thuận trách nhiệm bảo mật với nhân sự DPO (dpo.hasConfidentialityAgreement != true) — bắt buộc theo Khoản 5 Điều 13 NĐ 356/2025 (phạt 10–20 triệu đồng theo Điều 57 NĐ 330/2026).",
            )
        else:
            add("Bảo mật DPO", "DPO-NDA-K5", "PASS", "Đã xác nhận ký Thỏa thuận trách nhiệm bảo mật với DPO theo Khoản 5 Điều 13 NĐ 356/2025.")

    # 5. DPIA Deadlines (initial 60d vs urgent 10d vs periodic 6m — BUG FIXED!)
    trigger = str(proc.get("updateTriggerType") or "initial").lower()
    first_proc = parse_date(proc.get("firstProcessingDate"))
    sub_dpia = parse_date(proc.get("submissionDate")) or parse_date((profile.get("documentMeta") or {}).get("documentDate")) or today

    if trigger == "initial":
        if not first_proc:
            add("Thời hạn DPIA", "DPIA-DATE", "FAIL", "Thiếu ngày bắt đầu xử lý DLCN (processing.firstProcessingDate, định dạng YYYY-MM-DD).")
        else:
            delta_dpia = (sub_dpia - first_proc).days
            deadline_dpia = first_proc + dt.timedelta(days=60)
            if delta_dpia < 0:
                add("Thời hạn DPIA", "DPIA-60D", "WARN", f"Ngày nộp ({sub_dpia}) sớm hơn ngày bắt đầu xử lý ({first_proc}) — cần kiểm tra lại ngày.")
            elif delta_dpia <= 60:
                add("Thời hạn DPIA", "DPIA-60D", "PASS", f"Đúng hạn 60 ngày (Điều 21 Luật 91): nộp ngày {sub_dpia.strftime('%d/%m/%Y')} (ngày thứ {delta_dpia}/60, hạn chót {deadline_dpia.strftime('%d/%m/%Y')}).")
            else:
                add("Thời hạn DPIA", "DPIA-60D", "FAIL", f"QUÁ HẠN 60 NGÀY: bắt đầu xử lý {first_proc.strftime('%d/%m/%Y')}, hạn chót {deadline_dpia.strftime('%d/%m/%Y')}, ngày nộp {sub_dpia.strftime('%d/%m/%Y')} (trễ {delta_dpia - 60} ngày; phạt 20–30tr theo Đ55 NĐ 330/2026).")
    elif trigger == "urgent_10d":
        if not (proc.get("updateReason") or "").strip():
            add("Cập nhật Điều 20", "UPD-10D-REASON", "FAIL", "Cập nhật đột xuất 10 ngày (urgent_10d) nhưng thiếu nội dung/lý do thay đổi (processing.updateReason).")
        change_dt = parse_date(proc.get("changeEventDate"))
        if change_dt is None:
            add("Cập nhật Điều 20", "UPD-10D-DATE", "WARN", "Chưa điền ngày phát sinh sự kiện thay đổi (processing.changeEventDate) để kiểm tra chính xác hạn 10 ngày theo K2 Điều 20 NĐ 356.")
        else:
            delta_10 = (sub_dpia - change_dt).days
            if delta_10 < 0:
                add("Cập nhật Điều 20", "UPD-10D", "WARN", f"Ngày nộp cập nhật ({sub_dpia}) sớm hơn ngày phát sinh thay đổi ({change_dt}).")
            elif delta_10 <= 10:
                add("Cập nhật Điều 20", "UPD-10D", "PASS", f"Cập nhật đột xuất đúng hạn 10 ngày (K2 Điều 20 NĐ 356): ngày thứ {delta_10}/10 kể từ {change_dt.strftime('%d/%m/%Y')}.")
            else:
                add("Cập nhật Điều 20", "UPD-10D", "FAIL", f"Cập nhật đột xuất QUÁ HẠN 10 NGÀY: phát sinh {change_dt.strftime('%d/%m/%Y')}, nộp {sub_dpia.strftime('%d/%m/%Y')} (trễ {delta_10 - 10} ngày).")
    elif trigger == "periodic_6m":
        if not (proc.get("updateReason") or "").strip():
            add("Cập nhật Điều 20", "UPD-6M-REASON", "FAIL", "Cập nhật định kỳ 06 tháng (periodic_6m) nhưng thiếu nội dung thay đổi (processing.updateReason).")
        last_upd = parse_date(proc.get("lastUpdatedDate"))
        if last_upd and (sub_dpia - last_upd).days > 183:
            add("Cập nhật Điều 20", "UPD-6M-LATE", "WARN", f"Chu kỳ cập nhật vượt 06 tháng kể từ {last_upd.strftime('%d/%m/%Y')} ({(sub_dpia - last_upd).days} ngày).")
        else:
            add("Cập nhật Điều 20", "UPD-6M", "PASS", "Hồ sơ cập nhật định kỳ 06 tháng (K1 Điều 20 NĐ 356) hợp lệ.")

    # DPIA Content depth & Điều 5 SLA check
    dpia_content_missing = [
        name for name, val in [
            ("purposes", proc.get("purposes")),
            ("basicDataCategories", proc.get("basicDataCategories")),
            ("dataFlowDescription", (proc.get("dataFlowDescription") or "").strip()),
            ("consentMechanism", (proc.get("consentMechanism") or "").strip()),
            ("retentionAndDeletionPolicy", (proc.get("retentionAndDeletionPolicy") or "").strip()),
            ("technicalMeasures", proc.get("technicalMeasures")),
            ("organizationalMeasures", proc.get("organizationalMeasures")),
        ] if not val
    ]
    if dpia_content_missing:
        add("Nội dung Mẫu 10", "DPIA-CONTENT", "FAIL", f"Thiếu mục nội dung bắt buộc trong Mẫu 10: {', '.join(dpia_content_missing)}.")
    else:
        add("Nội dung Mẫu 10", "DPIA-CONTENT", "PASS", "Đầy đủ mục đích, danh mục DLCN, luồng dữ liệu, cơ chế đồng ý, lưu trữ/xóa và biện pháp bảo vệ.")

    ret_blob = f"{proc.get('retentionAndDeletionPolicy', '')} {proc.get('subjectRightsSla', '')}".lower()
    if "30 ngày" in ret_blob and "20 ngày" not in ret_blob:
        add("SLA Điều 5 NĐ 356", "SLA-DEL-20D", "WARN", "Chính sách xóa đang ghi '30 ngày' nhưng chưa nêu rõ mốc '20 ngày' (tự thực hiện) và '02 ngày làm việc' phản hồi thủ tục theo Điều 5 NĐ 356/2025/NĐ-CP.")
    else:
        add("SLA Điều 5 NĐ 356", "SLA-DEL-20D", "PASS", "Thời hạn thực hiện quyền chủ thể & xóa dữ liệu phù hợp Điều 5 NĐ 356/2025/NĐ-CP.")

    if proc.get("processesChildrenData"):
        consent_txt = str(proc.get("consentMechanism") or "").lower()
        if any(kw in consent_txt for kw in ("cha", "mẹ", "phụ huynh", "giám hộ", "đại diện")):
            add("Trẻ em Điều 24", "CHILD-CONSENT", "PASS", "Cơ chế đồng ý đã nêu xác nhận của cha/mẹ/người đại diện theo PL cho trẻ em dưới 16 tuổi (Điều 24 Luật 91).")
        else:
            add("Trẻ em Điều 24", "CHILD-CONSENT", "FAIL", "Hệ thống xử lý dữ liệu trẻ em (processesChildrenData=true) nhưng consentMechanism chưa nêu cơ chế đồng ý theo Điều 24 Luật 91/2025.")

    risks = proc.get("riskAssessments") or []
    sens_subjects = safe_int(proc.get("totalEstimatedSensitiveSubjects"), total_subjects if sensitive_cats else 0)
    need_3_aspects = bool(sensitive_cats) or total_subjects >= 100_000 or sens_subjects >= 10_000
    if len(risks) < (3 if need_3_aspects else 2):
        add("Đánh giá rủi ro", "DPIA-RISKS", "FAIL", f"Mục III Mẫu 10 cần đủ {'03 khía cạnh (2.1, 2.2, 2.3)' if need_3_aspects else '02 khía cạnh (2.1, 2.2)'}, hiện chỉ có {len(risks)}.")
    else:
        add("Đánh giá rủi ro", "DPIA-RISKS", "PASS", f"Đã đánh giá đầy đủ {len(risks)} khía cạnh tác động và Ma trận rủi ro.")

    related = proc.get("relatedParties") or {}
    if related and (related.get("controllers") or related.get("processors") or related.get("thirdParties")):
        add("Phần B Mẫu 10", "DPIA-PART-B", "PASS", "Đã khai báo thông tin các bên liên quan (Phần B Mẫu 10).")
    else:
        add("Phần B Mẫu 10", "DPIA-PART-B", "WARN", "Chưa khai báo processing.relatedParties (Phần B Mẫu 10) — cần kiểm tra bổ sung Bên xử lý/Bên thứ ba nếu có.")

    # 6. Cross-Border Transfer (DTIA) checks (Art 20 Law 91 & Art 17–18 Decree 356)
    if has_cb and reportable_transfers:
        first_tr = parse_date(cb.get("firstTransferDate"))
        sub_dtia = parse_date(cb.get("submissionDate")) or sub_dpia
        if trigger == "initial":
            if not first_tr:
                add("Thời hạn DTIA", "DTIA-DATE", "FAIL", "Có chuyển DLCN xuyên biên giới nhưng thiếu crossBorder.firstTransferDate.")
            else:
                delta_dtia = (sub_dtia - first_tr).days
                deadline_dtia = first_tr + dt.timedelta(days=60)
                if delta_dtia < 0:
                    add("Thời hạn DTIA", "DTIA-60D", "WARN", f"Ngày nộp DTIA ({sub_dtia}) sớm hơn ngày bắt đầu chuyển ({first_tr}).")
                elif delta_dtia <= 60:
                    add("Thời hạn DTIA", "DTIA-60D", "PASS", f"DTIA đúng hạn 60 ngày: nộp ngày {sub_dtia.strftime('%d/%m/%Y')} (ngày thứ {delta_dtia}/60, hạn chót {deadline_dtia.strftime('%d/%m/%Y')}).")
                else:
                    add("Thời hạn DTIA", "DTIA-60D", "FAIL", f"DTIA QUÁ HẠN 60 NGÀY: bắt đầu chuyển {first_tr.strftime('%d/%m/%Y')}, hạn chót {deadline_dtia.strftime('%d/%m/%Y')}, nộp {sub_dtia.strftime('%d/%m/%Y')} (trễ {delta_dtia - 60} ngày; phạt Đ56 NĐ 330/2026).")

        dtia_field_issues = []
        for idx, t in enumerate(reportable_transfers, start=1):
            for field in ("recipientName", "recipientCountry", "purpose", "contractReference", "recipientSafeguards", "recipientLawAdequacy", "disputeResolution", "riskAssessment", "dpoOpinion"):
                if not str(t.get(field) or "").strip():
                    dtia_field_issues.append(f"transfer[{idx}].{field}")
            if not (t.get("dataCategoriesTransferred") or []):
                dtia_field_issues.append(f"transfer[{idx}].dataCategoriesTransferred")
        if dtia_field_issues:
            add("Nội dung Mẫu 09", "DTIA-CONTENT", "FAIL", f"Thiếu trường bắt buộc trong Phần B Mẫu 09: {', '.join(dtia_field_issues)}.")
        else:
            add("Nội dung Mẫu 09", "DTIA-CONTENT", "PASS", f"Đủ thông tin Phần B Mẫu 09 (gồm pháp luật nước nhận, cơ chế khiếu nại, DPA & ý kiến DPO) cho {len(reportable_transfers)} bên nhận.")
    elif has_cb and not reportable_transfers and exempt_transfers:
        add("Chuyển xuyên biên giới", "DTIA-EXEMPT", "INFO", f"Toàn bộ {len(exempt_transfers)} dịch vụ nước ngoài thuộc diện miễn trừ (K6 Điều 20 Luật 91 / K3 Điều 17 NĐ 356) — cần xác minh chắc chắn không lẫn DLCN khách hàng ngoài phạm vi miễn trừ.")
    elif has_cb and not transfers:
        add("Chuyển xuyên biên giới", "DTIA-EMPTY", "FAIL", "crossBorder.hasCrossBorderTransfer=true nhưng crossBorder.transfers đang trống.")
    else:
        add("Chuyển xuyên biên giới", "DTIA-NA", "INFO", "Khai báo không có hoạt động chuyển DLCN xuyên biên giới.")

    # 7. Attachments checklist aligned strictly with QĐ 778/QĐ-BCA-A05
    att = profile.get("attachments") or {}
    if not att.get("hasDpoDecision"):
        add("Hồ sơ QĐ 778", "ATT-DPO", "FAIL", "Thiếu bản sao Quyết định chỉ định DPO hoặc Hợp đồng dịch vụ BVDLCN (attachments.hasDpoDecision=false).")
    else:
        add("Hồ sơ QĐ 778", "ATT-DPO", "PASS", "Đã xác nhận có bản sao Quyết định chỉ định DPO / Hợp đồng dịch vụ BVDLCN.")

    if not att.get("hasDpoQualificationProofs"):
        add("Hồ sơ QĐ 778", "ATT-DPO-PROOF", "FAIL", "Thiếu bản sao giấy tờ chứng minh năng lực nhân sự/tổ chức DPO theo QĐ 778/QĐ-BCA-A05 (attachments.hasDpoQualificationProofs=false).")
    else:
        add("Hồ sơ QĐ 778", "ATT-DPO-PROOF", "PASS", "Đã xác nhận có bản sao giấy tờ chứng minh năng lực DPO.")

    if not att.get("hasBusinessLicenseCopy"):
        add("Hồ sơ QĐ 778", "ATT-DKKD", "WARN", "Khuyến nghị đính kèm thêm bản sao GCNĐKDN để cán bộ A05 đối chiếu nhanh pháp nhân (attachments.hasBusinessLicenseCopy=false).")
    else:
        add("Hồ sơ QĐ 778", "ATT-DKKD", "PASS", "Đã xác nhận có bản sao GCNĐKDN đối chiếu pháp nhân.")

    if has_cb and reportable_transfers and not att.get("hasDpaContracts"):
        add("Hồ sơ QĐ 778", "ATT-DPA", "FAIL", "Có chuyển DLCN xuyên biên giới nhưng thiếu Hợp đồng/Phụ lục DPA đủ 07 điều khoản Điều 17 NĐ 356 (phạt 50–100tr Đ56 NĐ 330/2026).")
    elif has_cb and reportable_transfers:
        add("Hồ sơ QĐ 778", "ATT-DPA", "PASS", "Đã xác nhận có Hợp đồng / Phụ lục DPA với Bên nhận nước ngoài.")

    # 8. Rendered HTML dossier verification (if --dossier is supplied)
    if dossier_dir is not None:
        if not dossier_dir.exists():
            add("Tệp biểu mẫu HTML", "DOSSIER-DIR", "FAIL", f"Thư mục hồ sơ không tồn tại: {dossier_dir}")
        else:
            suffix = "b" if submitter_type == "individual" else "a"
            expected_files = [
                f"mau-02{suffix}-thong-bao-dpia-{'ca-nhan' if suffix == 'b' else 'to-chuc'}.html",
                "mau-10-bao-cao-dpia.html",
            ]
            if dpo_mode == "internal":
                expected_files.append("quyet-dinh-phan-cong-dpo.html")
            if proc.get("requiresConsent", True):
                expected_files.append("ban-dong-y-xu-ly-dlcn.html")
            if trigger != "initial":
                expected_files.append(f"mau-03{suffix}-thong-bao-cap-nhat.html")
            if has_cb and reportable_transfers:
                expected_files.extend([
                    f"mau-01{suffix}-thong-bao-dtia-{'ca-nhan' if suffix == 'b' else 'to-chuc'}.html",
                    "mau-09-bao-cao-dtia.html",
                ])

            # Fallback match if individual uses org template as base
            missing_files = []
            for ef in expected_files:
                if not (dossier_dir / ef).exists():
                    missing_files.append(ef)
            if missing_files:
                add("Tệp biểu mẫu HTML", "DOSSIER-FILES", "FAIL", f"Thiếu biểu mẫu HTML bắt buộc trong {dossier_dir}: {', '.join(missing_files)}.")
            else:
                add("Tệp biểu mẫu HTML", "DOSSIER-FILES", "PASS", f"Đủ {len(expected_files)} biểu mẫu HTML bắt buộc theo QĐ 778/QĐ-BCA-A05.")

            html_files = sorted(dossier_dir.glob("*.html"))
            unresolved_hits: list[str] = []
            placeholder_hits: list[str] = []
            margin_warn: list[str] = []
            cccd_hits: list[str] = []
            consistency_mismatches: list[str] = []

            org_name = str(org.get("nameVi") or "").strip()
            tax_code = str(org.get("taxCode") or "").strip()
            biz_no = str(org.get("businessLicenseNo") or "").strip()
            hq_addr = str(org.get("headquartersAddress") or "").strip()
            rep_name = str(rep.get("fullName") or "").strip()
            dpo_email = str(dpo.get("email") or "").strip()

            for hf in html_files:
                raw_text = hf.read_text(encoding="utf-8", errors="ignore")
                plain_text = html.unescape(raw_text)
                u = UNRESOLVED_TOKEN_RE.findall(raw_text)
                if u:
                    unresolved_hits.append(f"{hf.name} ({len(u)})")
                p = PLACEHOLDER_RE.findall(plain_text)
                if p:
                    placeholder_hits.append(f"{hf.name} ({len(p)})")
                if "20mm 15mm 20mm 30mm" not in raw_text:
                    margin_warn.append(hf.name)
                if CCCD_12_RE.search(plain_text):
                    cccd_hits.append(hf.name)

                # Cross-file consistency using html.unescape() (handles &, ", ' cleanly!)
                if org_name and not is_placeholder(org_name) and org_name not in plain_text and org_name.upper() not in plain_text:
                    consistency_mismatches.append(f"{hf.name} lệch tên tổ chức")
                if tax_code and not is_placeholder(tax_code) and tax_code not in plain_text:
                    consistency_mismatches.append(f"{hf.name} thiếu/lệch MST ({tax_code})")
                if dpo_email and not is_placeholder(dpo_email) and dpo_email not in plain_text:
                    consistency_mismatches.append(f"{hf.name} thiếu/lệch email DPO")
                if hf.name != "quyet-dinh-phan-cong-dpo.html":
                    if hq_addr and not is_placeholder(hq_addr) and hq_addr not in plain_text:
                        consistency_mismatches.append(f"{hf.name} thiếu/lệch địa chỉ trụ sở")
                if hf.name not in ("quyet-dinh-phan-cong-dpo.html", "ban-dong-y-xu-ly-dlcn.html") and not hf.name.startswith("phu-luc-thoa-thuan-dpa"):
                    if biz_no and not is_placeholder(biz_no) and biz_no not in plain_text:
                        consistency_mismatches.append(f"{hf.name} thiếu/lệch số GCN ĐKDN")
                if hf.name != "ban-dong-y-xu-ly-dlcn.html":
                    if rep_name and not is_placeholder(rep_name) and rep_name not in plain_text:
                        consistency_mismatches.append(f"{hf.name} thiếu/lệch tên Người đại diện PL")

            if consistency_mismatches:
                add("Nhất quán chéo", "CROSS-CONSISTENCY", "FAIL", "Phát hiện sai lệch thông tin pháp nhân/DPO giữa các biểu mẫu: " + "; ".join(consistency_mismatches[:6]) + ".")
            else:
                add("Nhất quán chéo", "CROSS-CONSISTENCY", "PASS", "Thông tin Tên tổ chức, MST, GCNĐKDN, Địa chỉ trụ sở, NĐD PL và Email DPO đồng nhất 100% giữa mọi biểu mẫu.")

            if unresolved_hits:
                add("Tệp biểu mẫu HTML", "HTML-TOKENS", "FAIL", f"Còn biến {{...}} chưa được thay thế trong: {', '.join(unresolved_hits)}.")
            else:
                add("Tệp biểu mẫu HTML", "HTML-TOKENS", "PASS", f"Toàn bộ {len(html_files)} tệp HTML sạch 100% biến {{...}}.")

            if placeholder_hits:
                add("Tệp biểu mẫu HTML", "HTML-PLACEHOLDERS", "FAIL", f"Còn vùng chưa điền trong tệp xuất: {', '.join(placeholder_hits)}.")
            else:
                add("Tệp biểu mẫu HTML", "HTML-PLACEHOLDERS", "PASS", "Không còn chỗ trống [CẦN DOANH NGHIỆP ĐIỀN] trong các tệp HTML.")

            if margin_warn:
                add("Thể thức NĐ 30/2020", "HTML-MARGINS", "WARN", f"Kiểm tra lại lề A4 chuẩn NĐ 30/2020 (20/15/20/30mm) ở: {', '.join(margin_warn)}.")
            else:
                add("Thể thức NĐ 30/2020", "HTML-MARGINS", "PASS", "Toàn bộ tệp HTML khóa đúng khổ giấy A4 và lề chuẩn Nghị định 30/2020/NĐ-CP.")

            if cccd_hits:
                add("Bảo mật dữ liệu", "PII-CCCD-HTML", "WARN", f"Phát hiện chuỗi 12 chữ số dạng CCCD trong {', '.join(cccd_hits)} — TUYỆT ĐỐI không commit lên Git công khai.")

    if CCCD_12_RE.search(raw_json):
        add("Bảo mật dữ liệu", "PII-CCCD-JSON", "WARN", "Phát hiện chuỗi 12 chữ số dạng CCCD trong a05-profile.json — đảm bảo tệp nằm trong .gitignore.")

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
        description="Validate Cục A05 DPIA/DTIA dossier against Law 91/2025, Decree 356/2025, Decision 778/2026 & Decree 330/2026."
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
