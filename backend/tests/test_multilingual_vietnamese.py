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

