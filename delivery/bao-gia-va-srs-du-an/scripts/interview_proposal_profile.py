#!/usr/bin/env python3
"""
Dual-mode field collection wizard for Vietnamese Software Quotation, PERT
Effort Estimation & Preliminary SRS (`proposal-profile.json`, schema v2026.1):

  - Option 1 (--mode manual-checklist): Export a concise Vietnamese Markdown
    worksheet listing EVERY remaining unfilled field so the user can fill
    sensitive client/vendor/rate/commercial data offline without pasting it
    into chat.
  - Option 2 (--mode next-round [--round N] [--batch-size 5]): Return ONLY
    the next short interview batch (3-5 Vietnamese questions with examples and
    dynamic branching) until 0 required fields remain.
  - Status (--mode status): Progress & active-branch summary.

Dynamic branching covers:
  - proposalMeta.pricingModel (fixed_price | tm_with_cap)
  - vendor.entityType (enterprise | household | individual)
  - estimation.pricingBasis (role_rates | blended)
  - srs.dataAndCompliance.usesPersonalData & dataResidency
  - srs.dataAndCompliance.eInvoiceOrETransactionCompliance
  - contractHandoff.disputeForum (court | viac)

Pure Python 3.10+ standard library.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

PLACEHOLDER_RE = re.compile(
    r"\[(?:CẦN ĐIỀN|CẦN DOANH NGHIỆP ĐIỀN|TÊN |MÃ SỐ|SỐ |ĐỊA CHỈ|HỌ TÊN|SĐT|TODO|TBD|CHƯA RÕ|XXX|\.\.\.|ĐANG CẬP NHẬT)[^\]]*\]",
    re.IGNORECASE,
)
SAMPLE_DOMAIN_RE = re.compile(
    r"(?:@|https?://)(?:www\.)?[a-z0-9.-]*example\.(?:vn|com)\b",
    re.IGNORECASE,
)

ROUND_TITLES = {
    1: "Vòng 1/5 — Thông tin Chung, Khách hàng, Đơn vị Phát hành & Mô hình Định giá",
    2: "Vòng 2/5 — Kiến trúc, Vai trò Người dùng, WBS/PERT & Đơn giá Ngày công",
    3: "Vòng 3/5 — Hạ tầng Tách riêng, Thuế GTGT 2026 & Phạm vi Loại trừ",
    4: "Vòng 4/5 — Yêu cầu Phi chức năng (NFR), Nghiệm thu & Tuân thủ Dữ liệu/ANM 2026",
    5: "Vòng 5/5 — Tiến độ (100%), Thanh toán (100%), Bảo hành & Handoff Hợp đồng",
}


@dataclass(frozen=True)
class FieldSpec:
    round_no: int
    path: str
    label_vi: str
    question_vi: str
    example: str
    kind: str = "string"  # string | date | number | pos_number | list
    sensitive_input: bool = False


def get_by_path(data: dict[str, Any], path: str) -> Any:
    cur: Any = data
    for key in path.split("."):
        if isinstance(cur, dict) and key in cur:
            cur = cur[key]
        else:
            return None
    return cur


def is_missing(spec: FieldSpec, value: Any) -> bool:
    if spec.kind in ("number", "pos_number"):
        if isinstance(value, bool):
            return True
        if isinstance(value, (int, float)):
            return value <= 0 if spec.kind == "pos_number" else value < 0
        if isinstance(value, str):
            cleaned = re.sub(r"[.,_\s]", "", value.strip())
            if not cleaned.isdigit():
                return True
            num = int(cleaned)
            return num <= 0 if spec.kind == "pos_number" else num < 0
        return True
    if spec.kind == "date":
        return not (
            isinstance(value, str)
            and bool(re.match(r"^\d{4}-\d{2}-\d{2}$", value.strip()))
        )
    if spec.kind == "list":
        if not isinstance(value, list) or len(value) == 0:
            return True
        blob = json.dumps(value, ensure_ascii=False)
        return bool(PLACEHOLDER_RE.search(blob))
    if not isinstance(value, str) or not value.strip():
        return True
    if PLACEHOLDER_RE.search(value):
        return True
    return False


def collect_dynamic_specs(profile: dict[str, Any]) -> list[FieldSpec]:
    meta = profile.get("proposalMeta") or {}
    vendor = profile.get("vendor") or {}
    est = profile.get("estimation") or {}
    srs = profile.get("srs") or {}
    data_comp = srs.get("dataAndCompliance") or {}
    handoff = profile.get("contractHandoff") or {}

    pricing_model = str(meta.get("pricingModel") or "fixed_price").lower()
    vendor_ent = str(vendor.get("entityType") or "enterprise").lower()
    pricing_basis = str(est.get("pricingBasis") or "role_rates").lower()
    uses_pii = bool(data_comp.get("usesPersonalData", True))
    residency = str(data_comp.get("dataResidency") or "vietnam_only").lower()
    einvoice = bool(data_comp.get("eInvoiceOrETransactionCompliance", False))
    forum = str(handoff.get("disputeForum") or "court").lower()

    specs: list[FieldSpec] = [
        # --- ROUND 1: Proposal Meta, Client & Vendor ---
        FieldSpec(
            1,
            "proposalMeta.proposalNo",
            "Số hiệu Báo giá / Đề xuất",
            "Số ký hiệu của Bản đề xuất & Báo giá theo sổ quản lý của đơn vị là gì?",
            "BG-2026/015",
        ),
        FieldSpec(
            1,
            "proposalMeta.projectName",
            "Tên Dự án / Hệ thống Phần mềm",
            "Tên chính thức của dự án hoặc hệ thống phần mềm chào giá?",
            "Hệ thống Quản lý Điều phối Giao nhận và Kho thông minh",
        ),
        FieldSpec(
            1,
            "proposalMeta.projectPhase",
            "Giai đoạn triển khai",
            "Báo giá áp dụng cho toàn bộ hệ thống hay Giai đoạn cụ thể nào?",
            "Giai đoạn 1 — Nền tảng Web Quản trị và REST API",
        ),
        FieldSpec(
            1,
            "proposalMeta.issueDate",
            "Ngày phát hành Báo giá",
            "Ngày phát hành Báo giá (định dạng YYYY-MM-DD)?",
            "2026-09-15",
            kind="date",
        ),
        FieldSpec(
            1,
            "proposalMeta.issueCity",
            "Tỉnh / Thành phố phát hành",
            "Địa danh tỉnh/thành phố ghi tại phần đầu Báo giá?",
            "Thành phố Hà Nội",
        ),
        FieldSpec(
            1,
            "proposalMeta.validDays",
            "Thời hạn hiệu lực Báo giá (ngày)",
            "Báo giá có hiệu lực trong bao nhiêu ngày kể từ ngày phát hành (khuyến nghị 15–30 ngày)?",
            "30",
            kind="pos_number",
        ),
        FieldSpec(
            1,
            "proposalMeta.executiveSummary",
            "Tóm tắt Điều hành (Executive Summary)",
            "Tóm tắt 3–5 câu về bài toán của khách hàng, giải pháp đề xuất và giá trị cốt lõi mang lại?",
            "Xây dựng nền tảng web quản lý đơn hàng, tồn kho và đối soát công nợ theo thời gian thực trong 12 tuần...",
        ),
    ]

    if pricing_model == "tm_with_cap":
        specs.append(
            FieldSpec(
                1,
                "proposalMeta.tmRateCardNote",
                "Ghi chú Rate Card & Trần ngân sách (T&M with Cap)",
                "Do chọn mô hình Time & Material có trần, vui lòng nêu rõ đơn giá theo vai trò và ngưỡng cảnh báo ngân sách (VD: 80% trần)?",
                "Senior BE 3.600.000/ngày; FE 3.200.000/ngày; QA 2.600.000/ngày; cảnh báo tại 80% trần",
                sensitive_input=True,
            )
        )

    # Client info (Round 1)
    specs.extend([
        FieldSpec(
            1,
            "client.name",
            "Tên đầy đủ Khách hàng (Bên nhận Báo giá)",
            "Tên đầy đủ của doanh nghiệp/tổ chức/cá nhân nhận báo giá?",
            "Công ty Cổ phần Thương mại Minh Khang",
            sensitive_input=True,
        ),
        FieldSpec(
            1,
            "client.address",
            "Địa chỉ Khách hàng",
            "Địa chỉ trụ sở / liên hệ của Khách hàng?",
            "Tầng 5, Số ..., Đường ..., Phường ..., TP ...",
            sensitive_input=True,
        ),
        FieldSpec(
            1,
            "client.contactName",
            "Đầu mối nhận Báo giá phía Khách hàng",
            "Họ tên người phụ trách nhận báo giá phía Khách hàng?",
            "Nguyễn Văn Minh",
            sensitive_input=True,
        ),
        FieldSpec(
            1,
            "client.contactTitle",
            "Chức vụ Đầu mối Khách hàng",
            "Chức vụ / bộ phận của đầu mối phía Khách hàng?",
            "Giám đốc Công nghệ / Trưởng phòng Vận hành",
        ),
        FieldSpec(
            1,
            "client.phone",
            "Số điện thoại Khách hàng",
            "Số điện thoại liên hệ phía Khách hàng?",
            "024-xxxx-xxxx / 09xx-xxx-xxx",
            sensitive_input=True,
        ),
        FieldSpec(
            1,
            "client.email",
            "Email nhận Báo giá phía Khách hàng",
            "Địa chỉ email chính thức nhận báo giá của Khách hàng?",
            "duan@khachhang.vn",
            sensitive_input=True,
        ),
    ])

    # Vendor info (Round 1)
    specs.append(
        FieldSpec(
            1,
            "vendor.name",
            "Tên Đơn vị Phát triển (Bên phát hành Báo giá)",
            "Tên đầy đủ của đơn vị lập và phát hành Báo giá?",
            "Công ty TNHH Giải pháp Công nghệ Việt Tín",
            sensitive_input=True,
        )
    )
    if vendor_ent != "individual":
        specs.extend([
            FieldSpec(
                1,
                "vendor.taxOrBudgetCode",
                "Mã số thuế Đơn vị Phát triển",
                "Mã số doanh nghiệp / Mã số thuế của đơn vị phát hành Báo giá?",
                "010xxxxxxx",
                sensitive_input=True,
            ),
            FieldSpec(
                1,
                "vendor.representativeName",
                "Họ tên Người đại diện ký Báo giá",
                "Họ và tên Người đại diện có thẩm quyền ký duyệt Báo giá của Đơn vị phát triển?",
                "Phạm Hoàng Nam",
                sensitive_input=True,
            ),
            FieldSpec(
                1,
                "vendor.representativeTitle",
                "Chức vụ Người đại diện ký Báo giá",
                "Chức vụ của Người đại diện ký Báo giá?",
                "Giám đốc / Giám đốc Kinh doanh",
            ),
        ])
    specs.extend([
        FieldSpec(
            1,
            "vendor.address",
            "Địa chỉ Đơn vị Phát triển",
            "Địa chỉ trụ sở của Đơn vị phát hành Báo giá?",
            "Tầng 8, Số ..., Phố ..., Quận/TP ...",
            sensitive_input=True,
        ),
        FieldSpec(
            1,
            "vendor.phone",
            "Số điện thoại Đơn vị Phát triển",
            "Số điện thoại liên hệ chính thức của Đơn vị phát triển?",
            "024-xxxx-xxxx",
            sensitive_input=True,
        ),
        FieldSpec(
            1,
            "vendor.email",
            "Email Đơn vị Phát triển",
            "Email chính thức gửi báo giá của Đơn vị phát triển?",
            "sales@donviphattrien.vn",
            sensitive_input=True,
        ),
    ])

    # --- ROUND 2: Architecture, User Roles, WBS/PERT & Day Rates ---
    specs.extend([
        FieldSpec(
            2,
            "srs.objective",
            "Mục tiêu nghiệp vụ hệ thống",
            "Mục tiêu nghiệp vụ cốt lõi và phạm vi tổng quát của phần mềm là gì?",
            "Số hóa quy trình đặt hàng, điều phối kho đa chi nhánh và đối soát công nợ tự động",
        ),
        FieldSpec(
            2,
            "srs.architectureOverview",
            "Kiến trúc tổng thể & Mô hình triển khai",
            "Mô tả ngắn gọn kiến trúc hệ thống (VD: SPA Web + REST API + PostgreSQL/Redis, Docker + Nginx trên Datacenter Việt Nam)?",
            "Kiến trúc 03 tầng React SPA + Spring Boot REST API + PostgreSQL/Redis đóng gói Docker tại Datacenter Việt Nam",
        ),
        FieldSpec(
            2,
            "srs.platformTypes",
            "Nền tảng triển khai",
            "Phần mềm triển khai trên những nền tảng nào (Web Application, REST API, Mobile App iOS/Android...)?",
            "Web Application (Responsive), RESTful API Backend",
            kind="list",
        ),
        FieldSpec(
            2,
            "srs.techStack",
            "Ngăn xếp công nghệ (Tech Stack)",
            "Các công nghệ đề xuất sử dụng (Frontend, Backend, Database, DevOps/Deploy)?",
            "React + TypeScript, Spring Boot 3, PostgreSQL 16 + Redis, Docker + Nginx",
            kind="list",
        ),
        FieldSpec(
            2,
            "srs.userRoles",
            "Danh mục Vai trò Người dùng (User Roles / RBAC)",
            "Hệ thống phục vụ những nhóm vai trò người dùng nào và quyền chính của từng nhóm?",
            "Admin (Quản trị), Quản lý (Xem báo cáo/duyệt), Nhân viên vận hành, Kế toán, Đối tác",
            kind="list",
        ),
        FieldSpec(
            2,
            "srs.modules",
            "Cấu trúc WBS Phân hệ / Tính năng & Ước lượng PERT (O/M/P)",
            "Danh sách các phân hệ (Module), tính năng chi tiết và ước lượng 3 điểm PERT (optimisticDays, mostLikelyDays, pessimisticDays) cho từng tính năng?",
            "M1 Quản trị & Danh mục (15,5 ngày); M2 Nghiệp vụ lõi (25,5 ngày); M3 Báo cáo & API (14,0 ngày)",
            kind="list",
        ),
    ])

    if pricing_basis == "blended":
        specs.append(
            FieldSpec(
                2,
                "estimation.blendedDayRateVnd",
                "Đơn giá ngày công tổng hợp (VNĐ/man-day)",
                "Do chọn pricingBasis='blended', đơn giá ngày công bình quân áp dụng cho toàn dự án là bao nhiêu VNĐ/ngày?",
                "3250000",
                kind="pos_number",
                sensitive_input=True,
            )
        )
    else:
        specs.append(
            FieldSpec(
                2,
                "estimation.roleAllocation",
                "Tỷ trọng & Đơn giá ngày công theo Vai trò (tổng = 100%)",
                "Xác nhận tỷ trọng (%) và đơn giá ngày công (VNĐ/ngày) cho từng vai trò (BA/UI, FE, BE, QA, PM/DevOps)?",
                "BA/UI 15% (3tr), FE 25% (3,2tr), BE 35% (3,6tr), QA 15% (2,6tr), PM/DevOps 10% (3,5tr)",
                kind="list",
                sensitive_input=True,
            )
        )

    specs.append(
        FieldSpec(
            2,
            "estimation.contingencyPercent",
            "Tỷ lệ Dự phòng rủi ro (Contingency Buffer %)",
            "Mức dự phòng rủi ro áp dụng là bao nhiêu % (khuyến nghị 10%–25% tùy độ phức tạp)?",
            "15",
            kind="number",
        )
    )

    # --- ROUND 3: Infrastructure VAT Separation & Exclusions ---
    specs.append(
        FieldSpec(
            3,
            "srs.exclusions",
            "Danh mục Hạng mục Loại trừ khỏi Báo giá",
            "Liệt kê rõ các hạng mục KHÔNG nằm trong báo giá (VD: App Mobile Giai đoạn 2, chuyển đổi dữ liệu cũ, phí SMS/SMTP bên thứ ba, gia hạn VPS năm 2)?",
            "App Mobile Giai đoạn 2; làm sạch/nhập liệu dữ liệu cũ; phí SMS/SMTP bên thứ ba; gia hạn hạ tầng năm thứ 2",
            kind="list",
        )
    )

    # --- ROUND 4: NFR, Acceptance & Data Compliance 2026 ---
    specs.append(
        FieldSpec(
            4,
            "srs.nonFunctionalRequirements",
            "Yêu cầu Phi chức năng (Hiệu năng CCU, Bảo mật, Sao lưu)",
            "Xác nhận mục tiêu hiệu năng (số người dùng đồng thời CCU, thời gian phản hồi), tương thích trình duyệt, bảo mật RBAC/Audit Log và sao lưu RPO/RTO?",
            "Đáp ứng >= 120 CCU, phản hồi < 2s màn hình danh sách, HTTPS/TLS, RBAC + Audit Log, backup hằng ngày",
            kind="list",
        )
    )
    if uses_pii:
        specs.append(
            FieldSpec(
                4,
                "srs.dataAndCompliance.basicPersonalDataCategories",
                "Danh mục Dữ liệu cá nhân cơ bản (Điều 3 NĐ 356/2025)",
                "Hệ thống dự kiến xử lý những nhóm dữ liệu cá nhân cơ bản nào (Họ tên, SĐT, Email, Địa chỉ, Tài khoản...)?",
                "Họ tên, SĐT, Email, Địa chỉ giao nhận, Tài khoản đăng nhập (Điều 3 NĐ 356/2025)",
                kind="list",
            )
        )
        if residency == "cross_border_approved":
            specs.extend([
                FieldSpec(
                    4,
                    "srs.dataAndCompliance.crossBorderCountries",
                    "Quốc gia đặt máy chủ / dịch vụ nước ngoài",
                    "Do dữ liệu dự kiến chuyển xuyên biên giới, liệt kê các quốc gia tiếp nhận (VD: Singapore, Hoa Kỳ)?",
                    "Singapore, Hoa Kỳ",
                    kind="list",
                ),
                FieldSpec(
                    4,
                    "srs.dataAndCompliance.crossBorderServices",
                    "Dịch vụ Cloud / API nước ngoài sử dụng",
                    "Liệt kê các dịch vụ nước ngoài xử lý DLCN (lưu ý nghĩa vụ lập DTIA nộp Cục A05 trong 60 ngày theo Điều 20 Luật 91/2025)?",
                    "AWS Singapore (ap-southeast-1), SendGrid Email API",
                    kind="list",
                ),
            ])
    if einvoice:
        specs.append(
            FieldSpec(
                4,
                "srs.dataAndCompliance.eInvoiceOrETransactionNote",
                "Yêu cầu tuân thủ Giao dịch điện tử / Hóa đơn điện tử",
                "Mô tả yêu cầu lưu vết chứng từ điện tử hoặc cổng HĐĐT tích hợp (Luật 20/2023, NĐ 23/2025, NĐ 70/2025, TT 32/2025/TT-BTC)?",
                "Đảm bảo toàn vẹn chứng từ điện tử theo Luật 20/2023 & NĐ 23/2025; tích hợp API HĐĐT chuẩn TT 32/2025",
            )
        )

    # --- ROUND 5: Schedule, Payment, Warranty & Contract Handoff ---
    specs.extend([
        FieldSpec(
            5,
            "scheduleAndPayment.totalDurationText",
            "Tổng thời gian triển khai dự kiến",
            "Tổng thời gian thực hiện dự kiến là bao nhiêu tuần / tháng?",
            "12 (mười hai) tuần",
        ),
        FieldSpec(
            5,
            "scheduleAndPayment.deliveryLocation",
            "Địa điểm triển khai & bàn giao",
            "Địa điểm bàn giao, đào tạo và triển khai hệ thống?",
            "Trụ sở Khách hàng và trực tuyến trên môi trường Production",
        ),
        FieldSpec(
            5,
            "scheduleAndPayment.milestones",
            "Kế hoạch Tiến độ theo Chặng (tổng tỷ trọng = 100%)",
            "Chia các chặng triển khai (phase, period, workSummary, deliverables, weightPercent sao cho tổng = 100%)?",
            "Chặng 1 SRS (15%), Chặng 2 M1 (25%), Chặng 3 M2 (30%), Chặng 4 M3+UAT (20%), Chặng 5 Go-live (10%)",
            kind="list",
        ),
        FieldSpec(
            5,
            "scheduleAndPayment.installments",
            "Lịch Thanh toán đề xuất (tổng = 100%)",
            "Chia các đợt thanh toán (VD: 30% ký HĐ — 30% Demo — 30% UAT — 10% Go-live; tổng = 100%)?",
            "Đợt 1: 30% (5 ngày LV); Đợt 2: 30%; Đợt 3: 30%; Đợt 4: 10% (7 ngày LV)",
            kind="list",
            sensitive_input=True,
        ),
        FieldSpec(
            5,
            "scheduleAndPayment.warrantyMonths",
            "Thời gian bảo hành miễn phí (tháng)",
            "Thời hạn bảo hành lỗi kỹ thuật miễn phí sau Go-live (thường 06 hoặc 12 tháng)?",
            "6",
            kind="pos_number",
        ),
    ])

    if forum == "viac":
        specs.append(
            FieldSpec(
                5,
                "contractHandoff.viacPlaceAndLanguage",
                "Cấu hình Trọng tài VIAC (khi chuyển sang Hợp đồng)",
                "Địa điểm trọng tài (Hà Nội/TP.HCM), ngôn ngữ tố tụng và số Trọng tài viên VIAC dự kiến?",
                "Địa điểm tại Thành phố Hà Nội; ngôn ngữ tiếng Việt; Hội đồng Trọng tài gồm 03 Trọng tài viên",
            )
        )
    else:
        specs.append(
            FieldSpec(
                5,
                "contractHandoff.courtLocation",
                "Địa phương Tòa án có thẩm quyền (khi chuyển sang Hợp đồng)",
                "Tòa án nhân dân có thẩm quyền tại tỉnh/thành phố nào nếu phát sinh tranh chấp?",
                "Thành phố Hà Nội",
            )
        )

    return specs


def analyze_profile(profile: dict[str, Any]) -> dict[str, Any]:
    specs = collect_dynamic_specs(profile)
    missing_by_round: dict[int, list[dict[str, Any]]] = {}
    total = len(specs)
    missing_count = 0

    for sp in specs:
        val = get_by_path(profile, sp.path)
        if is_missing(sp, val):
            missing_count += 1
            missing_by_round.setdefault(sp.round_no, []).append({
                "path": sp.path,
                "labelVi": sp.label_vi,
                "questionVi": sp.question_vi,
                "example": sp.example,
                "kind": sp.kind,
                "sensitiveInput": sp.sensitive_input,
                "currentValue": val,
            })

    completed = total - missing_count
    rounds = []
    for rno in sorted(ROUND_TITLES):
        items = missing_by_round.get(rno, [])
        rounds.append({
            "round": rno,
            "title": ROUND_TITLES[rno],
            "missingCount": len(items),
            "items": items,
        })

    meta = profile.get("proposalMeta") or {}
    est = profile.get("estimation") or {}
    srs = profile.get("srs") or {}
    data_comp = srs.get("dataAndCompliance") or {}
    handoff = profile.get("contractHandoff") or {}

    raw_blob = json.dumps(profile, ensure_ascii=False)
    has_sample_domains = bool(SAMPLE_DOMAIN_RE.search(raw_blob))

    return {
        "totalCheckedFields": total,
        "completedFields": completed,
        "missingFields": missing_count,
        "isComplete": missing_count == 0,
        "hasSampleDomains": has_sample_domains,
        "activeBranches": {
            "pricingModel": meta.get("pricingModel", "fixed_price"),
            "pricingBasis": est.get("pricingBasis", "role_rates"),
            "usesPersonalData": bool(data_comp.get("usesPersonalData", True)),
            "dataResidency": data_comp.get("dataResidency", "vietnam_only"),
            "governingRegime": handoff.get("governingRegime", "commercial"),
            "disputeForum": handoff.get("disputeForum", "court"),
        },
        "rounds": rounds,
    }


def render_manual_checklist_md(profile_path: Path, analysis: dict[str, Any]) -> str:
    br = analysis["activeBranches"]
    lines = [
        "# Phiếu Tổng hợp Các Mục Cần Tự Điền Thủ công (Option 1 — Báo giá & SRS Sơ bộ)",
        "",
        f"- **Tệp cấu hình:** `{profile_path}`",
        f"- **Tiến độ hiện tại:** Đã có `{analysis['completedFields']}/{analysis['totalCheckedFields']}` mục · Còn **`{analysis['missingFields']}` mục cần tự điền**.",
        (
            f"- **Nhánh cấu hình:** Giá=`{br['pricingModel']}` | Đơn giá=`{br['pricingBasis']}` | "
            f"Lưu trữ=`{br['dataResidency']}` | Chế độ HĐ=`{br['governingRegime']}` | Tài phán=`{br['disputeForum']}`."
        ),
        "",
        "> **Hướng dẫn hoàn thiện bảo mật tuyệt đối (không cần dán thông tin khách hàng/đơn giá vào chat AI):**",
        "> 1. Mở tệp proposal-profile.json ngay trên máy và điền các khóa liệt kê bên dưới (hoặc điền trực tiếp vào các ô tô vàng trong tệp Word .docx dự thảo).",
        "> 2. Chạy lại script render_proposal.py với chế độ format both và tham số export-contract-draft để xuất HTML A4, Word .docx và dự thảo hợp đồng.",
        "> 3. Chạy script validate_proposal.py để kiểm định đạt PASS (0 FAIL) trước khi gửi khách hàng.",
        "",
    ]

    if analysis["isComplete"]:
        lines.append(
            "**Hoàn tất!** Không còn trường bắt buộc nào bỏ trống trong `proposal-profile.json`. Hãy chạy `render_proposal.py` và `validate_proposal.py`."
        )
        return "\n".join(lines) + "\n"

    for rnd in analysis["rounds"]:
        if not rnd["items"]:
            continue
        lines.append(f"## {rnd['title']} ({rnd['missingCount']} mục còn trống)")
        lines.append("")
        lines.append("| # | Mục cần điền | Khóa trong `proposal-profile.json` | Gợi ý / Ví dụ định dạng | Nhạy cảm? |")
        lines.append("|---:|---|---|---|---|")
        for idx, item in enumerate(rnd["items"], start=1):
            badge = "Nhạy cảm (điền offline)" if item["sensitiveInput"] else "Thông thường"
            lines.append(
                f"| {idx} | **{item['labelVi']}** | `{item['path']}` | {item['example']} | {badge} |"
            )
        lines.append("")

    return "\n".join(lines) + "\n"


def render_next_round_md(
    analysis: dict[str, Any],
    target_round: int | None,
    batch_size: int,
) -> str:
    if analysis["isComplete"]:
        return (
            f"# Hoàn tất Phỏng vấn ({analysis['completedFields']}/{analysis['totalCheckedFields']} mục)\n\n"
            "Không còn trường bắt buộc nào bị bỏ trống trong proposal-profile.json. "
            "Bước tiếp theo: chạy render_proposal.py để xuất HTML A4, Word .docx, dự thảo hợp đồng "
            "và chạy validate_proposal.py để thẩm định.\n"
        )

    chosen = None
    for rnd in analysis["rounds"]:
        if target_round is not None and rnd["round"] != target_round:
            continue
        if rnd["items"]:
            chosen = rnd
            break

    if chosen is None:
        return f"Vòng {target_round} đã hoàn thành (0 mục còn trống).\n"

    batch = chosen["items"][:batch_size]
    remaining_in_round = len(chosen["items"]) - len(batch)
    suffix = (
        f" *(còn {remaining_in_round} mục nữa trong vòng này sau lượt này)*."
        if remaining_in_round > 0
        else " *(hết vòng này)*."
    )
    lines = [
        f"# {chosen['title']}",
        "",
        f"- **Tiến độ tổng thể:** `{analysis['completedFields']}/{analysis['totalCheckedFields']}` mục đã điền (còn `{analysis['missingFields']}` mục).",
        f"- **Lượt hỏi hiện tại:** `{len(batch)}` câu ngắn{suffix}",
        "",
        '> *Ghi chú: Với mọi thông tin nhạy cảm (tên khách hàng, MST, SĐT/email, đơn giá ngày công...), bạn luôn có thể trả lời "để trống" để tự điền offline trên máy sau.*',
        "",
    ]
    for idx, item in enumerate(batch, start=1):
        lines.append(f"{idx}. **{item['labelVi']}** (`{item['path']}`)")
        lines.append(f"   - Câu hỏi: {item['questionVi']}")
        lines.append(f"   - Ví dụ: `{item['example']}`")
    return "\n".join(lines) + "\n"


def render_status_md(analysis: dict[str, Any]) -> str:
    br = analysis["activeBranches"]
    lines = [
        "# Trạng thái Hoàn thiện Hồ sơ Báo giá & SRS (`proposal-profile.json`)",
        "",
        f"- **Tiến độ:** `{analysis['completedFields']}/{analysis['totalCheckedFields']}` mục hoàn thành · Còn **`{analysis['missingFields']}`** mục trống.",
        (
            f"- **Nhánh đang kích hoạt:** Giá=`{br['pricingModel']}` | Đơn giá=`{br['pricingBasis']}` | "
            f"Dữ liệu=`{br['dataResidency']}` | Chế độ HĐ=`{br['governingRegime']}` | Tài phán=`{br['disputeForum']}`."
        ),
        "",
        "| Vòng | Nội dung | Còn trống |",
        "|---:|---|---:|",
    ]
    for rnd in analysis["rounds"]:
        lines.append(f"| {rnd['round']} | {rnd['title']} | {rnd['missingCount']} |")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Support Option 1 (manual checklist), Option 2 (5-round interview), and status check for proposal-profile.json."
    )
    parser.add_argument("--profile", required=True, help="Path to proposal-profile.json")
    parser.add_argument(
        "--mode",
        choices=["manual-checklist", "next-round", "status"],
        default="next-round",
        help="manual-checklist (Option 1), next-round (Option 2, default), or status",
    )
    parser.add_argument(
        "--round",
        type=int,
        dest="target_round",
        help="Optional specific round (1-5) for next-round mode",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=5,
        help="Max questions per interview turn (default: 5)",
    )
    parser.add_argument("--out", help="Write Markdown output to file")
    parser.add_argument("--json", dest="json_out", help="Write structured JSON analysis to file")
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

    analysis = analyze_profile(profile)
    if args.mode == "manual-checklist":
        md = render_manual_checklist_md(profile_path, analysis)
    elif args.mode == "status":
        md = render_status_md(analysis)
    else:
        md = render_next_round_md(analysis, args.target_round, max(1, args.batch_size))

    if args.out:
        out_path = Path(args.out).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(md, encoding="utf-8")
        print(f"[OK] Wrote {args.mode} output to {out_path}")
    else:
        print(md)

    if args.json_out:
        json_path = Path(args.json_out).resolve()
        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(
            json.dumps(analysis, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"[OK] Wrote JSON analysis to {json_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
