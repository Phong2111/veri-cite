"""
Module Explainability — Hệ thống Explainable AI (XAI) cho VeriCite.

Sinh lý do và giải thích bằng ngôn ngữ tự nhiên (Human-readable explanations)
bằng tiếng Việt cho từng cờ nhãn trích dẫn và cho toàn bộ văn bản tiểu luận.

Đặc điểm:
- Cung cấp lý do cụ thể và minh bạch (Grounding).
- Đối chiếu số liệu định lượng (Metadata score, Cosine similarity, NLI labels).
- Đưa ra khuyến nghị hành động cụ thể (Actionable Recommendations) cho giảng viên và sinh viên.
"""

from typing import Any, Dict, List, Optional

from backend.app.core.constants import ErrorType, VerificationStatus
from backend.app.core.logging import get_logger
from backend.app.modules.decision_engine.rules import DecisionInput, RuleDecision

logger = get_logger(__name__)


class ExplanationGenerator:
    """
    Sinh lời giải thích chi tiết và trực quan theo phương pháp Explainable AI (XAI).
    """

    # Badge icon & màu sắc
    STATUS_LABELS = {
        VerificationStatus.VERIFIED: "🟢 XÁC THỰC (Hợp lệ)",
        VerificationStatus.SUSPICIOUS: "🟡 NGHI NGỜ (Cần xem xét)",
        VerificationStatus.HALLUCINATED: "🔴 ẢO GIÁC / BỊA ĐẶT (Nghiêm trọng)",
        VerificationStatus.METADATA_MISMATCH: "🟠 SAI LỆCH SIÊU DỮ LIỆU (Cần chỉnh sửa)",
        VerificationStatus.UNVERIFIABLE: "⚪ KHÔNG THỂ KIỂM CHỨNG (Thiếu dữ liệu)",
        VerificationStatus.PENDING: "⏳ ĐANG XỬ LÝ",
    }

    def generate_citation_explanation(
        self, decision: RuleDecision, input_data: DecisionInput
    ) -> str:
        """
        Sinh lời giải thích tự nhiên bằng tiếng Việt cho một citation.
        """
        ref = input_data.reference
        v_res = input_data.verification_result
        s_res = input_data.similarity_result
        nli_res = input_data.nli_result

        # 1. Bịa đặt hoàn toàn (Hallucination Type 1)
        if decision.rule_id == "RULE_01_FABRICATED":
            sources = "CrossRef, Semantic Scholar, OpenAlex"
            if v_res and v_res.sources_checked:
                sources = ", ".join([s.value if hasattr(s, "value") else str(s) for s in v_res.sources_checked])
            return (
                f"Nguồn tài liệu không tồn tại trên bất kỳ cơ sở dữ liệu học thuật quốc tế nào ({sources}). "
                f"Tiêu đề '{ref.title or 'N/A'}' và thông tin tác giả có khả năng rất cao là trích dẫn giả "
                f"được sinh ra bởi mô hình ngôn ngữ AI (Hallucination Type 1)."
            )

        # 2. Ghost citation forward (Type 4)
        if decision.rule_id == "RULE_02_GHOST_FORWARD":
            return (
                "Trích dẫn ma trong thân bài: Ký hiệu trích dẫn xuất hiện trong câu văn của bài viết, "
                "nhưng người viết không khai báo mục tài liệu này trong danh mục References cuối bài (Hallucination Type 4)."
            )

        # 3. Không thể kiểm chứng (Unverifiable)
        if decision.rule_id == "RULE_03_UNVERIFIABLE":
            return (
                "Mục tài liệu tham khảo không thể xác minh do thiếu các trường thông tin cơ bản "
                "(như tiêu đề bài báo, danh sách tác giả hoặc mã định danh DOI). "
                "Cần kiểm tra lại cú pháp trích dẫn theo chuẩn IEEE hoặc APA."
            )

        # 4. Sai lệch siêu dữ liệu (Type 2)
        if decision.rule_id == "RULE_04_METADATA_MISMATCH":
            matched_title = ""
            matched_year = ""
            matched_authors = ""
            matched_source = ""
            meta_pct = ""
            if v_res and v_res.matched_record:
                matched_title = f"'{v_res.matched_record.title}'"
                matched_year = f" ({v_res.matched_record.year})" if v_res.matched_record.year else ""
                if v_res.matched_record.authors:
                    matched_authors = f" của {', '.join(v_res.matched_record.authors[:2])}"
                matched_source = f" trên {v_res.matched_record.source.value}"
            if v_res and v_res.metadata_comparison:
                meta_pct = f" (Độ tương đồng metadata: {v_res.metadata_comparison.overall_score * 100:.0f}%)"

            return (
                f"Tài liệu có tồn tại nhưng thông tin bị sai lệch{meta_pct}. "
                f"Dữ liệu thực tế tìm thấy{matched_source}: {matched_title}{matched_authors}{matched_year}. "
                f"Sinh viên có thể đã nhớ nhầm năm xuất bản, gõ sai tên tác giả hoặc sao chép từ nguồn thứ cấp (Hallucination Type 2)."
            )

        # 5. Sai ngữ cảnh (Type 3)
        if decision.rule_id == "RULE_05_CONTEXT_MISMATCH":
            sim_score = s_res.similarity_score if s_res else 0.0
            nli_text = ""
            if nli_res:
                if nli_res.label == "contradiction":
                    nli_text = f", đồng thời mô hình NLI chỉ ra mâu thuẫn trực tiếp (xác suất mâu thuẫn: {nli_res.contradiction_prob * 100:.0f}%)"
                elif nli_res.label == "neutral":
                    nli_text = f", mô hình NLI đánh giá không đủ cơ sở suy diễn (neutral: {nli_res.neutral_prob * 100:.0f}%)"

            reason_prefix = "Nghi ngờ trích dẫn sai ngữ cảnh hoặc mâu thuẫn nội dung"
            if nli_res and nli_res.label == "contradiction" and nli_res.contradiction_prob >= 0.6:
                reason_prefix = "Mâu thuẫn ngữ nghĩa / sai lệch thông tin nghiêm trọng"

            return (
                f"{reason_prefix}: Bài báo gốc có tồn tại, nhưng nội dung câu khẳng định trong bài "
                f"lệch hoặc mâu thuẫn với tóm tắt (abstract) của nguồn "
                f"(Độ tương đồng ngữ nghĩa: {sim_score:.2f}{nli_text}). "
                f"Lưu ý: Độ tương đồng cosine chỉ đo mức độ gần gũi về chủ đề từ vựng; "
                f"mô hình NLI Cross-Encoder được dùng để phát hiện mâu thuẫn hoặc thiếu bằng chứng suy diễn (Hallucination Type 3)."
            )

        # 6. Orphan Reference (Type 4 backward)
        if decision.rule_id == "RULE_06_ORPHAN":
            return (
                "Tài liệu tham khảo mồ côi: Mục tài liệu này được liệt kê trong danh mục tham khảo cuối bài "
                "nhưng hoàn toàn không được nhắc đến hay trích dẫn ở bất kỳ đoạn văn nào trong thân bài. "
                "Có dấu hiệu 'làm đẹp' danh mục tài liệu tham khảo."
            )

        # 7. Verified
        if decision.rule_id == "RULE_07_VERIFIED":
            source_name = ""
            if v_res and v_res.matched_record:
                source_name = f" trên cơ sở dữ liệu {v_res.matched_record.source.value}"
            sim_text = ""
            if s_res and getattr(s_res, "is_applicable", True):
                nli_clause = ""
                if nli_res and nli_res.label == "entailment":
                    nli_clause = f" và được mô hình NLI xác nhận có bằng chứng suy diễn (xác suất suy diễn: {nli_res.entailment_prob * 100:.0f}%)"
                elif decision.metadata.get("nli_skipped_reason") == "multilingual_sbert_only":
                    nli_clause = " (đối sánh ngữ nghĩa bằng Multilingual Sentence-BERT; NLI tiếng Việt chưa bật)"
                sim_text = f" Nội dung câu trích dẫn trong bài tương thích với abstract gốc (Độ tương đồng: {s_res.similarity_score:.2f}{nli_clause})."
            elif s_res and getattr(s_res, "context_status", None) == "UNVERIFIABLE_NO_ABSTRACT":
                sim_text = " Lưu ý: Không thể đối soát ngữ cảnh nội dung do cơ sở dữ liệu tra cứu không cung cấp bản tóm tắt (abstract)."
            elif s_res and getattr(s_res, "context_status", None) == "UNVERIFIABLE_NO_CLAIM":
                sim_text = " Lưu ý: Không tìm thấy câu khẳng định trong thân bài để đối soát nội dung."

            return (
                f"Trích dẫn hợp lệ và đáng tin cậy. Nguồn tài liệu được tìm thấy xác thực{source_name} "
                f"với thông tin xuất bản chuẩn xác.{sim_text}"
            )

        # Mặc định
        return decision.primary_reason

    def generate_recommendation(self, decision: RuleDecision) -> str:
        """
        Sinh khuyến nghị xử lý dành cho Giảng viên / Người chấm.
        """
        if decision.verdict == VerificationStatus.HALLUCINATED:
            if decision.error_type == ErrorType.TYPE_4_GHOST:
                return "Yêu cầu sinh viên rà soát lại thân bài, bổ sung nguồn vào danh mục References hoặc gỡ bỏ marker trích dẫn ma."
            return "Cần yêu cầu sinh viên cung cấp file PDF bài báo gốc hoặc giải trình về nguồn trích dẫn không tồn tại này."

        if decision.verdict == VerificationStatus.METADATA_MISMATCH:
            return "Yêu cầu sinh viên tra cứu lại mã DOI/tên tác giả chính thức và chỉnh sửa lại thông tin trích dẫn cho chính xác."

        if decision.verdict == VerificationStatus.SUSPICIOUS:
            if decision.error_type == ErrorType.TYPE_4_GHOST:
                return "Yêu cầu sinh viên loại bỏ reference mồ côi nếu không sử dụng, hoặc bổ sung vị trí trích dẫn cụ thể trong bài."
            return "Kiểm tra kỹ câu văn trong bài đối chiếu với bài báo gốc để xác nhận sinh viên có diễn giải đúng ý tác giả hay không."

        if decision.verdict == VerificationStatus.UNVERIFIABLE:
            return "Nhắc nhở sinh viên viết lại tài liệu tham khảo theo đúng quy chuẩn định dạng (IEEE hoặc APA 7)."

        return "Nguồn trích dẫn đạt tiêu chuẩn, không cần can thiệp."

    def generate_executive_summary(
        self,
        total: int,
        verified: int,
        suspicious: int,
        hallucinated: int,
        mismatch: int,
        unverifiable: int,
        ghost_forward: int,
        orphan_backward: int,
        integrity_score: float,
    ) -> str:
        """
        Sinh tóm tắt nhận định tổng quan (Executive Summary) cho toàn tài liệu.
        """
        paragraphs = []

        # Đánh giá chung
        if integrity_score >= 90:
            header = f"Tài liệu đạt mức độ liêm chính học thuật XUẤT SẮC ({integrity_score:.1f}/100 điểm)."
        elif integrity_score >= 75:
            header = f"Tài liệu đạt mức độ liêm chính học thuật TỐT ({integrity_score:.1f}/100 điểm), xuất hiện một số sai sót nhỏ."
        elif integrity_score >= 50:
            header = f"Tài liệu ở mức CẦN RÀ SOÁT ({integrity_score:.1f}/100 điểm), phát hiện các vấn đề đáng lưu ý về nguồn trích dẫn."
        else:
            header = f"CẢNH BÁO NGUY CƠ CAO ({integrity_score:.1f}/100 điểm): Phát hiện nhiều dấu hiệu nghiêm trọng về ảo giác trích dẫn."

        paragraphs.append(header)

        # Chi tiết định lượng
        stat_parts = []
        if verified > 0:
            stat_parts.append(f"{verified} nguồn hợp lệ")
        if hallucinated > 0:
            stat_parts.append(f"{hallucinated} nguồn bịa đặt")
        if mismatch > 0:
            stat_parts.append(f"{mismatch} nguồn sai lệch siêu dữ liệu")
        context_suspicious = max(0, suspicious - orphan_backward)
        if context_suspicious > 0:
            stat_parts.append(f"{context_suspicious} trích dẫn sai ngữ cảnh")
        if orphan_backward > 0:
            stat_parts.append(f"{orphan_backward} tài liệu tham khảo mồ côi (chưa trích dẫn trong thân bài)")
        if unverifiable > 0:
            stat_parts.append(f"{unverifiable} nguồn thiếu dữ liệu tra cứu")

        paragraphs.append(f"Trong tổng số {total} tài liệu tham khảo được phân tích: {', '.join(stat_parts)}.")

        # Cảnh báo ghost citations nếu có
        anomaly_parts = []
        if ghost_forward > 0:
            anomaly_parts.append(f"{ghost_forward} trích dẫn ma trong thân bài")
        if anomaly_parts:
            paragraphs.append(f"Bổ sung: Phát hiện {' và '.join(anomaly_parts)}.")

        # Lời khuyên kết luận
        if hallucinated > 0 or ghost_forward > 0:
            paragraphs.append("Khuyến nghị: Giảng viên cần phỏng vấn trực tiếp sinh viên về các nguồn bị gắn cờ đỏ trước khi nghiệm thu điểm số.")
        elif suspicious > 0 or mismatch > 0:
            paragraphs.append("Khuyến nghị: Yêu cầu sinh viên rà soát và chỉnh sửa lại các trích dẫn có cờ vàng và cam.")
        else:
            paragraphs.append("Khuyến nghị: Tài liệu tuân thủ tốt tính liêm chính trong trích dẫn học thuật.")

        return " ".join(paragraphs)
