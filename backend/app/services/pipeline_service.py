"""
Pipeline Service — Orchestrator xử lý khép kín từ PDF đến Báo cáo nhãn Đỏ/Vàng/Xanh.

Quy trình tuần tự:
1. Trích xuất PDF & phân tách vùng Body/References (PDFExtractor - Tầng 1)
2. Bóc tách References list (ReferenceListParser - Tầng 1)
3. Bóc tách In-text Citations & Claims (InTextParser - Tầng 1)
4. Ghép cặp lưỡng phân & phát hiện Ghost/Orphan (CitationMapper - Tầng 1)
5. Xác minh sự tồn tại & siêu dữ liệu đa CSDL (VerificationService - Tầng 2)
6. Đo độ tương đồng ngữ nghĩa & suy diễn logic (SimilarityChecker & NLIChecker - Tầng 3)
7. Tổng hợp quyết định Neuro-Symbolic & XAI (DecisionEngine - Rules + Explainability + Score)
8. Xuất DocumentVerificationReport hoàn chỉnh.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from backend.app.core.config import Settings, get_settings
from backend.app.core.constants import CitationStyle, ErrorType, VerificationStatus
from backend.app.core.logging import get_logger
from backend.app.modules.decision_engine import (
    DecisionEngine,
    DecisionInput,
    ExplanationGenerator,
    NeuroSymbolicRuleEngine,
    ScoreCalculator,
)
from backend.app.modules.neuro_checker.nli_checker import NLIChecker
from backend.app.modules.neuro_checker.similarity import SimilarityChecker
from backend.app.modules.parser.citation_mapper import CitationMapper, MappingResult
from backend.app.modules.parser.intext_parser import InTextParser
from backend.app.modules.parser.pdf_extractor import PDFExtractor
from backend.app.modules.parser.ref_list_parser import ReferenceListParser
from backend.app.modules.validator.verification_service import VerificationService
from backend.app.schemas.citation import InTextCitation, ReferenceEntry
from backend.app.schemas.document import ExtractedDocument
from backend.app.schemas.report import (
    CitationVerificationReport,
    DocumentVerificationReport,
)

logger = get_logger(__name__)


class DocumentPipelineService:
    """
    Dịch vụ điều phối toàn bộ pipeline VeriCite.
    """

    def __init__(
        self,
        settings: Optional[Settings] = None,
        pdf_extractor: Optional[PDFExtractor] = None,
        ref_parser: Optional[ReferenceListParser] = None,
        intext_parser: Optional[InTextParser] = None,
        citation_mapper: Optional[CitationMapper] = None,
        verification_service: Optional[VerificationService] = None,
        similarity_checker: Optional[SimilarityChecker] = None,
        nli_checker: Optional[NLIChecker] = None,
        decision_engine: Optional[DecisionEngine] = None,
    ) -> None:
        self.settings = settings or get_settings()

        # Tầng 1: Parsers
        self.pdf_extractor = pdf_extractor or PDFExtractor()
        self.ref_parser = ref_parser or ReferenceListParser()
        self.intext_parser = intext_parser or InTextParser()
        self.citation_mapper = citation_mapper or CitationMapper()

        # Tầng 2: Existence Validator
        self.verification_service = verification_service or VerificationService(
            settings=self.settings
        )

        # Tầng 3: Neuro Similarity & NLI
        self.similarity_checker = similarity_checker or SimilarityChecker(
            settings=self.settings
        )
        self.nli_checker = nli_checker or (
            NLIChecker(settings=self.settings) if self.settings.NLI_ENABLED else None
        )

        # Decision Engine & XAI
        self.decision_engine = decision_engine or DecisionEngine(settings=self.settings)

    def process_pdf_file(
        self,
        file_path: Union[str, Path],
        run_neuro_checker: bool = True,
    ) -> DocumentVerificationReport:
        """
        Xử lý tài liệu từ file PDF trên đĩa.
        """
        path = Path(file_path)
        logger.info("Starting VeriCite pipeline for file: %s", path.name)
        extracted_doc = self.pdf_extractor.extract_from_file(str(path))
        return self.process_extracted_document(
            extracted_doc=extracted_doc,
            filename=path.name,
            run_neuro_checker=run_neuro_checker,
        )

    def process_pdf_bytes(
        self,
        pdf_bytes: bytes,
        filename: Optional[str] = "document.pdf",
        run_neuro_checker: bool = True,
    ) -> DocumentVerificationReport:
        """
        Xử lý tài liệu từ bytes (khi người dùng tải file lên API).
        """
        logger.info("Starting VeriCite pipeline for uploaded bytes: %s", filename)
        extracted_doc = self.pdf_extractor.extract_from_bytes(pdf_bytes, filename=filename)
        return self.process_extracted_document(
            extracted_doc=extracted_doc,
            filename=filename,
            run_neuro_checker=run_neuro_checker,
        )

    def process_extracted_document(
        self,
        extracted_doc: ExtractedDocument,
        filename: Optional[str] = None,
        run_neuro_checker: bool = True,
    ) -> DocumentVerificationReport:
        """
        Thực hiện toàn bộ luồng kiểm tra trên ExtractedDocument.
        """
        doc_filename = filename or extracted_doc.filename or "unknown.pdf"

        # ---------------------------------------------------------------------
        # BƯỚC 1: TẦNG 1 — BÓC TÁCH REFERENCES & IN-TEXT CITATIONS
        # ---------------------------------------------------------------------
        raw_ref_text = extracted_doc.references_raw_text or ""
        body_text = extracted_doc.body_text or ""

        # Nếu không tự phân tách được references_raw_text, thử parse từ full_text
        if not raw_ref_text.strip() and extracted_doc.full_text:
            logger.warning("references_raw_text is empty, fallback to full_text segment")
            raw_ref_text = extracted_doc.full_text

        # Bóc tách danh mục references
        references: List[ReferenceEntry] = self.ref_parser.parse_references(
            raw_ref_text, expected_style=extracted_doc.detected_style
        )
        logger.info("Extracted %d reference entries from references list", len(references))

        # Bóc tách in-text citations từ thân bài
        detected_style = (
            extracted_doc.detected_style
            if extracted_doc.detected_style != CitationStyle.UNKNOWN
            else (references[0].style if references else CitationStyle.IEEE)
        )
        parsed_citations = self.intext_parser.parse(body_text, style=detected_style)
        logger.info("Extracted %d in-text citations from body text", len(parsed_citations))

        # Ghép cặp In-text và References + phát hiện Ghost / Orphan
        mapping_result: MappingResult = self.citation_mapper.map_citations(
            parsed_citations=parsed_citations,
            reference_entries=references,
            style=detected_style,
        )

        orphan_ref_ids = {ref.ref_id for ref in mapping_result.orphan_references}
        ghost_warnings_data = [w.model_dump() for w in mapping_result.ghost_warnings]

        # Nhóm in-text citations theo matched_ref_id
        intext_by_ref: Dict[str, List[InTextCitation]] = {}
        for cit in mapping_result.mapped_citations:
            if cit.matched_ref_id:
                intext_by_ref.setdefault(cit.matched_ref_id, []).append(cit)

        # ---------------------------------------------------------------------
        # BƯỚC 2 & 3: TẦNG 2 (EXISTENCE) & TẦNG 3 (NEURO SIMILARITY)
        # ---------------------------------------------------------------------
        citation_reports: List[CitationVerificationReport] = []

        for ref in references:
            is_orphan = ref.ref_id in orphan_ref_ids
            matched_citations = intext_by_ref.get(ref.ref_id, [])

            # Gọi Tầng 2: Existence Validator
            v_res = self.verification_service.verify_reference(ref)

            # Gọi Tầng 3: Neuro Similarity & NLI (nếu nguồn có abstract và có in-text claim)
            s_res = None
            nli_res = None

            if run_neuro_checker and v_res and v_res.abstract_text and matched_citations:
                # Tìm claim sentence có độ dài và ý nghĩa tốt nhất
                claim_texts = [
                    c.claim_sentence.strip()
                    for c in matched_citations
                    if c.claim_sentence and len(c.claim_sentence.strip()) > 15
                ]
                if claim_texts:
                    primary_claim = max(claim_texts, key=len)
                    try:
                        s_res = self.similarity_checker.compute_similarity(
                            claim=primary_claim,
                            abstract=v_res.abstract_text,
                        )

                        # Nếu tương đồng nằm trong vùng xám và NLI được bật
                        if (
                            self.nli_checker
                            and self.similarity_checker._threshold_low
                            <= s_res.similarity_score
                            < self.similarity_checker._threshold_high
                        ):
                            nli_res = self.nli_checker.check_entailment(
                                premise=v_res.abstract_text,
                                hypothesis=primary_claim,
                            )
                    except Exception as e:
                        logger.error(
                            "Error running neuro similarity for ref_id=%s: %s",
                            ref.ref_id,
                            e,
                        )

            # -----------------------------------------------------------------
            # BƯỚC 4: DECISION ENGINE (NEURO-SYMBOLIC + XAI)
            # -----------------------------------------------------------------
            decision_input = DecisionInput(
                reference=ref,
                in_text_citations=matched_citations,
                verification_result=v_res,
                similarity_result=s_res,
                nli_result=nli_res,
                is_orphan=is_orphan,
                is_ghost=False,
            )

            report_item = self.decision_engine.process_citation(decision_input)
            citation_reports.append(report_item)

        # ---------------------------------------------------------------------
        # BƯỚC 5: XỬ LÝ GHOST CITATIONS (FORWARD GHOST - TRÍCH DẪN MA TRONG THÂN BÀI)
        # ---------------------------------------------------------------------
        for ghost in mapping_result.ghost_citations:
            dummy_ref = ReferenceEntry(
                ref_id=ghost.citation_id or ghost.marker,
                raw_text=f"Trích dẫn ma trong bài: {ghost.marker}",
                style=detected_style,
                title=f"Ghost Citation: {ghost.marker}",
            )
            ghost_input = DecisionInput(
                reference=dummy_ref,
                in_text_citations=[ghost],
                verification_result=None,
                similarity_result=None,
                nli_result=None,
                is_orphan=False,
                is_ghost=True,
            )
            ghost_report = self.decision_engine.process_citation(ghost_input)
            citation_reports.append(ghost_report)

        # ---------------------------------------------------------------------
        # BƯỚC 6: TỔNG HỢP DOCUMENT REPORT HOÀN CHỈNH
        # ---------------------------------------------------------------------
        doc_report = self.decision_engine.aggregate_document_report(
            citations=citation_reports,
            filename=doc_filename,
            ghost_warnings=ghost_warnings_data,
            ghost_forward_count=len(mapping_result.ghost_citations),
            orphan_backward_count=len(mapping_result.orphan_references),
        )

        logger.info(
            "VeriCite pipeline completed for '%s' | Score: %.1f | Status: %s | Citations: %d",
            doc_filename,
            doc_report.integrity_score,
            doc_report.verdict_status,
            len(doc_report.citations),
        )

        return doc_report
