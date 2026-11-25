import pytest
from pathlib import Path

from backend.app.schemas.citation import CitationStyle, ReferenceEntry
from backend.app.modules.parser.ref_list_parser import ReferenceListParser
from backend.app.modules.parser.pdf_extractor import PDFExtractor


# =============================================================================
# TEST CASES CHO REFERENCE LIST PARSER
# =============================================================================

class TestReferenceListParser:

    @pytest.fixture
    def parser(self):
        return ReferenceListParser()

    # --- 1. KIỂM THỬ CHUẨN IEEE ---

    def test_parse_ieee_standard(self, parser):
        raw = (
            '[1] A. Vaswani, N. Shazeer, N. Parmar, and J. Uszkoreit, '
            '"Attention is all you need," in Proc. NeurIPS, vol. 30, pp. 5998-6008, 2017, '
            'doi: 10.48550/arXiv.1706.03762.'
        )
        entry = parser.parse_single_entry(raw, fallback_id="1", style=CitationStyle.IEEE)

        assert entry.ref_id == "1"
        assert entry.style == CitationStyle.IEEE
        assert entry.year == 2017
        assert entry.title == "Attention is all you need"
        assert len(entry.authors) >= 3
        assert entry.volume == "30"
        assert entry.pages == "5998-6008"
        assert entry.doi == "10.48550/arXiv.1706.03762"

    def test_parse_ieee_unicode_quotes(self, parser):
        raw = (
            '[2] K. He, X. Zhang, S. Ren, and J. Sun, '
            '“Deep Residual Learning for Image Recognition,” '
            'in IEEE CVPR, pp. 770-778, 2016. https://doi.org/10.1109/CVPR.2016.90'
        )
        entry = parser.parse_single_entry(raw, fallback_id="2", style=CitationStyle.IEEE)

        assert entry.ref_id == "2"
        assert entry.year == 2016
        assert entry.title == "Deep Residual Learning for Image Recognition"
        assert entry.pages == "770-778"
        assert entry.doi == "10.1109/CVPR.2016.90"

    def test_segment_and_parse_multiple_ieee(self, parser):
        text = """
        [1] J. Devlin, M.-W. Chang, K. Lee, and K. Toutanova, "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding," in Proc. NAACL-HLT, 2019, pp. 4171-4186.
        [2] D. Ongaro and J. Ousterhout, "In Search of an Understandable Consensus Algorithm," in USENIX ATC, 2014, pp. 305-319.
        [3] J. C. Corbett et al., "Spanner: Google's Globally-Distributed Database," ACM TOCS, vol. 31, no. 3, 2013.
        """
        entries = parser.parse_references(text)

        assert len(entries) == 3
        assert entries[0].ref_id == "1"
        assert entries[0].year == 2019
        assert "BERT" in entries[0].title

        assert entries[1].ref_id == "2"
        assert entries[1].year == 2014
        assert "Consensus Algorithm" in entries[1].title

        assert entries[2].ref_id == "3"
        assert entries[2].year == 2013

    # --- 2. KIỂM THỬ CHUẨN APA 7 ---

    def test_parse_apa_standard(self, parser):
        raw = (
            "Vaswani, A., Shazeer, N., Parmar, N., & Uszkoreit, J. (2017). "
            "Attention is all you need. Advances in Neural Information Processing Systems, 30, 5998-6008. "
            "https://doi.org/10.48550/arXiv.1706.03762"
        )
        entry = parser.parse_single_entry(raw, fallback_id="ref1", style=CitationStyle.APA)

        assert entry.style == CitationStyle.APA
        assert entry.year == 2017
        assert entry.title == "Attention is all you need"
        assert len(entry.authors) >= 3
        assert entry.doi == "10.48550/arXiv.1706.03762"
        assert "Vaswani" in entry.ref_id

    def test_parse_apa_full_author_names(self, parser):
        raw = (
            "Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit (2017). "
            "Attention Is All You Need. NeurIPS. https://doi.org/10.48550/arXiv.1706.03762"
        )
        entry = parser.parse_single_entry(raw, fallback_id="Vaswani2017", style=CitationStyle.APA)

        assert entry.year == 2017
        assert entry.title == "Attention Is All You Need"
        assert entry.doi == "10.48550/arXiv.1706.03762"

    def test_segment_and_parse_multiple_apa(self, parser):
        text = """
        Devlin, J., Chang, M.-W., Lee, K., & Toutanova, K. (2019). BERT: Pre-training of deep bidirectional transformers for language understanding. NAACL-HLT, 4171-4186. https://doi.org/10.18653/v1/N19-1423
        
        He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image recognition. IEEE CVPR, 770-778. https://doi.org/10.1109/CVPR.2016.90
        """
        entries = parser.parse_references(text)

        assert len(entries) == 2
        assert entries[0].year == 2019
        assert "BERT" in entries[0].title
        assert entries[0].doi == "10.18653/v1/N19-1423"

        assert entries[1].year == 2016
        assert "residual learning" in entries[1].title.lower()
        assert entries[1].doi == "10.1109/CVPR.2016.90"

    # --- 3. KIỂM THỬ XỬ LÝ GÃY DÒNG (LINE WRAPPING TỪ PDF) ---

    def test_line_wrapping_handling(self, parser):
        text = """
        [1] A. Vaswani, N. Shazeer,
        N. Parmar, and J. Uszkoreit,
        "Attention is all you need,"
        in Proc. NeurIPS, 2017.
        
        [2] K. He et al., "Deep
        Residual Learning for Image Recognition,"
        in IEEE CVPR, 2016.
        """
        entries = parser.parse_references(text)

        assert len(entries) == 2
        assert entries[0].title == "Attention is all you need"
        assert entries[1].title == "Deep Residual Learning for Image Recognition"


# =============================================================================
# TEST CASES CHO PDF EXTRACTOR
# =============================================================================

class TestPDFExtractor:

    @pytest.fixture
    def extractor(self):
        return PDFExtractor()

    def test_split_references_section(self, extractor):
        sample_text = (
            "Introduction\nThis is the body of the essay with some in-text claims.\n\n"
            "References\n"
            "[1] A. Vaswani et al., \"Attention is all you need,\" NeurIPS, 2017.\n"
            "[2] K. He et al., \"Deep Residual Learning,\" CVPR, 2016."
        )
        body, refs, has_refs = extractor._split_references_section(sample_text)

        assert has_refs is True
        assert "This is the body of the essay" in body
        assert "Introduction" in body
        assert "[1] A. Vaswani" in refs
        assert "[2] K. He" in refs

    def test_extract_real_pdf(self, extractor):
        """Kiểm thử trích xuất trên một file PDF thực tế trong thư mục benchmarks/raw_pdfs."""
        pdf_dir = Path("benchmarks/raw_pdfs")
        pdf_files = list(pdf_dir.glob("*.pdf"))

        if not pdf_files:
            pytest.skip("Chưa có file PDF trong benchmarks/raw_pdfs để chạy integration test.")

        target_pdf = pdf_files[0]
        doc = extractor.extract_from_file(str(target_pdf))

        assert doc.total_pages > 0
        assert len(doc.pages) == doc.total_pages
        assert len(doc.full_text) > 500
        assert doc.has_references is True
        assert len(doc.references_raw_text) > 100

        # Thử parse các reference đã bóc tách từ PDF
        ref_parser = ReferenceListParser()
        entries = ref_parser.parse_references(doc.references_raw_text)

        assert len(entries) > 0
        first = entries[0]
        assert first.title is not None or first.year is not None

    def test_header_footer_patterns(self, extractor):
        """Kiểm thử các regex nhận diện số trang và watermark."""
        assert extractor.PAGE_NUMBER_PATTERN.match("1")
        assert extractor.PAGE_NUMBER_PATTERN.match("Page 12")
        assert extractor.PAGE_NUMBER_PATTERN.match("4 of 10")
        assert extractor.PAGE_NUMBER_PATTERN.match("iv")
        assert not extractor.PAGE_NUMBER_PATTERN.match("Introduction to Machine Learning")

        assert extractor.ARXIV_WATERMARK_PATTERN.search("arXiv:2302.01107v3 [cs.CL] 15 Feb 2023")

    def test_doi_normalization(self):
        parser = ReferenceListParser()
        doi1, url1 = parser._extract_doi_and_url("See https://doi.org/10.1109/CVPR.2016.90.")
        assert doi1 == "10.1109/CVPR.2016.90"
        assert url1 == "https://doi.org/10.1109/CVPR.2016.90"

        doi2, url2 = parser._extract_doi_and_url("Paper available at arXiv:1706.03762v2 [cs.CL]")
        assert doi2 == "10.48550/arXiv.1706.03762v2"
        assert url2 == "https://arxiv.org/abs/1706.03762v2"

        doi3, url3 = parser._extract_doi_and_url("doi: 10.1145/2491245;")
        assert doi3 == "10.1145/2491245"

    def test_empty_and_corrupt_input(self):
        parser = ReferenceListParser()
        assert parser.parse_references("") == []
        assert parser.parse_references("   \n\n  ") == []

        extractor = PDFExtractor()
        body, refs, has_refs = extractor._split_references_section("A short essay without any bibliography.")
        assert has_refs is False
        assert refs == ""
        assert body == "A short essay without any bibliography."

    def test_parse_author_list_full_name_and_order_regression(self):
        """Kiểm tra không bị cắt lẻ tên 'Vaswani, Ashish' thành hai tác giả."""
        parser = ReferenceListParser()
        assert parser._parse_author_list("Vaswani, Ashish") == ["Vaswani, Ashish"]
        assert parser._parse_author_list("Ashish Vaswani") == ["Ashish Vaswani"]
        assert parser._parse_author_list("Tomas Mikolov") == ["Tomas Mikolov"]
        assert parser._parse_author_list("Tomáš Mikolov") == ["Tomáš Mikolov"]

        multi = parser._parse_author_list("Vaswani, Ashish, Shazeer, Noam, and Uszkoreit, Jakob")
        assert multi == ["Vaswani, Ashish", "Shazeer, Noam", "Uszkoreit, Jakob"]

        semi = parser._parse_author_list("Mikolov, Tomas; Sutskever, Ilya; Chen, Kai")
        assert semi == ["Mikolov, Tomas", "Sutskever, Ilya", "Chen, Kai"]

    def test_parse_ieee_preserves_inline_year_over_arxiv_doi_digits(self):
        """Year (2020) must not be overwritten by digits inside DOI/arXiv IDs like arXiv.2005 or CVPR.2016."""
        parser = ReferenceListParser()
        raw_arxiv = (
            "[1] Tom B. Brown, Benjamin Mann, Nick Ryder, Melanie Subbiah (2020). "
            "Language Models are Few-Shot Learners. NeurIPS. https://doi.org/10.48550/arXiv.2005.14165"
        )
        e1 = parser.parse_single_entry(raw_arxiv, fallback_id="1", style=CitationStyle.IEEE)
        assert e1.year == 2020
        assert e1.doi == "10.48550/arXiv.2005.14165"

        raw_cvpr = (
            "[3] Alexander, T., & Lee, M. (2020). "
            "Deep Residual Learning for Image Recognition. IEEE CVPR. https://doi.org/10.1109/CVPR.2016.90"
        )
        e3 = parser.parse_single_entry(raw_cvpr, fallback_id="3", style=CitationStyle.IEEE)
        assert e3.year == 2020
        assert e3.doi == "10.1109/CVPR.2016.90"

    def test_parse_natbib_unparenthesized_year_references_and_map(self):
        """Natbib/ACL/NeurIPS author-year refs without parentheses around year parse authors+year and map."""
        from backend.app.modules.parser.citation_mapper import CitationMapper
        from backend.app.modules.parser.intext_parser import InTextParser

        parser = ReferenceListParser()
        refs_text = (
            "Tom B. Brown, Benjamin Mann, and Dario Amodei. 2020. "
            "Language models are few-shot learners. In Advances in Neural Information Processing Systems.\n\n"
            "Antony, M. V. Is 'consciousness' ambiguous? Journal of Consciousness Studies, 8(2):19-44, 2001.\n"
        )
        entries = parser.parse_references(refs_text)
        assert len(entries) == 2
        assert entries[0].year == 2020
        assert len(entries[0].authors) >= 2
        assert "Language models are few-shot learners" in (entries[0].title or "")
        assert entries[1].year == 2001
        assert len(entries[1].authors) >= 1

        body = "Few-shot prompting scales cleanly (Brown et al., 2020) as discussed in (Antony, 2001)."
        it = InTextParser().parse(body, style=CitationStyle.APA)
        mp = CitationMapper().map_citations(it, entries, style=CitationStyle.APA)
        assert len(mp.mapped_citations) == 2
        assert mp.mapping_rate == 1.0

    def test_parse_springer_lncs_dot_numbered_references(self):
        """Springer LNCS dot-numbered references with 'Authors: Title. Venue (YYYY)' should be detected as IEEE."""
        parser = ReferenceListParser()
        refs_text = (
            "1. Ji, Z., Lee, N., Frieske, R., Yu, T., Su, D., Xu, Y., Ishii, E., Bang, Y.J., Madotto, A., "
            "Fung, P.: Survey of hallucination in natural language generation. ACM Computing Surveys 55(12), 1-38 (2023)\n"
            "2. Lewis, M., Liu, Y., Goyal, N., Ghazvininejad, M.: Retrieval-augmented generation for knowledge-intensive NLP tasks. "
            "In: NeurIPS. vol. 33, pp. 9459-9474 (2020)\n"
        )
        assert parser.detect_style(refs_text) == CitationStyle.IEEE
        entries = parser.parse_references(refs_text)
        assert len(entries) == 2
        assert entries[0].ref_id == "1"
        assert entries[0].year == 2023
        assert "Survey of hallucination" in (entries[0].title or "")
        assert any("Ji" in a for a in entries[0].authors)
        assert entries[1].ref_id == "2"
        assert entries[1].year == 2020

    def test_parse_ieee_hybrid_title_with_colon_and_arxiv_venue(self):
        """Hybrid IEEE+APA entries with colons in the title and 'arXiv Preprint' venue must not split on title colon."""
        parser = ReferenceListParser()
        raw_roberta = (
            "[1] Yinhan Liu, Myle Ott, Naman Goyal, Jingfei Du (2019). "
            "RoBERTa: A Robustly Optimized BERT Pretraining Approach. arXiv Preprint. "
            "https://doi.org/10.48550/arXiv.1907.11692"
        )
        entry = parser.parse_single_entry(raw_roberta, fallback_id="1", style=CitationStyle.IEEE)
        assert entry.year == 2019
        assert entry.title == "RoBERTa: A Robustly Optimized BERT Pretraining Approach"
        assert entry.venue == "arXiv Preprint"
        assert entry.authors == ["Yinhan Liu", "Myle Ott", "Naman Goyal", "Jingfei Du"]
        assert entry.doi == "10.48550/arXiv.1907.11692"

        raw_vn_en = (
            "[3] Luong Duy Quang (2015). Determinants of banking crisis: The case of Vietnam. "
            "Ho Chi Minh City Open University Journal of Science - Economics and Business Administration."
        )
        entry_vn = parser.parse_single_entry(raw_vn_en, fallback_id="3", style=CitationStyle.IEEE)
        assert entry_vn.year == 2015
        assert entry_vn.authors == ["Luong Duy Quang"]
        assert entry_vn.title == "Determinants of banking crisis: The case of Vietnam"

    def test_parse_multilingual_conjunctions_and_et_al_variants(self):
        """Split localized Google Scholar/Word author conjunctions (en, und, et) and strip et all/en Others."""
        parser = ReferenceListParser()

        e1 = parser.parse_single_entry(
            '[1] S. Brotsis et all "Blockchain solutions for forensic evidence preservation in IoT environments" IEEE NetSoft 2019',
            fallback_id="1",
            style=CitationStyle.IEEE,
        )
        assert e1.authors == ["S. Brotsis"]

        e22 = parser.parse_single_entry(
            '[22] S. A. White en Others, “Process modeling notations and workflow patterns”, Workflow handbook, 2004.',
            fallback_id="22",
            style=CitationStyle.IEEE,
        )
        assert e22.authors == ["S. A. White"]

        e32 = parser.parse_single_entry(
            '[32] D. Malavalli en S. Sathappan, “Scalable microservice based architecture”, 2015.',
            fallback_id="32",
            style=CitationStyle.IEEE,
        )
        assert e32.authors == ["D. Malavalli", "S. Sathappan"]

        e3 = parser.parse_single_entry(
            '[3] D. Namiot und M. Sneps-Sneppe, “On micro-services architecture,” 2014.',
            fallback_id="3",
            style=CitationStyle.IEEE,
        )
        assert e3.authors == ["D. Namiot", "M. Sneps-Sneppe"]

        e49 = parser.parse_single_entry(
            '[49] M. Vianden, H. Lichter, en A. Steffens, “Experience on a microservice-based reference architecture”, 2014.',
            fallback_id="49",
            style=CitationStyle.IEEE,
        )
        assert e49.authors == ["M. Vianden", "H. Lichter", "A. Steffens"]

        # Capitalized 'En' surname/given name must NEVER be split as a conjunction
        e_cap = parser.parse_single_entry(
            '[9] En Chen and P. Lee, "Capitalized En Surname Test," 2024.',
            fallback_id="9",
            style=CitationStyle.IEEE,
        )
        assert e_cap.authors == ["En Chen", "P. Lee"]

    def test_parse_bullets_and_apa_month_year_parentheses(self):
        """Strip leading bullet symbols and parse APA (YYYY, Month) cleanly without leaking into authors."""
        parser = ReferenceListParser()

        e_bullet = parser.parse_single_entry(
            "• Pahl, C., & Jamshidi, P. (2016). Microservices: A Systematic Mapping Study. CLOSER.",
            fallback_id="9",
            style=CitationStyle.APA,
        )
        assert e_bullet.authors == ["Pahl, C.", "Jamshidi, P."]
        assert e_bullet.year == 2016

        e_month = parser.parse_single_entry(
            "Deryabin, S., Temkin, I., Kondratev, E. (2023, January). Microservices monitoring. IEEE Access.",
            fallback_id="3",
            style=CitationStyle.APA,
        )
        assert e_month.year == 2023
        assert e_month.authors == ["Deryabin, S.", "Temkin, I.", "Kondratev, E."]


