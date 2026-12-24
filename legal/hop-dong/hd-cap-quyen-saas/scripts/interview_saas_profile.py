#!/usr/bin/env python3
"""
Dual-mode field collection wizard for Vietnamese SaaS / Software Licensing
Contracts (`saas-profile.json`, schema v2026.1):

  - Option 1 (--mode manual-checklist): Export a clean Vietnamese Markdown
    worksheet listing EVERY remaining unfilled field so the user can fill
    sensitive party/commercial data offline without pasting it into chat.
  - Option 2 (--mode next-round [--round N] [--batch-size 5]): Return ONLY
    the next concise interview round (3–5 Vietnamese questions with examples &
    dynamic branching) until 0 required fields remain.
  - Status (--mode status): Concise progress & active legal-branch summary.

Dynamic branching covers:
  - governingRegime (commercial | civil | public_budget)
  - partyA / partyB entityType (enterprise | public_agency | household | individual)
  - saasScope.onboarding.dataMigrationIncluded
  - ipAndAiPolicy.aiFeaturesEnabled
  - dataAndSecurity.usesPersonalData & dataResidency (vietnam_only | cross_border_approved)
  - dataAndSecurity.eTransactionOrEInvoiceCompliance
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
    1: "Vòng 1/6 — Khung pháp lý, Tên Dịch vụ SaaS, Gói cước & Thông tin chung",
    2: "Vòng 2/6 — Thông tin Pháp lý của Bên A (Khách hàng) & Bên B (Nhà cung cấp SaaS)",
    3: "Vòng 3/6 — Phạm vi Cấp quyền SaaS, Hạn mức (Quotas), Onboarding & Tích hợp",
    4: "Vòng 4/6 — Thời hạn Thuê bao, Gia hạn, Bảng giá Bóc tách VAT 2026 & Trần tăng giá",
    5: "Vòng 5/6 — Chính sách AI, Cam kết SLA Uptime/RPO–RTO, Lưu trữ & Bảo vệ Dữ liệu cá nhân",
    6: "Vòng 6/6 — Xuất dữ liệu (Data Export Window), Chế tài, Giới hạn Trách nhiệm & Tranh chấp",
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
            "Nguyễn Minh An" if is_ind else "Công ty TNHH Công nghệ Đám mây Á Châu",
            sensitive_input=True,
        ),
    ]
    if is_ind:
        specs.extend([
            FieldSpec(
                2, f"{party_key}.businessLicenseOrIdNo",
                f"Số CCCD / Hộ chiếu {role_label}",
                f"Số Căn cước công dân (12 số) hoặc Hộ chiếu của {role_label}?",
                "001092xxxxxx",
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
            f"Địa chỉ 2 cấp chuẩn 2026 (Số nhà/Đường, Phường/Xã, Tỉnh/Thành phố) của {role_label}?",
            "Số 12 Phố Láng Hạ, Phường Láng Hạ, Thành phố Hà Nội",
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
            f"Email chính thức của {role_label} (đồng thời là kênh thông báo điện tử có giá trị pháp lý theo Luật GDĐT 20/2023)?",
            "hopdong@doanhnghiep.vn",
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
    scope = profile.get("saasScope") or {}
    onb = scope.get("onboarding") or {}
    ip_ai = profile.get("ipAndAiPolicy") or {}
    data_sec = profile.get("dataAndSecurity") or {}
    dispute = profile.get("disputeResolution") or {}

    regime = str(meta.get("governingRegime") or "commercial").lower()
    ent_a = str(party_a.get("entityType") or "enterprise").lower()
    ent_b = str(party_b.get("entityType") or "enterprise").lower()
    data_mig = bool(onb.get("dataMigrationIncluded", False))
    ai_enabled = bool(ip_ai.get("aiFeaturesEnabled", False))
    uses_pii = bool(data_sec.get("usesPersonalData", True))
    residency = str(data_sec.get("dataResidency") or "vietnam_only").lower()
    etx = bool(data_sec.get("eTransactionOrEInvoiceCompliance", False))
    forum = str(dispute.get("forum") or "court").lower()

    specs: list[FieldSpec] = [
        # --- ROUND 1: Contract Meta & Legal Regime ---
        FieldSpec(
            1, "contractMeta.contractNo",
            "Số ký hiệu Hợp đồng SaaS",
            "Số ký hiệu Hợp đồng theo sổ văn thư hai Bên là gì?",
            "01/2026/HĐSAAS-AB",
        ),
        FieldSpec(
            1, "contractMeta.serviceName",
            "Tên Nền tảng / Dịch vụ Phần mềm SaaS",
            "Tên chính thức của nền tảng phần mềm SaaS được cấp quyền sử dụng?",
            "Nền tảng Quản trị Bán hàng & Kho Đám mây CloudERP",
        ),
        FieldSpec(
            1, "contractMeta.planName",
            "Tên Gói cước thuê bao",
            "Bên A đăng ký gói cước nào (Standard / Business / Enterprise)?",
            "Gói Doanh nghiệp (Enterprise Multi-Branch)",
        ),
        FieldSpec(
            1, "contractMeta.signingDate",
            "Ngày ký Hợp đồng",
            "Ngày dự kiến ký Hợp đồng (YYYY-MM-DD)?",
            "2026-10-10",
            kind="date",
        ),
        FieldSpec(
            1, "contractMeta.signingCity",
            "Tỉnh / Thành phố ký Hợp đồng",
            "Địa danh tỉnh/thành phố ghi tại phần mở đầu Hợp đồng?",
            "Thành phố Hà Nội",
        ),
        FieldSpec(
            1, "contractMeta.basedOnOrderFormRef",
            "Căn cứ Đơn đặt hàng (Order Form) / Báo giá",
            "Số, ngày của Đơn đặt hàng (Order Form) / Báo giá (hoặc QĐ phê duyệt KQLCNT thuê dịch vụ CNTT nếu vốn NSNN)?",
            "Đơn đặt hàng số OF-2026/18 ngày 01/10/2026" if regime != "public_budget" else "Quyết định phê duyệt KQLCNT thuê dịch vụ CNTT số .../QĐ-... ngày ...",
        ),
    ]

    # --- ROUND 2: Party A & Party B ---
    specs.extend(build_party_specs("partyA", "Bên A (Khách hàng)", ent_a))
    specs.extend(build_party_specs("partyB", "Bên B (Nhà cung cấp SaaS)", ent_b))

    # --- ROUND 3: SaaS Scope, Quotas, Onboarding & Integrations ---
    specs.extend([
        FieldSpec(
            3, "saasScope.serviceDescription",
            "Mô tả chức năng & mục tiêu sử dụng SaaS",
            "Mô tả ngắn gọn chức năng chính của Dịch vụ SaaS được cấp quyền sử dụng?",
            "Quản trị bán hàng đa kênh, tồn kho, CRM hội viên và báo cáo quản trị trên nền tảng đám mây",
        ),
        FieldSpec(
            3, "saasScope.accessChannels",
            "Kênh truy cập dịch vụ",
            "Người dùng truy cập SaaS qua những kênh nào (Web Portal, Mobile App iOS/Android, OpenAPI)?",
            "Web Portal HTTPS, Mobile App iOS/Android, REST OpenAPI",
            kind="list",
        ),
        FieldSpec(
            3, "saasScope.tenantDomainOrId",
            "Tên miền phụ Tenant / Mã Không gian dữ liệu",
            "Tên miền truy cập hoặc mã Tenant riêng khởi tạo cho Bên A là gì?",
            "khachhang.nentaang.vn (Tenant ID: TEN-01)",
        ),
        FieldSpec(
            3, "saasScope.includedModules",
            "Danh mục Phân hệ SaaS được kích hoạt",
            "Gói cước bao gồm những phân hệ (module) chính nào trong Phụ lục A?",
            "S1: Bán hàng POS; S2: Quản trị kho; S3: CRM thành viên; S4: Báo cáo & API",
            kind="list",
        ),
        FieldSpec(
            3, "saasScope.quotas.maxAuthorizedUsers",
            "Hạn mức Người dùng được ủy quyền (Users/Seats)",
            "Tổng số Người dùng được ủy quyền (Users/Seats) tối đa trong gói đăng ký?",
            "50",
            kind="pos_number",
        ),
        FieldSpec(
            3, "saasScope.quotas.storageLimitGb",
            "Hạn mức Dung lượng lưu trữ (GB)",
            "Dung lượng lưu trữ dữ liệu và tệp đính kèm tối đa (GB) bao gồm trong gói?",
            "200",
            kind="pos_number",
        ),
        FieldSpec(
            3, "saasScope.exclusions",
            "Danh mục Hạng mục Loại trừ",
            "Các hạng mục nào KHÔNG thuộc phạm vi gói SaaS (VD: tùy biến mã nguồn riêng, thiết bị phần cứng, phí SMS vượt hạn mức)?",
            "Tùy biến mã nguồn riêng; thiết bị POS & Internet Bên A; phí SMS vượt gói",
            kind="list",
        ),
        FieldSpec(
            3, "saasScope.onboarding.configurationScope",
            "Phạm vi Khởi tạo & Cấu hình ban đầu (Onboarding)",
            "Nội dung triển khai ban đầu Bên B thực hiện cho Bên A là gì (khởi tạo Tenant, phân quyền RBAC, cấu hình tích hợp)?",
            "Khởi tạo Tenant, thiết lập phân quyền 05 vai trò và kết nối cổng HĐĐT",
        ),
    ])
    if data_mig:
        specs.append(FieldSpec(
            3, "saasScope.onboarding.dataMigrationNote",
            "Chi tiết hỗ trợ Di chuyển Dữ liệu ban đầu (Data Migration)",
            "Do dataMigrationIncluded=true, nêu rõ phạm vi, định dạng đầu vào và thời gian hỗ trợ nhập dữ liệu ban đầu?",
            "Hỗ trợ nhập danh mục sản phẩm và khách hàng từ biểu mẫu Excel chuẩn trong 05 ngày làm việc",
        ))

    # --- ROUND 4: Subscription Term, Renewal & VAT-Separated Pricing ---
    specs.extend([
        FieldSpec(
            4, "subscriptionTerm.initialTermMonths",
            "Thời hạn thuê bao kỳ đầu (tháng)",
            "Thời hạn thuê bao ban đầu là bao nhiêu tháng (VD: 12, 24, 36 tháng)?",
            "12",
            kind="pos_number",
        ),
        FieldSpec(
            4, "subscriptionTerm.serviceStartDate",
            "Ngày bắt đầu tính chu kỳ dịch vụ SaaS",
            "Ngày dự kiến bắt đầu kích hoạt Tenant và tính thời hạn thuê bao (YYYY-MM-DD)?",
            "2026-10-15",
            kind="date",
        ),
        FieldSpec(
            4, "pricingAndBilling.subscriptionItems",
            "Danh mục Phí thuê bao Phần mềm SaaS (KCT GTGT)",
            "Liệt kê các dòng gói thuê bao SaaS & đơn giá/tháng (VNĐ) — lưu ý Dịch vụ phần mềm SaaS thuộc diện KCT GTGT theo K21 Đ5 Luật 48/2024?",
            "SAAS-01: Gói Enterprise 50 Users (6.500.000 VNĐ/tháng x 12 tháng = 78.000.000 VNĐ, KCT)",
            kind="list",
            sensitive_input=True,
        ),
    ])

    # --- ROUND 5: AI Policy, SLA Uptime/RPO-RTO, Hosting & Personal Data ---
    if ai_enabled:
        specs.append(FieldSpec(
            5, "ipAndAiPolicy.aiPolicyNote",
            "Chính sách tính năng AI & Cấm huấn luyện mô hình chung",
            "Mô tả phạm vi tính năng AI trên nền tảng và xác nhận cấm Bên B dùng dữ liệu Bên A huấn luyện model dùng chung nếu chưa có đồng ý bằng văn bản?",
            "Tính năng AI dự báo tồn kho vận hành cô lập theo Tenant; cấm dùng dữ liệu Bên A huấn luyện AI dùng chung",
        ))

    specs.extend([
        FieldSpec(
            5, "slaAndSupport.uptimeCommitmentPercent",
            "Cam kết SLA Uptime hằng tháng (%)",
            "Tỷ lệ sẵn sàng dịch vụ cam kết hằng tháng là bao nhiêu % (VD: 99.5 hoặc 99.9)?",
            "99.9",
            kind="pos_number",
        ),
        FieldSpec(
            5, "dataAndSecurity.hostingLocationSummary",
            "Vị trí Trung tâm Dữ liệu / Vùng Cloud lưu trữ",
            "Hệ thống SaaS đặt máy chủ chính và bản sao lưu dự phòng tại Trung tâm dữ liệu / vùng Cloud nào?",
            "Datacenter Tier III tại TP. Hồ Chí Minh và vùng dự phòng tại TP. Hà Nội (100% Việt Nam)",
        ),
    ])

    if uses_pii:
        specs.extend([
            FieldSpec(
                5, "dataAndSecurity.basicPersonalDataCategories",
                "Danh mục Dữ liệu cá nhân cơ bản (Điều 3 NĐ 356/2025)",
                "Dịch vụ SaaS lưu trữ/xử lý những nhóm DLCN cơ bản nào (Họ tên, SĐT, Email, Địa chỉ, Tài khoản số...)?",
                "Họ tên, SĐT, Email, Địa chỉ giao hàng, Tài khoản đăng nhập (Điều 3 NĐ 356/2025)",
                kind="list",
            ),
            FieldSpec(
                5, "dataAndSecurity.incidentNotifyHoursBToA",
                "Hạn Bên B báo sự cố lộ lọt DLCN cho Bên A (giờ)",
                "Bên B phải báo sự cố DLCN cho Bên A tối đa bao nhiêu giờ (bắt buộc < 72 giờ, khuyến nghị ≤ 24 giờ để kịp nộp Mẫu 08 Cục A05)?",
                "24",
                kind="pos_number",
            ),
        ])
        if residency == "cross_border_approved":
            specs.extend([
                FieldSpec(
                    5, "dataAndSecurity.crossBorderDetails.recipientCountries",
                    "Quốc gia tiếp nhận DLCN xuyên biên giới",
                    "Hạ tầng Cloud / dịch vụ phụ đặt tại quốc gia nào (VD: Singapore, Hoa Kỳ)?",
                    "Singapore, Hoa Kỳ",
                    kind="list",
                ),
                FieldSpec(
                    5, "dataAndSecurity.crossBorderDetails.services",
                    "Dịch vụ Cloud / SaaS / AI nước ngoài sử dụng",
                    "Liệt kê các dịch vụ đặt ở nước ngoài được Bên A chấp thuận (VD: AWS Singapore ap-southeast-1, SendGrid SMTP, Firebase FCM...)?",
                    "AWS Singapore (ap-southeast-1), SendGrid SMTP",
                    kind="list",
                ),
                FieldSpec(
                    5, "dataAndSecurity.crossBorderDetails.dtiaResponsibility",
                    "Phân định trách nhiệm lập Hồ sơ DTIA 60 ngày (Điều 20 Luật 91)",
                    "Bên nào lập & nộp Hồ sơ DTIA (Mẫu 01a + Mẫu 09) tới Cục A05 trong 60 ngày, và Bên kia phối hợp cung cấp hồ sơ thế nào?",
                    "Bên A (Controller) lập & nộp DTIA trong 60 ngày; Bên B cung cấp tài liệu kỹ thuật & DPA đủ 07 nội dung trong 05 ngày làm việc",
                ),
                FieldSpec(
                    5, "dataAndSecurity.crossBorderDetails.recipientLawSafeguards",
                    "Biện pháp bảo vệ tương đương tại nước tiếp nhận",
                    "Tóm tắt biện pháp kỹ thuật/pháp lý bảo vệ dữ liệu xuyên biên giới (DPA chuẩn 07 nội dung K1 Đ7 & Đ17 NĐ 356, TLS 1.3, AES-256, ISO 27001)?",
                    "DPA chuẩn đủ 07 điều khoản K1 Đ7 & Đ17 NĐ 356, mã hóa TLS 1.3 & AES-256, chứng nhận ISO 27001",
                ),
            ])

    if etx:
        specs.append(FieldSpec(
            5, "dataAndSecurity.eTransactionOrEInvoiceNote",
            "Yêu cầu tuân thủ Giao dịch điện tử / Hóa đơn điện tử",
            "Nêu rõ phạm vi chứng từ điện tử hoặc cổng HĐĐT kết nối với SaaS theo Luật 20/2023, NĐ 23/2025, NĐ 70/2025 & TT 32/2025?",
            "Chứng từ bán hàng điện tử và đầu nối API cổng HĐĐT bảo đảm toàn vẹn dữ liệu theo Luật 20/2023 & NĐ 70/2025",
        ))

    # --- ROUND 6: Data Export, Liability Cap, Penalty & Dispute Resolution ---
    specs.extend([
        FieldSpec(
            6, "dataAndSecurity.dataExportWindowDays",
            "Thời gian xuất dữ liệu sau chấm dứt (Data Export Window — ngày)",
            "Khi chấm dứt hợp đồng, Bên A có bao nhiêu ngày để xuất toàn bộ dữ liệu định dạng mở CSV/Excel/JSON/SQL (khuyến nghị 30 ngày)?",
            "30",
            kind="pos_number",
        ),
        FieldSpec(
            6, "liabilityAndTermination.maxPenaltyCapPercent",
            "Trần phạt vi phạm (%)",
            f"Mức trần phạt vi phạm là bao nhiêu % ({'tối đa 8% theo Điều 301 Luật Thương mại 36/2005/QH11' if regime == 'commercial' else 'thường 8%–12% theo thỏa thuận'})?",
            "8",
            kind="pos_number",
        ),
        FieldSpec(
            6, "liabilityAndTermination.liabilityCapMonths",
            "Trần giới hạn trách nhiệm bồi thường (số tháng phí dịch vụ liền kề)",
            "Tổng mức bồi thường thiệt hại tối đa của Bên B bằng tổng phí dịch vụ của bao nhiêu tháng liền kề (chuẩn SaaS: 06 hoặc 12 tháng)?",
            "12",
            kind="pos_number",
        ),
    ])

    if forum == "viac":
        specs.append(FieldSpec(
            6, "disputeResolution.viacPlaceAndLanguage",
            "Địa điểm, ngôn ngữ & số Trọng tài viên VIAC",
            "Do chọn Trọng tài VIAC, chốt địa điểm giải quyết (Hà Nội / TP.HCM), ngôn ngữ tố tụng (tiếng Việt) và số Trọng tài viên (01 hoặc 03)?",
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
    term = profile.get("subscriptionTerm") or {}
    ip_ai = profile.get("ipAndAiPolicy") or {}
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
            "billingCycle": term.get("billingCycle", "annual"),
            "renewalMode": term.get("renewalMode", "manual_renew"),
            "partyAEntityType": party_a.get("entityType", "enterprise"),
            "partyBEntityType": party_b.get("entityType", "enterprise"),
            "aiFeaturesEnabled": bool(ip_ai.get("aiFeaturesEnabled", False)),
            "usesPersonalData": bool(data_sec.get("usesPersonalData", True)),
            "dataResidency": data_sec.get("dataResidency", "vietnam_only"),
            "disputeForum": dispute.get("forum", "court"),
        },
        "rounds": rounds,
    }


def render_manual_checklist_md(profile_path: Path, analysis: dict[str, Any]) -> str:
    br = analysis["activeBranches"]
    lines = [
        "# Phiếu Tổng hợp Các Mục Cần Tự Điền Thủ công (Option 1 — Hợp đồng SaaS)",
        "",
        f"- **Tệp cấu hình:** `{profile_path}`",
        f"- **Tiến độ hiện tại:** Đã có `{analysis['completedFields']}/{analysis['totalCheckedFields']}` mục · Còn **`{analysis['missingFields']}` mục cần tự điền**.",
        f"- **Nhánh pháp lý đang bật:** Chế độ=`{br['governingRegime']}` | Vị thế=`{br['perspective']}` | Chu kỳ=`{br['billingCycle']}` | Gia hạn=`{br['renewalMode']}` | Bên A=`{br['partyAEntityType']}` | Bên B=`{br['partyBEntityType']}` | AI=`{br['aiFeaturesEnabled']}` | DLCN=`{br['usesPersonalData']}` | Lưu trữ=`{br['dataResidency']}` | Tài phán=`{br['disputeForum']}`.",
        "",
        "> **Hướng dẫn hoàn thiện bảo mật tuyệt đối (không cần dán MST/CCCD/STK/đơn giá vào khung chat AI):**",
        "> 1. Mở tệp hồ sơ JSON ngay trên máy của bạn và điền các khóa liệt kê bên dưới (hoặc điền trực tiếp vào các ô tô vàng trong tệp Word `.docx` dự thảo).",
        "> 2. Chạy lại `render_saas_contract.py --profile <ho-so.json> --out <thu-muc-xuat> --format both` để đồng bộ cả HTML A4 và Word `.docx` (tự tính tổng tiền, bóc tách VAT & đổi số tiền sang chữ tiếng Việt).",
        "> 3. Chạy `validate_saas_contract.py --profile <ho-so.json> --output-dir <thu-muc-xuat>` để kiểm định đạt **`PASS (0 FAIL)`** trước khi ký.",
        "",
    ]

    if analysis["isComplete"]:
        lines.append("**Hoàn tất!** Không còn trường bắt buộc nào bỏ trống. Hãy chạy `render_saas_contract.py` và `validate_saas_contract.py`.")
        return "\n".join(lines) + "\n"

    for rnd in analysis["rounds"]:
        if not rnd["items"]:
            continue
        lines.append(f"## {rnd['title']} ({rnd['missingCount']} mục còn trống)")
        lines.append("")
        lines.append("| # | Mục cần điền | Khóa trong hồ sơ JSON | Gợi ý / Ví dụ định dạng | Nhạy cảm? |")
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
            "Không còn trường bắt buộc nào bị bỏ trống trong hồ sơ SaaS JSON. "
            "Bước tiếp theo: chạy `render_saas_contract.py --format both` để xuất HTML A4 + Word `.docx` và `validate_saas_contract.py` để thẩm định.\n"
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
        "# Trạng thái Hoàn thiện Hồ sơ Hợp đồng SaaS",
        "",
        f"- **Tiến độ:** `{analysis['completedFields']}/{analysis['totalCheckedFields']}` mục hoàn thành · Còn **`{analysis['missingFields']}`** mục trống.",
        f"- **Nhánh đang kích hoạt:** Chế độ=`{br['governingRegime']}` | Vị thế=`{br['perspective']}` | Chu kỳ=`{br['billingCycle']}` | Gia hạn=`{br['renewalMode']}` | Bên A=`{br['partyAEntityType']}` | Bên B=`{br['partyBEntityType']}` | AI=`{br['aiFeaturesEnabled']}` | DLCN=`{br['usesPersonalData']}` | Lưu trữ=`{br['dataResidency']}` | Tài phán=`{br['disputeForum']}`.",
        "",
        "| Vòng | Nội dung | Còn trống |",
        "|---:|---|---:|",
    ]
    for rnd in analysis["rounds"]:
        lines.append(f"| {rnd['round']} | {rnd['title']} | {rnd['missingCount']} |")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Support Option 1 (manual checklist), Option 2 (round-by-round interview), and status check for saas-profile.json."
    )
    parser.add_argument("--profile", required=True, help="Path to saas-profile.json")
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
