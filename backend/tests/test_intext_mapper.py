"""
Test suite cho InTextParser và CitationMapper.

Kiểm thử:
1. IEEE in-text parsing: [1], [1, 2], [1-3], [1, 3-5, 7]
2. APA parenthetical parsing: (Smith, 2023), (Smith & Jones, 2023; Lee, 2022)
3. APA narrative parsing: Smith (2023), Smith et al. (2023)
4. Bipartite mapping IEEE: direct number matching
5. Bipartite mapping APA: fuzzy author-year matching
6. Ghost citation detection (Type 4): forward + backward
7. Edge cases: empty input, no citations, mixed styles
"""

import pytest
from typing import List

from backend.app.schemas.citation import CitationStyle, ReferenceEntry, InTextCitation
from backend.app.modules.parser.intext_parser import InTextParser, ParsedCitationInfo
from backend.app.modules.parser.citation_mapper import (
    CitationMapper, MappingResult, GhostCitationWarning,
)


# =============================================================================
# FIXTURES
# =============================================================================

@pytest.fixture
def parser():
    return InTextParser()

@pytest.fixture
def mapper():
    return CitationMapper()

@pytest.fixture
def ieee_references() -> List[ReferenceEntry]:
    """Danh mục References giả lập cho IEEE."""
    return [
        ReferenceEntry(
            ref_id="1", raw_text='[1] A. Vaswani et al., "Attention is all you need," NeurIPS, 2017.',
            style=CitationStyle.IEEE, authors=["Vaswani, A.", "Shazeer, N."], year=2017,
            title="Attention is all you need",
        ),
        ReferenceEntry(
            ref_id="2", raw_text='[2] K. He et al., "Deep Residual Learning," IEEE CVPR, 2016.',
            style=CitationStyle.IEEE, authors=["He, K.", "Zhang, X."], year=2016,
            title="Deep Residual Learning for Image Recognition",
        ),
        ReferenceEntry(
            ref_id="3", raw_text='[3] J. Devlin et al., "BERT," NAACL-HLT, 2019.',
            style=CitationStyle.IEEE, authors=["Devlin, J.", "Chang, M."], year=2019,
            title="BERT: Pre-training of Deep Bidirectional Transformers",
        ),
    ]

@pytest.fixture
def apa_references() -> List[ReferenceEntry]:
    """Danh mục References giả lập cho APA."""
    return [
        ReferenceEntry(
            ref_id="Vaswani2017",
            raw_text="Vaswani, A., Shazeer, N. (2017). Attention is all you need. NeurIPS.",
            style=CitationStyle.APA, authors=["Vaswani, A.", "Shazeer, N."], year=2017,
            title="Attention is all you need",
        ),
        ReferenceEntry(
            ref_id="He2016",
            raw_text="He, K., Zhang, X. (2016). Deep Residual Learning. IEEE CVPR.",
            style=CitationStyle.APA, authors=["He, K.", "Zhang, X."], year=2016,
            title="Deep Residual Learning for Image Recognition",
        ),
        ReferenceEntry(
            ref_id="Devlin2019",
            raw_text="Devlin, J., Chang, M. (2019). BERT. NAACL-HLT.",
            style=CitationStyle.APA, authors=["Devlin, J.", "Chang, M."], year=2019,
            title="BERT: Pre-training of Deep Bidirectional Transformers",
        ),
    ]


# =============================================================================
# TEST INTEXT PARSER — IEEE
# =============================================================================

class TestInTextParserIEEE:

    def test_single_number(self, parser):
        """Test parse [1] đơn lẻ."""
        text = "The Transformer model relies on self-attention [1]."
        results = parser.parse(text, style=CitationStyle.IEEE)

        assert len(results) == 1
        assert results[0].ieee_ref_number == 1
        assert results[0].citation.marker == "[1]"
        assert results[0].citation.matched_ref_id == "1"
        assert "Transformer" in results[0].citation.claim_sentence

    def test_multiple_separate(self, parser):
        """Test parse nhiều [N] riêng biệt."""
        text = (
            "Self-attention was first proposed [1]. "
            "Residual learning solves vanishing gradients [2]. "
            "BERT uses bidirectional training [3]."
        )
        results = parser.parse(text, style=CitationStyle.IEEE)

        assert len(results) == 3
        nums = [r.ieee_ref_number for r in results]
        assert nums == [1, 2, 3]

    def test_comma_separated(self, parser):
        """Test parse [1, 2, 3] thành 3 citations riêng biệt."""
        text = "Multiple studies confirm this finding [1, 2, 3]."
        results = parser.parse(text, style=CitationStyle.IEEE)

        assert len(results) == 3
        nums = sorted([r.ieee_ref_number for r in results])
        assert nums == [1, 2, 3]
        # Tất cả cùng marker
        assert all(r.citation.marker == "[1, 2, 3]" for r in results)

    def test_range_expansion(self, parser):
        """Test parse [1-3] mở rộng thành 3 citations."""
        text = "As shown in previous work [1-3], the results are consistent."
        results = parser.parse(text, style=CitationStyle.IEEE)

        assert len(results) == 3
        nums = sorted([r.ieee_ref_number for r in results])
        assert nums == [1, 2, 3]

    def test_mixed_range_and_numbers(self, parser):
        """Test parse [1, 3-5, 7] thành 5 citations."""
        text = "Several approaches have been explored [1, 3-5, 7]."
        results = parser.parse(text, style=CitationStyle.IEEE)

        nums = sorted([r.ieee_ref_number for r in results])
        assert nums == [1, 3, 4, 5, 7]

    def test_em_dash_range(self, parser):
        """Test parse [2–4] với en-dash."""
        text = "Recent surveys [2\u20134] provide comprehensive overviews."
        results = parser.parse(text, style=CitationStyle.IEEE)

        nums = sorted([r.ieee_ref_number for r in results])
        assert nums == [2, 3, 4]

    def test_claim_sentence_extraction(self, parser):
        """Test trích xuất câu ngữ cảnh chứa citation."""
        text = (
            "Introduction to the topic. "
            "The Transformer architecture is highly effective [1]. "
            "This concludes the discussion."
        )
        results = parser.parse(text, style=CitationStyle.IEEE)

        assert len(results) == 1
        claim = results[0].citation.claim_sentence
        assert "Transformer" in claim
        assert "[1]" in claim

    def test_false_positive_filter(self, parser):
        """Test lọc false positive: số quá lớn không phải citation."""
        text = "The array has dimensions [1024] and the batch size is [512]."
        results = parser.parse(text, style=CitationStyle.IEEE)
        # 1024 và 512 > 500 → bị lọc
        assert len(results) == 0


# =============================================================================
# TEST INTEXT PARSER — APA
# =============================================================================

class TestInTextParserAPA:

    def test_simple_parenthetical(self, parser):
        """Test parse (Author, Year) đơn giản."""
        text = "The attention mechanism was proposed (Vaswani, 2017)."
        results = parser.parse(text, style=CitationStyle.APA)

        assert len(results) == 1
        assert results[0].apa_author_key == "Vaswani"
        assert results[0].apa_year == "2017"
        assert results[0].citation.matched_ref_id is None  # Chờ mapper

    def test_et_al(self, parser):
        """Test parse (Author et al., Year)."""
        text = "Residual networks (He et al., 2016) solve the vanishing gradient problem."
        results = parser.parse(text, style=CitationStyle.APA)

        assert len(results) == 1
        assert results[0].apa_author_key == "He"
        assert results[0].apa_year == "2016"

    def test_two_authors(self, parser):
        """Test parse (Author & Author, Year)."""
        text = "The Raft consensus algorithm (Ongaro & Ousterhout, 2014) improves readability."
        results = parser.parse(text, style=CitationStyle.APA)

        assert len(results) == 1
        assert results[0].apa_author_key == "Ongaro"
        assert results[0].apa_year == "2014"

    def test_multiple_semicolon(self, parser):
        """Test parse (Author1, Year1; Author2, Year2)."""
        text = "Several studies support this (Vaswani, 2017; He, 2016; Devlin, 2019)."
        results = parser.parse(text, style=CitationStyle.APA)

        assert len(results) == 3
        authors = [r.apa_author_key for r in results]
        assert "Vaswani" in authors
        assert "He" in authors
        assert "Devlin" in authors

    def test_year_suffix(self, parser):
        """Test parse (Author, 2023a)."""
        text = "The first study (Smith, 2023a) and second study (Smith, 2023b) differ."
        results = parser.parse(text, style=CitationStyle.APA)

        assert len(results) == 2
        assert results[0].apa_year == "2023a"
        assert results[1].apa_year == "2023b"

    def test_narrative_citation(self, parser):
        """Test parse APA narrative: Author (Year)."""
        text = "Vaswani (2017) introduced the Transformer architecture."
        results = parser.parse(text, style=CitationStyle.APA)

        assert len(results) >= 1
        assert any(r.apa_author_key == "Vaswani" and r.apa_year == "2017" for r in results)

    def test_narrative_et_al(self, parser):
        """Test parse APA narrative: Author et al. (Year)."""
        text = "He et al. (2016) proposed residual connections."
        results = parser.parse(text, style=CitationStyle.APA)

        assert len(results) >= 1
        assert any(r.apa_author_key == "He" and r.apa_year == "2016" for r in results)

    def test_prefix_removal(self, parser):
        """Test loại bỏ prefix: (e.g., Author, Year)."""
        text = "Various approaches exist (e.g., Smith, 2023)."
        results = parser.parse(text, style=CitationStyle.APA)

        assert len(results) == 1
        assert results[0].apa_author_key == "Smith"

    def test_false_positive_rejection(self, parser):
        """Test lọc false positive: (Fig. 1), (n = 50)."""
        text = (
            "See the results in (Fig. 1) and the sample size (n = 50). "
            "The accuracy was high (95.5%). "
            "This was confirmed (Vaswani, 2017)."
        )
        results = parser.parse(text, style=CitationStyle.APA)

        # Chỉ Vaswani, 2017 là citation thật
        assert len(results) == 1
        assert results[0].apa_author_key == "Vaswani"


# =============================================================================
# TEST INTEXT PARSER — STYLE DETECTION
# =============================================================================

class TestStyleDetection:

    def test_detect_ieee(self, parser):
        text = (
            "As shown in [1], the model [2] outperforms [3] on all benchmarks. "
            "Previous work [4] also confirms this [5]."
        )
        results = parser.parse(text, style=CitationStyle.UNKNOWN)
        assert all(r.ieee_ref_number is not None for r in results)

    def test_detect_apa(self, parser):
        text = (
            "As shown by Vaswani (2017), the model (He, 2016) outperforms "
            "previous approaches (Devlin, 2019)."
        )
        results = parser.parse(text, style=CitationStyle.UNKNOWN)
        assert all(r.apa_author_key is not None for r in results)

    def test_empty_input(self, parser):
        assert parser.parse("") == []
        assert parser.parse("   \n  ") == []
        assert parser.parse(None) == []


# =============================================================================
# TEST CITATION MAPPER — IEEE
# =============================================================================

class TestCitationMapperIEEE:

    def test_direct_mapping_all_match(self, parser, mapper, ieee_references):
        """Test IEEE: tất cả in-text citations đều có reference tương ứng."""
        text = (
            "Self-attention [1] enables parallel processing. "
            "Residual connections [2] solve vanishing gradients. "
            "BERT [3] achieves SOTA."
        )
        parsed = parser.parse(text, style=CitationStyle.IEEE)
        result = mapper.map_citations(parsed, ieee_references, CitationStyle.IEEE)

        assert len(result.mapped_citations) == 3
        assert len(result.ghost_citations) == 0
        assert len(result.orphan_references) == 0
        assert result.mapping_rate == 1.0

    def test_ghost_citation_forward(self, parser, mapper, ieee_references):
        """Test IEEE: ghost citation — [99] không có trong References."""
        text = (
            "Self-attention [1] enables parallel processing. "
            "Advanced caching accelerates pipelines [99]."
        )
        parsed = parser.parse(text, style=CitationStyle.IEEE)
        result = mapper.map_citations(parsed, ieee_references, CitationStyle.IEEE)

        assert len(result.mapped_citations) == 1
        assert result.mapped_citations[0].matched_ref_id == "1"

        assert len(result.ghost_citations) == 1
        assert "[99]" in result.ghost_citations[0].marker

        # Phải có warning FORWARD cho [99]
        forward_warnings = [w for w in result.ghost_warnings if w.direction == "FORWARD"]
        assert len(forward_warnings) == 1
        assert "99" in forward_warnings[0].marker

    def test_orphan_reference_backward(self, parser, mapper, ieee_references):
        """Test IEEE: orphan reference — [3] tồn tại nhưng không được trích dẫn."""
        text = "Only two papers are cited [1] and [2]."
        parsed = parser.parse(text, style=CitationStyle.IEEE)
        result = mapper.map_citations(parsed, ieee_references, CitationStyle.IEEE)

        assert len(result.mapped_citations) == 2
        assert len(result.orphan_references) == 1
        assert result.orphan_references[0].ref_id == "3"

        # Phải có warning BACKWARD cho [3]
        backward_warnings = [w for w in result.ghost_warnings if w.direction == "BACKWARD"]
        assert len(backward_warnings) == 1
        assert "3" in backward_warnings[0].citation_id

    def test_range_expansion_mapping(self, parser, mapper, ieee_references):
        """Test IEEE: [1-3] mở rộng và ghép đúng với 3 references."""
        text = "All models [1-3] show improvement."
        parsed = parser.parse(text, style=CitationStyle.IEEE)
        result = mapper.map_citations(parsed, ieee_references, CitationStyle.IEEE)

        assert len(result.mapped_citations) == 3
        matched_ids = sorted([c.matched_ref_id for c in result.mapped_citations])
        assert matched_ids == ["1", "2", "3"]
        assert len(result.orphan_references) == 0

    def test_mixed_valid_and_ghost(self, parser, mapper, ieee_references):
        """Test IEEE: hỗn hợp citation hợp lệ và ghost."""
        text = (
            "The Transformer [1] and ResNet [2] are foundational. "
            "Quantum computing [50] is the future. "
            "BERT [3] unifies NLP."
        )
        parsed = parser.parse(text, style=CitationStyle.IEEE)
        result = mapper.map_citations(parsed, ieee_references, CitationStyle.IEEE)

        assert len(result.mapped_citations) == 3   # [1], [2], [3]
        assert len(result.ghost_citations) == 1     # [50]
        assert result.ghost_citations[0].marker == "[50]"


# =============================================================================
# TEST CITATION MAPPER — APA
# =============================================================================

class TestCitationMapperAPA:

    def test_fuzzy_matching_all_match(self, parser, mapper, apa_references):
        """Test APA: tất cả citations khớp với references."""
        text = (
            "Self-attention (Vaswani, 2017) enables parallelism. "
            "Residual learning (He, 2016) solves gradient issues. "
            "BERT (Devlin, 2019) achieves SOTA."
        )
        parsed = parser.parse(text, style=CitationStyle.APA)
        result = mapper.map_citations(parsed, apa_references, CitationStyle.APA)

        assert len(result.mapped_citations) == 3
        assert len(result.ghost_citations) == 0

        # Kiểm tra matched_ref_id đúng
        ref_ids = sorted([c.matched_ref_id for c in result.mapped_citations])
        assert "Vaswani2017" in ref_ids
        assert "He2016" in ref_ids
        assert "Devlin2019" in ref_ids

    def test_ghost_citation_fabricated_author(self, parser, mapper, apa_references):
        """Test APA: tác giả bịa đặt → ghost citation."""
        text = (
            "Self-attention (Vaswani, 2017) is widely used. "
            "Quantum transformers (Smith, 2025) outperform all others."
        )
        parsed = parser.parse(text, style=CitationStyle.APA)
        result = mapper.map_citations(parsed, apa_references, CitationStyle.APA)

        assert len(result.mapped_citations) == 1
        assert result.mapped_citations[0].matched_ref_id == "Vaswani2017"

        assert len(result.ghost_citations) == 1
        assert "Smith" in result.ghost_citations[0].marker

    def test_orphan_references(self, parser, mapper, apa_references):
        """Test APA: reference không được trích dẫn."""
        text = "Only one study is cited (Vaswani, 2017)."
        parsed = parser.parse(text, style=CitationStyle.APA)
        result = mapper.map_citations(parsed, apa_references, CitationStyle.APA)

        assert len(result.mapped_citations) == 1
        assert len(result.orphan_references) == 2  # He2016, Devlin2019

    def test_multiple_citations_same_marker(self, parser, mapper, apa_references):
        """Test APA: nhiều citations trong cùng ngoặc (Vaswani, 2017; He, 2016)."""
        text = "Several models (Vaswani, 2017; He, 2016) have been proposed."
        parsed = parser.parse(text, style=CitationStyle.APA)
        result = mapper.map_citations(parsed, apa_references, CitationStyle.APA)

        assert len(result.mapped_citations) == 2
        ref_ids = sorted([c.matched_ref_id for c in result.mapped_citations])
        assert "He2016" in ref_ids
        assert "Vaswani2017" in ref_ids

    def test_confidence_scoring(self, parser, mapper, apa_references):
        """Test APA: confidence score được set đúng."""
        text = "The model (Vaswani, 2017) outperforms baselines."
        parsed = parser.parse(text, style=CitationStyle.APA)
        result = mapper.map_citations(parsed, apa_references, CitationStyle.APA)

        assert len(result.mapped_citations) == 1
        assert result.mapped_citations[0].confidence >= 0.8


# =============================================================================
# TEST GHOST CITATION WARNINGS (TYPE 4)
# =============================================================================

class TestGhostCitationDetection:

    def test_comprehensive_type4_detection(self, parser, mapper, ieee_references):
        """
        Test tổng hợp phát hiện Type 4:
        - [1], [2] hợp lệ
        - [99] ghost forward
        - [3] orphan backward (không được trích dẫn)
        """
        text = (
            "The Transformer [1] and ResNet [2] are key architectures. "
            "Neural quantum computing [99] will be revolutionary."
        )
        parsed = parser.parse(text, style=CitationStyle.IEEE)
        result = mapper.map_citations(parsed, ieee_references, CitationStyle.IEEE)

        # Forward ghost: [99]
        assert len(result.ghost_citations) == 1
        assert result.ghost_citations[0].marker == "[99]"

        # Backward ghost (orphan): [3] không được trích dẫn
        assert len(result.orphan_references) == 1
        assert result.orphan_references[0].ref_id == "3"

        # Warnings phải bao gồm cả hai loại
        forward = [w for w in result.ghost_warnings if w.direction == "FORWARD"]
        backward = [w for w in result.ghost_warnings if w.direction == "BACKWARD"]

        assert len(forward) == 1
        assert "99" in forward[0].marker
        assert "hallucination" in forward[0].description.lower() or "ghost" in forward[0].description.lower()

        assert len(backward) == 1
        assert "3" in backward[0].citation_id

    def test_all_ghost_no_references(self, parser, mapper):
        """Test khi không có references: tất cả citations là ghost."""
        text = "We build upon [1] and [2] and [3]."
        parsed = parser.parse(text, style=CitationStyle.IEEE)
        result = mapper.map_citations(parsed, [], CitationStyle.IEEE)

        assert len(result.mapped_citations) == 0
        assert len(result.ghost_citations) == 3
        assert result.mapping_rate == 0.0

    def test_no_citations_all_orphan(self, parser, mapper, ieee_references):
        """Test khi không có citations: tất cả references là orphan."""
        text = "This essay has no citations whatsoever."
        parsed = parser.parse(text, style=CitationStyle.IEEE)
        result = mapper.map_citations(parsed, ieee_references, CitationStyle.IEEE)

        assert len(result.mapped_citations) == 0
        assert len(result.ghost_citations) == 0
        assert len(result.orphan_references) == 3

    def test_mapping_result_statistics(self, parser, mapper, ieee_references):
        """Test các thống kê trong MappingResult."""
        text = "Model A [1] and model B [2] are great. Model C [99] is fake."
        parsed = parser.parse(text, style=CitationStyle.IEEE)
        result = mapper.map_citations(parsed, ieee_references, CitationStyle.IEEE)

        assert result.total_in_text == 3
        assert result.total_references == 3
        # 2 matched out of 3 → rate ≈ 0.6667
        assert 0.6 <= result.mapping_rate <= 0.7


# =============================================================================
# TEST EDGE CASES
# =============================================================================

class TestEdgeCases:

    def test_empty_body_text(self, parser, mapper, ieee_references):
        """Test với thân bài rỗng."""
        parsed = parser.parse("", style=CitationStyle.IEEE)
        assert parsed == []

        result = mapper.map_citations([], ieee_references)
        assert len(result.orphan_references) == 3

    def test_no_citations_in_text(self, parser):
        """Test thân bài không có citation nào."""
        text = "This is a plain paragraph without any academic citations or references."
        results = parser.parse(text)
        assert len(results) == 0

    def test_citation_at_beginning(self, parser):
        """Test citation ở đầu câu."""
        text = "[1] This finding was previously demonstrated."
        results = parser.parse(text, style=CitationStyle.IEEE)
        assert len(results) == 1

    def test_citation_at_end(self, parser):
        """Test citation ở cuối đoạn văn."""
        text = "The results confirm previous findings [1]"
        results = parser.parse(text, style=CitationStyle.IEEE)
        assert len(results) == 1

    def test_duplicate_citations_allowed(self, parser, mapper, ieee_references):
        """Test cùng một citation xuất hiện nhiều lần."""
        text = "First mention [1]. Second mention [1]."
        parsed = parser.parse(text, style=CitationStyle.IEEE)

        assert len(parsed) == 2
        assert all(r.ieee_ref_number == 1 for r in parsed)

        result = mapper.map_citations(parsed, ieee_references, CitationStyle.IEEE)
        assert len(result.mapped_citations) == 2

    def test_mapper_surname_extraction(self, mapper):
        """Test trích xuất surname từ nhiều format tên tác giả."""
        assert mapper._extract_surname("Vaswani, A.") == "Vaswani"
        assert mapper._extract_surname("A. Vaswani") == "Vaswani"
        assert mapper._extract_surname("Ashish Vaswani") == "Vaswani"
        assert mapper._extract_surname("van der Berg, J.") == "van der Berg"
        assert mapper._extract_surname("J. K. Rowling") == "Rowling"
        assert mapper._extract_surname("") is None

    def test_levenshtein_ratio(self, mapper):
        """Test tỉ lệ tương đồng Levenshtein."""
        assert mapper._levenshtein_ratio("vaswani", "vaswani") == 1.0
        assert mapper._levenshtein_ratio("vaswani", "vaswami") >= 0.8
        assert mapper._levenshtein_ratio("smith", "johnson") < 0.5
        assert mapper._levenshtein_ratio("", "") == 1.0
        assert mapper._levenshtein_ratio("abc", "") == 0.0
