"""
Unit & Integration Tests cho nâng cấp Hỗ trợ Tiếng Việt & Multilingual Sentence-BERT.

Kiểm thử toàn diện:
1. Tự động nhận diện Tiếng Việt và định tuyến sang Multilingual Sentence-BERT
   (`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`) ở Tier 3.
2. Đối sánh ngữ nghĩa đơn ngữ (Việt - Việt) và xuyên ngôn ngữ (Việt claim - Anh abstract).
3. Cơ chế Dual-Model Lazy Loading và Graceful Offline Fallback trong `TextEmbedder`.
4. Tách câu học thuật bảo vệ từ viết tắt Tiếng Việt (`cs.`, `tr.`, `PGS.`, `TS.`, `GS.`).
5. Bóc tách trích dẫn APA/IEEE Tiếng Việt (`(Nguyễn và cs., 2023)`, `Trần và Lê (2022)`)
   và ghép cặp bất biến dấu (`Nguyễn` <-> `Nguyen`) trong `CitationMapper`.
"""

from unittest.mock import MagicMock, patch
import numpy as np
import pytest

from backend.app.core.config import Settings
from backend.app.core.constants import VerificationStatus
from backend.app.modules.neuro_checker.embedder import TextEmbedder
from backend.app.modules.neuro_checker.similarity import (
    SimilarityChecker,
    _detect_language,
    _split_into_sentences,
)
from backend.app.modules.parser.intext_parser import InTextParser
from backend.app.modules.parser.ref_list_parser import ReferenceListParser
from backend.app.modules.parser.citation_mapper import CitationMapper
from backend.app.schemas.citation import CitationStyle, ReferenceEntry


class TestMultilingualSentenceBertRouting:
    """Kiểm thử định tuyến tự động sang Multilingual Sentence-BERT cho Tiếng Việt."""

    def test_config_has_multilingual_model_settings(self):
        settings = Settings()
        assert (
            settings.MULTILINGUAL_EMBEDDING_MODEL_NAME
            == "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
        )
        assert settings.MULTILINGUAL_AUTO_ROUTING is True

    def test_detect_language_vietnamese_and_english(self):
        lang_vi, warn_vi = _detect_language(
            "Mô hình Transformer sử dụng cơ chế tự chú ý để xử lý ngôn ngữ tự nhiên."
        )
        assert lang_vi == "vi"
        assert warn_vi is not None
        assert "tiếng Việt" in warn_vi
        assert "Multilingual Sentence-BERT" in warn_vi

        lang_en, warn_en = _detect_language(
            "The Transformer architecture relies entirely on self-attention mechanisms."
        )
        assert lang_en == "en"
        assert warn_en is None

    def test_similarity_checker_routes_vietnamese_and_cross_lingual_to_multilingual(self):
        routing_calls = []

        mock_embedder = MagicMock(spec=TextEmbedder)

        def fake_encode(texts, normalize=True, batch_size=32, multilingual=False):
            routing_calls.append(multilingual)
            if isinstance(texts, str):
                return np.ones(384, dtype=np.float32) / np.sqrt(384)
            return np.ones((len(texts), 384), dtype=np.float32) / np.sqrt(384)

        mock_embedder.encode.side_effect = fake_encode
        checker = SimilarityChecker(embedder=mock_embedder, settings=Settings())

        # 1. Cross-lingual: Claim Tiếng Việt vs Abstract Tiếng Anh
        res_cross = checker.compute_similarity(
            claim="Theo Nguyễn và cs. (2023), cơ chế tự chú ý giúp mô hình học phụ thuộc xa hiệu quả.",
            abstract="We propose the Transformer, a model architecture eschewing recurrence and relying entirely on attention mechanisms.",
        )
        assert res_cross.language_detected == "vi"
        assert res_cross.multilingual_routed is True
        assert routing_calls[-2:] == [True, True]
        assert res_cross.verdict == VerificationStatus.VERIFIED

        # 2. Monolingual English: Claim Tiếng Anh vs Abstract Tiếng Anh -> multilingual=False
        routing_calls.clear()
        res_en = checker.compute_similarity(
            claim="Vaswani et al. (2017) introduced the Transformer model based on self-attention.",
            abstract="We propose the Transformer, a model architecture relying entirely on attention mechanisms.",
        )
        assert res_en.language_detected == "en"
        assert res_en.multilingual_routed is False
        assert routing_calls == [False, False]

    def test_chunked_similarity_routes_vietnamese_to_multilingual(self):
        routing_calls = []
        mock_embedder = MagicMock(spec=TextEmbedder)

        def fake_encode(texts, normalize=True, batch_size=32, multilingual=False):
            routing_calls.append(multilingual)
            if isinstance(texts, str):
                return np.ones(384, dtype=np.float32) / np.sqrt(384)
            return np.ones((len(texts), 384), dtype=np.float32) / np.sqrt(384)

        mock_embedder.encode.side_effect = fake_encode
        checker = SimilarityChecker(embedder=mock_embedder, settings=Settings())

        long_vi_abstract = (
            "Theo PGS. TS. Nguyễn Văn A và cs. (2023), bài toán kiểm chứng trích dẫn học thuật rất quan trọng. "
            "Ở Việt Nam, các công trình nghiên cứu thường trích dẫn cả tài liệu tiếng Việt lẫn tiếng Anh. "
            "Do đó, việc tích hợp mô hình Multilingual Sentence-BERT giúp đối sánh ngữ nghĩa chính xác hơn. "
            "Kết quả thực nghiệm trên tập dữ liệu chuẩn cho thấy độ chính xác vượt trội so với phương pháp cũ. "
            "Hệ thống có khả năng phát hiện trích dẫn ma và trích dẫn sai ngữ cảnh với độ tin cậy cao."
        )
        res = checker.compute_similarity_chunked(
            claim="Việc tích hợp Multilingual Sentence-BERT giúp đối sánh ngữ nghĩa tiếng Việt chính xác.",
            abstract=long_vi_abstract,
            chunk_size=2,
        )
        assert res.language_detected == "vi"
        assert res.multilingual_routed is True
        assert all(flag is True for flag in routing_calls)

    def test_embedder_dual_model_lazy_load_and_offline_fallback(self):
        TextEmbedder.reset_instance()
        try:
            embedder = TextEmbedder(Settings())
            mock_primary = MagicMock()
            mock_primary.get_sentence_embedding_dimension.return_value = 384
            mock_primary.max_seq_length = 256
            mock_primary.encode.return_value = np.zeros((1, 384), dtype=np.float32)

            mock_multi = MagicMock()
            mock_multi.encode.return_value = np.ones((1, 384), dtype=np.float32)

            with patch(
                "backend.app.modules.neuro_checker.embedder._import_sentence_transformer"
            ) as mock_import:
                mock_cls = MagicMock(side_effect=[mock_primary, mock_multi])
                mock_import.return_value = mock_cls

                vec_en = embedder.encode("English sentence", multilingual=False)
                vec_vi = embedder.encode("Câu tiếng Việt", multilingual=True)

                assert np.allclose(vec_en, 0.0)
                assert np.allclose(vec_vi, 1.0)
                assert embedder.get_active_model_name(multilingual=True) == (
                    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
                )
        finally:
            TextEmbedder.reset_instance()


class TestVietnameseSentenceSplittingAndParser:
    """Kiểm thử tách câu học thuật và bóc tách trích dẫn Tiếng Việt (Tier 1)."""

    def test_vietnamese_academic_sentence_splitting_protects_abbreviations(self):
        text = (
            "Theo PGS. TS. Nguyễn Văn An và cs. (2023, tr. 45), mô hình đạt độ chính xác 94%. "
            "Ở chiều ngược lại, Đặng và cộng sự (2022) chỉ ra hạn chế khi thiếu dữ liệu huấn luyện."
        )
        sentences = _split_into_sentences(text)
        assert len(sentences) == 2
        assert "PGS. TS. Nguyễn Văn An và cs." in sentences[0]
        assert sentences[1].startswith("Ở chiều ngược lại")

    def test_intext_parser_vietnamese_apa_parenthetical_and_narrative(self):
        parser = InTextParser()
        body = (
            "Các nghiên cứu gần đây về xử lý ngôn ngữ tự nhiên tiếng Việt đã đạt nhiều bước tiến "
            "(Nguyễn và cs., 2023; Trần & Lê, 2022). Bên cạnh đó, Đặng và cộng sự (2021) cũng như "
            "Phạm và Võ (2020) đã xây dựng bộ dữ liệu đối sánh quy mô lớn (xem thêm Hồ và cs., 2024)."
        )
        parsed = parser.parse(body, style=CitationStyle.APA)
        authors_years = [(p.apa_author_key, p.apa_year) for p in parsed]

        assert ("Nguyễn", "2023") in authors_years
        assert ("Trần", "2022") in authors_years
        assert ("Đặng", "2021") in authors_years
        assert ("Phạm", "2020") in authors_years
        assert ("Hồ", "2024") in authors_years

    def test_vietnamese_reference_parsing_and_diacritic_tolerant_mapping(self):
        ref_parser = ReferenceListParser()
        intext_parser = InTextParser()
        mapper = CitationMapper()

        raw_refs = """
Nguyễn, V. A., & Trần, T. B. (2023). Mô hình kiểm chứng trích dẫn học thuật tiếng Việt. Tạp chí Khoa học và Công nghệ, 15(2), 45-58. https://doi.org/10.1234/vn.2023.01
Dang, Q. H., & Le, M. T. (2022). Cross-lingual citation verification for Vietnamese academic texts. Journal of Computer Science, 10(1), 12-25.
"""
        refs = ref_parser.parse_references(raw_refs, expected_style=CitationStyle.APA)
        assert len(refs) == 2
        assert refs[0].year == 2023
        assert refs[1].year == 2022

        body = (
            "Phương pháp kiểm chứng trích dẫn đa ngôn ngữ được đề xuất bởi (Nguyễn và cs., 2023) "
            "và mở rộng xuyên ngôn ngữ trong nghiên cứu của Đặng và Lê (2022)."
        )
        parsed_citations = intext_parser.parse(body, style=CitationStyle.APA)
        mapping_res = mapper.map_citations(
            parsed_citations, refs, style=CitationStyle.APA
        )

        assert len(mapping_res.mapped_citations) == 2
        assert len(mapping_res.ghost_citations) == 0
        assert mapping_res.mapping_rate == 1.0

    def test_vietnamese_unicode_apa_style_dot_list_subgroup_and_false_positives(self):
        from backend.app.modules.parser.pdf_extractor import PDFExtractor

        extractor = PDFExtractor()
        vn_apa_sample = (
            "Nghiên cứu cho thấy kết quả khả quan (Nguyễn & Trần, 2022).\n\n"
            "TÀI LIỆU THAM KHẢO\n"
            "Đặng, T. H. (2021). Ứng dụng học sâu. Tạp chí Khoa học, 12(1), 1-10.\n"
        )
        assert extractor._detect_citation_style(vn_apa_sample) == CitationStyle.APA

        ref_parser = ReferenceListParser()
        raw_grouped_dot = """
I. Tài liệu tiếng Việt
1. Nguyễn Văn An (2022). Ứng dụng trí tuệ nhân tạo trong giáo dục đại học. Tạp chí Khoa học Việt Nam, 18(3), 10-22.
2. Đặng Thị Hoa (2021). Đánh giá chuyển đổi số tại Đồng bằng sông Cửu Long. Tạp chí Giáo dục, 20(1), 5-14.
II. Tài liệu tiếng Anh
3. Vaswani, A., Shazeer, N., & Parmar, N. (2017). Attention is all you need. Advances in Neural Information Processing Systems, 30, 5998-6008.
"""
        refs = ref_parser.parse_references(raw_grouped_dot)
        assert len(refs) == 3
        assert refs[0].title == "Ứng dụng trí tuệ nhân tạo trong giáo dục đại học"
        assert refs[1].title == "Đánh giá chuyển đổi số tại Đồng bằng sông Cửu Long"
        assert refs[1].venue and "Tạp chí Giáo dục" in refs[1].venue
        assert refs[2].year == 2017

        intext_parser = InTextParser()
        body = (
            "Theo Nguyễn Văn An (2022), AI giúp nâng cao hiệu quả giảng dạy. "
            "Số liệu được minh họa tại (Bảng 1, 2022) và Nghị định (2023) không phải trích dẫn. "
            "Ngoài ra, Đặng Thị Hoa (2021) cũng đồng tình."
        )
        parsed = intext_parser.parse(body, style=CitationStyle.APA)
        keys = [(p.apa_author_key, p.apa_year) for p in parsed]
        assert ("Nguyễn Văn An", "2022") in keys
        assert ("Đặng Thị Hoa", "2021") in keys
        assert all(k[0] not in {"Bảng", "Nghị", "Theo"} for k in keys)

        mapper = CitationMapper()
        mapped = mapper.map_citations(parsed, refs, style=CitationStyle.APA)
        assert len(mapped.mapped_citations) == 2
        assert len(mapped.ghost_citations) == 0


class TestVietnameseNLIAndDecisionSafety:
    """Kiểm thử Tier 3 NLI skip/multilingual và Tier 4 rule an toàn cho Tiếng Việt."""

    def test_nli_checker_skips_vietnamese_when_multilingual_disabled_and_routes_when_enabled(self):
        from backend.app.modules.neuro_checker.nli_checker import NLIChecker

        NLIChecker.reset_instance()
        try:
            checker = NLIChecker(Settings(NLI_ENABLED=True, MULTILINGUAL_NLI_ENABLED=False))
            assert checker.should_run_for_language("en") is True
            assert checker.should_run_for_language("vi") is False

            with patch.object(checker, "_load_model") as mock_load_en:
                res = checker.check_entailment(
                    "Nghiên cứu đề xuất mô hình học sâu.",
                    "Mô hình học sâu đạt độ chính xác cao.",
                    language="vi",
                )
                mock_load_en.assert_not_called()
                assert res.label == "neutral"

            NLIChecker.reset_instance()
            checker_multi = NLIChecker(Settings(NLI_ENABLED=True, MULTILINGUAL_NLI_ENABLED=True))
            assert checker_multi.should_run_for_language("vi") is True

            fake_multi_model = MagicMock()
            fake_multi_model.config = MagicMock(
                id2label={0: "entailment", 1: "neutral", 2: "contradiction"}
            )
            fake_multi_model.predict.return_value = [np.array([0.85, 0.10, 0.05])]
            with patch(
                "backend.app.modules.neuro_checker.nli_checker._import_cross_encoder",
                return_value=MagicMock(return_value=fake_multi_model),
            ):
                res_multi = checker_multi.check_entailment(
                    "PhoBERT đạt 92% F1.",
                    "PhoBERT đạt hiệu năng cao.",
                    language="vi",
                )
                assert res_multi.label == "entailment"
                assert res_multi.is_supported is True
                assert res_multi.entailment_prob > 0.8
        finally:
            NLIChecker.reset_instance()

    def test_vietnamese_gray_zone_and_missing_abstract_decision_safety(self):
        from backend.app.core.constants import APISource, ErrorType, VerificationStatus
        from backend.app.modules.decision_engine.rules import DecisionInput, NeuroSymbolicRuleEngine
        from backend.app.modules.neuro_checker.nli_checker import NLIResult
        from backend.app.modules.neuro_checker.similarity import SimilarityResult
        from backend.app.modules.validator.base import ExternalPaperRecord
        from backend.app.modules.validator.verification_service import VerificationResult
        from backend.app.schemas.citation import ReferenceEntry

        engine = NeuroSymbolicRuleEngine(
            Settings(SIMILARITY_THRESHOLD=0.45, MULTILINGUAL_SIMILARITY_THRESHOLD=0.42, SIMILARITY_HIGH_THRESHOLD=0.65)
        )
        ref = ReferenceEntry(ref_id="vn-1", raw_text="Nguyễn (2024)", title="Bài báo Việt", year=2024)
        v_res = VerificationResult(
            ref_id="vn-1",
            status=VerificationStatus.VERIFIED,
            matched_record=ExternalPaperRecord(
                source=APISource.VJOL_LOCAL,
                title="Bài báo Việt",
                authors=["Nguyễn Văn An"],
                year=2024,
            ),
            confidence=0.95,
        )

        # 1) Gray zone without NLI -> VERIFIED with medium confidence advisory (no false-positive Type 3)
        gray_sim = SimilarityResult(
            claim_text="Mô hình giúp cải thiện đáng kể hiệu năng.",
            abstract_text="Bài báo đề xuất mô hình cải thiện hiệu năng.",
            similarity_score=0.52,
            verdict=VerificationStatus.SUSPICIOUS,
            context_status="TOPIC_RELEVANT",
            is_applicable=True,
            language_detected="vi",
            multilingual_routed=True,
        )
        dec_gray = engine.evaluate(DecisionInput(reference=ref, verification_result=v_res, similarity_result=gray_sim, nli_result=None))
        assert dec_gray.verdict == VerificationStatus.VERIFIED
        assert dec_gray.error_type is None
        assert 0.70 <= dec_gray.confidence <= 0.85
        assert dec_gray.metadata.get("nli_skipped_reason") == "multilingual_sbert_only"

        # 2) Below multilingual low threshold (0.35 < 0.42) -> SUSPICIOUS + TYPE_3_CONTEXT
        low_sim = SimilarityResult(
            claim_text="Câu hoàn toàn khác chủ đề.",
            abstract_text="Bài báo nói về nông nghiệp.",
            similarity_score=0.35,
            verdict=VerificationStatus.SUSPICIOUS,
            error_type=ErrorType.TYPE_3_CONTEXT,
            context_status="TOPIC_DIVERGENT",
            is_applicable=True,
            language_detected="vi",
            multilingual_routed=True,
        )
        dec_low = engine.evaluate(DecisionInput(reference=ref, verification_result=v_res, similarity_result=low_sim, nli_result=None))
        assert dec_low.verdict == VerificationStatus.SUSPICIOUS
        assert dec_low.error_type == ErrorType.TYPE_3_CONTEXT

        # 3) Missing abstract -> VERIFIED with clear notice (never Type 3)
        no_abs = SimilarityResult(
            claim_text="Câu khẳng định tiếng Việt.",
            abstract_text="",
            similarity_score=0.0,
            verdict=VerificationStatus.UNVERIFIABLE,
            context_status="UNVERIFIABLE_NO_ABSTRACT",
            is_applicable=False,
        )
        dec_no_abs = engine.evaluate(DecisionInput(reference=ref, verification_result=v_res, similarity_result=no_abs, nli_result=None))
        assert dec_no_abs.verdict == VerificationStatus.VERIFIED
        assert dec_no_abs.error_type is None
        assert "abstract" in dec_no_abs.primary_reason.lower()

        # 4) Contradiction when Multilingual NLI enabled -> SUSPICIOUS + TYPE_3_CONTEXT
        contra_nli = NLIResult(
            label="contradiction", entailment_prob=0.05, contradiction_prob=0.88, neutral_prob=0.07, is_supported=False
        )
        dec_contra = engine.evaluate(DecisionInput(reference=ref, verification_result=v_res, similarity_result=gray_sim, nli_result=contra_nli))
        assert dec_contra.verdict == VerificationStatus.SUSPICIOUS
        assert dec_contra.error_type == ErrorType.TYPE_3_CONTEXT

    def test_pipeline_service_skips_english_nli_on_vietnamese_and_handles_missing_abstract(self, tmp_path):
        from backend.app.core.constants import APISource, VerificationStatus
        from backend.app.modules.neuro_checker.nli_checker import NLIChecker
        from backend.app.modules.neuro_checker.similarity import SimilarityResult
        from backend.app.modules.validator.base import ExternalPaperRecord
        from backend.app.modules.validator.verification_service import VerificationResult
        from backend.app.schemas.document import ExtractedDocument
        from backend.app.services.pipeline_service import DocumentPipelineService

        NLIChecker.reset_instance()
        try:
            settings = Settings(
                SQLITE_CACHE_DB_PATH=str(tmp_path / "cache.db"),
                SQLITE_VN_INDEX_DB_PATH=str(tmp_path / "vn.db"),
                NLI_ENABLED=True,
                MULTILINGUAL_NLI_ENABLED=False,
            )
            mock_verif = MagicMock()
            mock_verif.verify_reference.side_effect = [
                VerificationResult(
                    ref_id="1",
                    status=VerificationStatus.VERIFIED,
                    matched_record=ExternalPaperRecord(source=APISource.VJOL_LOCAL, title="Tiêu đề 1", authors=["Nguyễn Văn An"], year=2023),
                    abstract_text="Bài báo đề xuất phương pháp phân loại văn bản pháp luật bằng học sâu.",
                    confidence=0.95,
                ),
                VerificationResult(
                    ref_id="2",
                    status=VerificationStatus.VERIFIED,
                    matched_record=ExternalPaperRecord(source=APISource.VJOL_LOCAL, title="Tiêu đề 2", authors=["Trần Thị Bình"], year=2022),
                    abstract_text=None,
                    confidence=0.92,
                ),
            ]

            mock_sim = MagicMock()
            mock_sim._threshold_low = 0.45
            mock_sim._multilingual_threshold_low = 0.42
            mock_sim.get_threshold_low_for_language.side_effect = lambda l: 0.42 if l != "en" else 0.45
            mock_sim.compute_similarity_chunked.return_value = SimilarityResult(
                claim_text="Theo Nguyễn Văn An (2023), học sâu giúp phân loại văn bản hiệu quả.",
                abstract_text="Bài báo đề xuất phương pháp phân loại văn bản pháp luật bằng học sâu.",
                similarity_score=0.54,
                verdict=VerificationStatus.SUSPICIOUS,
                context_status="TOPIC_RELEVANT",
                is_applicable=True,
                language_detected="vi",
                multilingual_routed=True,
            )
            mock_sim.compute_similarity.return_value = SimilarityResult(
                claim_text="Trần Thị Bình (2022) đề xuất giải pháp mới cho hệ thống.",
                abstract_text="",
                similarity_score=0.0,
                verdict=VerificationStatus.UNVERIFIABLE,
                context_status="UNVERIFIABLE_NO_ABSTRACT",
                is_applicable=False,
            )

            nli = NLIChecker(settings)
            with patch.object(nli, "check_entailment") as mock_nli_call:
                pipe = DocumentPipelineService(
                    settings=settings,
                    verification_service=mock_verif,
                    similarity_checker=mock_sim,
                    nli_checker=nli,
                )
                doc = ExtractedDocument(
                    filename="vn_essay.pdf",
                    total_pages=1,
                    pages=[],
                    full_text="Full",
                    body_text=(
                        "Theo Nguyễn Văn An (2023), học sâu giúp phân loại văn bản hiệu quả. "
                        "Bên cạnh đó, Trần Thị Bình (2022) đề xuất giải pháp mới cho hệ thống."
                    ),
                    references_raw_text=(
                        "1. Nguyễn Văn An (2023). Phân loại văn bản pháp luật. Tạp chí Khoa học, 10(1), 1-10.\n"
                        "2. Trần Thị Bình (2022). Giải pháp hệ thống thông tin. Tạp chí Công nghệ, 8(2), 15-22."
                    ),
                    has_references=True,
                    detected_style=CitationStyle.APA,
                )
                report = pipe.process_extracted_document(doc, run_neuro_checker=True)
                mock_nli_call.assert_not_called()
                assert report.total_references == 2
                assert report.verified_count == 2
                assert report.suspicious_count == 0
                assert any("abstract" in (c.explanation or "").lower() for c in report.citations)
        finally:
            NLIChecker.reset_instance()

    def test_line_wrapped_apa_intext_and_duplicate_surname_year_disambiguation(self):
        """Regression tests: line-wrapped '(Author,\\n2023)' and duplicate 'Nguyễn2023' refs must not collide."""
        ref_parser = ReferenceListParser()
        raw_refs = (
            "Đinh Hồng Hải (2023). Nghiên cứu tôn giáo và nhân học tôn giáo. Tạp chí Nghiên cứu Tôn Giáo.\n"
            "Nguyễn Thị Thanh Vân, Hoàng Văn Chung (2023). Bảo tồn di tích tín ngưỡng ở Hà Nội. Tạp chí Nghiên cứu Tôn Giáo.\n"
            "Nguyễn Quốc Hoàng (2023). Hoạt động giáo dục Phật giáo tại Kiên Giang. Tạp chí Nghiên cứu Tôn Giáo."
        )
        refs = ref_parser.parse_references(raw_refs)
        assert len(refs) == 3
        ref_ids = [r.ref_id for r in refs]
        assert len(set(ref_ids)) == 3
        assert refs[1].ref_id == "Nguyễn2023"
        assert refs[2].ref_id == "Nguyễn2023_2"

        intext_parser = InTextParser()
        body = (
            "Nhân học tôn giáo trải qua nhiều giai đoạn (Đinh Hồng Hải,\n2023). "
            "Di tích tại Hà Nội được trùng tu rộng khắp (Nguyễn Thị Thanh Vân & Hoàng Văn\nChung, 2023). "
            "Giáo dục tăng ni ở Kiên Giang phát triển mạnh (Nguyễn\nQuốc Hoàng, 2023)."
        )
        parsed = intext_parser.parse(body, style=CitationStyle.APA)
        assert len(parsed) == 3
        keys = [(p.apa_author_key, p.apa_year) for p in parsed]
        assert ("Đinh Hồng Hải", "2023") in keys
        assert ("Nguyễn Thị Thanh Vân", "2023") in keys
        assert ("Nguyễn Quốc Hoàng", "2023") in keys

        mapper = CitationMapper()
        mapped = mapper.map_citations(parsed, refs, style=CitationStyle.APA)
        assert len(mapped.ghost_citations) == 0
        assert len(mapped.orphan_references) == 0
        by_marker = {m.marker: m.matched_ref_id for m in mapped.mapped_citations}
        assert by_marker["(Đinh Hồng Hải,\n2023)"] == refs[0].ref_id
        assert by_marker["(Nguyễn Thị Thanh Vân & Hoàng Văn\nChung, 2023)"] == refs[1].ref_id
        assert by_marker["(Nguyễn\nQuốc Hoàng, 2023)"] == refs[2].ref_id

    def test_metadata_mismatch_weak_match_overrides_high_similarity(self):
        """Regression test: Type 2 metadata mismatch stays METADATA_MISMATCH even when similarity is high."""
        from backend.app.core.constants import APISource, ErrorType, MatchLevel, VerificationStatus
        from backend.app.modules.decision_engine.rules import DecisionInput, NeuroSymbolicRuleEngine
        from backend.app.modules.neuro_checker.similarity import SimilarityResult
        from backend.app.modules.validator.base import ExternalPaperRecord
        from backend.app.modules.validator.fuzzy_matcher import FuzzyMatcher
        from backend.app.modules.validator.verification_service import VerificationResult
        from backend.app.schemas.citation import InTextCitation, ReferenceEntry

        fm = FuzzyMatcher()
        comp = fm.compare_metadata(
            "Công giáo ở tỉnh Tây Ninh",
            ["Lê Thành Tâm"],
            2019,
            "Công giáo ở tỉnh Tây Ninh",
            ["Võ Thành Tâm"],
            2023,
        )
        assert comp.match_level == MatchLevel.WEAK_MATCH

        engine = NeuroSymbolicRuleEngine(Settings())
        ref = ReferenceEntry(
            ref_id="Lê2019",
            raw_text="Lê Thành Tâm (2019). Công giáo ở tỉnh Tây Ninh.",
            authors=["Lê Thành Tâm"],
            year=2019,
            title="Công giáo ở tỉnh Tây Ninh",
        )
        v_res = VerificationResult(
            ref_id="Lê2019",
            status=VerificationStatus.SUSPICIOUS,
            error_type=ErrorType.TYPE_2_METADATA,
            matched_record=ExternalPaperRecord(
                source=APISource.VJOL_LOCAL,
                title="Công giáo ở tỉnh Tây Ninh",
                authors=["Võ Thành Tâm"],
                year=2023,
            ),
            metadata_comparison=comp,
            confidence=0.55,
        )
        s_res = SimilarityResult(
            claim_text="Sự hình thành xóm đạo ở Tây Ninh.",
            abstract_text="Bài viết giới thiệu sự hình thành xóm đạo tại Tây Ninh.",
            similarity_score=0.88,
            verdict=VerificationStatus.VERIFIED,
            context_status="SUPPORTED",
            is_applicable=True,
            language_detected="vi",
        )
        dec = engine.evaluate(
            DecisionInput(
                reference=ref,
                in_text_citations=[InTextCitation(citation_id="c1", marker="(Lê Thành Tâm, 2019)", claim_sentence=s_res.claim_text)],
                verification_result=v_res,
                similarity_result=s_res,
            )
        )
        assert dec.verdict == VerificationStatus.METADATA_MISMATCH
        assert dec.error_type == ErrorType.TYPE_2_METADATA
        assert dec.rule_id == "RULE_04_METADATA_MISMATCH"


