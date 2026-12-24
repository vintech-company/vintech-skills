#!/usr/bin/env python3
"""
Dual-mode field collection wizard for Vietnamese Software Maintenance & SLA
Retainer Contracts (`maint-profile.json`, schema v2026.1):

  - Option 1 (--mode manual-checklist): Export a clean Vietnamese Markdown
    worksheet listing EVERY remaining unfilled field so the user can complete
    sensitive party/commercial/escalation data offline without pasting into chat.
  - Option 2 (--mode next-round [--round N] [--batch-size 5]): Return ONLY
    the next concise interview round (3-5 Vietnamese questions with examples &
    dynamic branching) until 0 required fields remain.
  - Status (--mode status): Concise progress & active legal-branch summary.

Dynamic branching covers:
  - governingRegime (commercial | civil | public_budget)
  - partyA / partyB entityType (enterprise | public_agency | household | individual)
  - crHourBank.enabled & crHourBank.rolloverPolicy
  - slaAndSupport.serviceCreditEnabled
  - dataAndSecurity.usesPersonalData & dataResidency (vietnam_only | cross_border_approved)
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
    1: "Vòng 1/6 — Khung pháp lý, Thông tin chung, Thời hạn & Cơ chế Gia hạn",
    2: "Vòng 2/6 — Thông tin Pháp lý của Bên A (Khách hàng) & Bên B (Đơn vị Bảo trì)",
    3: "Vòng 3/6 — Thông số Hệ thống, Phạm vi Bảo trì, Gói Giờ công CR & Loại trừ",
    4: "Vòng 4/6 — Phí Bảo trì, Gia hạn Hạ tầng (Bóc tách VAT 2026) & Chu kỳ Thanh toán",
    5: "Vòng 5/6 — Cam kết SLA (P1–P4), Kênh hỗ trợ, Sao lưu RPO/RTO & Bảo mật / DLCN",
    6: "Vòng 6/6 — Giảm trừ SLA / Phạt, Giới hạn trách nhiệm, Bàn giao (Handover) & Tranh chấp",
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
            "Nguyễn Văn A" if is_ind else "Công ty TNHH Giải pháp Số Phương Nam",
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
                f"Họ và tên đầy đủ của Người đại diện ký Hợp đồng bên {role_label} (nếu ký theo ủy quyền bổ sung thêm `{party_key}.authorizationRef`)?",
                "Trần Minh Quân",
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
            f"Địa chỉ {'thường trú/liên hệ' if is_ind else 'trụ sở chính'} chuẩn hành chính 2 cấp (Xã/Phường, Tỉnh/Thành phố) của {role_label}?",
            "Số ..., Đường ..., Phường ..., Thành phố Hà Nội",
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
            f"Email chính thức của {role_label} (kênh thông báo điện tử có giá trị pháp lý theo Luật GDĐT 20/2023)?",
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
    cr = profile.get("crHourBank") or {}
    sla = profile.get("slaAndSupport") or {}
    data_sec = profile.get("dataAndSecurity") or {}
    dispute = profile.get("disputeResolution") or {}

    regime = str(meta.get("governingRegime") or "commercial").lower()
    ent_a = str(party_a.get("entityType") or "enterprise").lower()
    ent_b = str(party_b.get("entityType") or "enterprise").lower()
    cr_enabled = bool(cr.get("enabled", True))
    cr_rollover = str(cr.get("rolloverPolicy") or "no_rollover").lower()
    sc_enabled = bool(sla.get("serviceCreditEnabled", True))
    uses_pii = bool(data_sec.get("usesPersonalData", True))
    residency = str(data_sec.get("dataResidency") or "vietnam_only").lower()
    forum = str(dispute.get("forum") or "court").lower()

    specs: list[FieldSpec] = [
        # --- ROUND 1: Contract Meta, Regime & Term ---
        FieldSpec(
            1, "contractMeta.contractNo",
            "Số ký hiệu Hợp đồng bảo trì",
            "Số ký hiệu Hợp đồng bảo trì theo sổ văn thư hai Bên là gì?",
            "01/2026/HĐBTPM-AB",
        ),
        FieldSpec(
            1, "contractMeta.systemName",
            "Tên Hệ thống Phần mềm được bảo trì",
            "Tên chính thức của hệ thống phần mềm đưa vào phạm vi bảo trì, vận hành?",
            "Hệ thống Quản lý Điều phối Vận tải (TMS Portal)",
        ),
        FieldSpec(
            1, "contractMeta.originalContractRef",
            "Căn cứ Hợp đồng gốc / Báo giá bảo trì",
            "Căn cứ Hợp đồng phát triển phần mềm gốc, Biên bản nghiệm thu Go-live hoặc Báo giá bảo trì (hoặc QĐ phê duyệt KQLCNT nếu vốn NSNN)?",
            "Hợp đồng phát triển số .../HĐPTPM và Báo giá bảo trì số BG-2026/12 ngày ..." if regime != "public_budget" else "Quyết định phê duyệt KQLCNT số .../QĐ-... ngày ...",
        ),
        FieldSpec(
            1, "contractMeta.signingDate",
            "Ngày ký Hợp đồng",
            "Ngày dự kiến ký Hợp đồng (YYYY-MM-DD)?",
            "2026-09-20",
            kind="date",
        ),
        FieldSpec(
            1, "contractMeta.signingCity",
            "Tỉnh / Thành phố ký Hợp đồng",
            "Địa danh tỉnh/thành phố ghi tại phần mở đầu Hợp đồng?",
            "Thành phố Hà Nội",
        ),
        FieldSpec(
            1, "termAndRenewal.termMonths",
            "Thời hạn Hợp đồng bảo trì (tháng)",
            "Thời hạn bảo trì là bao nhiêu tháng (thường 12 tháng)?",
            "12",
            kind="pos_number",
        ),
        FieldSpec(
            1, "termAndRenewal.startDate",
            "Ngày bắt đầu hiệu lực bảo trì",
            "Ngày bắt đầu tính dịch vụ bảo trì (YYYY-MM-DD)?",
            "2026-10-01",
            kind="date",
        ),
        FieldSpec(
            1, "termAndRenewal.endDate",
            "Ngày kết thúc thời hạn bảo trì",
            "Ngày kết thúc thời hạn bảo trì (YYYY-MM-DD)?",
            "2027-09-30",
            kind="date",
        ),
    ]

    # --- ROUND 2: Party A & Party B ---
    specs.extend(build_party_specs("partyA", "Bên A (Khách hàng)", ent_a))
    specs.extend(build_party_specs("partyB", "Bên B (Đơn vị Bảo trì)", ent_b))

    # --- ROUND 3: System Inventory, Maintenance Scope & CR Hour-Bank ---
    specs.extend([
        FieldSpec(
            3, "systemInventory.description",
            "Mô tả tổng quát Hệ thống được bảo trì",
            "Mô tả ngắn gọn chức năng chính, quy mô người dùng và vai trò của Hệ thống được bảo trì?",
            "Hệ thống Web ERP quản lý vận hành phục vụ 200 nhân sự nội bộ và cổng đối tác",
        ),
        FieldSpec(
            3, "systemInventory.productionUrls",
            "Địa chỉ vận hành (URL Production)",
            "Liệt kê các URL/tên miền chính thức của Hệ thống đang vận hành?",
            "https://erp.congty.vn, https://api.congty.vn",
            kind="list",
        ),
        FieldSpec(
            3, "systemInventory.platformTypes",
            "Nền tảng hệ thống",
            "Hệ thống gồm những nền tảng nào (Web Application, REST API, Mobile App iOS/Android...)?",
            "Web Application, REST API Backend",
            kind="list",
        ),
        FieldSpec(
            3, "systemInventory.techStack",
            "Ngăn xếp công nghệ (Tech Stack)",
            "Các công nghệ cốt lõi đang chạy trên hệ thống (Frontend, Backend, Database, OS/Container)?",
            "React + TypeScript, Spring Boot 3, PostgreSQL 16, Ubuntu LTS + Docker",
            kind="list",
        ),
        FieldSpec(
            3, "systemInventory.modulesInScope",
            "Danh sách Phân hệ trong phạm vi bảo trì",
            "Liệt kê các phân hệ (Module) thuộc phạm vi bảo trì của Hợp đồng này?",
            "Phân hệ 1: Quản trị & RBAC; Phân hệ 2: Đơn hàng & Kho; Phân hệ 3: Công nợ & Báo cáo",
            kind="list",
        ),
        FieldSpec(
            3, "systemInventory.hostingLocation",
            "Vị trí đặt máy chủ / Datacenter",
            "Hệ thống đang đặt tại trung tâm dữ liệu nào (Việt Nam hay Cloud nước ngoài) và ai quản lý tài khoản gốc?",
            "Cloud Server VPS tại Datacenter Việt Nam do Bên A sở hữu tài khoản quản trị",
        ),
        FieldSpec(
            3, "maintenanceScope.exclusions",
            "Danh mục Hạng mục Loại trừ khỏi phí bảo trì trọn gói",
            "Những hạng mục nào KHÔNG nằm trong gói bảo trì định kỳ (VD: phát triển phân hệ mới, redesign toàn bộ UI, nhập liệu hộ, phí API bên thứ ba)?",
            "Phát triển tính năng/phân hệ mới; thiết kế lại toàn bộ giao diện; phí SMS/Email bên thứ ba",
            kind="list",
        ),
    ])

    if cr_enabled:
        specs.extend([
            FieldSpec(
                3, "crHourBank.includedHoursPerCycle",
                "Định mức Gói giờ công nâng cấp nhỏ (CR Hour-Bank)",
                f"Mỗi {cr.get('cycleUnit', 'quý')} gói bảo trì bao gồm bao nhiêu giờ công nâng cấp nhỏ (CR Hour-Bank)?",
                "24 (giờ/quý) hoặc 8 (giờ/tháng)",
                kind="pos_number",
            ),
            FieldSpec(
                3, "crHourBank.overageHourlyRateVnd",
                "Đơn giá giờ công vượt gói CR (VNĐ/giờ)",
                "Nếu Bên A sử dụng vượt định mức giờ công CR trong kỳ thì đơn giá giờ công vượt gói (VNĐ/giờ, KCT GTGT nếu là dịch vụ phần mềm) là bao nhiêu?",
                "350000",
                kind="pos_number",
                sensitive_input=True,
            ),
        ])
        if cr_rollover == "rollover_next_cycle_cap":
            specs.append(FieldSpec(
                3, "crHourBank.rolloverCapPercent",
                "Tỷ lệ trần cộng dồn giờ CR sang kỳ liền kề (%)",
                "Giờ công CR chưa dùng hết được phép cộng dồn tối đa bao nhiêu % sang kỳ liền kề (VD: 25% hoặc 50%)?",
                "25",
                kind="pos_number",
            ))

    # --- ROUND 4: Maintenance Pricing, Infra Renewal & VAT Separation ---
    specs.extend([
        FieldSpec(
            4, "pricingAndPayment.maintenanceItems",
            "Bảng phí Dịch vụ Bảo trì Phần mềm (KCT GTGT)",
            "Liệt kê các hạng mục phí bảo trì phần mềm, số lượng, đơn giá và thành tiền (VNĐ — dịch vụ phần mềm thuộc diện KCT GTGT theo K21 Đ5 Luật 48/2024 & K13 Đ4 NĐ 181/2025)?",
            "MT1: Dịch vụ bảo trì & SLA (12 tháng × 6.500.000 = 78.000.000 VNĐ); MT2: Gói giờ CR (4 quý × 6.000.000 = 24.000.000 VNĐ)",
            kind="list",
            sensitive_input=True,
        ),
        FieldSpec(
            4, "pricingAndPayment.billingPeriodsCount",
            "Số kỳ thanh toán trong thời hạn Hợp đồng",
            "Tổng số kỳ thanh toán tương ứng với chu kỳ thanh toán (VD: 12 kỳ nếu theo tháng, 4 kỳ nếu theo quý, 1 kỳ nếu theo năm)?",
            "4",
            kind="pos_number",
        ),
        FieldSpec(
            4, "pricingAndPayment.paymentDueWorkDays",
            "Thời hạn thanh toán mỗi kỳ (ngày làm việc)",
            "Bên A thanh toán phí bảo trì trong tối đa bao nhiêu ngày làm việc kể từ ngày ký Biên bản nghiệm thu kỳ & nhận đủ hóa đơn điện tử?",
            "7",
            kind="pos_number",
        ),
    ])

    # --- ROUND 5: SLA Channels, Escalation, Backup & Personal Data ---
    specs.extend([
        FieldSpec(
            5, "slaAndSupport.supportChannels.helpdeskPortal",
            "Cổng tiếp nhận phiếu sự cố (Helpdesk / Ticket)",
            "Tên hệ thống Ticket/Helpdesk hoặc kênh tiếp nhận sự cố chính thức của Bên B?",
            "https://support.congty.vn (Hệ thống Helpdesk chính thức)",
        ),
        FieldSpec(
            5, "slaAndSupport.supportChannels.email",
            "Email tiếp nhận sự cố kỹ thuật",
            "Địa chỉ email chuyên trách tiếp nhận báo lỗi và yêu cầu bảo trì của Bên B?",
            "hotro@congty.vn",
            sensitive_input=True,
        ),
        FieldSpec(
            5, "slaAndSupport.supportChannels.hotline",
            "Số Hotline trực khẩn cấp (P1)",
            "Số điện thoại Hotline tiếp nhận sự cố khẩn cấp P1 của Bên B?",
            "024-xxxx-xxxx / 09xx-xxx-xxx",
            sensitive_input=True,
        ),
        FieldSpec(
            5, "slaAndSupport.escalationMatrix",
            "Danh bạ Leo thang sự cố 03 cấp (L1 / L2 / L3)",
            "Cung cấp họ tên, chức vụ, SĐT và email các đầu mối leo thang L1 (Trực ca), L2 (Tech Lead), L3 (Ban Giám đốc Bên B)?",
            "L1: Kỹ sư trực ca; L2: Trưởng nhóm SRE; L3: Giám đốc Kỹ thuật",
            kind="list",
            sensitive_input=True,
        ),
    ])

    if uses_pii:
        specs.extend([
            FieldSpec(
                5, "dataAndSecurity.basicPersonalDataCategories",
                "Danh mục Dữ liệu cá nhân cơ bản trên Hệ thống (Điều 3 NĐ 356/2025)",
                "Hệ thống được bảo trì có lưu trữ những nhóm dữ liệu cá nhân cơ bản nào (Họ tên, SĐT, Email, Địa chỉ, Tài khoản người dùng...)?",
                "Họ tên, SĐT, Email, Địa chỉ, Tài khoản đăng nhập (Điều 3 NĐ 356/2025)",
                kind="list",
            ),
            FieldSpec(
                5, "dataAndSecurity.incidentNotifyHoursBToA",
                "Hạn Bên B báo sự cố DLCN cho Bên A (giờ)",
                "Khi phát hiện lộ lọt/xâm nhập DLCN trong quá trình vận hành, Bên B phải báo cho Bên A trong tối đa bao nhiêu giờ (bắt buộc < 72 giờ, khuyến nghị ≤ 24 giờ kịp Mẫu 08 Cục A05)?",
                "24",
                kind="pos_number",
            ),
        ])
        if residency == "cross_border_approved":
            specs.extend([
                FieldSpec(
                    5, "dataAndSecurity.crossBorderDetails.recipientCountries",
                    "Quốc gia tiếp nhận DLCN xuyên biên giới",
                    "Dữ liệu hệ thống được lưu trữ hoặc sao lưu tại quốc gia nào ngoài Việt Nam (VD: Singapore, Nhật Bản)?",
                    "Singapore",
                    kind="list",
                ),
                FieldSpec(
                    5, "dataAndSecurity.crossBorderDetails.services",
                    "Dịch vụ Cloud / SaaS nước ngoài đang sử dụng",
                    "Liệt kê các dịch vụ nước ngoài được Bên A chấp thuận kết nối trong vận hành bảo trì?",
                    "AWS Singapore (ap-southeast-1), Sentry Error Tracking",
                    kind="list",
                ),
                FieldSpec(
                    5, "dataAndSecurity.crossBorderDetails.dtiaResponsibility",
                    "Phân định trách nhiệm lập Hồ sơ DTIA (Điều 20 Luật 91)",
                    "Bên nào lập & nộp Hồ sơ DTIA (Mẫu 01a + Mẫu 09) tới Cục A05 trong 60 ngày và trách nhiệm phối hợp của Bên kia?",
                    "Bên A (Bên kiểm soát) lập & nộp DTIA trong 60 ngày; Bên B cung cấp tài liệu kiến trúc & DPA trong 05 ngày LV",
                ),
                FieldSpec(
                    5, "dataAndSecurity.crossBorderDetails.recipientLawSafeguards",
                    "Biện pháp bảo vệ tương đương tại nước tiếp nhận",
                    "Nêu biện pháp kỹ thuật/pháp lý bảo vệ dữ liệu xuyên biên giới (đủ 07 nội dung K1 Điều 7 & Điều 17 NĐ 356/2025)?",
                    "DPA chuẩn đủ 07 nội dung K1 Điều 7 NĐ 356, mã hóa TLS 1.3 & AES-256, chứng chỉ ISO 27001",
                ),
            ])

    # --- ROUND 6: SLA Credits, Liability, Handover & Dispute Resolution ---
    if sc_enabled:
        specs.append(FieldSpec(
            6, "slaAndSupport.maxServiceCreditCapPercent",
            "Trần giảm trừ phí SLA tối đa trong kỳ (%)",
            f"Mức trần giảm trừ phí SLA tối đa trong một kỳ là bao nhiêu % ({'bắt buộc ≤ 8% theo Điều 301 Luật Thương mại 2005' if regime == 'commercial' else 'thường 8%–12% theo thỏa thuận'})?",
            "8",
            kind="pos_number",
        ))
    specs.extend([
        FieldSpec(
            6, "liabilityAndTermination.maxPenaltyCapPercent",
            "Trần phạt vi phạm Hợp đồng (%)",
            f"Mức trần phạt vi phạm nghĩa vụ Hợp đồng là bao nhiêu % ({'bắt buộc ≤ 8% theo Điều 301 Luật Thương mại 2005' if regime == 'commercial' else 'thường 8%–12% theo thỏa thuận'})?",
            "8",
            kind="pos_number",
        ),
        FieldSpec(
            6, "liabilityAndTermination.handoverTransitionDays",
            "Thời hạn Bàn giao chuyển tiếp khi chấm dứt (ngày)",
            "Khi chấm dứt hoặc không gia hạn Hợp đồng, Bên B có trách nhiệm bàn giao chuyển tiếp (mã nguồn bản vá, Runbook, lịch sử sự cố) trong bao nhiêu ngày?",
            "15",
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
    cr = profile.get("crHourBank") or {}
    sla = profile.get("slaAndSupport") or {}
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
            "perspective": meta.get("perspective", "balanced"),
            "partyAEntityType": party_a.get("entityType", "enterprise"),
            "partyBEntityType": party_b.get("entityType", "enterprise"),
            "crHourBankEnabled": bool(cr.get("enabled", True)),
            "crRolloverPolicy": cr.get("rolloverPolicy", "no_rollover"),
            "supportWindowType": sla.get("supportWindowType", "8x5_plus_p1_24x7"),
            "usesPersonalData": bool(data_sec.get("usesPersonalData", True)),
            "dataResidency": data_sec.get("dataResidency", "vietnam_only"),
            "disputeForum": dispute.get("forum", "court"),
        },
        "rounds": rounds,
    }


def render_manual_checklist_md(profile_path: Path, analysis: dict[str, Any]) -> str:
    br = analysis["activeBranches"]
    lines = [
        "# Phiếu Tổng hợp Các Mục Cần Tự Điền Thủ công (Option 1 — Hợp đồng Bảo trì & SLA Phần mềm)",
        "",
        f"- **Tệp cấu hình:** `{profile_path}`",
        f"- **Tiến độ hiện tại:** Đã có `{analysis['completedFields']}/{analysis['totalCheckedFields']}` mục · Còn **`{analysis['missingFields']}` mục cần tự điền**.",
        f"- **Nhánh đang kích hoạt:** Chế độ=`{br['governingRegime']}` | Vị thế=`{br['perspective']}` | Bên A=`{br['partyAEntityType']}` | Bên B=`{br['partyBEntityType']}` | CR Hour-Bank=`{br['crHourBankEnabled']}` (`{br['crRolloverPolicy']}`) | SLA=`{br['supportWindowType']}` | Lưu trữ=`{br['dataResidency']}` | Tài phán=`{br['disputeForum']}`.",
        "",
        "> **Hướng dẫn hoàn thiện bảo mật tuyệt đối (không cần nhập MST/CCCD/STK/phí bảo trì/danh bạ L1–L3 vào chat AI):**",
        "> 1. Mở tệp `maint-profile.json` ngay trên máy và điền các khóa liệt kê bên dưới (hoặc điền trực tiếp vào các ô tô vàng trong tệp Word `.docx` dự thảo).",
        "> 2. Chạy lại `render_maint_contract.py --profile maint-profile.json --out ./hop-dong-bao-tri-xuat --format both` để đồng bộ HTML A4 + Word `.docx` (tự động tính tổng tiền, bóc tách VAT 2026 & đổi số tiền sang chữ tiếng Việt).",
        "> 3. Chạy `validate_maint_contract.py --profile maint-profile.json --output-dir ./hop-dong-bao-tri-xuat` để kiểm định đạt **`PASS (0 FAIL)`** trước khi ký.",
        "",
    ]

    if analysis["isComplete"]:
        lines.append("**Hoàn tất!** Không còn trường bắt buộc nào bỏ trống trong `maint-profile.json`. Hãy chạy `render_maint_contract.py` và `validate_maint_contract.py`.")
        return "\n".join(lines) + "\n"

    for rnd in analysis["rounds"]:
        if not rnd["items"]:
            continue
        lines.append(f"## {rnd['title']} ({rnd['missingCount']} mục còn trống)")
        lines.append("")
        lines.append("| # | Mục cần điền | Khóa trong `maint-profile.json` | Gợi ý / Ví dụ định dạng | Nhạy cảm? |")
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
            "Không còn trường bắt buộc nào bị bỏ trống trong `maint-profile.json`. "
            "Bước tiếp theo: chạy `render_maint_contract.py --format both` để xuất HTML A4 + Word `.docx` và `validate_maint_contract.py` để thẩm định.\n"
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
        "> *Ghi chú: Với mọi thông tin nhạy cảm (MST, CCCD, STK ngân hàng, họ tên đại diện, đơn giá bảo trì, SĐT trực L1–L3...), bạn luôn có thể trả lời `\"để trống\"` để tự điền offline trên máy sau.*",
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
        "# Trạng thái Hoàn thiện Hồ sơ Hợp đồng Bảo trì (`maint-profile.json`)",
        "",
        f"- **Tiến độ:** `{analysis['completedFields']}/{analysis['totalCheckedFields']}` mục hoàn thành · Còn **`{analysis['missingFields']}`** mục trống.",
        f"- **Nhánh đang kích hoạt:** Chế độ=`{br['governingRegime']}` | Vị thế=`{br['perspective']}` | Bên A=`{br['partyAEntityType']}` | Bên B=`{br['partyBEntityType']}` | CR=`{br['crHourBankEnabled']}` | SLA=`{br['supportWindowType']}` | Dữ liệu=`{br['dataResidency']}` | Tài phán=`{br['disputeForum']}`.",
        "",
        "| Vòng | Nội dung | Còn trống |",
        "|---:|---|---:|",
    ]
    for rnd in analysis["rounds"]:
        lines.append(f"| {rnd['round']} | {rnd['title']} | {rnd['missingCount']} |")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Support Option 1 (manual checklist), Option 2 (round-by-round interview), and status check for maint-profile.json."
    )
    parser.add_argument("--profile", required=True, help="Path to maint-profile.json")
    parser.add_argument(
        "--mode",
        choices=["manual-checklist", "next-round", "status"],
        default="next-round",
        help="manual-checklist (Option 1), next-round (Option 2, default), or status",
    )
    parser.add_argument("--round", type=int, dest="target_round", help="Optional specific round (1-6) for next-round mode")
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
