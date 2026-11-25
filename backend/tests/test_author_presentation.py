"""
Test suite cho tính năng rút gọn tác giả (Primary Author & Author Presentation) trong VeriCite.

Kiểm tra:
1. Nhiều tác giả (Multiple authors): Chỉ hiển thị tác giả đầu tiên làm primaryAuthor/displayAuthor, giữ nguyên toàn bộ authors trong data.
2. Một tác giả (Single author): Hiển thị chính xác tác giả duy nhất đó.
3. Tác giả rỗng (Empty authors): Fallback rõ ràng về "Unknown Author", không gây lỗi crash hay undefined.
4. Lệch tác giả (Author mismatch): Phân biệt rõ tác giả được trích trong bài và tác giả nguồn đối chiếu, không âm thầm ghi đè.
5. Chuẩn hóa khoảng trắng (Whitespace trimming).
"""

import pytest

from backend.app.core.config import Settings
from backend.app.core.constants import ErrorType, VerificationStatus, APISource, MatchLevel
from backend.app.modules.decision_engine.rules import DecisionInput
from backend.app.modules.decision_engine import DecisionEngine
from backend.app.modules.validator.verification_service import VerificationResult, ExternalPaperRecord
from backend.app.modules.validator.fuzzy_matcher import MetadataComparisonResult, MatchResult
from backend.app.schemas.citation import ReferenceEntry
from backend.app.api.deps import transform_report_to_response


@pytest.fixture
def test_settings():
    return Settings(
        SIMILARITY_THRESHOLD=0.45,
        SIMILARITY_HIGH_THRESHOLD=0.65,
    )


@pytest.fixture
def decision_engine(test_settings):
    return DecisionEngine(settings=test_settings)


# ═══════════════════════════════════════════════════════════════════════════════
# 1. Nhiều tác giả (Multiple Authors)
# ═══════════════════════════════════════════════════════════════════════════════

def test_multiple_authors_primary_author(decision_engine):
    """
    Khi reference có danh sách dài nhiều tác giả:
    - primaryAuthor và displayAuthor chỉ là tác giả đầu tiên.
    - Toàn bộ danh sách authors vẫn được giữ nguyên đầy đủ trong report và API response.
    """
    authors = ["Vaswani, A.", "Shazeer, N.", "Parmar, N.", "Uszkoreit, J.", "Jones, L."]
    ref = ReferenceEntry(
        ref_id="1",
        raw_text="Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L. (2017). Attention Is All You Need.",
        title="Attention Is All You Need",
        authors=authors,
        year=2017,
        doi="10.48550/arXiv.1706.03762",
    )

    v_res = VerificationResult(
        ref_id="1",
        status=VerificationStatus.VERIFIED,
        confidence=0.98,
        sources_checked=[APISource.CROSSREF],
        matched_record=ExternalPaperRecord(
            title="Attention Is All You Need",
            authors=authors,
            year=2017,
            doi="10.48550/arXiv.1706.03762",
            source=APISource.CROSSREF,
        ),
    )

    decision_input = DecisionInput(
        reference=ref,
        verification_result=v_res,
    )

    cit_report = decision_engine.process_citation(decision_input)
    assert cit_report.primary_author == "Vaswani, A."
    assert cit_report.display_author == "Vaswani, A."
    assert cit_report.reference.authors == authors  # Dữ liệu gốc nguyên vẹn
    assert len(cit_report.reference.authors) == 5

    doc_report = decision_engine.aggregate_document_report(
        citations=[cit_report],
        filename="test_paper.pdf",
    )

    api_resp = transform_report_to_response(
        doc_report=doc_report,
        filename="test_paper.pdf",
        file_size_str="250 KB",
    )

    cit_resp = api_resp.citations[0]
    assert cit_resp.primaryAuthor == "Vaswani, A."
    assert cit_resp.displayAuthor == "Vaswani, A."
    # API response vẫn lưu giữ đầy đủ authors cho phân tích nội bộ / search
    assert cit_resp.authors == authors
    assert len(cit_resp.authors) == 5


# ═══════════════════════════════════════════════════════════════════════════════
# 2. Một tác giả (Single Author)
# ═══════════════════════════════════════════════════════════════════════════════

def test_single_author_primary_author(decision_engine):
    """Khi bài báo chỉ có đúng 1 tác giả duy nhất."""
    authors = ["LeCun, Y."]
    ref = ReferenceEntry(
        ref_id="2",
        raw_text="LeCun, Y. (2015). Deep Learning.",
        title="Deep Learning",
        authors=authors,
        year=2015,
    )

    v_res = VerificationResult(
        ref_id="2",
        status=VerificationStatus.VERIFIED,
        confidence=0.95,
        sources_checked=[APISource.CROSSREF],
        matched_record=ExternalPaperRecord(
            title="Deep Learning",
            authors=authors,
            year=2015,
            source=APISource.CROSSREF,
        ),
    )

    cit_report = decision_engine.process_citation(DecisionInput(reference=ref, verification_result=v_res))
    assert cit_report.primary_author == "LeCun, Y."
    assert cit_report.display_author == "LeCun, Y."
    assert cit_report.reference.authors == ["LeCun, Y."]

    doc_report = decision_engine.aggregate_document_report(citations=[cit_report])
    api_resp = transform_report_to_response(doc_report, "test.pdf", "100 KB")

    assert api_resp.citations[0].primaryAuthor == "LeCun, Y."
    assert api_resp.citations[0].displayAuthor == "LeCun, Y."
    assert api_resp.citations[0].authors == ["LeCun, Y."]


# ═══════════════════════════════════════════════════════════════════════════════
# 3. Tác giả rỗng (Empty Authors Fallback)
# ═══════════════════════════════════════════════════════════════════════════════

def test_empty_authors_fallback(decision_engine):
    """
    Khi reference không trích xuất được tác giả (danh sách rỗng):
    - primaryAuthor là None
    - displayAuthor tự động fallback về "Unknown Author"
    - Không bị lỗi crash hay TypeError/IndexError
    """
    ref = ReferenceEntry(
        ref_id="3",
        raw_text="Anonymous Technical Whitepaper. (2024). https://example.com/paper",
        title="Anonymous Technical Whitepaper",
        authors=[],  # Empty authors
        year=2024,
    )

    cit_report = decision_engine.process_citation(DecisionInput(reference=ref, verification_result=None))
    assert cit_report.primary_author is None
    assert cit_report.display_author == "Unknown Author"
    assert cit_report.reference.authors == []

    doc_report = decision_engine.aggregate_document_report(citations=[cit_report])
    api_resp = transform_report_to_response(doc_report, "test.pdf", "50 KB")

    cit_resp = api_resp.citations[0]
    assert cit_resp.primaryAuthor is None
    assert cit_resp.displayAuthor == "Unknown Author"
    assert cit_resp.authors == []


# ═══════════════════════════════════════════════════════════════════════════════
# 4. Tác giả lệch (Author Mismatch Preservation)
# ═══════════════════════════════════════════════════════════════════════════════

def test_author_mismatch_preserves_both(decision_engine):
    """
    CRITICAL: Khi bài viết ghi sai tác giả (Type 2 Metadata Mismatch):
    Ví dụ: Bài viết ghi 'Alexander & Lee', nhưng DOI thực tế là của 'Kingma & Ba'.
    Hệ thống KHÔNG ĐƯỢC âm thầm ghi đè tác giả trong bài bằng tác giả nguồn.
    Phải giữ khả năng phân biệt rõ:
    - primaryAuthor = 'Alexander, T.' (tác giả sinh viên ghi)
    - matchedPrimaryAuthor = 'Kingma, D. P.' (tác giả nguồn thật)
    """
    cited_authors = ["Alexander, T.", "Lee, M."]
    source_authors = ["Kingma, D. P.", "Ba, J."]

    ref = ReferenceEntry(
        ref_id="4",
        raw_text="Alexander, T., & Lee, M. (2019). Adam: A Method for Stochastic Optimization. https://doi.org/10.48550/arXiv.1412.6980",
        title="Adam: A Method for Stochastic Optimization",
        authors=cited_authors,
        year=2019,
        doi="10.48550/arXiv.1412.6980",
    )

    v_res = VerificationResult(
        ref_id="4",
        status=VerificationStatus.METADATA_MISMATCH,
        error_type=ErrorType.TYPE_2_METADATA,
        confidence=0.88,
        sources_checked=[APISource.CROSSREF],
        matched_record=ExternalPaperRecord(
            title="Adam: A Method for Stochastic Optimization",
            authors=source_authors,
            year=2015,
            doi="10.48550/arXiv.1412.6980",
            source=APISource.CROSSREF,
        ),
        metadata_comparison=MetadataComparisonResult(
            match_level=MatchLevel.PARTIAL_MATCH,
            title_match=MatchResult(field_name="title", score=1.0, is_match=True),
            author_match=MatchResult(field_name="authors", score=0.1, is_match=False),
            year_match=MatchResult(field_name="year", score=0.2, is_match=False),
            overall_score=0.55,
        ),
    )

    decision_input = DecisionInput(
        reference=ref,
        verification_result=v_res,
    )

    cit_report = decision_engine.process_citation(decision_input)
    assert cit_report.final_status == VerificationStatus.METADATA_MISMATCH
    assert cit_report.final_error_type == ErrorType.TYPE_2_METADATA
    assert cit_report.primary_author == "Alexander, T."
    assert cit_report.matched_paper_authors == source_authors

    doc_report = decision_engine.aggregate_document_report(citations=[cit_report])
    api_resp = transform_report_to_response(doc_report, "test.pdf", "80 KB")

    cit_resp = api_resp.citations[0]
    assert cit_resp.status == "METADATA_MISMATCH"
    # Phân biệt rõ rệt tác giả trong bài và tác giả nguồn đối chiếu
    assert cit_resp.primaryAuthor == "Alexander, T."
    assert cit_resp.matchedPrimaryAuthor == "Kingma, D. P."
    assert cit_resp.authors == cited_authors
    assert cit_resp.matchedAuthors == source_authors
    assert cit_resp.primaryAuthor != cit_resp.matchedPrimaryAuthor
    assert cit_resp.authorMatched is False


# ═══════════════════════════════════════════════════════════════════════════════
# 5. Chuẩn hóa khoảng trắng (Whitespace Trimming)
# ═══════════════════════════════════════════════════════════════════════════════

def test_whitespace_author_handling(decision_engine):
    """Tác giả có khoảng trắng thừa đầu cuối được strip sạch sẽ."""
    ref = ReferenceEntry(
        ref_id="5",
        raw_text="   Hinton, G. E.   (2012). Neural Networks.",
        title="Neural Networks",
        authors=["   Hinton, G. E.   ", " Bengio, Y. "],
        year=2012,
    )

    cit_report = decision_engine.process_citation(DecisionInput(reference=ref, verification_result=None))
    assert cit_report.primary_author == "Hinton, G. E."
    assert cit_report.display_author == "Hinton, G. E."
