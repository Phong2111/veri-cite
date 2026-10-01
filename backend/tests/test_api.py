"""
Integration tests cho VeriCite API endpoints.

Bao gồm:
- Upload endpoint (valid PDF, empty, wrong ext, fake PDF, too large)
- GET /documents         (list)
- GET /documents/{id}    (single doc)
- GET /reports/{id}      (full report)
- GET /history
- GET /settings + PUT /settings
- Error responses (404, 400, 413)

Chiến lược:
- Dùng FastAPI TestClient (sync, không cần event loop setup)
- Mock ``get_pipeline_service`` để không load ML models
- Dùng ``DocumentStore.reset_instance()`` để isolate test DB per-session
- Tạo minimal valid PDF bytes từ pymupdf để upload thật
"""

import io
import os
import tempfile
from typing import Generator
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from backend.app.core.constants import APISource, ErrorType, VerificationStatus
from backend.app.modules.validator.base import ExternalPaperRecord
from backend.app.modules.validator.verification_service import (
    VerificationResult,
    VerificationService,
)
from backend.app.schemas.citation import CitationStyle, ReferenceEntry
from backend.app.schemas.document import ExtractedDocument
from backend.app.schemas.report import (
    CitationVerificationReport,
    DocumentVerificationReport,
)


# ══════════════════════════════════════════════════════════════════════════════
# Helpers
# ══════════════════════════════════════════════════════════════════════════════


def _make_minimal_pdf() -> bytes:
    """
    Tạo PDF tối thiểu hợp lệ 1 trang trắng bằng pymupdf.

    Nếu pymupdf không khả dụng, fallback về hardcoded minimal PDF bytes
    tương thích với magic header %PDF-.
    """
    try:
        import pymupdf  # type: ignore

        doc = pymupdf.open()
        doc.new_page()
        buf = io.BytesIO()
        doc.save(buf)
        doc.close()
        return buf.getvalue()
    except Exception:
        # Minimal valid PDF (1 page, no content) — hardcoded bytes
        return (
            b"%PDF-1.4\n"
            b"1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
            b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
            b"3 0 obj<</Type/Page/MediaBox[0 0 612 792]/Parent 2 0 R>>endobj\n"
            b"xref\n0 4\n0000000000 65535 f \n"
            b"0000000009 00000 n \n"
            b"0000000058 00000 n \n"
            b"0000000115 00000 n \n"
            b"trailer<</Size 4/Root 1 0 R>>\n"
            b"startxref\n190\n%%EOF\n"
        )


def _build_mock_doc_report() -> DocumentVerificationReport:
    """Xây dựng DocumentVerificationReport tối thiểu cho testing."""
    ref = ReferenceEntry(
        ref_id="1",
        raw_text="[1] A. Author, 'A Real Paper,' Journal, 2020.",
        style=CitationStyle.IEEE,
        title="A Real Paper",
        authors=["A. Author"],
        year=2020,
    )

    citation_report = CitationVerificationReport(
        ref_id="1",
        reference=ref,
        final_status=VerificationStatus.VERIFIED,
        existence_verified=True,
        api_source="crossref",
        confidence=0.9,
        explanation="Source verified via CrossRef.",
        recommendation="No action required.",
        in_text_claims=[],
    )

    return DocumentVerificationReport(
        filename="test_essay.pdf",
        citations=[citation_report],
        total_references=1,
        verified_count=1,
        suspicious_count=0,
        hallucinated_count=0,
        metadata_mismatch_count=0,
        unverifiable_count=0,
        integrity_score=95.0,
        verdict_status="PASS",
        executive_summary="Tài liệu có 1 trích dẫn, tất cả đều hợp lệ.",
    )


# ══════════════════════════════════════════════════════════════════════════════
# Fixtures
# ══════════════════════════════════════════════════════════════════════════════


@pytest.fixture(scope="module")
def mock_pipeline():
    """Mock DocumentPipelineService — không load ML models."""
    pipeline = MagicMock()
    pipeline.process_pdf_bytes.return_value = _build_mock_doc_report()
    return pipeline


@pytest.fixture(scope="module")
def tmp_db_path(tmp_path_factory):
    """Thư mục tạm riêng cho DB trong test session."""
    return tmp_path_factory.mktemp("test_db")


@pytest.fixture(scope="module")
def client(mock_pipeline, tmp_db_path) -> Generator[TestClient, None, None]:
    """
    TestClient với:
    - Pipeline bị mock (không load sentence-transformers)
    - DocumentStore dùng DB tạm (không ảnh hưởng DB thật)

    Vì get_pipeline_service() và get_document_store() được gọi trực tiếp
    trong endpoint body (không qua Depends()), ta dùng unittest.mock.patch
    thay vì dependency_overrides.
    """
    from unittest.mock import patch

    from backend.app.core.config import Settings
    from backend.app.db.document_store import DocumentStore

    # Reset singleton để dùng DB path riêng
    DocumentStore.reset_instance()

    # Tạo settings với DB path tạm
    test_settings = Settings(
        SQLITE_CACHE_DB_PATH=str(tmp_db_path / "api_cache.db"),
        SQLITE_DOCS_DB_PATH=str(tmp_db_path / "documents.db"),
        NLI_ENABLED=False,
    )

    # Khởi tạo DocumentStore singleton với settings test
    DocumentStore(settings=test_settings)

    # Patch get_pipeline_service ở tất cả các chỗ import nó
    # upload.py import: from backend.app.api.deps import get_pipeline_service
    with patch(
        "backend.app.api.deps.get_pipeline_service",
        return_value=mock_pipeline,
    ) as _p1, patch(
        "backend.app.api.v1.endpoints.upload.get_pipeline_service",
        return_value=mock_pipeline,
    ) as _p2:
        from backend.main import create_app

        app = create_app()

        with TestClient(app) as c:
            yield c

    DocumentStore.reset_instance()



@pytest.fixture(scope="module")
def minimal_pdf() -> bytes:
    return _make_minimal_pdf()


@pytest.fixture(scope="module")
def uploaded_report(client: TestClient, minimal_pdf: bytes):
    """Upload một PDF mẫu và trả về JSON response để các test khác dùng."""
    resp = client.post(
        "/api/v1/documents/upload",
        files={"file": ("test_essay.pdf", minimal_pdf, "application/pdf")},
    )
    assert resp.status_code == 200, f"Upload failed: {resp.text}"
    return resp.json()


# ══════════════════════════════════════════════════════════════════════════════
# Test Upload Endpoint
# ══════════════════════════════════════════════════════════════════════════════


class TestUploadEndpoint:
    """Tests cho POST /api/v1/documents/upload."""

    def test_upload_valid_pdf_returns_200(self, client: TestClient, minimal_pdf: bytes):
        """File PDF hợp lệ → 200, response có đủ trường."""
        resp = client.post(
            "/api/v1/documents/upload",
            files={"file": ("essay.pdf", minimal_pdf, "application/pdf")},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "id" in data
        assert "integrityScore" in data
        assert "citations" in data
        assert "filename" in data
        assert data["filename"] == "essay.pdf"
        assert data["status"] == "COMPLETED"

    def test_upload_empty_file_returns_400(self, client: TestClient):
        """File rỗng → 400 với thông báo lỗi phù hợp."""
        resp = client.post(
            "/api/v1/documents/upload",
            files={"file": ("empty.pdf", b"", "application/pdf")},
        )
        assert resp.status_code == 400
        assert "empty" in resp.json()["detail"].lower()

    def test_upload_non_pdf_extension_returns_400(self, client: TestClient):
        """File không phải .pdf → 400."""
        resp = client.post(
            "/api/v1/documents/upload",
            files={"file": ("essay.docx", b"some bytes", "application/octet-stream")},
        )
        assert resp.status_code == 400
        detail = resp.json()["detail"].lower()
        assert "pdf" in detail

    def test_upload_fake_pdf_wrong_magic_bytes_returns_400(self, client: TestClient):
        """File đặt tên .pdf nhưng không có magic bytes %PDF- → 400."""
        fake_content = b"This is not a PDF, just a text file renamed to .pdf"
        resp = client.post(
            "/api/v1/documents/upload",
            files={"file": ("fake.pdf", fake_content, "application/pdf")},
        )
        assert resp.status_code == 400
        detail = resp.json()["detail"].lower()
        assert "not a valid pdf" in detail or "pdf" in detail

    def test_upload_no_filename_returns_400(self, client: TestClient, minimal_pdf: bytes):
        """Không có filename → 400."""
        resp = client.post(
            "/api/v1/documents/upload",
            files={"file": ("", minimal_pdf, "application/pdf")},
        )
        # FastAPI có thể raise 422 (validation) hoặc 400 tùy implementation
        assert resp.status_code in (400, 422)

    def test_upload_file_too_large_via_stream_read_returns_413(
        self, client: TestClient
    ):
        """
        File thực sự > 50MB → 413.

        Tạo payload > 50MB bắt đầu bằng %PDF- magic bytes.
        Capped read (MAX+1) sẽ phát hiện file quá lớn.

        Lưu ý: Test này tạo ~50.001 MB trong RAM — chấp nhận được cho test.
        """
        _MAX = 50 * 1024 * 1024
        # Tạo nội dung > 50MB: magic bytes + padding
        oversized = b"%PDF-" + b"X" * _MAX
        assert len(oversized) > _MAX

        resp = client.post(
            "/api/v1/documents/upload",
            files={"file": ("huge.pdf", oversized, "application/pdf")},
        )
        assert resp.status_code == 413
        assert "too large" in resp.json()["detail"].lower()


# ══════════════════════════════════════════════════════════════════════════════
# Test Document Endpoints
# ══════════════════════════════════════════════════════════════════════════════


class TestDocumentEndpoints:
    """Tests cho GET /api/v1/documents và GET /api/v1/documents/{id}."""

    def test_list_documents_returns_200_with_list(self, client: TestClient):
        """GET /documents → 200, body là array."""
        resp = client.get("/api/v1/documents")
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_list_documents_after_upload_contains_entry(
        self, client: TestClient, uploaded_report: dict
    ):
        """Sau khi upload, GET /documents phải có ít nhất 1 entry."""
        resp = client.get("/api/v1/documents")
        assert resp.status_code == 200
        docs = resp.json()
        assert len(docs) >= 1
        ids = [d["id"] for d in docs]
        assert uploaded_report["id"] in ids

    def test_get_single_document_by_id_returns_200(
        self, client: TestClient, uploaded_report: dict
    ):
        """GET /documents/{id} → 200, đúng document."""
        doc_id = uploaded_report["id"]
        resp = client.get(f"/api/v1/documents/{doc_id}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == doc_id
        assert "filename" in data
        assert "integrityScore" in data

    def test_get_single_document_not_found_returns_404(self, client: TestClient):
        """GET /documents/nonexistent-id → 404."""
        resp = client.get("/api/v1/documents/nonexistent-doc-id-xyz")
        assert resp.status_code == 404

    def test_document_list_item_has_required_fields(
        self, client: TestClient, uploaded_report: dict
    ):
        """Mỗi item trong list phải có đủ các trường cần thiết."""
        resp = client.get("/api/v1/documents")
        assert resp.status_code == 200
        docs = resp.json()
        for doc in docs:
            assert "id" in doc
            assert "filename" in doc
            assert "status" in doc
            assert "integrityScore" in doc
            assert "totalCitations" in doc


# ══════════════════════════════════════════════════════════════════════════════
# Test Report Endpoint
# ══════════════════════════════════════════════════════════════════════════════


class TestReportEndpoints:
    """Tests cho GET /api/v1/reports/{id}."""

    def test_get_report_after_upload_returns_200(
        self, client: TestClient, uploaded_report: dict
    ):
        """GET /reports/{id} → 200, full AnalysisReportResponse."""
        report_id = uploaded_report["id"]
        resp = client.get(f"/api/v1/reports/{report_id}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == report_id
        assert "citations" in data
        assert "integrityScore" in data
        assert "totalCitations" in data

    def test_get_report_contains_citations(
        self, client: TestClient, uploaded_report: dict
    ):
        """Report phải chứa danh sách citations (kể cả empty list)."""
        report_id = uploaded_report["id"]
        resp = client.get(f"/api/v1/reports/{report_id}")
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data["citations"], list)

    def test_get_report_not_found_returns_404(self, client: TestClient):
        """GET /reports/unknown-id → 404."""
        resp = client.get("/api/v1/reports/nonexistent-report-id-xyz")
        assert resp.status_code == 404
        assert "not found" in resp.json()["detail"].lower()

    def test_get_report_by_document_id_also_works(
        self, client: TestClient, uploaded_report: dict
    ):
        """
        GET /reports/{documentId} cũng phải trả được report.

        Vì report.id == report.documentId trong thiết kế hiện tại,
        test này đảm bảo DocumentStore.get_report() tìm được cả 2 cách.
        """
        doc_id = uploaded_report["documentId"]
        resp = client.get(f"/api/v1/reports/{doc_id}")
        assert resp.status_code == 200

    def test_report_integrity_score_in_valid_range(
        self, client: TestClient, uploaded_report: dict
    ):
        """integrityScore phải trong khoảng [0, 100]."""
        report_id = uploaded_report["id"]
        resp = client.get(f"/api/v1/reports/{report_id}")
        data = resp.json()
        score = data["integrityScore"]
        assert 0 <= score <= 100


# ══════════════════════════════════════════════════════════════════════════════
# Test History Endpoint
# ══════════════════════════════════════════════════════════════════════════════


class TestHistoryEndpoint:
    """Tests cho GET /api/v1/history."""

    def test_history_returns_200_with_list(self, client: TestClient):
        """GET /history → 200, body là array."""
        resp = client.get("/api/v1/history")
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_history_contains_uploaded_document(
        self, client: TestClient, uploaded_report: dict
    ):
        """History phải chứa document vừa upload."""
        resp = client.get("/api/v1/history")
        assert resp.status_code == 200
        ids = [d["id"] for d in resp.json()]
        assert uploaded_report["id"] in ids

    def test_history_items_have_required_fields(self, client: TestClient):
        """Mỗi history item phải có đủ trường."""
        resp = client.get("/api/v1/history")
        assert resp.status_code == 200
        for item in resp.json():
            assert "id" in item
            assert "filename" in item
            assert "uploadDate" in item
            assert "integrityScore" in item


# ══════════════════════════════════════════════════════════════════════════════
# Test Settings Endpoints
# ══════════════════════════════════════════════════════════════════════════════


class TestSettingsEndpoints:
    """Tests cho GET/PUT /api/v1/settings."""

    def test_get_settings_returns_200(self, client: TestClient):
        """GET /settings → 200 với các trường hợp lệ."""
        resp = client.get("/api/v1/settings")
        assert resp.status_code == 200
        data = resp.json()
        assert "citationStyle" in data
        assert "similarityThreshold" in data
        assert "notifyOnComplete" in data
        assert "emailNotification" in data

    def test_get_settings_default_values(self, client: TestClient):
        """Settings mặc định phải hợp lý."""
        resp = client.get("/api/v1/settings")
        data = resp.json()
        assert data["citationStyle"] in ("APA", "IEEE", "MLA", "Chicago")
        assert 0.0 <= data["similarityThreshold"] <= 1.0
        assert isinstance(data["notifyOnComplete"], bool)
        assert isinstance(data["emailNotification"], bool)

    def test_update_settings_full_returns_200(self, client: TestClient):
        """PUT /settings với đủ trường → 200, giá trị được cập nhật."""
        payload = {
            "citationStyle": "IEEE",
            "similarityThreshold": 0.6,
            "notifyOnComplete": False,
            "emailNotification": True,
        }
        resp = client.put("/api/v1/settings", json=payload)
        assert resp.status_code == 200
        data = resp.json()
        assert data["citationStyle"] == "IEEE"
        assert abs(data["similarityThreshold"] - 0.6) < 0.001
        assert data["notifyOnComplete"] is False
        assert data["emailNotification"] is True

    def test_update_settings_partial_returns_200(self, client: TestClient):
        """PUT /settings với 1 trường → 200, chỉ trường đó thay đổi."""
        # Lấy giá trị hiện tại
        current = client.get("/api/v1/settings").json()

        # Chỉ update citationStyle
        resp = client.put("/api/v1/settings", json={"citationStyle": "APA"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["citationStyle"] == "APA"
        # similarityThreshold không đổi
        assert abs(data["similarityThreshold"] - current["similarityThreshold"]) < 0.001

    def test_update_settings_invalid_threshold_ignored_or_rejected(
        self, client: TestClient
    ):
        """
        Threshold âm → server xử lý gracefully (không crash).

        FastAPI/Pydantic không validate range mặc định → test cho crash safety.
        """
        resp = client.put("/api/v1/settings", json={"similarityThreshold": -999.0})
        # Chấp nhận 200 (lưu giá trị) hoặc 422 (validation error)
        assert resp.status_code in (200, 422)


# ══════════════════════════════════════════════════════════════════════════════
# Test Error Response Structure
# ══════════════════════════════════════════════════════════════════════════════


class TestErrorResponses:
    """Kiểm tra cấu trúc error responses."""

    def test_404_has_detail_field(self, client: TestClient):
        """404 responses phải có 'detail' field."""
        resp = client.get("/api/v1/reports/nonexistent")
        assert resp.status_code == 404
        assert "detail" in resp.json()

    def test_400_upload_has_detail_field(self, client: TestClient):
        """400 upload errors phải có 'detail' field."""
        resp = client.post(
            "/api/v1/documents/upload",
            files={"file": ("not_pdf.txt", b"hello", "text/plain")},
        )
        assert resp.status_code == 400
        assert "detail" in resp.json()

    def test_health_endpoint_returns_200(self, client: TestClient):
        """GET /health → 200 luôn."""
        resp = client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "healthy"

    def test_pipeline_health_endpoint_returns_200(self, client: TestClient):
        """GET /api/v1/health/pipeline → 200 (degraded OK trong test)."""
        resp = client.get("/api/v1/health/pipeline")
        assert resp.status_code == 200
        data = resp.json()
        assert "overall" in data
        assert "components" in data
        assert data["overall"] in ("healthy", "degraded")


# ══════════════════════════════════════════════════════════════════════════════
# Test Persistence (SQLite survives)
# ══════════════════════════════════════════════════════════════════════════════


class TestSQLitePersistence:
    """
    Kiểm tra DocumentStore persistence — simulate restart bằng cách
    reset singleton và tạo lại với cùng DB path.
    """

    def test_document_persists_after_store_reset(
        self, client: TestClient, uploaded_report: dict, tmp_db_path
    ):
        """
        Sau khi reset DocumentStore singleton (mô phỏng restart),
        vẫn đọc được document từ DB.
        """
        from backend.app.core.config import Settings
        from backend.app.db.document_store import DocumentStore

        doc_id = uploaded_report["id"]

        # Reset singleton — mô phỏng process restart
        DocumentStore.reset_instance()

        # Tạo lại với cùng DB path
        test_settings = Settings(
            SQLITE_DOCS_DB_PATH=str(tmp_db_path / "documents.db"),
        )
        new_store = DocumentStore(settings=test_settings)

        # Document vẫn phải đọc được
        doc = new_store.get_document(doc_id)
        assert doc is not None
        assert doc.id == doc_id

        # Restore
        DocumentStore.reset_instance()
        DocumentStore(settings=test_settings)

    def test_report_persists_after_store_reset(
        self, client: TestClient, uploaded_report: dict, tmp_db_path
    ):
        """Sau khi reset singleton, report vẫn đọc được."""
        from backend.app.core.config import Settings
        from backend.app.db.document_store import DocumentStore

        report_id = uploaded_report["id"]

        DocumentStore.reset_instance()
        test_settings = Settings(
            SQLITE_DOCS_DB_PATH=str(tmp_db_path / "documents.db"),
        )
        new_store = DocumentStore(settings=test_settings)

        report = new_store.get_report(report_id)
        assert report is not None
        assert report.id == report_id
        assert "citations" in report.model_dump()

        DocumentStore.reset_instance()
        DocumentStore(settings=test_settings)
