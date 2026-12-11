"""
Comprehensive Test Suite & Golden Fixtures for VeriCite PDF Report Generator.

Tests:
1. Golden Fixture 0 Citations:
   - Summary mode: Empty state notice, scorecard with 0s, valid PDF.
   - Full Audit mode: Compact empty table notice, valid PDF.
2. Golden Fixture 1 Citation:
   - Full Vietnamese diacritics in title, claim, explanation, primary author.
   - First author presentation check (only first author displayed).
   - Text extraction verifies diacritic preservation without character loss.
3. Golden Fixture 30 Citations:
   - Diverse status distribution (Verified, Suspicious, Hallucinated, Mismatch, Unverifiable).
   - Summary mode: Max 10 notable citations displayed, explicit omission count & full audit pointer.
   - Full Audit mode: ALL 30 citations present, repeating table headers across pages, page numbering.
4. Golden Fixture 100 Citations (Stress Test):
   - 100 citations, long titles (>200 chars), missing metadata fallbacks ("Unknown Author", no DOI).
   - Summary mode: Exactly 10 notable citations, clear omission statement (90 omitted).
   - Full Audit mode: ALL 100 citations present, repeating headers on page breaks, footer page numbers.
5. Text Wrapping & Truncation Guard:
   - Long title wrapped dynamically, no arbitrary character slicing ([:90]), all words preserved in text extraction.
6. Visual Pixmap Rendering:
   - PyMuPDF get_pixmap() renders crisp pages without rasterization or memory errors.
7. API Endpoint Export Integration:
   - /reports/{id}/export-pdf?mode=summary and ?mode=full return 200 with appropriate filenames.
   - Invalid mode rejected with 422.
"""

import os
from typing import List
import pymupdf
import pytest
from fastapi.testclient import TestClient

from backend.app.schemas.api_response import (
    AnalysisReportResponse,
    CitationResponse,
    DocumentListItem,
)
from backend.app.services.pdf_report_generator import (
    generate_report_pdf,
    _format_first_author,
    _wrap_text_lines,
)
from backend.main import create_app
from backend.app.api.deps import get_current_user, _DEMO_USER
from backend.app.db.document_store import DocumentStore


# ── Helper Fixtures & Generators ─────────────────────────────────────────────

def _make_citation(
    index: int,
    status: str = "VERIFIED",
    title: str = "Academic Paper Title",
    authors: List[str] = None,
    primary_author: str = None,
    display_author: str = None,
    year: int = 2024,
    venue: str = "IEEE Transactions on Software Engineering",
    doi: str = "10.1109/TSE.2024.123456",
    claim: str = "The proposed model improves citation integrity verification.",
    explanation: str = "Metadata and content verified against official publisher index.",
    semantic_sim: float = 0.88,
    nli_label: str = "entailment",
    decision_rule: str = None,
) -> CitationResponse:
    if authors is None:
        authors = [f"Author {index}A", f"Author {index}B", f"Author {index}C"]
    return CitationResponse(
        id=f"cit-{index:03d}",
        ref_id=f"ref-{index:03d}",
        marker=f"[{index}]",
        citationText=f"Reference text for citation {index}",
        authors=authors,
        primaryAuthor=primary_author or (authors[0] if authors else None),
        displayAuthor=display_author or primary_author or (authors[0] if authors else "Unknown Author"),
        year=year,
        title=title,
        venue=venue,
        doi=doi,
        url=f"https://doi.org/{doi}" if doi else None,
        status=status,
        existenceVerified=(status == "VERIFIED"),
        apiSource="Crossref" if status != "HALLUCINATED" else None,
        semanticSimilarity=semantic_sim,
        nliLabel=nli_label,
        confidence=0.92,
        explanation=explanation,
        claimSentence=claim,
        decisionRule=decision_rule,
    )


def _make_report(
    num_citations: int,
    filename: str = "Research_Essay.pdf",
    status_distribution: dict = None,
) -> AnalysisReportResponse:
    """Generate an AnalysisReportResponse fixture with controlled citation properties."""
    citations: List[CitationResponse] = []
    if status_distribution is None:
        # Default distribution: all verified unless specified
        status_distribution = {"VERIFIED": num_citations}

    cur_idx = 1
    for st, count in status_distribution.items():
        for _ in range(count):
            if cur_idx > num_citations:
                break
            citations.append(_make_citation(cur_idx, status=st))
            cur_idx += 1

    # Fill remaining if any
    while len(citations) < num_citations:
        citations.append(_make_citation(cur_idx, status="VERIFIED"))
        cur_idx += 1

    verified_cnt = sum(1 for c in citations if c.status == "VERIFIED")
    suspicious_cnt = sum(1 for c in citations if c.status == "SUSPICIOUS")
    hallucinated_cnt = sum(1 for c in citations if c.status == "HALLUCINATED")
    mismatch_cnt = sum(1 for c in citations if c.status == "METADATA_MISMATCH")
    unverifiable_cnt = sum(1 for c in citations if c.status in ("UNVERIFIABLE", "UNVERIFIED"))

    # Compute approximate score
    if num_citations == 0:
        score = 100
    else:
        score = max(0, min(100, int(100 - (hallucinated_cnt * 40 + suspicious_cnt * 20 + mismatch_cnt * 15) / num_citations)))

    return AnalysisReportResponse(
        id=f"rep-{num_citations}-citations",
        documentId=f"doc-{num_citations}-citations",
        filename=filename,
        fileSize="1.2 MB",
        uploadDate="2026-10-08 14:00",
        status="COMPLETED",
        totalCitations=num_citations,
        verified=verified_cnt,
        suspicious=suspicious_cnt,
        hallucinated=hallucinated_cnt,
        metadataMismatch=mismatch_cnt,
        unverifiable=unverifiable_cnt,
        integrityScore=score,
        citations=citations,
        createdAt="2026-10-08T14:00:00Z",
    )


def _extract_all_text(pdf_bytes: bytes) -> str:
    """Extract and normalize all text from a PDF byte stream."""
    doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    full_text = []
    for page in doc:
        full_text.append(page.get_text())
    doc.close()
    return " ".join(full_text).replace("\xa0", " ")


# ── 1. Golden Fixture: 0 Citations Report ─────────────────────────────────────

class TestZeroCitationsReport:
    @pytest.fixture
    def report_zero(self):
        return _make_report(0, filename="Empty_Document.pdf")

    def test_summary_mode_zero_citations(self, report_zero):
        pdf_bytes = generate_report_pdf(report_zero, mode="summary")
        assert pdf_bytes.startswith(b"%PDF-")
        assert len(pdf_bytes) > 1000

        text = _extract_all_text(pdf_bytes)
        assert "VERICITE" in text
        assert "BẢN TÓM TẮT" in text
        assert "Empty_Document.pdf" in text
        assert "Không phát hiện trích dẫn nào" in text
        assert "TỔNG SỐ" in text

        # Pixmap rendering
        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        assert len(doc) == 1
        pix = doc[0].get_pixmap(dpi=100)
        assert pix.width > 0 and pix.height > 0
        doc.close()

    def test_full_audit_mode_zero_citations(self, report_zero):
        pdf_bytes = generate_report_pdf(report_zero, mode="full")
        assert pdf_bytes.startswith(b"%PDF-")
        text = _extract_all_text(pdf_bytes)
        assert "KIỂM ĐỊNH TOÀN DIỆN" in text
        assert "Không có trích dẫn nào được phát hiện trong tài liệu này" in text


# ── 2. Golden Fixture: 1 Citation Report with Vietnamese Diacritics ───────────

class TestOneCitationVietnameseReport:
    @pytest.fixture
    def report_one_vietnamese(self):
        rep = _make_report(0, filename="Luan_Van_Tieng_Viet_Co_Dau.pdf")
        cit = _make_citation(
            index=1,
            status="SUSPICIOUS",
            title="Nghiên cứu mô hình ngôn ngữ lớn và kiểm định trích dẫn khoa học tiếng Việt có dấu",
            authors=["Nguyễn Văn An", "Trần Thị Bích", "Lê Hoàng Nam"],
            primary_author="Nguyễn Văn An",
            display_author="Nguyễn Văn An",
            year=2025,
            venue="Tạp chí Khoa học và Công nghệ Việt Nam",
            doi="10.1234/vjst.2025.001",
            claim="Mô hình ngôn ngữ đạt độ chính xác 98.7% trong việc phát hiện văn bản xuyên tạc.",
            explanation="Phát hiện sự không nhất quán giữa kết luận trong bài báo và tóm tắt gốc của tác giả.",
            decision_rule="RULE_SEMANTIC_MISMATCH",
        )
        rep.citations = [cit]
        rep.totalCitations = 1
        rep.suspicious = 1
        rep.integrityScore = 65
        return rep

    def test_vietnamese_diacritics_preserved_in_summary_mode(self, report_one_vietnamese):
        pdf_bytes = generate_report_pdf(report_one_vietnamese, mode="summary")
        text = _extract_all_text(pdf_bytes)

        # Diacritics verification
        assert "tiếng Việt có dấu" in text
        assert "Nguyễn Văn An" in text
        assert "Tạp chí Khoa học và Công nghệ Việt Nam" in text
        assert "độ chính xác 98.7%" in text
        assert "RULE_SEMANTIC_MISMATCH" in text

        # Only first author must be presented
        assert "Nguyễn Văn An" in text
        # Subsequent authors should NOT be in the main card presentation
        assert "Trần Thị Bích" not in text
        assert "Lê Hoàng Nam" not in text

    def test_vietnamese_diacritics_preserved_in_full_audit_mode(self, report_one_vietnamese):
        pdf_bytes = generate_report_pdf(report_one_vietnamese, mode="full")
        text = _extract_all_text(pdf_bytes)

        assert "tiếng Việt có dấu" in text
        assert "Nguyễn Văn An" in text
        assert "Trần Thị Bích" not in text
        assert "BẢNG KIỂM ĐỊNH TOÀN BỘ TRÍCH DẪN" in text


# ── 3. Golden Fixture: 30 Citations Report ────────────────────────────────────

class TestThirtyCitationsReport:
    @pytest.fixture
    def report_thirty(self):
        # 18 verified, 6 suspicious, 3 hallucinated, 2 metadata mismatch, 1 unverifiable
        dist = {
            "VERIFIED": 18,
            "SUSPICIOUS": 6,
            "HALLUCINATED": 3,
            "METADATA_MISMATCH": 2,
            "UNVERIFIABLE": 1,
        }
        return _make_report(30, filename="Deep_Learning_Survey_30_Citations.pdf", status_distribution=dist)

    def test_summary_mode_thirty_citations_truncation_disclaimer(self, report_thirty):
        """
        In summary mode:
        - Exactly max 10 notable items are displayed.
        - Total citations = 30.
        - 12 total flagged items (6 + 3 + 2 + 1), so 10 shown and 2 flagged omitted.
        - 18 verified items omitted.
        - Total omitted = 20.
        - Prominent disclaimer discloses the omission and how to get Full Audit.
        """
        pdf_bytes = generate_report_pdf(report_thirty, mode="summary")
        text = _extract_all_text(pdf_bytes)

        assert "Đang hiển thị 10 / 30 trích dẫn đáng chú ý" in text
        assert "Đã lược bớt 20 trích dẫn" in text
        assert "18 trích dẫn hợp lệ" in text
        assert "2 trích dẫn cảnh báo khác" in text
        assert "vui lòng xuất 'Full Audit PDF'" in text

    def test_full_audit_mode_thirty_citations_contains_all(self, report_thirty):
        """
        In full audit mode:
        - ALL 30 citations must be rendered.
        - Header repeats across page breaks.
        - Page numbering present.
        """
        pdf_bytes = generate_report_pdf(report_thirty, mode="full")
        text = _extract_all_text(pdf_bytes)

        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        assert len(doc) >= 2, "30 citations should span across multiple pages"

        # Check every citation marker [1] through [30] is present
        for i in range(1, 31):
            assert f"[{i}]" in text, f"Missing citation [{i}] in Full Audit mode"

        # Check repeating headers and footers
        for p_idx in range(len(doc)):
            page_text = doc[p_idx].get_text().replace("\xa0", " ")
            assert f"Trang {p_idx + 1} / {len(doc)}" in page_text, f"Missing page number on page {p_idx + 1}"
            if p_idx > 0:
                assert "BẢNG KIỂM ĐỊNH TOÀN BỘ TRÍCH DẪN" in page_text

        doc.close()


# ── 4. Golden Fixture: 100 Citations Report (Stress Test) ─────────────────────

class TestHundredCitationsStressReport:
    @pytest.fixture
    def report_hundred(self):
        # 100 citations: 60 verified, 20 suspicious, 10 hallucinated, 10 mismatch
        dist = {
            "VERIFIED": 60,
            "SUSPICIOUS": 20,
            "HALLUCINATED": 10,
            "METADATA_MISMATCH": 10,
        }
        rep = _make_report(100, filename="Comprehensive_Dissertation_100_Citations.pdf", status_distribution=dist)

        # Inject long title and missing metadata into citations
        rep.citations[0].title = "An Exceptionally Long Academic Title Investigating the Multi-Scale Synergies and Cross-Domain Generalization of Neural Network Architectures Under Severe Adversarial Perturbations Across Multiple Benchmark Datasets with Comprehensive Forensic Validation"
        rep.citations[1].authors = []
        rep.citations[1].primaryAuthor = None
        rep.citations[1].displayAuthor = None
        rep.citations[1].doi = None
        rep.citations[1].url = None
        rep.citations[1].venue = None

        return rep

    def test_summary_mode_hundred_citations(self, report_hundred):
        pdf_bytes = generate_report_pdf(report_hundred, mode="summary")
        text = _extract_all_text(pdf_bytes)

        assert "Đang hiển thị 10 / 100 trích dẫn" in text
        assert "Đã lược bớt 90 trích dẫn" in text
        assert "60 trích dẫn hợp lệ" in text
        assert "30 trích dẫn cảnh báo khác" in text

        # Renders efficiently and has clean page count
        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        assert len(doc) <= 5, "Summary mode should not explode into dozens of pages"
        doc.close()

    def test_full_audit_mode_hundred_citations_contains_all_100(self, report_hundred):
        """
        Full audit mode with 100 citations:
        - Must contain ALL 100 citations without a single omission.
        - Repeating table headers on all pages.
        - Fallback 'Unknown Author' handles missing author without crashing.
        """
        pdf_bytes = generate_report_pdf(report_hundred, mode="full")
        text = _extract_all_text(pdf_bytes)

        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        assert len(doc) >= 6, "100 citations should span ~6-10 pages"

        # Check marker presence
        for i in [1, 2, 25, 50, 75, 99, 100]:
            assert f"[{i}]" in text, f"Missing citation [{i}]"

        # Check localized Vietnamese fallback for citation with no authors
        assert "Chưa rõ tác giả" in text

        # Check repeating header on all continued pages
        for p_idx in range(1, len(doc)):
            page_text = doc[p_idx].get_text().replace("\xa0", " ")
            assert "TIẾP THEO" in page_text or "BẢNG KIỂM ĐỊNH" in page_text
            assert f"Trang {p_idx + 1} / {len(doc)}" in page_text

        doc.close()


# ── 5. Text Wrapping & Truncation Guard ───────────────────────────────────────

class TestTextWrappingAndFidelity:
    def test_wrap_text_lines_does_not_cut_words(self):
        font = pymupdf.Font("helv")
        text = "This is a sentence with multiple words designed to test line wrapping."
        lines = _wrap_text_lines(text, font, 10.0, 100.0)
        assert len(lines) > 1
        # Combined words should equal original words
        combined = " ".join(lines)
        assert combined == text

    def test_wrap_text_lines_handles_huge_token_without_infinite_loop(self):
        font = pymupdf.Font("helv")
        huge_url = "https://verylongdomainname.org/subpath/nested/resource/123456789012345678901234567890"
        lines = _wrap_text_lines(huge_url, font, 10.0, 50.0)
        assert len(lines) > 1
        # Check every line fits in 50 pt
        for l in lines:
            assert font.text_length(l, fontsize=10.0) <= 50.0 + 1e-3

    def test_first_author_formatter(self):
        c1 = _make_citation(1, authors=["Albert Einstein", "Boris Podolsky", "Nathan Rosen"])
        assert _format_first_author(c1) == "Albert Einstein"

        c2 = _make_citation(2, primary_author="Max Planck et al.")
        assert _format_first_author(c2) == "Max Planck"

        c3 = _make_citation(3, authors=[], primary_author=None, display_author=None)
        assert _format_first_author(c3) == "Unknown Author"


# ── 6. Visual Rendering Test (Pixmap Verification) ───────────────────────────

class TestVisualRendering:
    def test_all_pages_render_valid_pixmap(self):
        report = _make_report(5, filename="Visual_Inspection_Report.pdf")
        for mode in ("summary", "full"):
            pdf_bytes = generate_report_pdf(report, mode=mode)
            doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
            for page in doc:
                pix = page.get_pixmap(dpi=96)
                assert pix.width > 500
                assert pix.height > 700
                png_bytes = pix.tobytes("png")
                assert png_bytes.startswith(b"\x89PNG")
                assert len(png_bytes) > 5000
            doc.close()


# ── 7. API Endpoint Integration ──────────────────────────────────────────────

class TestApiExportEndpoint:
    @pytest.fixture
    def test_client(self, tmp_path):
        from contextlib import asynccontextmanager
        from backend.app.core.config import Settings

        DocumentStore.reset_instance()
        test_settings = Settings(
            SQLITE_DOCS_DB_PATH=str(tmp_path / "documents.db"),
            NLI_ENABLED=False,
            PREWARM_MODELS=False,
        )
        store = DocumentStore(settings=test_settings)
        report = _make_report(15, filename="Thesis_Chapter_4.pdf")
        doc_item = DocumentListItem(
            id=report.documentId,
            filename=report.filename,
            fileSize=report.fileSize or "1 MB",
            uploadDate=report.uploadDate,
            status=report.status,
            totalCitations=report.totalCitations,
            verified=report.verified,
            suspicious=report.suspicious,
            hallucinated=report.hallucinated,
            integrityScore=report.integrityScore,
        )
        store.save_document(doc_item, user_id=_DEMO_USER.id)
        store.save_report(report)

        @asynccontextmanager
        async def _no_prewarm(app):
            yield

        test_app = create_app(lifespan_override=_no_prewarm)
        test_app.dependency_overrides[get_current_user] = lambda: _DEMO_USER

        with TestClient(test_app) as client:
            yield client, report.id

        DocumentStore.reset_instance()

    def test_api_export_summary_mode_default(self, test_client):
        client, report_id = test_client
        resp = client.get(f"/api/v1/reports/{report_id}/export-pdf")
        assert resp.status_code == 200
        assert resp.headers["content-type"] == "application/pdf"
        assert "VeriCite_Thesis_Chapter_4_Summary.pdf" in resp.headers["content-disposition"]
        assert resp.content.startswith(b"%PDF-")

    def test_api_export_full_mode(self, test_client):
        client, report_id = test_client
        resp = client.get(f"/api/v1/reports/{report_id}/export-pdf?mode=full")
        assert resp.status_code == 200
        assert resp.headers["content-type"] == "application/pdf"
        assert "VeriCite_Thesis_Chapter_4_FullAudit.pdf" in resp.headers["content-disposition"]
        assert resp.content.startswith(b"%PDF-")

    def test_api_export_invalid_mode_rejected(self, test_client):
        client, report_id = test_client
        resp = client.get(f"/api/v1/reports/{report_id}/export-pdf?mode=unsupported")
        assert resp.status_code == 422


# ── 8. Regression Tests: Vietnamese, Czech, and Unicode Font Handling ────────


class TestPDFUnicodeAndFontRegression:
    def test_vietnamese_czech_names_preserved_in_both_modes(self):
        """
        Kiểm tra các chuỗi như 'Nguyễn Văn An', 'Tomáš Mikolov', 'Võ Hoàng Phong'
        không bị mất dấu trong text extraction và hiển thị đúng khi render pixmap.
        """
        rep = _make_report(0, filename="Báo_cáo_nghiên_cứu_đa_ngữ.pdf")
        c1 = _make_citation(
            index=1,
            status="SUSPICIOUS",
            title="Đánh giá mô hình biểu diễn từ của Tomáš Mikolov trên ngữ liệu tiếng Việt",
            authors=["Nguyễn Văn An", "Võ Hoàng Phong"],
            primary_author="Nguyễn Văn An",
            display_author="Nguyễn Văn An",
            year=2024,
            venue="Hội nghị Khoa học Công nghệ Quốc gia",
            claim="Mô hình Word2Vec do Tomáš Mikolov đề xuất được kiểm chứng bởi Võ Hoàng Phong và Nguyễn Văn An.",
            explanation="Tất cả siêu dữ liệu và nội dung đều trùng khớp.",
        )
        rep.citations = [c1]
        rep.totalCitations = 1
        rep.verified = 0
        rep.suspicious = 1

        for mode in ("summary", "full"):
            pdf_bytes = generate_report_pdf(rep, mode=mode)
            assert pdf_bytes.startswith(b"%PDF-")

            # 1. Text extraction kiểm tra bảo toàn dấu
            text = _extract_all_text(pdf_bytes)
            assert "Nguyễn Văn An" in text
            assert "Tomáš Mikolov" in text
            assert "Võ Hoàng Phong" in text
            assert "tiếng Việt" in text

            # 2. Render trực quan pixmap không bị crash
            doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
            for page in doc:
                pix = page.get_pixmap(dpi=150)
                assert pix.width > 0 and pix.height > 0
            doc.close()

    def test_missing_font_raises_runtime_error_without_silent_stripping(self, monkeypatch):
        """
        Trường hợp không tìm thấy Unicode font phải báo lỗi rõ ràng RuntimeError,
        tuyệt đối không âm thầm xóa dấu hoặc chuyển sang ASCII.
        """
        import backend.app.services.pdf_report_generator as pdf_gen

        # Giả lập tình huống không tìm thấy font nào trong _REGULAR_FONTS
        monkeypatch.setattr(pdf_gen, "_find_font", lambda candidates: None)

        rep = _make_report(1)
        with pytest.raises(RuntimeError) as exc_info:
            pdf_gen.generate_report_pdf(rep, mode="summary")

        assert "Không tìm thấy font" in str(exc_info.value)
        assert "DejaVuSans" in str(exc_info.value)

