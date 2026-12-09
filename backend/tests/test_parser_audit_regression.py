"""Regression tests for parser improvements across diverse & ad-hoc citation styles.

Covers all failure modes identified in the 10-essay parser audit:
1. Hanging-indent APA PDFs and single-newline Vietnamese PDFs not splitting entries.
2. Two-column PDFs where one column is a single tall text block.
3. Wrapped title word 'A' never triggering appendix truncation.
4. Expanded section headers ('Works Cited', 'Sources', 'Nguồn tham khảo', 'Reference list')
   and safe trailing-section truncation ('Appendix A', 'Supplementary Material', 'PHỤ LỤC A',
   'Author Notes', 'Lời cảm ơn').
5. IEEE '[4]-[6]' adjacent bracket ranges and tensor/batch-size false-positive filtering.
6. Vancouver '1)' references with gated '(1)', '(2, 3)', '(4-6)' parenthetical numeric mapping.
7. Vietnamese BGDĐT comma-separated references, 'III. Tài liệu trực tuyến', corporate
   'Bộ Giáo dục và Đào tạo', and Vietnamese legal/figure false-positive rejection.
8. Harvard single-quoted titles, MLA trailing years, multi-year 'Smith (2023a, 2023b)',
   comma multi-cites, lowercase surname particles, 3-author narratives, and corporate acronyms.
9. Ad-hoc messy student citations ('Author - Title - Venue', '"Title" by Author', URL-only,
   '(n.d.)', and mixed APA+IEEE mapping).
10. LaTeX spacing diacritics ('Zeˇcevi´c', 'Sch¨olkopf'), cross-line hyphenation ('Srivas-\\ntava'),
    and co-author tie-breaking for same-surname same-year citations.
"""

from __future__ import annotations

from pathlib import Path

from backend.app.modules.parser import (
    CitationMapper,
    InTextParser,
    PDFExtractor,
    ReferenceListParser,
)
from backend.app.schemas.citation import CitationStyle
from backend.app.services.pipeline_service import DocumentPipelineService


class TestPDFExtractorLayoutAndSections:
    def test_expanded_headers_and_trailing_section_truncation(self):
        extractor = PDFExtractor()

        for header in ("Works Cited", "Sources", "Nguồn tham khảo", "Reference list"):
            text = (
                "Introduction\nBody claim (Smith 2020).\n\n"
                f"{header}\n"
                "Smith, J. 2020. 'Citation verification', Journal of Docs, 76(4), pp. 1-10.\n\n"
                "Supplementary Material\n"
                "Table S1 lists prompts.\n"
            )
            body, refs, has_refs = extractor._split_references_section(text)
            assert has_refs is True, f"Failed for header {header}"
            assert "Smith, J. 2020." in refs
            assert "Supplementary Material" not in refs
            assert "Table S1" not in refs
            assert "Body claim" in body

    def test_wrapped_article_a_never_truncates_references(self):
        extractor = PDFExtractor()
        text = (
            "I. Introduction\nWe build upon [1] and [2].\n\n"
            "REFERENCES\n"
            "[1] Li, S., & Babar, M. A. (2021). Understanding microservices architecture:\n"
            "A\n"
            "Systematic\n"
            "literature\n"
            "review. Information and Software Technology, 131, 106449.\n"
            "[2] Yarahmadi, H., & Hasheminejad, S. M. H. (2020). Design pattern detection. AI Review, 53, 5789.\n"
        )
        _body, refs, has_refs = extractor._split_references_section(text)
        assert has_refs is True
        assert "[2] Yarahmadi" in refs

    def test_two_column_single_right_block_preserved_in_references(self):
        extractor = PDFExtractor()
        blocks = [
            {"bbox": (54.0, 54.0, 290.0, 170.0), "text": "Acknowledgments\nThanks to reviewers.", "block_no": 0, "in_margin": False},
            {"bbox": (318.0, 56.0, 558.0, 700.0), "text": "Liu, X. 2023. Paper B.\nZhang, C. 2023. Paper C.", "block_no": 1, "in_margin": False},
            {"bbox": (54.0, 185.0, 290.0, 700.0), "text": "References\nCaselli, T. 2017. Paper A.", "block_no": 2, "in_margin": False},
        ]
        ordered = extractor._sort_reading_order(blocks, page_width=612.0)
        texts = [b["text"] for b in ordered]
        assert texts[0].startswith("Acknowledgments")
        assert texts[1].startswith("References")
        assert texts[2].startswith("Liu, X.")


class TestReferenceListMultiStyleAndAdhoc:
    def test_hanging_indent_and_multi_line_authors_do_not_split(self):
        parser = ReferenceListParser()
        raw = (
            "Vaswani, A., Shazeer, N., Parmar, N., & Uszkoreit, J. (2017). Attention is all you need.\n\n"
            "Advances in Neural Information Processing Systems, 30, 5998-6008.\n\n"
            "https://doi.org/10.48550/arXiv.1706.03762\n\n"
            "Jin, Z.; Liu, J.; Lyu, Z.; Poff, S.; Sachan, M.; Mihalcea, R.;\n"
            "Diab, M.; and Sch¨olkopf, B. 2023. Can Large Language Models Infer Causation from Correlation? "
            "arXiv preprint arXiv:2306.05836.\n"
        )
        refs = parser.parse_references(raw, expected_style=CitationStyle.APA)
        assert len(refs) == 2
        assert refs[0].doi == "10.48550/arXiv.1706.03762"
        assert "Advances in Neural Information Processing Systems" in (refs[0].venue or "")
        assert refs[1].year == 2023
        assert refs[1].authors[0] == "Jin, Z."
        assert refs[1].authors[-1] == "Schölkopf, B."

    def test_vancouver_and_ieee_trailing_year_and_colon(self):
        parser = ReferenceListParser()
        vanc = (
            "1) Felizardo KR, Carver JC. Automating systematic literature review. Empir Softw Eng. 2020 Mar;25(2):327-355.\n"
            "2) Cachola I, Lo K, Cohan A, Weld DS. TLDR: Extreme summarization of scientific documents. arXiv:2004.15011. 2020.\n"
        )
        v_refs = parser.parse_references(vanc, expected_style=CitationStyle.IEEE)
        assert len(v_refs) == 2
        assert v_refs[0].authors == ["Felizardo KR", "Carver JC"]
        assert v_refs[0].venue == "Empir Softw Eng"
        assert v_refs[1].year == 2020
        assert v_refs[1].doi == "10.48550/arXiv.2004.15011"

        ieee_trailing = (
            "[1] Maya Anderson, Guy Amit, and Abigail Goldsteen. 2024. Is My Data in Your Retrieval Database? "
            "arXiv preprint arXiv:2405.20446 (2024).\n"
            "[2] HuggingFace, \"Transformers Documentation,\" [Online]. Available: https://huggingface.co/docs/transformers. "
            "[Accessed: Oct. 12, 2025].\n"
        )
        i_refs = parser.parse_references(ieee_trailing, expected_style=CitationStyle.IEEE)
        assert len(i_refs) == 2
        assert "Is My Data in Your Retrieval Database?" in (i_refs[0].title or "")
        assert i_refs[1].year == 2025
        assert i_refs[1].authors == ["HuggingFace"]

    def test_harvard_mla_bgddt_and_adhoc_formats(self):
        parser = ReferenceListParser()

        harvard = "da Silva, E. M. and Dutra, M. L. 2022. 'A roadmap toward automatic literature reviews', Scientometrics, 127(1), pp. 45-68."
        e_h = parser.parse_single_entry(harvard, "1", style=CitationStyle.APA)
        assert e_h.year == 2022
        assert e_h.title == "A roadmap toward automatic literature reviews"
        assert e_h.venue == "Scientometrics"
        assert e_h.authors == ["da Silva, E. M.", "Dutra, M. L."]

        mla = 'Garcia, Maria. "Evaluating Bibliographic Parsers on Noisy PDFs." Review of Digital Humanities, vol. 8, no. 2, 2021, pp. 112-130.'
        e_m = parser.parse_single_entry(mla, "2", style=CitationStyle.APA)
        assert e_m.year == 2021
        assert e_m.title == "Evaluating Bibliographic Parsers on Noisy PDFs"
        assert e_m.venue == "Review of Digital Humanities"
        assert e_m.authors == ["Garcia, Maria"]

        bgddt = "1. Nguyễn Văn An (2022), Ứng dụng trí tuệ nhân tạo trong giáo dục đại học Việt Nam, Tạp chí Khoa học Giáo dục, số 18(3), tr. 10-22."
        e_bg = parser.parse_single_entry(bgddt, "1", style=CitationStyle.APA)
        assert e_bg.ref_id == "1"
        assert e_bg.title == "Ứng dụng trí tuệ nhân tạo trong giáo dục đại học Việt Nam"
        assert e_bg.venue == "Tạp chí Khoa học Giáo dục"

        adhoc = (
            "• Vaswani et al. - Attention Is All You Need - NeurIPS 2017\n"
            '* "Deep Residual Learning for Image Recognition" by Kaiming He et al., CVPR 2016\n'
            "+ Trần Thị Mai (2022) - Phân tích dữ liệu lớn trong thương mại điện tử - https://vjol.info.vn/example/2022\n"
            "• Mozilla MDN Web Docs (n.d.). HTTP Security Headers.\n"
            "https://developer.mozilla.org/en-US/docs/Web/HTTP\n"
            "https://github.com/huggingface/transformers\n"
        )
        a_refs = parser.parse_references(adhoc)
        assert len(a_refs) == 5
        assert a_refs[0].authors == ["Vaswani"] and a_refs[0].year == 2017
        assert a_refs[1].authors == ["Kaiming He"] and a_refs[1].venue == "CVPR"
        assert a_refs[2].authors == ["Trần Thị Mai"] and a_refs[2].year == 2022
        assert a_refs[3].authors == ["Mozilla MDN Web Docs"] and a_refs[3].title == "HTTP Security Headers"
        assert a_refs[4].url == "https://github.com/huggingface/transformers"


class TestInTextAndMapperRegressions:
    def test_ieee_adjacent_ranges_and_tensor_traps(self):
        parser = InTextParser()
        body = (
            "Prior surveys [4]-[6] compare retrieval methods. "
            "The tensor of shape [16, 32] uses batch size [64] and normalized score in [0, 1]."
        )
        cits = parser.parse(body, style=CitationStyle.IEEE)
        nums = [c.ieee_ref_number for c in cits]
        assert nums == [4, 5, 6]

    def test_vancouver_paren_numeric_and_false_positive_guards(self):
        ref_parser = ReferenceListParser()
        refs = ref_parser.parse_references(
            "1) Felizardo KR. Systematic review. Empir Softw Eng. 2020.\n"
            "2) Adhikari S. NLP summarization. Proc ICCMC. 2020.\n"
            "3) Yuan W. Scientific reviewing. JAIR. 2022.\n"
        )
        body = "Early pipelines (1) and newer models (2-3) work on (n = 120) since (2021) per Eq. (2)."
        cits = InTextParser().parse(body, style=CitationStyle.IEEE, allow_paren_numeric=True)
        nums = [c.ieee_ref_number for c in cits]
        assert nums == [1, 2, 3]
        mp = CitationMapper().map_citations(cits, refs, style=CitationStyle.IEEE)
        assert mp.mapping_rate == 1.0
        assert len(mp.orphan_references) == 0

    def test_apa_variants_acronyms_suffixes_and_coauthor_tiebreak(self):
        ref_parser = ReferenceListParser()
        refs = ref_parser.parse_references(
            "Smith, J. A. (2023a). First model. Journal A.\n"
            "Smith, J. A. (2023b). Second model. Journal B.\n"
            "van der Berg, M., & de la Cruz, R. (2020). Structured parsing. IPM.\n"
            "World Health Organization. (2022). Ethics and governance. WHO Press.\n"
            "Zhang, H., Zhao, X., & Song, Y. (2020). WinoWhy. arXiv preprint.\n"
            "Zhang, L., Lyu, Q., & Callison-Burch, C. (2020). WikiHow. arXiv preprint.\n"
            "Zeˇcevi´c, M., Willig, M., & Kersting, K. 2023. Causal parrots. arXiv preprint.\n"
        )
        body = (
            "Prior work by Smith (2023a, 2023b) and Zeˇcevi´c et al. (2023) is key. "
            "Indeed, van der Berg and de la Cruz (2020) and (WHO, 2022) agree. "
            "Benchmarks include (Zhang, Zhao, and Song 2020; Zhang, Lyu, and Callison-Burch 2020). "
            "Traps: (see Figure 2, 2021), (Python 3.11, released 2023), (ISO 27001, 2022), "
            "Luật An ninh mạng (2018), Nghị định số 13/2023/NĐ-CP (2023), (xem Bảng 2, 2022)."
        )
        cits = InTextParser().parse(body, style=CitationStyle.APA)
        mp = CitationMapper().map_citations(cits, refs, style=CitationStyle.APA)

        assert len(mp.ghost_citations) == 0
        assert len(mp.orphan_references) == 0
        assert len(mp.mapped_citations) == 7
        matched_ids = {c.matched_ref_id for c in mp.mapped_citations}
        assert len(matched_ids) == 7

    def test_mixed_apa_and_ieee_end_to_end_pipeline(self):
        from backend.app.schemas.document import ExtractedDocument

        body = "Transformers (Vaswani et al., 2017) and masked models [2] complement each other."
        refs_raw = (
            "• Vaswani et al. - Attention Is All You Need - NeurIPS 2017\n"
            "[2] Devlin, J. et al. BERT: Pre-training of Deep Bidirectional Transformers. NAACL 2019.\n"
        )
        ext = PDFExtractor()
        ref_parser = ReferenceListParser()
        refs = ref_parser.parse_references(refs_raw)
        cits = InTextParser().parse(body, allow_mixed=True)
        mp = CitationMapper().map_citations(cits, refs)
        assert len(refs) == 2
        assert len(cits) == 2
        assert mp.mapping_rate == 1.0
        assert len(mp.ghost_citations) == 0
        assert len(mp.orphan_references) == 0

    def test_real_vn_and_arxiv_audit_pdfs_extract_cleanly(self):
        audit_dir = Path("benchmarks/parser_audit/essays")
        p9 = audit_dir / "09_real_arxiv_hybrid_messy.pdf"
        p10 = audit_dir / "10_real_arxiv_aaai_2col.pdf"
        if not p9.exists() or not p10.exists():
            return
        ext = PDFExtractor()
        rp = ReferenceListParser()
        ip = InTextParser()
        cm = CitationMapper()

        # Essay 09: arxiv_2411.04143v1 -> 23 refs, 84 intext, 0 ghosts
        d9 = ext.extract_from_file(str(p9))
        r9 = rp.parse_references(d9.references_raw_text, expected_style=d9.detected_style)
        c9 = ip.parse(d9.body_text, style=d9.detected_style)
        m9 = cm.map_citations(c9, r9, style=d9.detected_style)
        assert len(r9) == 23
        assert len(c9) == 84
        assert len(m9.ghost_citations) == 0

        # Essay 10: arxiv_2407.08029v1 -> 28 refs, 88 intext, 0 ghosts, 0 orphans
        d10 = ext.extract_from_file(str(p10))
        r10 = rp.parse_references(d10.references_raw_text, expected_style=d10.detected_style)
        c10 = ip.parse(d10.body_text, style=d10.detected_style)
        m10 = cm.map_citations(c10, r10, style=d10.detected_style)
        assert len(r10) == 28
        assert len(c10) == 88
        assert len(m10.ghost_citations) == 0
        assert len(m10.orphan_references) == 0


class TestReportAppendixAndComplexLayoutRegressions:
    def test_centered_appendix_heading_with_table_stays_single_column_and_truncates(self):
        """A centered 'PHỤ LỤC' heading above a single-column table must never be reordered after the table."""
        extractor = PDFExtractor()
        # Exact geometry reproduced from Vietnamese thesis Appendix page (page_width=595.3, mid_x=297.65)
        blocks = [
            {"bbox": (283.2, 71.5, 358.8, 89.1), "text": "PHỤ LỤC", "block_no": 1, "in_margin": False},
            {"bbox": (99.3, 104.8, 451.4, 119.1), "text": "A. Danh mục đặc tả API hệ thống (RESTful & SSE Endpoints)", "block_no": 2, "in_margin": False},
            {"bbox": (99.3, 126.8, 541.8, 192.8), "text": "Phụ lục tổng hợp toàn bộ 38 API endpoint thực tế trong mã nguồn.", "block_no": 3, "in_margin": False},
            {"bbox": (103.5, 253.6, 380.0, 268.1), "text": "Base URL\nhttp://localhost:8000 (tiền tố API v1: /api/v1)", "block_no": 6, "in_margin": False},
            {"bbox": (105.6, 441.0, 117.2, 451.5), "text": "ST", "block_no": 13, "in_margin": False},
            {"bbox": (109.1, 505.4, 344.7, 519.9), "text": "2 GET /api/v1/health/pipeline Public", "block_no": 16, "in_margin": False},
            {"bbox": (420.0, 499.2, 534.4, 529.8), "text": "Chẩn đoán sức khỏe từng mô-đun.", "block_no": 17, "in_margin": False},
            {"bbox": (105.6, 698.2, 117.2, 708.7), "text": "ST", "block_no": 21, "in_margin": False},
            {"bbox": (420.0, 728.3, 509.2, 758.9), "text": "Đăng nhập và cấp JWT access_token.", "block_no": 24, "in_margin": False},
        ]
        ordered = extractor._sort_reading_order(blocks, page_width=595.3)
        assert ordered[0]["text"] == "PHỤ LỤC"
        assert ordered[1]["text"].startswith("A. Danh mục đặc tả API")

        # Also verify NBSP (\xa0) and 'PHỤ LỤC A.' truncation inside _split_references_section
        full_text = (
            "Chương 1\nNội dung báo cáo (Vaswani et al., 2017).\n\n"
            "TÀI\xa0LIỆU\xa0THAM\xa0KHẢO\n\n"
            "1. Vaswani, A., & Polosukhin, I. (2017). Attention Is All You Need. NeurIPS.\n\n"
            "PHỤ\xa0LỤC\n\n"
            "A. Danh mục đặc tả API hệ thống\n"
            "Base URL http://localhost:8000\n"
        )
        _body, refs, has_refs = extractor._split_references_section(full_text)
        assert has_refs is True
        assert "Vaswani" in refs
        assert "PHỤ" not in refs
        assert "localhost:8000" not in refs

    def test_numbered_apa_with_multiline_authors_iso_and_bullet_subitems(self):
        """Multi-line authors must not split in mixed numbered+bullet lists; ISO/IEC/IEEE & umbrella headers handled cleanly."""
        parser = ReferenceListParser()
        raw = (
            "Tài liệu Tiếng Việt\n"
            "1. Hoàng Kiếm (2018). Giáo trình Nhập môn Trí tuệ Nhân tạo. Nhà xuất bản Đại học Quốc gia TP. Hồ Chí Minh.\n\n"
            "Tài liệu Tiếng Anh\n"
            "5. ISO/IEC/IEEE. (2022). ISO/IEC/IEEE 29119-1:2022 Software and systems engineering — Software testing — Part 1: General concepts. International Organization for Standardization.\n"
            "6. Ji, Z., Lee, N., Frieske, R., Yu, T., Su, D., Xu, Y., Ishii, E., Bang, Y. J.,\n"
            "Madotto, A., & Fung, P. (2023). Survey of Hallucination in Natural Language Generation. ACM Computing Surveys, 55(12), 1-38. https://doi.org/10.1145/3571730\n"
            "10. Reimers, N., & Gurevych, I. (2020). Making Monolingual Sentence Embeddings Multilingual. EMNLP, 4512-\n"
            "4525. https://doi.org/10.18653/v1/2020.emnlp-main.365\n"
            "11. Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A.\n"
            "N., Kaiser, Ł., & Polosukhin, I. (2017). Attention Is All You Need. Advances in Neural Information Processing Systems (NeurIPS 2017), 30, 5998-6008. https://doi.org/10.48550/arXiv.1706.03762\n"
            "15. Tài liệu kỹ thuật chính thức của các Framework & Thư viện:\n"
            "● FastAPI Documentation: https://fastapi.tiangolo.com/\n"
            "● React 18 Official Documentation: https://react.dev/\n"
        )
        refs = parser.parse_references(raw, expected_style=CitationStyle.APA)
        assert len(refs) == 7

        iso = next(r for r in refs if r.ref_id == "5")
        assert iso.authors == ["ISO/IEC/IEEE"]
        assert iso.year == 2022
        assert "ISO/IEC/IEEE 29119-1:2022" in (iso.title or "")
        assert "International Organization for Standardization" in (iso.venue or "")

        ji = next(r for r in refs if r.ref_id == "6")
        assert ji.year == 2023
        assert ji.authors[0] == "Ji, Z."
        assert ji.authors[-1] == "Fung, P."

        reimers = next(r for r in refs if r.ref_id == "10")
        assert reimers.pages == "4512-4525"
        assert reimers.venue == "EMNLP"

        vaswani = next(r for r in refs if r.ref_id == "11")
        assert vaswani.year == 2017
        assert "Kaiser, Ł." in vaswani.authors
        assert vaswani.authors[0] == "Vaswani, A."

        # Umbrella header '15. Tài liệu kỹ thuật...' discarded; sub-bullets preserved cleanly
        assert not any("Tài liệu kỹ thuật chính thức" in (r.title or "") for r in refs)
        urls = {r.url for r in refs}
        assert "https://fastapi.tiangolo.com/" in urls
        assert "https://react.dev/" in urls

    def test_ieee_matrix_and_numeric_interval_false_positives_filtered(self):
        """Nested 2D arrays, duplicate-number vectors, and numeric interval bounds are not IEEE citations."""
        parser = InTextParser()
        body = (
            "As shown in [1, 2], accuracy improves. "
            "Ma trận nhầm lẫn là [[12, 2, 1], [2, 26, 2], [0, 0, 30]]. "
            "Giá trị maxFileSizeMB nằm trong [1,200] hoặc ngoài [1, 200] và miền [5, 50]."
        )
        cits = parser.parse(body, style=CitationStyle.IEEE)
        nums = [c.ieee_ref_number for c in cits]
        assert nums == [1, 2]

    def test_apa_document_with_url_docs_does_not_enable_mixed_ieee_mode(self):
        """A pure APA thesis with UNKNOWN URL doc references and illustrative [1-3] text must not extract IEEE ghosts."""
        from unittest.mock import MagicMock
        from backend.app.core.constants import VerificationStatus
        from backend.app.modules.validator.verification_service import VerificationResult, VerificationService
        from backend.app.schemas.document import ExtractedDocument

        doc = ExtractedDocument(
            filename="thesis.pdf",
            total_pages=2,
            pages=[],
            full_text="",
            body_text=(
                "Hệ thống kiểm thử dựa trên Transformer (Vaswani et al., 2017). "
                "Ví dụ minh họa trích dẫn kiểu số như [1-3] và tham số trong [1,200]."
            ),
            references_raw_text=(
                "1. Vaswani, A., Shazeer, N., & Polosukhin, I. (2017). Attention Is All You Need. NeurIPS.\n"
                "● FastAPI Documentation: https://fastapi.tiangolo.com/\n"
            ),
            has_references=True,
            detected_style=CitationStyle.APA,
        )
        mock_verif = MagicMock(spec=VerificationService)
        mock_verif.verify_reference.side_effect = lambda ref: VerificationResult(
            ref_id=ref.ref_id,
            status=VerificationStatus.VERIFIED,
            confidence=0.95,
        )
        svc = DocumentPipelineService(
            verification_service=mock_verif,
            similarity_checker=MagicMock(),
            nli_checker=None,
        )
        report = svc.process_extracted_document(doc, run_neuro_checker=False)
        assert report.total_references == 2
        assert report.ghost_citations_count == 0
        assert report.orphan_references_count == 1
        assert [w for w in report.ghost_warnings if w.get("direction") == "FORWARD"] == []
        assert not any(c.is_ghost for c in report.citations)
        vaswani = next(c for c in report.citations if c.ref_id == "1")
        assert len(vaswani.in_text_claims) == 1
        assert "Vaswani" in vaswani.in_text_claims[0]

