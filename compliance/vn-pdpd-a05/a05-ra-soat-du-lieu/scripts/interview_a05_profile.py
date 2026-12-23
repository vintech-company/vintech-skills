#!/usr/bin/env python3
"""
Dual-mode field collection helper for Cục A05 dossiers (a05-profile.json):
  - Option 1 (--mode manual-checklist): Export a clean Vietnamese Markdown
    worksheet listing EVERY remaining unfilled field so the user can fill
    sensitive legal/personal info manually offline without pasting it into chat.
  - Option 2 (--mode next-round / --round N): Return ONLY the next concise
    interview round (3–6 Vietnamese questions with examples & legal context)
    so the AI agent can interview the user step-by-step and write answers
    directly into a05-profile.json until 0 missing fields remain.

Pure Python 3 standard library.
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
    r"\[(?:CẦN DOANH NGHIỆP ĐIỀN|TÊN |MÃ SỐ|SỐ |ĐỊA CHỈ|HỌ TÊN|SĐT|QUỐC GIA|DỊCH VỤ|HỢP ĐỒNG|CẦN BỔ SUNG|ĐIỀN|TODO|TBD|CHƯA RÕ|XXX|\.\.\.|ĐANG CẬP NHẬT)[^\]]*\]",
    re.IGNORECASE,
)
SAMPLE_DOMAIN_RE = re.compile(r"(?:@|https?://)(?:www\.)?example\.(?:vn|com)\b", re.IGNORECASE)


@dataclass(frozen=True)
class FieldSpec:
    round_no: int
    round_title: str
    path: str
    label_vi: str
    question_vi: str
    example: str
    kind: str = "string"  # string | number | bool_true | list | date
    sensitive_input: bool = False


FIELD_SPECS: tuple[FieldSpec, ...] = (
    # Round 1: Scope & Organization (ĐKKD)
    FieldSpec(1, "Vòng 1/6 — Phạm vi & Thông tin Pháp nhân (theo GCNĐKDN)", "organization.nameVi",
              "Tên đầy đủ tổ chức (tiếng Việt)", "Tên đầy đủ của doanh nghiệp/tổ chức ghi chính xác trên GCNĐKDN là gì?",
              "Công ty Cổ phần Công nghệ ABC", sensitive_input=True),
    FieldSpec(1, "Vòng 1/6 — Phạm vi & Thông tin Pháp nhân (theo GCNĐKDN)", "organization.enterpriseType",
              "Loại hình doanh nghiệp", "Loại hình doanh nghiệp của bạn là gì (Công ty cổ phần, TNHH, Hộ kinh doanh...)?",
              "Trong nước — Công ty cổ phần"),
    FieldSpec(1, "Vòng 1/6 — Phạm vi & Thông tin Pháp nhân (theo GCNĐKDN)", "organization.taxCode",
              "Mã số doanh nghiệp / MST", "Mã số doanh nghiệp / Mã số thuế (MST) trên ĐKKD là gì?",
              "010xxxxxxx", sensitive_input=True),
    FieldSpec(1, "Vòng 1/6 — Phạm vi & Thông tin Pháp nhân (theo GCNĐKDN)", "organization.businessLicenseNo",
              "Số GCN Đăng ký doanh nghiệp", "Số GCN Đăng ký doanh nghiệp (thường trùng MST với công ty) là gì?",
              "010xxxxxxx", sensitive_input=True),
    FieldSpec(1, "Vòng 1/6 — Phạm vi & Thông tin Pháp nhân (theo GCNĐKDN)", "organization.businessLicenseDate",
              "Ngày cấp GCN ĐKDN", "Ngày cấp GCN Đăng ký doanh nghiệp (lần đầu hoặc lần thay đổi gần nhất, YYYY-MM-DD)?",
              "2024-01-15", kind="date"),
    FieldSpec(1, "Vòng 1/6 — Phạm vi & Thông tin Pháp nhân (theo GCNĐKDN)", "organization.businessLicenseIssuer",
              "Cơ quan cấp GCN ĐKDN", "Cơ quan cấp GCN ĐKDN ghi trên giấy phép là đơn vị nào?",
              "Phòng Đăng ký kinh doanh — Sở Tài chính TP Hà Nội"),
    FieldSpec(1, "Vòng 1/6 — Phạm vi & Thông tin Pháp nhân (theo GCNĐKDN)", "organization.headquartersAddress",
              "Địa chỉ trụ sở chính", "Địa chỉ trụ sở chính ghi chính xác theo ĐKKD là gì?",
              "Số ..., Đường ..., Phường ..., Quận/TP ...", sensitive_input=True),
    FieldSpec(1, "Vòng 1/6 — Phạm vi & Thông tin Pháp nhân (theo GCNĐKDN)", "organization.contactAddress",
              "Địa chỉ liên hệ / giao dịch", "Địa chỉ nhận văn bản/liên hệ (nếu giống trụ sở chính chỉ cần báo 'Giống trụ sở chính')?",
              "Giống trụ sở chính", sensitive_input=True),
    FieldSpec(1, "Vòng 1/6 — Phạm vi & Thông tin Pháp nhân (theo GCNĐKDN)", "organization.phone",
              "Số điện thoại cơ quan", "Số điện thoại liên hệ chính thức của tổ chức?",
              "024-xxxx-xxxx", sensitive_input=True),
    FieldSpec(1, "Vòng 1/6 — Phạm vi & Thông tin Pháp nhân (theo GCNĐKDN)", "organization.email",
              "Email chính thức", "Email liên hệ chính thức của doanh nghiệp (không dùng example.vn)?",
              "lienhe@tencongty.vn", sensitive_input=True),
    FieldSpec(1, "Vòng 1/6 — Phạm vi & Thông tin Pháp nhân (theo GCNĐKDN)", "organization.website",
              "Website chính thức", "Website chính thức (và URL các sản phẩm nếu gộp nhiều sản phẩm)?",
              "https://tencongty.vn"),
    FieldSpec(1, "Vòng 1/6 — Phạm vi & Thông tin Pháp nhân (theo GCNĐKDN)", "organization.businessSectors",
              "Ngành, nghề kinh doanh chính", "Các mã ngành cấp 4 liên quan hoạt động xử lý DLCN (VD: 6201 Lập trình máy vi tính)?",
              "6201 — Lập trình máy vi tính", kind="list"),
    FieldSpec(1, "Vòng 1/6 — Phạm vi & Thông tin Pháp nhân (theo GCNĐKDN)", "organization.enterpriseSize",
              "Quy mô doanh nghiệp (Điều 38 Luật 91)", "Quy mô đơn vị thuộc nhóm nào: Hộ kinh doanh (household), Siêu nhỏ (micro), Nhỏ (small), Vừa (medium), Lớn (large) — và có phải DN khởi nghiệp không?",
              "small (DN nhỏ)"),
    FieldSpec(1, "Vòng 1/6 — Phạm vi & Thông tin Pháp nhân (theo GCNĐKDN)", "organization.legalRepresentative.fullName",
              "Họ tên Người đại diện pháp luật", "Họ và tên đầy đủ của Người đại diện theo pháp luật ký hồ sơ?",
              "Nguyễn Văn A", sensitive_input=True),
    FieldSpec(1, "Vòng 1/6 — Phạm vi & Thông tin Pháp nhân (theo GCNĐKDN)", "organization.legalRepresentative.title",
              "Chức danh Người đại diện pháp luật", "Chức danh của Người đại diện theo pháp luật (Giám đốc / Tổng Giám đốc)?",
              "Giám đốc"),

    # Round 2: DPO (Điều 13–16 NĐ 356)
    FieldSpec(2, "Vòng 2/6 — Bộ phận / Nhân sự Bảo vệ DLCN (DPO — Điều 13–16 NĐ 356)", "dpo.departmentName",
              "Tên Bộ phận BVDLCN", "Tên bộ phận phụ trách bảo vệ DLCN (nếu nội bộ) là gì?",
              "Bộ phận An toàn thông tin & Bảo vệ DLCN"),
    FieldSpec(2, "Vòng 2/6 — Bộ phận / Nhân sự Bảo vệ DLCN (DPO — Điều 13–16 NĐ 356)", "dpo.decisionNo",
              "Số Quyết định chỉ định DPO / Hợp đồng DV", "Số Quyết định chỉ định DPO (nội bộ) hoặc Số Hợp đồng dịch vụ BVDLCN (thuê ngoài)?",
              "01/2026/QĐ-DPO"),
    FieldSpec(2, "Vòng 2/6 — Bộ phận / Nhân sự Bảo vệ DLCN (DPO — Điều 13–16 NĐ 356)", "dpo.decisionDate",
              "Ngày ban hành QĐ DPO / ký HĐ", "Ngày ký Quyết định chỉ định DPO hoặc Hợp đồng dịch vụ DPO (YYYY-MM-DD)?",
              "2026-01-10", kind="date"),
    FieldSpec(2, "Vòng 2/6 — Bộ phận / Nhân sự Bảo vệ DLCN (DPO — Điều 13–16 NĐ 356)", "dpo.fullName",
              "Họ và tên Nhân sự DPO", "Họ và tên nhân sự phụ trách chính về bảo vệ DLCN (DPO)?",
              "Trần Thị B", sensitive_input=True),
    FieldSpec(2, "Vòng 2/6 — Bộ phận / Nhân sự Bảo vệ DLCN (DPO — Điều 13–16 NĐ 356)", "dpo.title",
              "Chức vụ của DPO", "Chức vụ / vị trí công tác hiện tại của nhân sự DPO?",
              "Trưởng phòng Kỹ thuật / DPO"),
    FieldSpec(2, "Vòng 2/6 — Bộ phận / Nhân sự Bảo vệ DLCN (DPO — Điều 13–16 NĐ 356)", "dpo.phone",
              "Số điện thoại DPO", "Số điện thoại công vụ trực tiếp của DPO (công bố cho Cục A05 & chủ thể dữ liệu)?",
              "09xx-xxx-xxx", sensitive_input=True),
    FieldSpec(2, "Vòng 2/6 — Bộ phận / Nhân sự Bảo vệ DLCN (DPO — Điều 13–16 NĐ 356)", "dpo.email",
              "Email công vụ DPO", "Email công vụ của DPO để tiếp nhận yêu cầu quyền chủ thể và làm việc với Cục A05?",
              "dpo@tencongty.vn", sensitive_input=True),
    FieldSpec(2, "Vòng 2/6 — Bộ phận / Nhân sự Bảo vệ DLCN (DPO — Điều 13–16 NĐ 356)", "dpo.educationLevel",
              "Trình độ học vấn DPO", "Trình độ đào tạo của DPO (yêu cầu từ Cao đẳng trở lên theo K2 Điều 13 NĐ 356)?",
              "Đại học"),
    FieldSpec(2, "Vòng 2/6 — Bộ phận / Nhân sự Bảo vệ DLCN (DPO — Điều 13–16 NĐ 356)", "dpo.yearsOfExperience",
              "Số năm kinh nghiệm DPO", "Số năm kinh nghiệm tính từ thời điểm tốt nghiệp (nội bộ >= 2 năm; cá nhân thuê ngoài >= 3 năm)?",
              "3", kind="number"),
    FieldSpec(2, "Vòng 2/6 — Bộ phận / Nhân sự Bảo vệ DLCN (DPO — Điều 13–16 NĐ 356)", "dpo.experienceDomain",
              "Lĩnh vực kinh nghiệm DPO", "Lĩnh vực kinh nghiệm của DPO (CNTT, an ninh mạng, pháp chế, quản trị rủi ro, quản lý nhân sự...)?",
              "Công nghệ thông tin và An toàn thông tin"),
    FieldSpec(2, "Vòng 2/6 — Bộ phận / Nhân sự Bảo vệ DLCN (DPO — Điều 13–16 NĐ 356)", "dpo.hasSpecializedTraining",
              "Đào tạo bồi dưỡng BVDLCN", "Nhân sự DPO đã hoàn thành đào tạo bồi dưỡng chuyên môn BVDLCN chưa (Có/Chưa + tên chứng nhận)?",
              "Có — Chứng nhận hoàn thành khóa đào tạo BVDLCN", kind="bool_true"),
    FieldSpec(2, "Vòng 2/6 — Bộ phận / Nhân sự Bảo vệ DLCN (DPO — Điều 13–16 NĐ 356)", "dpo.hasConfidentialityAgreement",
              "Thỏa thuận bảo mật DPO (K5 Điều 13)", "Doanh nghiệp đã ký Thỏa thuận trách nhiệm bảo mật riêng với nhân sự DPO chưa (bắt buộc K5 Điều 13 — phạt 10–20tr Đ57 NĐ 330/2026 nếu thiếu)?",
              "Có — đã ký ngày ...", kind="bool_true"),

    # Round 3: Deadlines, Scale & Document Meta
    FieldSpec(3, "Vòng 3/6 — Mốc thời gian pháp lý, Số văn bản & Quy mô chủ thể", "processing.role",
              "Vai trò pháp lý xử lý DLCN", "Vai trò chính của đơn vị là: Bên kiểm soát & xử lý DLCN, Bên kiểm soát, hay Bên xử lý?",
              "Bên kiểm soát và xử lý dữ liệu cá nhân"),
    FieldSpec(3, "Vòng 3/6 — Mốc thời gian pháp lý, Số văn bản & Quy mô chủ thể", "processing.systemName",
              "Tên hệ thống / các sản phẩm nộp DPIA", "Tên hệ thống chính (hoặc danh sách các sản phẩm gộp chung trong 1 hồ sơ DPIA này)?",
              "Hệ thống quản lý trường học Vschool (Web CMS + App phụ huynh)"),
    FieldSpec(3, "Vòng 3/6 — Mốc thời gian pháp lý, Số văn bản & Quy mô chủ thể", "processing.firstProcessingDate",
              "Ngày bắt đầu xử lý DLCN đầu tiên", "Ngày hệ thống bắt đầu xử lý DLCN thực tế (YYYY-MM-DD — tính hạn 60 ngày theo Điều 21 Luật 91)?",
              "2026-01-05", kind="date"),
    FieldSpec(3, "Vòng 3/6 — Mốc thời gian pháp lý, Số văn bản & Quy mô chủ thể", "processing.submissionDate",
              "Ngày dự kiến nộp hồ sơ", "Ngày dự kiến ký & nộp hồ sơ lên Cục A05 (YYYY-MM-DD)?",
              "2026-02-20", kind="date"),
    FieldSpec(3, "Vòng 3/6 — Mốc thời gian pháp lý, Số văn bản & Quy mô chủ thể", "processing.totalEstimatedSubjects",
              "Tổng số chủ thể dữ liệu ước tính", "Tổng số lượng chủ thể dữ liệu ước tính hiện tại (đối chiếu ngưỡng 100.000 cơ bản / 10.000 nhạy cảm)?",
              "15000", kind="number"),
    FieldSpec(3, "Vòng 3/6 — Mốc thời gian pháp lý, Số văn bản & Quy mô chủ thể", "processing.dataSubjectGroups",
              "Phân nhóm chủ thể dữ liệu", "Chia theo từng nhóm chủ thể và số lượng ước tính (VD: Phụ huynh ~7.000, Học sinh ~7.500, Giáo viên/NV ~500)?",
              "Khách hàng / Phụ huynh, Học sinh, Nhân sự", kind="list"),
    FieldSpec(3, "Vòng 3/6 — Mốc thời gian pháp lý, Số văn bản & Quy mô chủ thể", "documentMeta.city",
              "Tỉnh / Thành phố lập văn bản", "Địa danh tỉnh/thành phố ghi góc phải đầu văn bản hành chính?",
              "Hà Nội"),
    FieldSpec(3, "Vòng 3/6 — Mốc thời gian pháp lý, Số văn bản & Quy mô chủ thể", "documentMeta.documentDate",
              "Ngày ký ban hành văn bản", "Ngày ghi trên tiêu đề các biểu mẫu thông báo/báo cáo (YYYY-MM-DD)?",
              "2026-02-20", kind="date"),
    FieldSpec(3, "Vòng 3/6 — Mốc thời gian pháp lý, Số văn bản & Quy mô chủ thể", "documentMeta.noticeNoDpia",
              "Số văn bản Thông báo DPIA (Mẫu 02a)", "Số ký hiệu văn bản cho Mẫu 02a theo sổ văn thư nội bộ?",
              "01/2026/TB-DPIA"),

    # Round 4: Infrastructure, Security Reality & Processes (Zero-Hallucination)
    FieldSpec(4, "Vòng 4/6 — Xác nhận Hạ tầng, Bảo mật thực tế & Quy trình (Chống khai khống)", "processing.infrastructureMeasures",
              "Hạ tầng máy chủ / DC thực tế", "Server & CSDL production đang đặt tại Trung tâm dữ liệu nào ở Việt Nam (FPT/Viettel/VNPT/CMC...) hay Cloud nào? Có site DR dự phòng riêng không?",
              "Thuê máy chủ/VPS đặt tại DC Viettel IDC Việt Nam; chưa có site DR riêng"),
    FieldSpec(4, "Vòng 4/6 — Xác nhận Hạ tầng, Bảo mật thực tế & Quy trình (Chống khai khống)", "processing.technicalMeasures",
              "Biện pháp kỹ thuật ĐANG CÓ thực tế", "Xác nhận các biện pháp kỹ thuật ĐÃ triển khai thật (HTTPS, mã hóa mật khẩu, RBAC, backup, audit log...) và biện pháp nào CHƯA có (VD: MFA, DR) để tách sang kế hoạch?",
              "HTTPS TLS 1.3, bcrypt, RBAC theo đơn vị, backup mã hóa hằng ngày", kind="list"),
    FieldSpec(4, "Vòng 4/6 — Xác nhận Hạ tầng, Bảo mật thực tế & Quy trình (Chống khai khống)", "processing.organizationalMeasures",
              "Biện pháp tổ chức & quản lý", "Đơn vị đã có Quy chế nội bộ BVDLCN, NDA nhân sự, đào tạo nhận thức và quy trình trực sự cố 72h (Mẫu 08) chưa?",
              "QĐ DPO, Quy chế BVDLCN, NDA 100% nhân sự, quy trình 72h", kind="list"),
    FieldSpec(4, "Vòng 4/6 — Xác nhận Hạ tầng, Bảo mật thực tế & Quy trình (Chống khai khống)", "processing.securityTestingAndAudit",
              "Kiểm tra, đánh giá ATTT / Pentest", "Thực tế đơn vị có lịch quét lỗ hổng/pentest định kỳ nào chưa (hoặc ghi rõ là kế hoạch thực hiện)?",
              "Rà soát lỗ hổng định kỳ 6 tháng/lần và trước các bản phát hành lớn"),
    FieldSpec(4, "Vòng 4/6 — Xác nhận Hạ tầng, Bảo mật thực tế & Quy trình (Chống khai khống)", "processing.retentionAndDeletionPolicy",
              "Chính sách lưu trữ & xóa (Điều 5 NĐ 356)", "Thời hạn lưu trữ từng loại dữ liệu và quy trình xóa (lưu ý Điều 5 NĐ 356: phản hồi 02 ngày LV, xóa trong 20 ngày hoặc tối đa 30 ngày nếu có bên xử lý)?",
              "Lưu suốt thời gian hợp đồng; chứng từ kế toán 10 năm; xóa trong 20 ngày (30 ngày nếu có bên xử lý)"),
    FieldSpec(4, "Vòng 4/6 — Xác nhận Hạ tầng, Bảo mật thực tế & Quy trình (Chống khai khống)", "processing.consentMechanism",
              "Cơ chế thu thập sự đồng ý (Điều 9 Luật 91)", "Hệ thống thu thập sự đồng ý người dùng ra sao (checkbox tách từng mục đích không tích sẵn, lưu timestamp/IP, xác nhận phụ huynh nếu có trẻ <16 tuổi)?",
              "Checkbox opt-in không tích sẵn khi đăng ký, lưu timestamp/version/IP"),
    FieldSpec(4, "Vòng 4/6 — Xác nhận Hạ tầng, Bảo mật thực tế & Quy trình (Chống khai khống)", "processing.complianceSelfAssessment",
              "Tự đánh giá tuân thủ", "Tóm tắt hiện trạng tự đánh giá mức độ tuân thủ và lịch rà soát định kỳ 06 tháng/lần?",
              "Đã kiểm kê DLCN, chỉ định DPO đủ chuẩn và rà soát định kỳ 6 tháng/lần"),
    FieldSpec(4, "Vòng 4/6 — Xác nhận Hạ tầng, Bảo mật thực tế & Quy trình (Chống khai khống)", "processing.impactOverview",
              "Đánh giá tổng quan tác động", "Tóm tắt sự cần thiết, thuận lợi và các rủi ro trọng yếu khi hệ thống xử lý DLCN?",
              "Cần thiết để vận hành phần mềm; rủi ro chính là phân quyền tenant & rò rỉ dữ liệu nhạy cảm"),

    # Round 5: Related Parties (Phần B) & Cross-Border (DTIA)
    FieldSpec(5, "Vòng 5/6 — Đối tác liên quan (Phần B Mẫu 10) & Dịch vụ nước ngoài (DTIA)", "processing.relatedParties.processors",
              "Danh sách Bên xử lý (Processor — Phần B)", "Liệt kê các đối tác hạ tầng/xử lý dữ liệu trong nước (tên công ty, MST, số hợp đồng: DC, ngân hàng/cổng thanh toán, T-VAN, CA...)?",
              "Công ty DC Việt Nam — MST ... — HĐ số ...", kind="list", sensitive_input=True),
    FieldSpec(5, "Vòng 5/6 — Đối tác liên quan (Phần B Mẫu 10) & Dịch vụ nước ngoài (DTIA)", "processing.riskAssessments",
              "Đánh giá rủi ro (2.1, 2.2, 2.3)", "Xác nhận bảng đánh giá rủi ro 03 khía cạnh (Chủ thể dữ liệu, ATTT hệ thống, ANQG/TTATXH) AI đã dự thảo từ hệ thống?",
              "3 mục R1, R2, R3 kèm mức rủi ro còn lại", kind="list"),

    # Round 6: Attachments (QĐ 778/QĐ-BCA-A05)
    FieldSpec(6, "Vòng 6/6 — Xác nhận Tài liệu đính kèm (QĐ 778/QĐ-BCA-A05)", "attachments.hasDpoDecision",
              "Bản sao QĐ chỉ định DPO / HĐ dịch vụ DPO", "Đã sẵn sàng bản sao Quyết định chỉ định DPO hoặc Hợp đồng thuê dịch vụ DPO để đính kèm chưa (Có/Chưa)?",
              "Có (true)", kind="bool_true"),
    FieldSpec(6, "Vòng 6/6 — Xác nhận Tài liệu đính kèm (QĐ 778/QĐ-BCA-A05)", "attachments.hasDpoQualificationProofs",
              "Giấy tờ chứng minh năng lực DPO (QĐ 778)", "Đã chuẩn bị bản sao bằng cấp, xác nhận thâm niên, chứng nhận đào tạo & Thỏa thuận bảo mật DPO chưa (Có/Chưa)?",
              "Có (true)", kind="bool_true"),
    FieldSpec(6, "Vòng 6/6 — Xác nhận Tài liệu đính kèm (QĐ 778/QĐ-BCA-A05)", "attachments.hasBusinessLicenseCopy",
              "Bản sao GCN Đăng ký doanh nghiệp", "Có đính kèm bản sao GCNĐKDN để Cục A05 đối chiếu nhanh pháp nhân không (Có/Chưa)?",
              "Có (true)", kind="bool_true"),
)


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
    if spec.kind == "number":
        if isinstance(value, bool):
            return True
        if isinstance(value, (int, float)):
            return False
        if isinstance(value, str):
            cleaned = re.sub(r"[.,_\s]", "", value.strip())
            return not cleaned.isdigit()
        return True
    if spec.kind == "list":
        if not isinstance(value, list) or len(value) == 0:
            return True
        return bool(PLACEHOLDER_RE.search(json.dumps(value, ensure_ascii=False)))
    if spec.kind == "date":
        return not (isinstance(value, str) and bool(re.match(r"^\d{4}-\d{2}-\d{2}$", value.strip())))
    # string
    if not isinstance(value, str) or not value.strip():
        return True
    if PLACEHOLDER_RE.search(value) or SAMPLE_DOMAIN_RE.search(value):
        return True
    return False


def collect_dynamic_specs(profile: dict[str, Any]) -> list[FieldSpec]:
    specs: list[FieldSpec] = []
    dpo_mode = str((profile.get("dpo") or {}).get("mode") or "internal").lower()
    proc = profile.get("processing") or {}
    trigger = str(proc.get("updateTriggerType") or "initial").lower()
    cb = profile.get("crossBorder") or {}
    has_cb = bool(cb.get("hasCrossBorderTransfer"))

    for sp in FIELD_SPECS:
        # Adjust Round 2 for external DPO
        if dpo_mode == "external" and sp.path in ("dpo.departmentName", "dpo.hasConfidentialityAgreement"):
            continue
        if trigger != "initial" and sp.path == "processing.firstProcessingDate":
            continue
        specs.append(sp)

    if dpo_mode == "external":
        specs.append(FieldSpec(
            2, "Vòng 2/6 — Bộ phận / Nhân sự Bảo vệ DLCN (DPO — Điều 13–16 NĐ 356)",
            "dpo.externalVendor", "Tên tổ chức / cá nhân cung cấp dịch vụ BVDLCN",
            "Tên tổ chức hoặc cá nhân cung cấp dịch vụ bảo vệ DLCN thuê ngoài (Điều 15–16 NĐ 356)?",
            "Công ty TNHH Dịch vụ Bảo vệ Dữ liệu XYZ", sensitive_input=True,
        ))
        if str((profile.get("dpo") or {}).get("externalType") or "organization").lower() != "individual":
            specs.append(FieldSpec(
                2, "Vòng 2/6 — Bộ phận / Nhân sự Bảo vệ DLCN (DPO — Điều 13–16 NĐ 356)",
                "dpo.externalPersonnelCount", "Số nhân sự đạt chuẩn Điều 15 của tổ chức DV BVDLCN",
                "Tổ chức dịch vụ BVDLCN có bao nhiêu nhân sự đạt chuẩn Điều 15 (Điều 16 yêu cầu tối thiểu 03 nhân sự)?",
                "3", kind="number",
            ))

    if trigger != "initial":
        specs.append(FieldSpec(
            3, "Vòng 3/6 — Mốc thời gian pháp lý, Số văn bản & Quy mô chủ thể",
            "processing.previousSubmissionRef", "Số & Ngày tiếp nhận hồ sơ lần trước",
            "Số văn bản / mã tiếp nhận và ngày nộp hồ sơ lần trước là gì?",
            "HS-A05-2026/001 ngày 20/02/2026",
        ))
        specs.append(FieldSpec(
            3, "Vòng 3/6 — Mốc thời gian pháp lý, Số văn bản & Quy mô chủ thể",
            "processing.updateReason", "Lý do & Nội dung cập nhật (Mẫu 03a)",
            "Tóm tắt lý do và nội dung thay đổi so với hồ sơ đã nộp?",
            "Bổ sung ngành nghề xử lý DLCN và thay đổi nhà cung cấp hạ tầng",
        ))
        specs.append(FieldSpec(
            3, "Vòng 3/6 — Mốc thời gian pháp lý, Số văn bản & Quy mô chủ thể",
            "documentMeta.noticeNoUpdate", "Số văn bản Thông báo cập nhật (Mẫu 03a)",
            "Số ký hiệu văn bản cho Mẫu 03a?",
            "01/2026/TB-CNHS",
        ))
        if trigger == "urgent_10d":
            specs.append(FieldSpec(
                3, "Vòng 3/6 — Mốc thời gian pháp lý, Số văn bản & Quy mô chủ thể",
                "processing.changeEventDate", "Ngày phát sinh sự kiện thay đổi (hạn 10 ngày)",
                "Sự kiện thay đổi phát sinh ngày nào (YYYY-MM-DD — tính hạn đột xuất 10 ngày K2 Điều 20 NĐ 356)?",
                "2026-08-20", kind="date",
            ))

    if has_cb:
        specs.append(FieldSpec(
            5, "Vòng 5/6 — Đối tác liên quan (Phần B Mẫu 10) & Dịch vụ nước ngoài (DTIA)",
            "crossBorder.firstTransferDate", "Ngày bắt đầu chuyển DLCN ra nước ngoài",
            "Ngày đầu tiên chuyển DLCN ra nước ngoài thực tế (YYYY-MM-DD — tính hạn 60 ngày Điều 20 Luật 91)?",
            "2026-01-10", kind="date",
        ))
        specs.append(FieldSpec(
            5, "Vòng 5/6 — Đối tác liên quan (Phần B Mẫu 10) & Dịch vụ nước ngoài (DTIA)",
            "documentMeta.noticeNoDtia", "Số văn bản Thông báo DTIA (Mẫu 01a)",
            "Số ký hiệu văn bản cho Mẫu 01a?",
            "01/2026/TB-DTIA",
        ))
        specs.append(FieldSpec(
            5, "Vòng 5/6 — Đối tác liên quan (Phần B Mẫu 10) & Dịch vụ nước ngoài (DTIA)",
            "crossBorder.transfers", "Chi tiết từng Bên nhận nước ngoài (Mẫu 09)",
            "Xác nhận tên pháp nhân, quốc gia, region, loại miễn trừ (exemptionBasis), số chủ thể, DPA, pháp luật nước nhận và ý kiến DPO cho từng dịch vụ nước ngoài?",
            "AWS Singapore (ap-southeast-1) — AWS DPA", kind="list",
        ))
        specs.append(FieldSpec(
            6, "Vòng 6/6 — Xác nhận Tài liệu đính kèm (QĐ 778/QĐ-BCA-A05)",
            "attachments.hasDpaContracts", "Bản sao Hợp đồng / Phụ lục DPA (Điều 17 NĐ 356)",
            "Đã có bản sao Hợp đồng / Phụ lục DPA đủ 07 điều khoản Điều 17 NĐ 356 cho từng Bên nhận nước ngoài chưa (Có/Chưa)?",
            "Có (true)", kind="bool_true",
        ))

    return specs


def analyze_profile(profile: dict[str, Any]) -> dict[str, Any]:
    specs = collect_dynamic_specs(profile)
    missing_by_round: dict[int, list[dict[str, Any]]] = {}
    round_titles: dict[int, str] = {}
    total = len(specs)
    missing_count = 0

    for sp in specs:
        round_titles[sp.round_no] = sp.round_title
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
    for rno in sorted(round_titles):
        items = missing_by_round.get(rno, [])
        rounds.append({
            "round": rno,
            "title": round_titles[rno],
            "missingCount": len(items),
            "items": items,
        })

    return {
        "totalCheckedFields": total,
        "completedFields": completed,
        "missingFields": missing_count,
        "isComplete": missing_count == 0,
        "rounds": rounds,
    }


def render_manual_checklist_md(profile_path: Path, analysis: dict[str, Any]) -> str:
    lines = [
        "# Phiếu Tổng hợp Các Mục Cần Tự Điền Thủ công (Option 1 — Hồ sơ Cục A05)",
        "",
        f"- **Tệp dữ liệu gốc:** `{profile_path}`",
        f"- **Tiến độ hiện tại:** Đã có `{analysis['completedFields']}/{analysis['totalCheckedFields']}` mục · Còn **`{analysis['missingFields']}` mục cần tự điền**.",
        "",
        "> **Cách hoàn thiện nhanh & bảo mật tuyệt đối (không cần dán thông tin nhạy cảm vào chat AI):**",
        "> 1. Mở tệp `a05-profile.json` ngay trên máy của bạn và điền các trường liệt kê dưới đây (mỗi mục đã ghi rõ đúng khóa JSON & ví dụ định dạng).",
        "> 2. Chạy lại `render_a05_html.py --profile a05-profile.json --out ./ho-so-a05 --suite all` để tự động cập nhật đồng bộ toàn bộ 08 biểu mẫu HTML.",
        "> 3. Chạy `validate_a05_dossier.py --profile a05-profile.json --dossier ./ho-so-a05` để kiểm định đạt **`PASS (0 FAIL)`** trước khi in PDF ký số.",
        "",
    ]

    if analysis["isComplete"]:
        lines.append("**Tuyệt vời!** Không còn mục nào bị bỏ trống trong `a05-profile.json` — bạn có thể chuyển sang chạy `render_a05_html.py` và `validate_a05_dossier.py`.")
        return "\n".join(lines) + "\n"

    for rnd in analysis["rounds"]:
        if not rnd["items"]:
            continue
        lines.append(f"## {rnd['title']} ({rnd['missingCount']} mục còn trống)")
        lines.append("")
        lines.append("| # | Mục cần điền | Khóa trong `a05-profile.json` | Gợi ý / Ví dụ định dạng | Nhạy cảm? |")
        lines.append("|---:|---|---|---|---|")
        for idx, item in enumerate(rnd["items"], start=1):
            sens_badge = "Nhạy cảm (điền trên máy)" if item["sensitiveInput"] else "Bình thường"
            lines.append(
                f"| {idx} | **{item['labelVi']}** | `{item['path']}` | {item['example']} | {sens_badge} |"
            )
        lines.append("")

    return "\n".join(lines) + "\n"


def render_next_round_md(analysis: dict[str, Any], target_round: int | None, batch_size: int) -> str:
    if analysis["isComplete"]:
        return (
            f"# Hoàn tất Phỏng vấn (`{analysis['completedFields']}/{analysis['totalCheckedFields']}` mục)\n\n"
            "Không còn trường bắt buộc nào bị bỏ trống trong `a05-profile.json`. "
            "Bước tiếp theo: chạy `render_a05_html.py` để xuất toàn bộ biểu mẫu HTML và `validate_a05_dossier.py` để kiểm định trước khi nộp Cục A05.\n"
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
        "> *Lưu ý cho người dùng: Với thông tin nhạy cảm bạn chưa muốn nhập ngay, cứ trả lời `\"để trống\"` — AI sẽ giữ nguyên ô `[CẦN DOANH NGHIỆP ĐIỀN]` để bạn tự điền trên máy sau.*",
        "",
    ]
    for idx, item in enumerate(batch, start=1):
        lines.append(f"{idx}. **{item['labelVi']}** (`{item['path']}`)")
        lines.append(f"   - Câu hỏi: {item['questionVi']}")
        lines.append(f"   - Ví dụ: `{item['example']}`")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Support Option 1 (manual checklist) and Option 2 (round-by-round AI interview) for a05-profile.json."
    )
    parser.add_argument("--profile", required=True, help="Path to a05-profile.json")
    parser.add_argument(
        "--mode",
        choices=["manual-checklist", "next-round"],
        default="next-round",
        help="manual-checklist (Option 1) or next-round (Option 2, default)",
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
        json_path.write_text(json.dumps(analysis, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[OK] Wrote JSON analysis to {json_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
