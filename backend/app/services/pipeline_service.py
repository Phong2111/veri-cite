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

from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
import re
import threading
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

from backend.app.core.config import Settings, get_settings
from backend.app.core.constants import ErrorType, VerificationStatus
from backend.app.core.logging import get_logger
from backend.app.schemas.citation import CitationStyle, InTextCitation, ReferenceEntry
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
from backend.app.schemas.document import ExtractedDocument
from backend.app.schemas.report import (
    CitationVerificationReport,
    DocumentVerificationReport,
)

logger = get_logger(__name__)

ProgressCallback = Callable[[str, int, Optional[str]], None]


@dataclass(frozen=True)
class AnalysisPreferences:
    """Per-request analysis preferences (thread-safe override without mutating singleton Settings)."""

    citation_style: Optional[CitationStyle] = None
    similarity_threshold: Optional[float] = None
    multilingual_similarity_threshold: Optional[float] = None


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

    def reconfigure(self) -> None:
        """
        Áp dụng cấu hình runtime (admin Settings) lên các thành phần đã khởi tạo
        mà không phải nạp lại model ML: ngưỡng similarity, NLI, và các nguồn Tier 2.
        """
        threshold = self.settings.SIMILARITY_THRESHOLD
        multi_threshold = getattr(self.settings, "MULTILINGUAL_SIMILARITY_THRESHOLD", 0.42)
        base_high = getattr(self.settings, "SIMILARITY_HIGH_THRESHOLD", 0.65)
        effective_high = max(
            base_high,
            min(0.98, round(max(threshold, multi_threshold) + 0.10, 2)),
        )
        sim_checker = getattr(self, "similarity_checker", None)
        if sim_checker is not None:
            if hasattr(sim_checker, "_threshold_low"):
                sim_checker._threshold_low = threshold
            if hasattr(sim_checker, "_multilingual_threshold_low"):
                sim_checker._multilingual_threshold_low = multi_threshold
            if hasattr(sim_checker, "_threshold_high"):
                sim_checker._threshold_high = effective_high
        rule_engine = getattr(getattr(self, "decision_engine", None), "rule_engine", None)
        if rule_engine is not None:
            if hasattr(rule_engine, "sim_low_threshold"):
                rule_engine.sim_low_threshold = threshold
            if hasattr(rule_engine, "multilingual_sim_low_threshold"):
                rule_engine.multilingual_sim_low_threshold = multi_threshold
            if hasattr(rule_engine, "sim_high_threshold"):
                rule_engine.sim_high_threshold = effective_high
        vs = getattr(self, "verification_service", None)
        if vs is not None:
            if hasattr(vs, "reconfigure"):
                vs.reconfigure()
            else:
                for attr in ("_crossref", "_semantic_scholar", "_openalex", "_vn_local", "_doaj", "_core"):
                    client = getattr(vs, attr, None)
                    if client is not None and hasattr(client, "reconfigure"):
                        client.reconfigure()
        nli_checker = getattr(self, "nli_checker", None)
        if nli_checker is not None and hasattr(nli_checker, "reconfigure"):
            nli_checker.reconfigure()

    def _configured_default_style(self) -> Optional[CitationStyle]:
        """Phong cách mặc định do admin cấu hình (None nếu để Auto-detect)."""
        raw = str(getattr(self.settings, "DEFAULT_CITATION_STYLE", "UNKNOWN") or "UNKNOWN").upper()
        if raw in ("APA", "IEEE"):
            return CitationStyle(raw)
        return None

    def process_pdf_file(
        self,
        file_path: Union[str, Path],
        run_neuro_checker: bool = True,
        progress_callback: Optional[ProgressCallback] = None,
        preferences: Optional[AnalysisPreferences] = None,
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
            progress_callback=progress_callback,
            preferences=preferences,
        )

    def process_pdf_bytes(
        self,
        pdf_bytes: bytes,
        filename: Optional[str] = "document.pdf",
        run_neuro_checker: bool = True,
        progress_callback: Optional[ProgressCallback] = None,
        preferences: Optional[AnalysisPreferences] = None,
    ) -> DocumentVerificationReport:
        """
        Xử lý tài liệu từ bytes (khi người dùng tải file lên API).
        """
        logger.info("Starting VeriCite pipeline for uploaded bytes: %s", filename)
        if progress_callback:
            try:
                progress_callback("extract", 5, "Extracting text and metadata from PDF...")
            except Exception as e:
                logger.warning("progress_callback error: %s", e)

        extracted_doc = self.pdf_extractor.extract_from_bytes(pdf_bytes, filename=filename)
        return self.process_extracted_document(
            extracted_doc=extracted_doc,
            filename=filename,
            run_neuro_checker=run_neuro_checker,
            progress_callback=progress_callback,
            preferences=preferences,
        )

    def process_extracted_document(
        self,
        extracted_doc: ExtractedDocument,
        filename: Optional[str] = None,
        run_neuro_checker: bool = True,
        progress_callback: Optional[ProgressCallback] = None,
        preferences: Optional[AnalysisPreferences] = None,
    ) -> DocumentVerificationReport:
        """
        Thực hiện toàn bộ luồng kiểm tra trên ExtractedDocument.
        """
        def _emit(step: str, percent: int, msg: Optional[str] = None):
            if progress_callback:
                try:
                    progress_callback(step, percent, msg)
                except Exception as exc:
                    logger.warning("progress_callback error: %s", exc)

        doc_filename = filename or extracted_doc.filename or "unknown.pdf"

        # ---------------------------------------------------------------------
        # BƯỚC 1: TẦNG 1 — BÓC TÁCH REFERENCES & IN-TEXT CITATIONS
        # ---------------------------------------------------------------------
        _emit("extract", 12, "Parsing document body and bibliography sections...")
        raw_ref_text = extracted_doc.references_raw_text or ""
        body_text = extracted_doc.body_text or ""

        # Nếu không tự phân tách được references_raw_text, thử parse từ full_text
        if not raw_ref_text.strip() and extracted_doc.full_text:
            logger.warning("references_raw_text is empty, fallback to full_text segment")
            raw_ref_text = extracted_doc.full_text

        # Bóc tách danh mục references (tôn trọng user citation_style khi user chọn rõ APA/IEEE)
        user_style = (
            preferences.citation_style
            if (preferences and preferences.citation_style in (CitationStyle.APA, CitationStyle.IEEE))
            else None
        )
        expected_ref_style = (
            user_style
            if user_style is not None
            else (
                extracted_doc.detected_style
                if extracted_doc.detected_style != CitationStyle.UNKNOWN
                else self._configured_default_style()
            )
        )
        references: List[ReferenceEntry] = self.ref_parser.parse_references(
            raw_ref_text, expected_style=expected_ref_style
        )
        logger.info("Extracted %d reference entries from references list", len(references))

        # Bóc tách in-text citations từ thân bài
        configured_style = user_style or self._configured_default_style()
        if user_style is not None:
            detected_style = user_style
        elif extracted_doc.detected_style != CitationStyle.UNKNOWN:
            detected_style = extracted_doc.detected_style
        elif references:
            detected_style = references[0].style
            if detected_style == CitationStyle.UNKNOWN and configured_style:
                detected_style = configured_style
        else:
            detected_style = configured_style or CitationStyle.IEEE

        paren_num_refs = sum(
            1 for r in references
            if re.match(r"^\s*(?:\d{1,3}\)|\(\d{1,3}\))\s+", r.raw_text or "")
        )
        apa_style_refs = sum(1 for r in references if r.style == CitationStyle.APA)
        allow_paren_numeric = (paren_num_refs >= 2 and apa_style_refs < 2)
        ref_styles = {r.style for r in references if r.style != CitationStyle.UNKNOWN}
        has_bracket_refs = any(re.match(r"^\s*\[\d+\]", r.raw_text or "") for r in references)
        allow_mixed = (
            len(ref_styles) >= 2
            or (
                has_bracket_refs
                and bool(re.search(r"\[[1-9]\d*(?:\s*[-–,;]\s*[1-9]\d*)*\]", body_text))
                and bool(re.search(r"\([A-Za-zÀ-ỹ][^()]{1,80}(?:19|20)\d{2}[a-z]?\)", body_text))
            )
        )
        parsed_citations = self.intext_parser.parse(
            body_text,
            style=detected_style,
            allow_paren_numeric=allow_paren_numeric,
            allow_mixed=allow_mixed,
        )
        logger.info("Extracted %d in-text citations from body text", len(parsed_citations))

        # Ghép cặp In-text và References + phát hiện Ghost / Orphan
        _emit("extract", 20, "Resolving citation pairs and detecting ghost/orphan citations...")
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

        _emit("extract", 25, f"Extracted {len(references)} references and {len(parsed_citations)} in-text citations")

        # ---------------------------------------------------------------------
        # ---------------------------------------------------------------------
        # BƯỚC 2: TẦNG 2 — XÁC MINH SỰ TỒN TẠI (EXISTENCE VALIDATOR ĐA LUỒNG)
        # ---------------------------------------------------------------------
        total_refs = len(references)
        _emit("verify", 25, f"Verifying {total_refs} references against academic databases...")
        verification_results: Dict[str, Any] = {}

        max_workers = max(1, getattr(self.settings, "MAX_CONCURRENT_API_CALLS", 4))

        if total_refs <= 1 or max_workers <= 1:
            for idx, ref in enumerate(references):
                v_res = self.verification_service.verify_reference(ref)
                verification_results[ref.ref_id] = v_res

                cur_pct = 25 + int(35 * ((idx + 1) / max(1, total_refs)))
                ref_label = (ref.title[:30] + "...") if ref.title else (ref.doi or ref.ref_id)
                _emit("verify", cur_pct, f"Verified [{idx + 1}/{total_refs}]: {ref_label}")
        else:
            completed_count = 0
            progress_lock = threading.Lock()

            def _verify_single(ref_item: ReferenceEntry) -> Tuple[str, Any, str]:
                res = self.verification_service.verify_reference(ref_item)
                label = (ref_item.title[:30] + "...") if ref_item.title else (ref_item.doi or ref_item.ref_id)
                return ref_item.ref_id, res, label

            with ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="cit-verify") as executor:
                future_to_ref = {executor.submit(_verify_single, ref): ref for ref in references}
                for future in as_completed(future_to_ref):
                    ref_id, v_res, ref_label = future.result()
                    verification_results[ref_id] = v_res

                    with progress_lock:
                        completed_count += 1
                        cur_pct = 25 + int(35 * (completed_count / max(1, total_refs)))
                        _emit("verify", cur_pct, f"Verified [{completed_count}/{total_refs}]: {ref_label}")

        # ---------------------------------------------------------------------
        # BƯỚC 3: TẦNG 3 — SO SÁNH NGỮ NGHĨA & SUY DIỄN LOGIC (NEURO CHECKER)
        # ---------------------------------------------------------------------
        _emit("compare", 60, "Evaluating claim-source semantic alignment and NLI...")
        similarity_results: Dict[str, Any] = {}
        nli_results: Dict[str, Any] = {}

        neuro_candidates = []
        if run_neuro_checker:
            for ref in references:
                v_res = verification_results.get(ref.ref_id)
                matched_citations = intext_by_ref.get(ref.ref_id, [])
                if v_res and matched_citations:
                    claim_texts = [
                        c.claim_sentence.strip()
                        for c in matched_citations
                        if c.claim_sentence and len(c.claim_sentence.strip()) > 15
                    ]
                    if claim_texts:
                        primary_claim = max(claim_texts, key=len)
                        if v_res.abstract_text:
                            neuro_candidates.append((ref.ref_id, v_res.abstract_text, primary_claim))
                        elif v_res.status == VerificationStatus.VERIFIED:
                            # Ghi nhận rõ UNVERIFIABLE_NO_ABSTRACT (không quy kết Type 3)
                            similarity_results[ref.ref_id] = self.similarity_checker.compute_similarity(
                                claim=primary_claim,
                                abstract="",
                            )

        user_thr_override = (
            preferences.similarity_threshold
            if (preferences and preferences.similarity_threshold is not None)
            else None
        )
        user_ml_thr_override = (
            preferences.multilingual_similarity_threshold
            if (preferences and preferences.multilingual_similarity_threshold is not None)
            else user_thr_override
        )

        total_neuro = len(neuro_candidates)
        if total_neuro == 0:
            _emit("compare", 85, "Context comparison complete (no abstracts required check).")
        else:
            for n_idx, (ref_id, abstract_text, primary_claim) in enumerate(neuro_candidates):
                try:
                    if user_thr_override is not None:
                        try:
                            s_res = self.similarity_checker.compute_similarity_chunked(
                                claim=primary_claim,
                                abstract=abstract_text,
                                threshold_low=user_thr_override,
                            )
                        except TypeError:
                            s_res = self.similarity_checker.compute_similarity_chunked(
                                claim=primary_claim,
                                abstract=abstract_text,
                            )
                    else:
                        s_res = self.similarity_checker.compute_similarity_chunked(
                            claim=primary_claim,
                            abstract=abstract_text,
                        )
                    similarity_results[ref_id] = s_res

                    detected_lang = getattr(s_res, "language_detected", "en") or "en"
                    if detected_lang != "en" and user_ml_thr_override is not None:
                        low_thr = user_ml_thr_override
                    elif user_thr_override is not None:
                        low_thr = user_thr_override
                    else:
                        get_thr = getattr(self.similarity_checker, "get_threshold_low_for_language", None)
                        raw_thr = get_thr(detected_lang) if callable(get_thr) else None
                        low_thr = (
                            raw_thr
                            if isinstance(raw_thr, (int, float))
                            else self.similarity_checker._threshold_low
                        )

                    # Chỉ chạy NLI khi ngôn ngữ phù hợp (bỏ qua English NLI trên tiếng Việt nếu chưa bật Multilingual NLI)
                    can_run_nli = bool(
                        self.nli_checker
                        and s_res.similarity_score >= low_thr
                        and (
                            self.nli_checker.should_run_for_language(detected_lang)
                            if hasattr(self.nli_checker, "should_run_for_language")
                            else detected_lang == "en"
                        )
                    )
                    if can_run_nli:
                        nli_premise = s_res.best_matching_chunk or abstract_text
                        nli_res = self.nli_checker.check_entailment(
                            premise=nli_premise,
                            hypothesis=primary_claim,
                            language=detected_lang,
                        )
                        nli_results[ref_id] = nli_res
                except Exception as e:
                    logger.error(
                        "Error running neuro similarity for ref_id=%s: %s",
                        ref_id,
                        e,
                    )

                cur_pct = 60 + int(25 * ((n_idx + 1) / total_neuro))
                _emit("compare", cur_pct, f"Context checked [{n_idx + 1}/{total_neuro}]")

        # ---------------------------------------------------------------------
        # BƯỚC 4: TỔNG HỢP QUYẾT ĐỊNH NEURO-SYMBOLIC & XAI (DECISION ENGINE)
        # ---------------------------------------------------------------------
        _emit("report", 88, "Synthesizing Neuro-Symbolic decision rules & explainability...")
        citation_reports: List[CitationVerificationReport] = []

        for ref in references:
            is_orphan = ref.ref_id in orphan_ref_ids
            matched_citations = intext_by_ref.get(ref.ref_id, [])
            v_res = verification_results.get(ref.ref_id)
            s_res = similarity_results.get(ref.ref_id)
            nli_res = nli_results.get(ref.ref_id)

            decision_input = DecisionInput(
                reference=ref,
                in_text_citations=matched_citations,
                verification_result=v_res,
                similarity_result=s_res,
                nli_result=nli_res,
                is_orphan=is_orphan,
                is_ghost=False,
            )

            cit_lang = (getattr(s_res, "language_detected", None) or "en").lower() if s_res else "en"
            cit_thr_override = (
                user_ml_thr_override if (cit_lang != "en" and user_ml_thr_override is not None) else user_thr_override
            )
            if cit_thr_override is not None:
                report_item = self.decision_engine.process_citation(
                    decision_input,
                    threshold_low_override=cit_thr_override,
                )
            else:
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

        _emit("report", 100, f"Analysis complete. Score: {doc_report.integrity_score:.0f}/100")
        return doc_report
