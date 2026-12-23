#!/usr/bin/env python3
"""
Dual-mode field collection wizard for Vietnamese Software Development Contracts
(`contract-profile.json`, schema v2026.1):

  - Option 1 (--mode manual-checklist): Export a clean Vietnamese Markdown
    worksheet listing EVERY remaining unfilled field so the user can fill
    sensitive party/commercial data offline without pasting it into chat.
  - Option 2 (--mode next-round [--round N] [--batch-size 5]): Return ONLY
    the next concise interview round (3–5 Vietnamese questions with examples &
    dynamic branching) until 0 required fields remain.
  - Status (--mode status): Concise progress & active legal-branch summary.

Dynamic branching covers:
  - governingRegime (commercial | civil | public_budget)
  - pricingModel (fixed_price | tm_with_cap)
  - partyA / partyB entityType (enterprise | public_agency | household | individual)
  - dataAndSecurity.usesPersonalData & dataResidency (vietnam_only | cross_border_approved)
  - dataAndSecurity.eInvoiceOrETransactionCompliance
  - disputeResolution.forum (court | viac)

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
SAMPLE_DOMAIN_RE = re.compile(r"(?:@|https?://)(?:www\.)?[a-z0-9.-]*example\.(?:vn|com)\b", re.IGNORECASE)

ROUND_TITLES = {
    1: "Vòng 1/6 — Khung pháp lý, Loại hợp đồng & Thông tin chung",
    2: "Vòng 2/6 — Thông tin Pháp lý của Bên A (Đặt hàng) & Bên B (Phát triển)",
    3: "Vòng 3/6 — Phạm vi Kỹ thuật, Phân hệ, Hạ tầng & Bảng giá Bóc tách VAT",
    4: "Vòng 4/6 — Tiến độ Triển khai, Kiểm thử Nghiệm thu (UAT) & Đợt Thanh toán",
    5: "Vòng 5/6 — Sở hữu trí tuệ, OSS/AI, Bảo mật, Dữ liệu cá nhân & An ninh mạng",
    6: "Vòng 6/6 — Bảo hành/SLA, Change Request, Chế tài & Giải quyết Tranh chấp",
}


@dataclass(frozen=True)
class FieldSpec:
    round_no: int
    path: str
    label_vi: str
    question_vi: str
    example: str
    kind: str = "string"  # string | date | number | pos_number | list | bool_true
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
    if spec.kind == "bool_true":
        return value is not True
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
        return not (isinstance(value, str) and bool(re.match(r"^\d{4}-\d{2}-\d{2}$", value.strip())))
    if spec.kind == "list":
        if not isinstance(value, list) or len(value) == 0:
            return True
        blob = json.dumps(value, ensure_ascii=False)
        return bool(PLACEHOLDER_RE.search(blob))
    # string
    if not isinstance(value, str) or not value.strip():
        return True
    if PLACEHOLDER_RE.search(value):
        return True
    return False


def build_party_specs(party_key: str, role_label: str, entity_type: str) -> list[FieldSpec]:
    is_ind = entity_type == "individual"
    is_pub = entity_type == "public_agency"
    specs: list[FieldSpec] = [
        FieldSpec(
            2, f"{party_key}.name",
            f"Tên đầy đủ {role_label}",
            f"Tên đầy đủ của {role_label} ghi chính xác theo {'CCCD/Hộ chiếu' if is_ind else ('Quyết định thành lập' if is_pub else 'GCNĐKDN')}?",
            "Nguyễn Văn A" if is_ind else "Công ty TNHH Công nghệ Sao Việt",
            sensitive_input=True,
        ),
    ]
    if is_ind:
        specs.extend([
            FieldSpec(
                2, f"{party_key}.businessLicenseOrIdNo",
                f"Số CCCD / Hộ chiếu {role_label}",
                f"Số Căn cước công dân (12 số) hoặc Hộ chiếu của {role_label}?",
                "001090xxxxxx",
                sensitive_input=True,
            ),
            FieldSpec(
                2, f"{party_key}.idIssueDate",
                f"Ngày cấp CCCD {role_label}",
                f"Ngày cấp CCCD/Hộ chiếu của {role_label} (YYYY-MM-DD)?",
                "2022-05-10",
                kind="date",
                sensitive_input=True,
            ),
            FieldSpec(
                2, f"{party_key}.idIssuePlace",
                f"Nơi cấp CCCD {role_label}",
                f"Cơ quan cấp CCCD/Hộ chiếu của {role_label}?",
                "Cục Cảnh sát QLHC về TTXH",
            ),
        ])
    else:
        code_lbl = "Mã ĐVQHNS / Mã số thuế" if is_pub else "Mã số doanh nghiệp / Mã số thuế"
        specs.extend([
            FieldSpec(
                2, f"{party_key}.taxOrBudgetCode",
                f"{code_lbl} {role_label}",
                f"{code_lbl} của {role_label} là gì?",
                "010xxxxxxx",
                sensitive_input=True,
            ),
            FieldSpec(
                2, f"{party_key}.representativeName",
                f"Họ tên Người đại diện ký {role_label}",
                f"Họ và tên đầy đủ của Người đại diện ký Hợp đồng bên {role_label} (nếu ký theo ủy quyền nhớ bổ sung `{party_key}.authorizationRef`)?",
                "Nguyễn Minh Quân",
                sensitive_input=True,
            ),
            FieldSpec(
                2, f"{party_key}.representativeTitle",
                f"Chức vụ Người đại diện {role_label}",
                f"Chức vụ của Người đại diện ký Hợp đồng bên {role_label}?",
                "Giám đốc / Tổng Giám đốc / Phó Giám đốc (theo GUQ)",
            ),
        ])

    specs.extend([
        FieldSpec(
            2, f"{party_key}.address",
            f"Địa chỉ {'thường trú/liên hệ' if is_ind else 'trụ sở chính'} {role_label}",
            f"Địa chỉ {'thường trú/liên hệ' if is_ind else 'trụ sở chính'} của {role_label}?",
            "Số ..., Đường ..., Phường ..., Quận/TP ...",
            sensitive_input=True,
        ),
        FieldSpec(
            2, f"{party_key}.phone",
            f"Số điện thoại {role_label}",
            f"Số điện thoại liên hệ chính thức của {role_label}?",
            "024-xxxx-xxxx / 09xx-xxx-xxx",
            sensitive_input=True,
        ),
        FieldSpec(
            2, f"{party_key}.email",
            f"Email chính thức {role_label}",
            f"Email chính thức của {role_label} (cũng là kênh gửi thông báo điện tử có giá trị pháp lý theo Luật GDĐT 20/2023)?",
            "hopdong@congty.vn",
            sensitive_input=True,
        ),
        FieldSpec(
            2, f"{party_key}.bankAccountNo",
            f"Số tài khoản ngân hàng {'/ Kho bạc ' if is_pub else ''}{role_label}",
            f"Số tài khoản ngân hàng {'(hoặc Kho bạc Nhà nước) ' if is_pub else ''}của {role_label}?",
            "102000xxxxxx",
            sensitive_input=True,
        ),
        FieldSpec(
            2, f"{party_key}.bankName",
            f"Tên Ngân hàng & Chi nhánh {role_label}",
            f"Tên ngân hàng và chi nhánh mở tài khoản của {role_label}?",
            "Vietcombank — Chi nhánh Sở Giao dịch",
            sensitive_input=True,
        ),
    ])
    return specs


def collect_dynamic_specs(profile: dict[str, Any]) -> list[FieldSpec]:
    meta = profile.get("contractMeta") or {}
    party_a = profile.get("partyA") or {}
    party_b = profile.get("partyB") or {}
    data_sec = profile.get("dataAndSecurity") or {}
    dispute = profile.get("disputeResolution") or {}

    regime = str(meta.get("governingRegime") or "commercial").lower()
    pricing_model = str(meta.get("pricingModel") or "fixed_price").lower()
    ent_a = str(party_a.get("entityType") or "enterprise").lower()
    ent_b = str(party_b.get("entityType") or "enterprise").lower()
    uses_pii = bool(data_sec.get("usesPersonalData", True))
    residency = str(data_sec.get("dataResidency") or "vietnam_only").lower()
    einvoice = bool(data_sec.get("eInvoiceOrETransactionCompliance", False))
    forum = str(dispute.get("forum") or "court").lower()

    specs: list[FieldSpec] = [
        # --- ROUND 1: Contract Meta & Legal Regime ---
        FieldSpec(
            1, "contractMeta.contractNo",
            "Số ký hiệu Hợp đồng",
            "Số ký hiệu Hợp đồng theo sổ văn thư hai Bên là gì?",
            "01/2026/HĐPTPM-AB",
        ),
        FieldSpec(
            1, "contractMeta.projectName",
            "Tên Dự án / Hệ thống Phần mềm",
            "Tên chính thức của hệ thống phần mềm sẽ phát triển là gì?",
            "Hệ thống Quản lý Kho vận và Đại lý (DMS Portal)",
        ),
        FieldSpec(
            1, "contractMeta.projectPhase",
            "Giai đoạn dự án",
            "Hợp đồng này triển khai toàn bộ dự án hay Giai đoạn cụ thể nào?",
            "Giai đoạn 1 — Hệ thống Web Quản trị & API",
        ),
        FieldSpec(
            1, "contractMeta.signingDate",
            "Ngày ký Hợp đồng",
            "Ngày dự kiến ký Hợp đồng (YYYY-MM-DD)?",
            "2026-10-01",
            kind="date",
        ),
        FieldSpec(
            1, "contractMeta.signingCity",
            "Tỉnh / Thành phố ký Hợp đồng",
            "Địa danh tỉnh/thành phố ghi tại phần mở đầu Hợp đồng?",
            "Thành phố Hà Nội",
        ),
        FieldSpec(
            1, "contractMeta.basedOnProposalRef",
            "Căn cứ Báo giá / Đề xuất kỹ thuật",
            "Số, ngày của Bảng báo giá / Đề xuất kỹ thuật (hoặc Quyết định phê duyệt KQLCNT nếu vốn NSNN) làm căn cứ ký Hợp đồng?",
            "Bảng báo giá số BG-2026/15 ngày 20/09/2026" if regime != "public_budget" else "Quyết định phê duyệt KQLCNT số .../QĐ-... ngày ...",
        ),
    ]

    if pricing_model == "tm_with_cap":
        specs.append(FieldSpec(
            1, "contractMeta.tmMonthlyRateCapNote",
            "Đơn giá ngày công (Rate Card) & Trần ngân sách (T&M)",
            "Do áp dụng mô hình Time & Material có trần (tm_with_cap), vui lòng nêu đơn giá ngày công/giờ công theo vai trò và quy định ngưỡng cảnh báo ngân sách (VD: 80% trần)?",
            "Tech Lead 4.500.000 VNĐ/ngày; Senior 3.500.000 VNĐ/ngày; QA 2.200.000 VNĐ/ngày; cảnh báo khi đạt 80% trần ngân sách",
        ))

    # --- ROUND 2: Party A & Party B ---
    specs.extend(build_party_specs("partyA", "Bên A (Khách hàng)", ent_a))
    specs.extend(build_party_specs("partyB", "Bên B (Đơn vị phát triển)", ent_b))

    # --- ROUND 3: Technical Scope, Modules, Infra & VAT ---
    specs.extend([
        FieldSpec(
            3, "scope.objective",
            "Mục tiêu nghiệp vụ hệ thống",
            "Mô tả ngắn gọn mục tiêu nghiệp vụ cốt lõi của Phần mềm (để ghi tại Phụ lục A — SRS)?",
            "Số hóa quy trình quản lý đơn hàng, tồn kho và báo cáo doanh thu theo thời gian thực",
        ),
        FieldSpec(
            3, "scope.platformTypes",
            "Loại nền tảng triển khai",
            "Phần mềm gồm những nền tảng nào (Web Application, REST API, Mobile App iOS/Android, Desktop...)?",
            "Web Application, REST API Backend",
            kind="list",
        ),
        FieldSpec(
            3, "scope.techStack",
            "Ngăn xếp công nghệ (Tech Stack)",
            "Các công nghệ chính dự kiến sử dụng (Frontend, Backend, Database, Deploy)?",
            "React + TypeScript, Spring Boot, PostgreSQL, Docker/Nginx",
            kind="list",
        ),
        FieldSpec(
            3, "scope.modules",
            "Danh mục Phân hệ (Modules) & Đơn giá phần mềm",
            "Liệt kê các phân hệ (Module), nhóm tính năng chính và thành tiền chưa thuế (VNĐ) cho từng phân hệ (lưu ý: Phần mềm thuộc diện không chịu thuế GTGT theo K21 Đ5 Luật 48/2024)?",
            "Module 1: Quản trị & Phân quyền (50.000.000); Module 2: Nghiệp vụ chính (80.000.000)",
            kind="list",
            sensitive_input=True,
        ),
        FieldSpec(
            3, "scope.exclusions",
            "Danh mục Hạng mục Loại trừ",
            "Các hạng mục nào KHÔNG thuộc phạm vi Hợp đồng này (VD: App Mobile Giai đoạn 2, phí SMS/Email bên thứ ba, gia hạn VPS từ năm 2)?",
            "App Mobile Giai đoạn 2; phí dịch vụ bên thứ ba; gia hạn tên miền/VPS từ năm thứ 2",
            kind="list",
        ),
        FieldSpec(
            3, "scope.nonFunctionalRequirements",
            "Yêu cầu Phi chức năng (Hiệu năng / Bảo mật)",
            "Xác nhận yêu cầu hiệu năng (số người dùng đồng thời CCU, thời gian phản hồi), tương thích trình duyệt và sao lưu?",
            "Đáp ứng tối thiểu 100 CCU, phản hồi < 3 giây, HTTPS/TLS, backup hằng ngày",
            kind="list",
        ),
    ])

    # --- ROUND 4: Schedule, UAT & Payment Installments ---
    specs.extend([
        FieldSpec(
            4, "scheduleAndAcceptance.totalDurationText",
            "Tổng thời gian triển khai",
            "Tổng thời gian thực hiện dự kiến là bao nhiêu tuần / tháng?",
            "12 (mười hai) tuần",
        ),
        FieldSpec(
            4, "scheduleAndAcceptance.deliveryLocation",
            "Địa điểm triển khai & bàn giao",
            "Địa điểm bàn giao, đào tạo và triển khai hệ thống?",
            "Trụ sở Bên A tại Hà Nội và trực tuyến trên môi trường Production",
        ),
        FieldSpec(
            4, "scheduleAndAcceptance.milestones",
            "Bảng Tiến độ chi tiết (tổng tỷ trọng = 100%)",
            "Chia các chặng triển khai (Giai đoạn, Tuần, Công việc, Deliverable, Tỷ trọng % sao cho tổng = 100%)?",
            "Chặng 1 SRS (15%), Chặng 2-3 Dev (55%), Chặng 4 UAT (20%), Chặng 5 Go-live (10%)",
            kind="list",
        ),
        FieldSpec(
            4, "pricingAndPayment.installments",
            "Kế hoạch Thanh toán theo đợt (tổng = 100%)",
            "Chia các đợt thanh toán (VD: 30% ký HĐ — 30% Demo — 30% UAT — 10% Go-live; tổng = 100%) và số ngày làm việc thanh toán mỗi đợt?",
            "Đợt 1: 30% (5 ngày LV); Đợt 2: 30% (5 ngày LV); Đợt 3: 30% (5 ngày LV); Đợt 4: 10% (7 ngày LV)",
            kind="list",
            sensitive_input=True,
        ),
    ])

    # --- ROUND 5: IP, OSS/AI, Confidentiality, Personal Data & Security ---
    if uses_pii:
        specs.append(FieldSpec(
            5, "dataAndSecurity.basicPersonalDataCategories",
            "Danh mục Dữ liệu cá nhân cơ bản (Điều 3 NĐ 356/2025)",
            "Phần mềm có xử lý những nhóm dữ liệu cá nhân cơ bản nào (Họ tên, SĐT, Email, Địa chỉ, Tài khoản...)?",
            "Họ tên, SĐT, Email, Địa chỉ, Tài khoản đăng nhập (Điều 3 NĐ 356/2025)",
            kind="list",
        ))
        specs.append(FieldSpec(
            5, "dataAndSecurity.incidentNotifyHoursBToA",
            "Hạn Bên B báo sự cố DLCN cho Bên A (giờ)",
            "Bên B phải thông báo sự cố lộ lọt DLCN cho Bên A tối đa trong bao nhiêu giờ (bắt buộc < 72 giờ, khuyến nghị 24 giờ để kịp nộp Mẫu 08 Cục A05)?",
            "24",
            kind="pos_number",
        ))
        if residency == "cross_border_approved":
            specs.extend([
                FieldSpec(
                    5, "dataAndSecurity.crossBorderDetails.recipientCountries",
                    "Quốc gia tiếp nhận DLCN xuyên biên giới",
                    "Dữ liệu cá nhân dự kiến lưu trữ / xử lý tại quốc gia nào (VD: Singapore, Hoa Kỳ)?",
                    "Singapore, Hoa Kỳ",
                    kind="list",
                ),
                FieldSpec(
                    5, "dataAndSecurity.crossBorderDetails.services",
                    "Dịch vụ Cloud / SaaS nước ngoài sử dụng",
                    "Liệt kê các dịch vụ nước ngoài được Bên A chấp thuận (VD: AWS Singapore ap-southeast-1, Firebase FCM...)?",
                    "AWS Singapore (ap-southeast-1), SendGrid SMTP",
                    kind="list",
                ),
                FieldSpec(
                    5, "dataAndSecurity.crossBorderDetails.dtiaResponsibility",
                    "Phân định trách nhiệm lập Hồ sơ DTIA (Điều 20 Luật 91)",
                    "Bên nào chịu trách nhiệm lập & nộp Hồ sơ DTIA (Mẫu 01a + Mẫu 09) tới Cục A05 trong 60 ngày, và Bên còn lại phối hợp thế nào?",
                    "Bên A (Bên kiểm soát) lập & nộp DTIA trong 60 ngày; Bên B cung cấp tài liệu kỹ thuật & DPA trong 05 ngày làm việc",
                ),
                FieldSpec(
                    5, "dataAndSecurity.crossBorderDetails.recipientLawSafeguards",
                    "Biện pháp bảo vệ tương đương tại nước tiếp nhận",
                    "Tóm tắt biện pháp kỹ thuật/pháp lý bảo vệ dữ liệu khi chuyển xuyên biên giới (VD: AWS DPA, mã hóa TLS 1.3 & AES-256, ISO 27001)?",
                    "Áp dụng DPA chuẩn đủ 07 nội dung K1 Điều 7 & Điều 17 NĐ 356, mã hóa TLS 1.3 & AES-256",
                ),
            ])

    if einvoice:
        specs.append(FieldSpec(
            5, "dataAndSecurity.eInvoiceOrETransactionNote",
            "Yêu cầu tuân thủ Giao dịch điện tử / Hóa đơn điện tử",
            "Nêu rõ phạm vi chứng từ điện tử hoặc cổng HĐĐT tích hợp (VD: Viettel/MISA/FAST theo NĐ 123/2020, NĐ 70/2025 & TT 32/2025/TT-BTC)?",
            "Tích hợp API cổng HĐĐT chuẩn NĐ 70/2025 & TT 32/2025/TT-BTC; lưu vết chứng từ điện tử toàn vẹn theo Luật 20/2023",
        ))

    # --- ROUND 6: Warranty/SLA, Liability & Dispute Resolution ---
    specs.extend([
        FieldSpec(
            6, "warrantyAndMaintenance.warrantyMonths",
            "Thời gian bảo hành miễn phí (tháng)",
            "Thời hạn bảo hành lỗi kỹ thuật miễn phí sau Go-live là bao nhiêu tháng (thường 06 hoặc 12 tháng)?",
            "6",
            kind="pos_number",
        ),
        FieldSpec(
            6, "changeRequestAndLiability.maxPenaltyCapPercent",
            "Trần phạt vi phạm (%)",
            f"Mức trần phạt vi phạm là bao nhiêu % ({'tối đa 8% theo Điều 301 Luật Thương mại 2005' if regime == 'commercial' else 'thường 8%–12% theo thỏa thuận'})?",
            "8",
            kind="pos_number",
        ),
    ])

    if forum == "viac":
        specs.append(FieldSpec(
            6, "disputeResolution.viacPlaceAndLanguage",
            "Địa điểm, ngôn ngữ & số Trọng tài viên VIAC",
            "Do chọn Trọng tài VIAC, vui lòng chốt địa điểm giải quyết (Hà Nội / TP.HCM), ngôn ngữ tố tụng (tiếng Việt) và số Trọng tài viên (01 hoặc 03)?",
            "Địa điểm tại Thành phố Hà Nội; ngôn ngữ tiếng Việt; Hội đồng Trọng tài gồm 03 (ba) Trọng tài viên",
        ))
    else:
        specs.append(FieldSpec(
            6, "disputeResolution.courtLocation",
            "Địa phương Tòa án nhân dân có thẩm quyền",
            "Tòa án nhân dân có thẩm quyền tại tỉnh/thành phố nào sẽ giải quyết tranh chấp?",
            "Thành phố Hà Nội",
        ))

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

    meta = profile.get("contractMeta") or {}
    party_a = profile.get("partyA") or {}
    party_b = profile.get("partyB") or {}
    data_sec = profile.get("dataAndSecurity") or {}
    dispute = profile.get("disputeResolution") or {}

    raw_blob = json.dumps(profile, ensure_ascii=False)
    has_sample_domains = bool(SAMPLE_DOMAIN_RE.search(raw_blob))

    return {
        "totalCheckedFields": total,
        "completedFields": completed,
        "missingFields": missing_count,
        "isComplete": missing_count == 0,
        "hasSampleDomains": has_sample_domains,
        "activeBranches": {
            "governingRegime": meta.get("governingRegime", "commercial"),
            "pricingModel": meta.get("pricingModel", "fixed_price"),
            "perspective": meta.get("perspective", "balanced"),
            "partyAEntityType": party_a.get("entityType", "enterprise"),
            "partyBEntityType": party_b.get("entityType", "enterprise"),
            "usesPersonalData": bool(data_sec.get("usesPersonalData", True)),
            "dataResidency": data_sec.get("dataResidency", "vietnam_only"),
            "disputeForum": dispute.get("forum", "court"),
        },
        "rounds": rounds,
    }


def render_manual_checklist_md(profile_path: Path, analysis: dict[str, Any]) -> str:
    br = analysis["activeBranches"]
    lines = [
        "# Phiếu Tổng hợp Các Mục Cần Tự Điền Thủ công (Option 1 — Hợp đồng Phát triển Phần mềm)",
        "",
        f"- **Tệp cấu hình:** `{profile_path}`",
        f"- **Tiến độ hiện tại:** Đã có `{analysis['completedFields']}/{analysis['totalCheckedFields']}` mục · Còn **`{analysis['missingFields']}` mục cần tự điền**.",
        f"- **Cấu hình nhánh pháp lý:** Chế độ=`{br['governingRegime']}` | Giá=`{br['pricingModel']}` | Vị thế=`{br['perspective']}` | Bên A=`{br['partyAEntityType']}` | Bên B=`{br['partyBEntityType']}` | Lưu trữ=`{br['dataResidency']}` | Tài phán=`{br['disputeForum']}`.",
        "",
        "> **Hướng dẫn hoàn thiện bảo mật tuyệt đối (không cần dán MST/CCCD/STK/đơn giá vào chat AI):**",
        "> 1. Mở tệp `contract-profile.json` ngay trên máy của bạn và điền các khóa liệt kê bên dưới (hoặc điền trực tiếp vào các ô tô vàng trong tệp Word `.docx` dự thảo).",
        "> 2. Chạy lại `render_contract.py --profile contract-profile.json --out ./hop-dong-xuat --format both` để đồng bộ cả HTML A4 và Word `.docx` (tự tính tổng tiền & đổi số tiền sang chữ tiếng Việt).",
        "> 3. Chạy `validate_contract.py --profile contract-profile.json --output-dir ./hop-dong-xuat` để kiểm định đạt **`PASS (0 FAIL)`** trước khi ký.",
        "",
    ]

    if analysis["isComplete"]:
        lines.append("**Hoàn tất!** Không còn trường bắt buộc nào bỏ trống trong `contract-profile.json`. Hãy chạy `render_contract.py` và `validate_contract.py`.")
        return "\n".join(lines) + "\n"

    for rnd in analysis["rounds"]:
        if not rnd["items"]:
            continue
        lines.append(f"## {rnd['title']} ({rnd['missingCount']} mục còn trống)")
        lines.append("")
        lines.append("| # | Mục cần điền | Khóa trong `contract-profile.json` | Gợi ý / Ví dụ định dạng | Nhạy cảm? |")
        lines.append("|---:|---|---|---|---|")
        for idx, item in enumerate(rnd["items"], start=1):
            badge = "Nhạy cảm (điền offline)" if item["sensitiveInput"] else "Thông thường"
            lines.append(f"| {idx} | **{item['labelVi']}** | `{item['path']}` | {item['example']} | {badge} |")
        lines.append("")

    return "\n".join(lines) + "\n"


def render_next_round_md(analysis: dict[str, Any], target_round: int | None, batch_size: int) -> str:
    if analysis["isComplete"]:
        return (
            f"# Hoàn tất Phỏng vấn (`{analysis['completedFields']}/{analysis['totalCheckedFields']}` mục)\n\n"
            "Không còn trường bắt buộc nào bị bỏ trống trong `contract-profile.json`. "
            "Bước tiếp theo: chạy `render_contract.py --format both` để xuất HTML A4 + Word `.docx` và `validate_contract.py` để thẩm định.\n"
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
    lines = [
        f"# {chosen['title']}",
        "",
        f"- **Tiến độ tổng thể:** `{analysis['completedFields']}/{analysis['totalCheckedFields']}` mục đã điền (còn `{analysis['missingFields']}` mục).",
        f"- **Lượt hỏi hiện tại:** `{len(batch)}` câu ngắn"
        + (f" *(còn {remaining_in_round} mục nữa trong vòng này sau lượt này)*." if remaining_in_round > 0 else " *(hết vòng này)*."),
        "",
        "> *Ghi chú: Với mọi thông tin nhạy cảm (MST, CCCD, STK ngân hàng, họ tên đại diện, đơn giá...), bạn luôn có thể trả lời `\"để trống\"` để tự điền offline trên máy sau.*",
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
        "# Trạng thái Hoàn thiện Hồ sơ Hợp đồng (`contract-profile.json`)",
        "",
        f"- **Tiến độ:** `{analysis['completedFields']}/{analysis['totalCheckedFields']}` mục hoàn thành · Còn **`{analysis['missingFields']}`** mục trống.",
        f"- **Nhánh đang kích hoạt:** Chế độ=`{br['governingRegime']}` | Giá=`{br['pricingModel']}` | Vị thế=`{br['perspective']}` | Bên A=`{br['partyAEntityType']}` | Bên B=`{br['partyBEntityType']}` | Dữ liệu=`{br['dataResidency']}` | Tài phán=`{br['disputeForum']}`.",
        "",
        "| Vòng | Nội dung | Còn trống |",
        "|---:|---|---:|",
    ]
    for rnd in analysis["rounds"]:
        lines.append(f"| {rnd['round']} | {rnd['title']} | {rnd['missingCount']} |")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Support Option 1 (manual checklist), Option 2 (round-by-round interview), and status check for contract-profile.json."
    )
    parser.add_argument("--profile", required=True, help="Path to contract-profile.json")
    parser.add_argument(
        "--mode",
        choices=["manual-checklist", "next-round", "status"],
        default="next-round",
        help="manual-checklist (Option 1), next-round (Option 2, default), or status",
    )
    parser.add_argument("--round", type=int, dest="target_round", help="Optional specific round (1–6) for next-round mode")
    parser.add_argument("--batch-size", type=int, default=5, help="Max questions per interview turn (default: 5)")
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
        json_path.write_text(json.dumps(analysis, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[OK] Wrote JSON analysis to {json_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
