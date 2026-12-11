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
    from contextlib import asynccontextmanager

    from backend.app.core.config import Settings
    from backend.app.db.document_store import DocumentStore

    # Reset singleton để dùng DB path riêng
    DocumentStore.reset_instance()

    # Tạo settings với DB path tạm và tắt pre-warm để không phụ thuộc tải model
    test_settings = Settings(
        SQLITE_CACHE_DB_PATH=str(tmp_db_path / "api_cache.db"),
        SQLITE_DOCS_DB_PATH=str(tmp_db_path / "documents.db"),
        NLI_ENABLED=False,
        PREWARM_MODELS=False,
    )

    # Khởi tạo DocumentStore singleton với settings test
    DocumentStore(settings=test_settings)

    @asynccontextmanager
    async def _no_prewarm_lifespan(app):
        """Bypass pre-warm trong API test suite."""
        yield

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
        from backend.app.api.deps import get_current_user, _DEMO_USER

        app = create_app(lifespan_override=_no_prewarm_lifespan)
        app.dependency_overrides[get_current_user] = lambda: _DEMO_USER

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

    def test_get_document_stats_returns_200_with_all_fields(self, client: TestClient):
        """GET /documents/stats → 200 với đầy đủ các trường thống kê tổng hợp (DEF-01)."""
        resp = client.get("/api/v1/documents/stats")
        assert resp.status_code == 200
        data = resp.json()
        assert "totalDocuments" in data
        assert "totalCitations" in data
        assert "verified" in data
        assert "suspicious" in data
        assert "hallucinated" in data
        assert "avgIntegrityScore" in data
        assert isinstance(data["totalDocuments"], int)
        assert isinstance(data["totalCitations"], int)
        assert isinstance(data["verified"], int)

    def test_get_document_stats_not_shadowed_by_id_route(self, client: TestClient):
        """Đảm bảo /documents/stats không bị route /documents/{id} bắt nhầm thành 404."""
        resp = client.get("/api/v1/documents/stats")
        assert resp.status_code == 200
        assert resp.status_code != 404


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

    def test_export_report_pdf_returns_200_and_valid_pdf_bytes(
        self, client: TestClient, uploaded_report: dict
    ):
        """GET /reports/{id}/export-pdf → 200, Content-Type: application/pdf, valid PDF bytes (DEF-02)."""
        report_id = uploaded_report["id"]
        resp = client.get(f"/api/v1/reports/{report_id}/export-pdf")
        assert resp.status_code == 200
        assert "application/pdf" in resp.headers.get("content-type", "")
        assert resp.content.startswith(b"%PDF-")
        assert len(resp.content) > 1000
        assert "attachment;" in resp.headers.get("content-disposition", "")
        assert ".pdf" in resp.headers.get("content-disposition", "")

    def test_export_report_pdf_not_found_returns_404(self, client: TestClient):
        """GET /reports/unknown-id/export-pdf → 404."""
        resp = client.get("/api/v1/reports/nonexistent-report-xyz/export-pdf")
        assert resp.status_code == 404
        assert "not found" in resp.json()["detail"].lower()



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
        assert data["citationStyle"] in ("UNKNOWN", "AUTO", "APA", "IEEE", "MLA", "Chicago")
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

    def test_pipeline_health_healthy_with_mocked_models(self, client: TestClient):
        """
        GET /api/v1/health/pipeline với model health được mock:
        - Không load sentence-transformers / cross-encoder weights vào RAM
        - Trả về 200 overall: healthy và thông số component chính xác
        """
        from unittest.mock import MagicMock, patch
        import numpy as np

        mock_embedder = MagicMock()
        mock_embedder.encode.return_value = np.zeros(384)

        mock_nli_result = MagicMock()
        mock_nli_result.label = "ENTAILMENT"
        mock_nli = MagicMock()
        mock_nli.check_entailment.return_value = mock_nli_result

        with patch("backend.app.modules.neuro_checker.embedder.TextEmbedder", return_value=mock_embedder), \
             patch("backend.app.modules.neuro_checker.nli_checker.NLIChecker", return_value=mock_nli):
            resp = client.get("/api/v1/health/pipeline")
            assert resp.status_code == 200
            data = resp.json()
            assert data["overall"] == "healthy"
            assert data["components"]["pymupdf"]["ok"] is True
            assert data["components"]["sqlite_cache"]["ok"] is True
            assert data["components"]["embedder"]["ok"] is True
            assert data["components"]["embedder"]["dim"] == 384
            assert data["components"]["nli"]["ok"] is True
            assert data["components"]["nli"]["label"] == "ENTAILMENT"

    def test_pipeline_health_degraded_when_embedder_fails(self, client: TestClient):
        """
        GET /api/v1/health/pipeline khi embedder lỗi:
        - Mock embedder raise exception
        - API không crash, trả về 200 với status: degraded
        """
        from unittest.mock import MagicMock, patch

        mock_embedder = MagicMock()
        mock_embedder.encode.side_effect = RuntimeError("Model weights corrupted")

        with patch("backend.app.modules.neuro_checker.embedder.TextEmbedder", return_value=mock_embedder):
            resp = client.get("/api/v1/health/pipeline")
            assert resp.status_code == 200
            data = resp.json()
            assert data["overall"] == "degraded"
            assert data["components"]["embedder"]["ok"] is False
            assert "Model weights corrupted" in data["components"]["embedder"]["error"]

    def test_pipeline_health_nli_disabled_in_config(self, client: TestClient):
        """
        GET /api/v1/health/pipeline khi NLI_ENABLED=False trong config:
        - NLI component trả về note 'disabled in config'
        """
        from unittest.mock import MagicMock, patch
        from backend.app.core.config import Settings
        import numpy as np

        mock_embedder = MagicMock()
        mock_embedder.encode.return_value = np.zeros(384)

        test_settings = Settings(NLI_ENABLED=False)

        with patch("backend.app.api.v1.endpoints.upload.get_settings", return_value=test_settings), \
             patch("backend.app.modules.neuro_checker.embedder.TextEmbedder", return_value=mock_embedder):
            resp = client.get("/api/v1/health/pipeline")
            assert resp.status_code == 200
            data = resp.json()
            assert data["components"]["nli"]["ok"] is True
            assert data["components"]["nli"]["note"] == "disabled in config"


# ══════════════════════════════════════════════════════════════════════════════
# Test Lifespan Prewarm Decoupling
# ══════════════════════════════════════════════════════════════════════════════


class TestLifespanPrewarm:
    """Kiểm tra logic pre-warm độc lập, không phụ thuộc việc tải weights thật."""

    def test_prewarm_models_runs_when_enabled(self):
        """Khi PREWARM_MODELS=True, lifespan kích hoạt _load_model() của cả 2 service."""
        import asyncio
        from unittest.mock import MagicMock, patch
        from fastapi import FastAPI
        from backend.app.core.config import Settings
        from backend.main import lifespan

        mock_embedder = MagicMock()
        mock_nli = MagicMock()

        test_settings = Settings(PREWARM_MODELS=True, NLI_ENABLED=True)

        async def _test():
            with patch("backend.main.get_settings", return_value=test_settings), \
                 patch("backend.app.modules.neuro_checker.embedder.TextEmbedder", return_value=mock_embedder), \
                 patch("backend.app.modules.neuro_checker.nli_checker.NLIChecker", return_value=mock_nli):
                app = FastAPI()
                async with lifespan(app):
                    pass
                mock_embedder._load_model.assert_called_once()
                mock_nli._load_model.assert_called_once()

        asyncio.run(_test())

    def test_prewarm_models_skipped_when_disabled(self):
        """Khi PREWARM_MODELS=False, lifespan bỏ qua pre-warm, không khởi tạo model."""
        import asyncio
        from unittest.mock import MagicMock, patch
        from fastapi import FastAPI
        from backend.app.core.config import Settings
        from backend.main import lifespan

        mock_embedder = MagicMock()
        mock_nli = MagicMock()

        test_settings = Settings(PREWARM_MODELS=False, NLI_ENABLED=True)

        async def _test():
            with patch("backend.main.get_settings", return_value=test_settings), \
                 patch("backend.app.modules.neuro_checker.embedder.TextEmbedder", return_value=mock_embedder), \
                 patch("backend.app.modules.neuro_checker.nli_checker.NLIChecker", return_value=mock_nli):
                app = FastAPI()
                async with lifespan(app):
                    pass
                mock_embedder._load_model.assert_not_called()
                mock_nli._load_model.assert_not_called()

        asyncio.run(_test())


# ══════════════════════════════════════════════════════════════════════════════
# Test Persistence (SQLite survives across process & real restarts)
# ══════════════════════════════════════════════════════════════════════════════


class TestSQLitePersistence:
    """
    Kiểm tra DocumentStore persistence:
    1. Singleton reset trong cùng process
    2. Restart toàn bộ API server instance (Client A upload → Client B đọc từ đĩa)
    3. Restart thật qua tiến trình hệ điều hành độc lập (OS subprocess isolation)
    4. Kiểm tra trực tiếp file SQLite bằng driver sqlite3 thuần
    """

    def test_document_persists_after_store_reset(
        self, client: TestClient, uploaded_report: dict, tmp_db_path
    ):
        """Sau khi reset DocumentStore singleton, vẫn đọc được document từ DB."""
        from backend.app.core.config import Settings
        from backend.app.db.document_store import DocumentStore

        doc_id = uploaded_report["id"]

        # Reset singleton — mô phỏng reset instance
        DocumentStore.reset_instance()

        test_settings = Settings(
            SQLITE_DOCS_DB_PATH=str(tmp_db_path / "documents.db"),
        )
        new_store = DocumentStore(settings=test_settings)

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

    def test_persistence_across_full_api_server_restart(
        self, tmp_path_factory, mock_pipeline, minimal_pdf: bytes
    ):
        """
        Kiểm tra persistence qua chu kỳ restart toàn diện của API server:
        1. Khởi động Server A (App 1 + TestClient 1) kết nối tới DB file X.
        2. Upload tài liệu và ghi nhận ID.
        3. Tắt hoàn toàn Server A (thoát context, reset singleton, giải phóng client).
        4. Khởi động Server B (App 2 + TestClient 2) hoàn toàn mới kết nối cùng DB file X.
        5. Gọi các endpoint GET: /documents, /documents/{id}, /reports/{id}, /history.
        6. Xác thực 100% dữ liệu được đọc lại đầy đủ qua HTTP API.
        """
        from contextlib import asynccontextmanager
        from unittest.mock import patch
        from backend.app.core.config import Settings
        from backend.app.db.document_store import DocumentStore
        from backend.main import create_app

        restart_db_dir = tmp_path_factory.mktemp("restart_api_test")
        db_path = str(restart_db_dir / "documents.db")

        test_settings = Settings(
            SQLITE_CACHE_DB_PATH=str(restart_db_dir / "api_cache.db"),
            SQLITE_DOCS_DB_PATH=db_path,
            NLI_ENABLED=False,
            PREWARM_MODELS=False,
        )

        @asynccontextmanager
        async def _no_prewarm(app):
            yield

        # ─── BƯỚC 1: Server A (Session 1) ──────────────────────────────────
        DocumentStore.reset_instance()
        DocumentStore(settings=test_settings)

        with patch("backend.app.api.deps.get_pipeline_service", return_value=mock_pipeline), \
             patch("backend.app.api.v1.endpoints.upload.get_pipeline_service", return_value=mock_pipeline):
            from backend.app.api.deps import get_current_user, _DEMO_USER

            app_1 = create_app(lifespan_override=_no_prewarm)
            app_1.dependency_overrides[get_current_user] = lambda: _DEMO_USER
            with TestClient(app_1) as client_1:
                upload_resp = client_1.post(
                    "/api/v1/documents/upload",
                    files={"file": ("thesis_restart_test.pdf", minimal_pdf, "application/pdf")},
                )
                assert upload_resp.status_code == 200
                doc_data = upload_resp.json()
                doc_id = doc_data["id"]
                assert doc_id

                # Server 1 kiểm tra thấy document vừa upload
                assert client_1.get(f"/api/v1/documents/{doc_id}").status_code == 200

        # ─── BƯỚC 2: TẮT HOÀN TOÀN SERVER A ─────────────────────────────────
        del client_1
        del app_1
        DocumentStore.reset_instance()

        # ─── BƯỚC 3: SERVER B KHỞI ĐỘNG LẠI (Session 2 - Khởi tạo từ đầu) ───
        DocumentStore(settings=test_settings)

        with patch("backend.app.api.deps.get_pipeline_service", return_value=mock_pipeline), \
             patch("backend.app.api.v1.endpoints.upload.get_pipeline_service", return_value=mock_pipeline):
            from backend.app.api.deps import get_current_user, _DEMO_USER

            app_2 = create_app(lifespan_override=_no_prewarm)
            app_2.dependency_overrides[get_current_user] = lambda: _DEMO_USER
            with TestClient(app_2) as client_2:
                # 1. GET /documents (danh sách)
                list_resp = client_2.get("/api/v1/documents")
                assert list_resp.status_code == 200
                docs = list_resp.json()
                matching = [d for d in docs if d["id"] == doc_id]
                assert len(matching) == 1, "Document không xuất hiện trong danh sách sau restart!"
                assert matching[0]["filename"] == "thesis_restart_test.pdf"

                # 2. GET /documents/{id} (chi tiết document)
                single_resp = client_2.get(f"/api/v1/documents/{doc_id}")
                assert single_resp.status_code == 200
                single_doc = single_resp.json()
                assert single_doc["id"] == doc_id
                assert single_doc["filename"] == "thesis_restart_test.pdf"
                assert single_doc["integrityScore"] == doc_data["integrityScore"]

                # 3. GET /reports/{id} (chi tiết report)
                rep_resp = client_2.get(f"/api/v1/reports/{doc_id}")
                assert rep_resp.status_code == 200
                report_data = rep_resp.json()
                assert report_data["id"] == doc_id
                assert "citations" in report_data

                # 4. GET /history (lịch sử audit trail)
                hist_resp = client_2.get("/api/v1/history")
                assert hist_resp.status_code == 200
                history_items = hist_resp.json()
                assert any(h["id"] == doc_id for h in history_items)

        DocumentStore.reset_instance()
        DocumentStore(settings=test_settings)

    def test_persistence_across_real_os_subprocess_restart(
        self, tmp_path_factory, uploaded_report: dict, tmp_db_path
    ):
        """
        Kiểm tra persistence qua restart thật bằng một TIẾN TRÌNH HỆ ĐIỀU HÀNH ĐỘC LẬP:
        - Tạo một sub-process Python hoàn toàn mới (khác PID, không chia sẻ bộ nhớ)
        - Đọc file SQLite đã ghi từ test trước
        - Xác thực dữ liệu qua DocumentStore và qua sqlite3 thuần
        """
        import subprocess
        import sys
        from pathlib import Path

        repo_root = str(Path(__file__).resolve().parents[2])
        db_file = str(tmp_db_path / "documents.db")
        doc_id = uploaded_report["id"]

        script = f"""
import sys
import sqlite3
import json
from backend.app.core.config import Settings
from backend.app.db.document_store import DocumentStore

# 1. Đọc qua DocumentStore trong tiến trình độc lập
settings = Settings(SQLITE_DOCS_DB_PATH={repr(db_file)})
store = DocumentStore(settings=settings)

doc = store.get_document({repr(doc_id)})
if doc is None or doc.id != {repr(doc_id)}:
    print(f"FAILED: Document {{doc_id}} not found in new process", file=sys.stderr)
    sys.exit(1)

report = store.get_report({repr(doc_id)})
if report is None or report.id != {repr(doc_id)}:
    print(f"FAILED: Report {{doc_id}} not found in new process", file=sys.stderr)
    sys.exit(2)

docs = store.list_documents()
if not any(d.id == {repr(doc_id)} for d in docs):
    print("FAILED: Document missing from list_documents", file=sys.stderr)
    sys.exit(3)

# 2. Đọc trực tiếp file SQLite bằng sqlite3 driver thuần (kiểm tra đĩa thật)
conn = sqlite3.connect({repr(db_file)})
cursor = conn.cursor()

cursor.execute("SELECT filename, integrity_score FROM documents WHERE id = ?", ({repr(doc_id)},))
row = cursor.fetchone()
if not row:
    print("FAILED: Raw SQL query returned no rows", file=sys.stderr)
    sys.exit(4)

cursor.execute("SELECT report_json FROM reports WHERE document_id = ?", ({repr(doc_id)},))
rep_row = cursor.fetchone()
if not rep_row:
    print("FAILED: Raw SQL query for reports returned no rows", file=sys.stderr)
    sys.exit(5)

parsed_json = json.loads(rep_row[0])
if parsed_json.get("id") != {repr(doc_id)}:
    print("FAILED: Deserialized JSON id mismatch", file=sys.stderr)
    sys.exit(6)

conn.close()
print("SUBPROCESS_PERSISTENCE_VERIFIED_OK")
sys.exit(0)
"""

        res = subprocess.run(
            [sys.executable, "-c", script],
            capture_output=True,
            text=True,
            cwd=repo_root,
            env={**os.environ, "PYTHONPATH": repo_root},
        )

        assert res.returncode == 0, f"Subprocess restart persistence test failed:\nStdout: {res.stdout}\nStderr: {res.stderr}"
        assert "SUBPROCESS_PERSISTENCE_VERIFIED_OK" in res.stdout

    def test_persistence_raw_sqlite_disk_inspection(self, tmp_db_path, uploaded_report: dict):
        """
        Kiểm tra trực tiếp cấu trúc file SQLite trên đĩa:
        - WAL journal mode được kích hoạt
        - Bảng documents và reports có dữ liệu thật
        - Các chỉ mục cần thiết tồn tại
        """
        import sqlite3

        db_file = str(tmp_db_path / "documents.db")
        doc_id = uploaded_report["id"]

        conn = sqlite3.connect(db_file)
        try:
            cursor = conn.cursor()

            # Kiểm tra journal mode
            cursor.execute("PRAGMA journal_mode;")
            journal_mode = cursor.fetchone()[0]
            assert journal_mode.lower() == "wal", f"Expected WAL mode, got: {journal_mode}"

            # Kiểm tra chỉ mục
            cursor.execute("SELECT name FROM sqlite_master WHERE type='index';")
            indexes = [row[0] for row in cursor.fetchall()]
            assert "idx_doc_created" in indexes
            assert "idx_report_doc" in indexes

            # Kiểm tra bản ghi
            cursor.execute("SELECT count(*) FROM documents WHERE id = ?", (doc_id,))
            assert cursor.fetchone()[0] == 1

            cursor.execute("SELECT count(*) FROM reports WHERE document_id = ?", (doc_id,))
            assert cursor.fetchone()[0] == 1
        finally:
            conn.close()


# ══════════════════════════════════════════════════════════════════════════════
# Test Asynchronous Jobs, Real Progress & Streaming (SSE / Polling)
# ══════════════════════════════════════════════════════════════════════════════


class TestAsyncJobAndProgress:
    """Kiểm tra toàn diện cơ chế Job bất đồng bộ và theo dõi tiến độ thật (SSE & Polling)."""

    def test_upload_async_endpoint_returns_202_and_job_metadata(
        self, client: TestClient, minimal_pdf: bytes
    ):
        """POST /api/v1/documents/upload-async trả về HTTP 202 Accepted và metadata job."""
        from unittest.mock import patch, MagicMock

        mock_pipeline = MagicMock()
        mock_pipeline.process_pdf_bytes.return_value = MagicMock()

        with patch("backend.app.api.deps.get_pipeline_service", return_value=mock_pipeline):
            resp = client.post(
                "/api/v1/documents/upload-async",
                files={"file": ("thesis_async.pdf", minimal_pdf, "application/pdf")},
            )
            assert resp.status_code == 202
            data = resp.json()
            assert "job_id" in data
            assert data["job_id"].startswith("job-")
            assert data["filename"] == "thesis_async.pdf"
            assert data["status"] in ("pending", "processing")
            assert data["step"] == "extract"
            assert data["progress"] >= 0
            assert f"/api/v1/jobs/{data['job_id']}" in data["poll_url"]
            assert f"/api/v1/jobs/{data['job_id']}/events" in data["stream_url"]

    def test_upload_with_async_mode_query_param_returns_202(
        self, client: TestClient, minimal_pdf: bytes
    ):
        """POST /api/v1/documents/upload?async_mode=true trả về HTTP 202 Accepted."""
        from unittest.mock import patch, MagicMock

        mock_pipeline = MagicMock()
        with patch("backend.app.api.deps.get_pipeline_service", return_value=mock_pipeline):
            resp = client.post(
                "/api/v1/documents/upload?async_mode=true",
                files={"file": ("thesis_flag.pdf", minimal_pdf, "application/pdf")},
            )
            assert resp.status_code == 202
            data = resp.json()
            assert "job_id" in data
            assert data["poll_url"].endswith(data["job_id"])

    def test_job_polling_progression_and_completion(self, client: TestClient):
        """GET /api/v1/jobs/{job_id} theo dõi tiến độ qua từng tầng và nhận kết quả hoàn thành."""
        from backend.app.services.job_manager import get_job_manager

        mgr = get_job_manager()
        job = mgr.create_job(filename="thesis_poll.pdf", file_size_str="1.5 MB")
        job_id = job.job_id

        # 1. Trạng thái khởi tạo: pending, progress 0
        resp = client.get(f"/api/v1/jobs/{job_id}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["job_id"] == job_id
        assert data["status"] == "pending"
        assert data["progress"] == 0

        # 2. Tầng 1: extract (20%)
        mgr.update_progress(job_id, "extract", 20, "Parsing bibliography...")
        resp = client.get(f"/api/v1/jobs/{job_id}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "processing"
        assert data["step"] == "extract"
        assert data["progress"] == 20
        assert "Parsing bibliography" in data["message"]

        # 3. Tầng 2: verify (50%)
        mgr.update_progress(job_id, "verify", 50, "Verified 5/10 sources against CrossRef...")
        resp = client.get(f"/api/v1/jobs/{job_id}")
        data = resp.json()
        assert data["step"] == "verify"
        assert data["progress"] == 50

        # 4. Tầng 3: compare (75%)
        mgr.update_progress(job_id, "compare", 75, "Analyzing claim semantic similarity...")
        resp = client.get(f"/api/v1/jobs/{job_id}")
        data = resp.json()
        assert data["step"] == "compare"
        assert data["progress"] == 75

        # 5. Tầng 4 & Hoàn thành: report (100%)
        mock_result = {
            "id": "rep-poll-123",
            "filename": "thesis_poll.pdf",
            "integrityScore": 92,
            "verdictStatus": "ACCEPT",
        }
        mgr.set_completed(job_id, mock_result)
        resp = client.get(f"/api/v1/jobs/{job_id}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "completed"
        assert data["step"] == "report"
        assert data["progress"] == 100
        assert data["completed_at"] is not None
        assert data["result"]["integrityScore"] == 92

    def test_job_polling_not_found_returns_404(self, client: TestClient):
        """GET /api/v1/jobs/{job_id} trả về 404 khi job_id không tồn tại."""
        resp = client.get("/api/v1/jobs/job-unknown-999999999999")
        assert resp.status_code == 404
        assert "not found" in resp.json()["detail"].lower()

    def test_job_failure_state_reporting(self, client: TestClient):
        """GET /api/v1/jobs/{job_id} phản ánh chính xác khi job bị lỗi."""
        from backend.app.services.job_manager import get_job_manager

        mgr = get_job_manager()
        job = mgr.create_job(filename="corrupt.pdf", file_size_str="50 KB")
        job_id = job.job_id

        mgr.set_failed(job_id, "PDF syntax error: Encrypted document cannot be parsed")
        resp = client.get(f"/api/v1/jobs/{job_id}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "failed"
        assert "Encrypted document" in data["error"]
        assert data["completed_at"] is not None

    def test_job_sse_stream_events(self, client: TestClient):
        """GET /api/v1/jobs/{job_id}/events truyền đúng stream Server-Sent Events."""
        from backend.app.services.job_manager import get_job_manager

        mgr = get_job_manager()
        job = mgr.create_job(filename="stream_test.pdf", file_size_str="300 KB")
        job_id = job.job_id
        mgr.set_completed(job_id, {"id": "rep-sse", "integrityScore": 95})

        resp = client.get(f"/api/v1/jobs/{job_id}/events")
        assert resp.status_code == 200
        assert "text/event-stream" in resp.headers.get("content-type", "")
        body = resp.text
        assert "data:" in body
        assert job_id in body
        assert "completed" in body
        assert "rep-sse" in body

    def test_job_sse_stream_not_found_returns_404(self, client: TestClient):
        """GET /api/v1/jobs/{job_id}/events trả về 404 khi job_id không tồn tại."""
        resp = client.get("/api/v1/jobs/job-nonexistent/events")
        assert resp.status_code == 404

    def test_job_manager_unit_operations(self):
        """Unit test các phương thức cốt lõi của JobManager."""
        import asyncio
        from backend.app.services.job_manager import JobManager

        async def _test():
            mgr = JobManager(max_workers=2)
            job = mgr.create_job("unit_test.pdf", "100 KB")
            assert job.job_id.startswith("job-")
            assert mgr.get_job(job.job_id) is not None

            # Test subscription
            queue = mgr.subscribe(job.job_id)
            mgr.update_progress(job.job_id, "verify", 40, "Verifying...")

            event = await asyncio.wait_for(queue.get(), timeout=1.0)
            assert event["step"] == "verify"
            assert event["progress"] == 40

            mgr.unsubscribe(job.job_id, queue)

        asyncio.run(_test())


# ══════════════════════════════════════════════════════════════════════════════
# Test JWT Authentication & Multi-user Security
# ══════════════════════════════════════════════════════════════════════════════


class TestJWTAuthentication:
    """
    Kiểm tra cơ chế xác thực JWT thật ở backend:
    - Login & Register trả JWT token
    - Mật khẩu lưu trong SQLite được hash bằng bcrypt
    - Token giải mã đúng claims, phát hiện token sai / hết hạn
    - Bảo vệ endpoints với HTTP 401 khi không có Bearer token
    - Phân tách dữ liệu tài liệu theo người dùng (multi-user isolation)
    """

    def test_login_success_returns_jwt_token(self, client: TestClient):
        """POST /auth/login với thông tin hợp lệ trả về HTTP 200 và JWT access_token."""
        resp = client.post(
            "/api/v1/auth/login",
            json={"email": "phong.vo@university.edu", "password": "password123"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["email"] == "phong.vo@university.edu"
        assert len(data["access_token"]) > 20

    def test_login_wrong_password_returns_401(self, client: TestClient):
        """POST /auth/login sai mật khẩu trả về HTTP 401 Unauthorized."""
        resp = client.post(
            "/api/v1/auth/login",
            json={"email": "phong.vo@university.edu", "password": "wrong_password_xyz"},
        )
        assert resp.status_code == 401
        assert "incorrect" in resp.json()["detail"].lower()

    def test_login_nonexistent_user_returns_401(self, client: TestClient):
        """POST /auth/login với email chưa đăng ký trả về HTTP 401."""
        resp = client.post(
            "/api/v1/auth/login",
            json={"email": "nonexistent@univ.edu", "password": "any_password"},
        )
        assert resp.status_code == 401

    def test_register_new_user_success_and_hashes_password(
        self, client: TestClient, tmp_db_path
    ):
        """POST /auth/register tạo người dùng mới, hash bcrypt mật khẩu, trả về token."""
        import uuid
        from backend.app.db.document_store import DocumentStore

        new_email = f"researcher.{uuid.uuid4().hex[:8]}@university.edu"
        resp = client.post(
            "/api/v1/auth/register",
            json={
                "name": "Dr. Alice Nguyen",
                "email": new_email,
                "password": "strongPassword123",
                "role": "researcher",
                "department": "Department of AI",
            },
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["email"] == new_email
        assert data["access_token"]
        assert data["token_type"] == "bearer"

        # Kiểm tra mật khẩu trong SQLite thực sự được băm bcrypt ($2b$)
        store = DocumentStore()
        db_user = store.get_user_by_email(new_email)
        assert db_user is not None
        assert db_user.hashed_password.startswith("$2b$")
        assert db_user.hashed_password != "strongPassword123"

    def test_register_duplicate_email_returns_400(self, client: TestClient):
        """POST /auth/register trùng email trả về HTTP 400 Bad Request."""
        resp = client.post(
            "/api/v1/auth/register",
            json={
                "name": "Duplicate User",
                "email": "phong.vo@university.edu",
                "password": "newpassword123",
            },
        )
        assert resp.status_code == 400
        assert "already registered" in resp.json()["detail"].lower()

    def test_register_short_password_returns_400(self, client: TestClient):
        """POST /auth/register mật khẩu dưới 6 ký tự trả về HTTP 400."""
        resp = client.post(
            "/api/v1/auth/register",
            json={
                "name": "Short Pass User",
                "email": "short@university.edu",
                "password": "123",
            },
        )
        assert resp.status_code == 400
        assert "6 characters" in resp.json()["detail"].lower()

    def test_auth_me_with_bearer_token(self, client: TestClient):
        """GET /auth/me với header Authorization Bearer trả về user profile đã xác thực."""
        from backend.app.api.deps import get_current_user

        saved = client.app.dependency_overrides.pop(get_current_user, None)
        try:
            # 1. Login lấy token
            login_resp = client.post(
                "/api/v1/auth/login",
                json={"email": "phong.vo@university.edu", "password": "password123"},
            )
            token = login_resp.json()["access_token"]

            # 2. Gọi /auth/me với token thật
            me_resp = client.get(
                "/api/v1/auth/me",
                headers={"Authorization": f"Bearer {token}"},
            )
            assert me_resp.status_code == 200
            user_info = me_resp.json()
            assert user_info["email"] == "phong.vo@university.edu"
            assert user_info["name"] == "Vo Hoang Phong"
        finally:
            if saved:
                client.app.dependency_overrides[get_current_user] = saved

    def test_auth_me_with_invalid_token_returns_401(self, client: TestClient):
        """GET /auth/me với token sai định dạng trả về HTTP 401."""
        from backend.app.api.deps import get_current_user

        saved = client.app.dependency_overrides.pop(get_current_user, None)
        try:
            resp = client.get(
                "/api/v1/auth/me",
                headers={"Authorization": "Bearer invalid.jwt.token.here"},
            )
            assert resp.status_code == 401
            assert "invalid" in resp.json()["detail"].lower()
        finally:
            if saved:
                client.app.dependency_overrides[get_current_user] = saved

    def test_auth_me_with_expired_token_returns_401(self, client: TestClient):
        """GET /auth/me với token đã hết hạn trả về HTTP 401."""
        from datetime import timedelta
        from backend.app.api.deps import get_current_user
        from backend.app.core.security import create_access_token

        # Tạo token đã hết hạn từ 10 giây trước
        expired_token = create_access_token(
            data={"sub": "user-001", "email": "phong.vo@university.edu"},
            expires_delta=timedelta(seconds=-10),
        )

        saved = client.app.dependency_overrides.pop(get_current_user, None)
        try:
            resp = client.get(
                "/api/v1/auth/me",
                headers={"Authorization": f"Bearer {expired_token}"},
            )
            assert resp.status_code == 401
            assert "expired" in resp.json()["detail"].lower() or "invalid" in resp.json()["detail"].lower()
        finally:
            if saved:
                client.app.dependency_overrides[get_current_user] = saved

    def test_endpoint_protection_rejects_unauthenticated_request(self, tmp_db_path):
        """
        Kiểm tra trực tiếp cơ chế bảo vệ endpoint khi AUTH_REQUIRED=True:
        - Request không có token -> 401 Unauthorized
        - Request có token hợp lệ -> 200 OK
        """
        from contextlib import asynccontextmanager
        from backend.app.core.config import Settings
        from backend.app.core.security import create_access_token
        from backend.app.db.document_store import DocumentStore
        from backend.main import create_app

        DocumentStore.reset_instance()
        secure_settings = Settings(
            SQLITE_DOCS_DB_PATH=str(tmp_db_path / "documents.db"),
            AUTH_REQUIRED=True,
            PREWARM_MODELS=False,
        )
        DocumentStore(settings=secure_settings)

        @asynccontextmanager
        async def _lifespan(app):
            yield

        secure_app = create_app(lifespan_override=_lifespan)

        with TestClient(secure_app) as secure_client:
            # 1. Không có header -> 401
            unauth_resp = secure_client.get("/api/v1/documents")
            assert unauth_resp.status_code == 401
            assert "bearer token required" in unauth_resp.json()["detail"].lower()

            # 2. Có header Bearer hợp lệ -> 200
            token = create_access_token(
                data={"sub": "user-001", "email": "phong.vo@university.edu"},
                settings=secure_settings,
            )
            auth_resp = secure_client.get(
                "/api/v1/documents",
                headers={"Authorization": f"Bearer {token}"},
            )
            assert auth_resp.status_code == 200

            # 3. Có token qua query param ?token= (dành cho browser SSE EventSource) -> 200
            query_resp = secure_client.get(f"/api/v1/documents?token={token}")
            assert query_resp.status_code == 200

    def test_multi_user_document_isolation(self, tmp_db_path):
        """
        Kiểm tra phân tách dữ liệu tài liệu giữa các người dùng khác nhau (Multi-user):
        - User A lưu tài liệu -> User A thấy
        - User B query -> Không thấy tài liệu riêng của User A
        """
        from backend.app.core.config import Settings
        from backend.app.db.document_store import DocumentStore
        from backend.app.schemas.api_response import DocumentListItem

        DocumentStore.reset_instance()
        store = DocumentStore(
            settings=Settings(SQLITE_DOCS_DB_PATH=str(tmp_db_path / "documents.db"))
        )

        user_a = store.create_user(
            name="User A",
            email="user_a@univ.edu",
            hashed_password="hash_a_dummy_password",
        )
        user_b = store.create_user(
            name="User B",
            email="user_b@univ.edu",
            hashed_password="hash_b_dummy_password",
        )

        doc_a = DocumentListItem(
            id="doc-user-a-1",
            filename="essay_user_a.pdf",
            fileSize="1.2 MB",
            uploadDate="Oct 02, 2026",
            status="COMPLETED",
            totalCitations=5,
            verified=4,
            suspicious=1,
            hallucinated=0,
            integrityScore=88,
        )
        store.save_document(doc_a, user_id=user_a.id)

        # User A query: thấy document của mình
        docs_a = store.list_documents(user_id=user_a.id)
        assert any(d.id == "doc-user-a-1" for d in docs_a)

        # User B query: không thấy document riêng của User A
        docs_b = store.list_documents(user_id=user_b.id)
        assert not any(d.id == "doc-user-a-1" for d in docs_b)


def test_map_error_type_preserves_type4_ghost():
    """ErrorType.TYPE_4_GHOST must map to 'TYPE_4', not None."""
    from backend.app.api.deps import _map_error_type

    assert _map_error_type(ErrorType.TYPE_1_FABRICATED) == "TYPE_1"
    assert _map_error_type(ErrorType.TYPE_2_METADATA) == "TYPE_2"
    assert _map_error_type(ErrorType.TYPE_3_CONTEXT) == "TYPE_3"
    assert _map_error_type(ErrorType.TYPE_4_GHOST) == "TYPE_4"
    assert _map_error_type("TYPE_4_GHOST") == "TYPE_4"
    assert _map_error_type(None) is None


def test_document_store_migrates_legacy_db_before_creating_indexes(tmp_path):
    """DocumentStore must apply ALTER TABLE column migrations before creating indexes on new columns."""
    import sqlite3
    from backend.app.core.config import Settings
    from backend.app.db.document_store import DocumentStore

    legacy_db = tmp_path / "legacy_docs.db"
    conn = sqlite3.connect(str(legacy_db))
    conn.execute(
        """
        CREATE TABLE users (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            hashed_password TEXT NOT NULL,
            avatar TEXT,
            role TEXT NOT NULL DEFAULT 'lecturer',
            department TEXT NOT NULL DEFAULT 'Faculty of IT',
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE documents (
            id TEXT PRIMARY KEY,
            filename TEXT NOT NULL,
            file_size TEXT NOT NULL,
            upload_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'COMPLETED',
            total_citations INTEGER NOT NULL DEFAULT 0,
            verified INTEGER NOT NULL DEFAULT 0,
            suspicious INTEGER NOT NULL DEFAULT 0,
            hallucinated INTEGER NOT NULL DEFAULT 0,
            integrity_score INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        )
        """
    )
    conn.commit()
    conn.close()

    DocumentStore.reset_instance()
    store = DocumentStore(settings=Settings(SQLITE_DOCS_DB_PATH=str(legacy_db)))
    try:
        with store._connect() as c:
            user_cols = {r[1] for r in c.execute("PRAGMA table_info(users)").fetchall()}
            doc_cols = {r[1] for r in c.execute("PRAGMA table_info(documents)").fetchall()}
            indexes = {r[1] for r in c.execute("SELECT name, name FROM sqlite_master WHERE type='index'").fetchall()}
            assert {"status", "last_login"}.issubset(user_cols)
            assert "user_id" in doc_cols
            assert "idx_users_status" in indexes
            assert "idx_doc_user" in indexes
    finally:
        DocumentStore.reset_instance()

