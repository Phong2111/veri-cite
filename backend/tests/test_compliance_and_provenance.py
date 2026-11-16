"""
Tests kiểm tra tuân thủ điều khoản API, provenance, retention, và cơ chế an toàn.

Bao gồm:
1. Cache Provenance & Audit fields (external_id, fields_retrieved, has_abstract, expires_at).
2. Provider Toggles (ENABLE_CROSSREF, ENABLE_SEMANTIC_SCHOLAR, ENABLE_OPENALEX).
3. 429 Retry-After & Backoff handling.
4. Data Minimization (chỉ gửi DOI / title-author, không gửi essay body/claims).
5. Gated Live API Test (chỉ chạy khi ENABLE_LIVE_API_TEST=True, giới hạn đúng 1 DOI call).
"""

import os
import time
from unittest.mock import MagicMock, patch

import pytest

from backend.app.core.config import Settings
from backend.app.core.constants import APISource, LookupType, VerificationStatus
from backend.app.db.base import init_database
from backend.app.db.session import CacheManager
from backend.app.modules.validator.base import ExternalPaperRecord
from backend.app.modules.validator.crossref_client import CrossRefClient
from backend.app.modules.validator.openalex_client import OpenAlexClient
from backend.app.modules.validator.semantic_scholar import SemanticScholarClient
from backend.app.modules.validator.verification_service import VerificationService
from backend.app.schemas.citation import CitationStyle, ReferenceEntry


class TestCacheProvenanceAndAudit:
    """Kiểm tra lưu trữ cache kèm thông tin provenance, fields và TTL."""

    def test_cache_stores_provenance_and_audit_fields(self, tmp_path):
        db_path = tmp_path / "test_provenance_cache.db"
        settings = Settings(
            SQLITE_CACHE_DB_PATH=str(db_path),
            CACHE_TTL_DAYS=14,
        )
        CacheManager.reset_instance()
        cache = CacheManager(settings)

        # Lưu một bản ghi có abstract
        cache.set(
            api_source="semantic_scholar",
            lookup_type="doi",
            query="10.1145/test",
            response_data={"title": "Attention Is All You Need", "year": 2017},
            found=True,
            external_id="S2-12345",
            fields_retrieved=["title", "year", "abstract"],
            has_abstract=True,
        )

        res = cache.get("semantic_scholar", "doi", "10.1145/test")
        assert res is not None
        assert res["found"] is True
        assert res["api_source"] == "semantic_scholar"
        assert res["lookup_type"] == "doi"
        assert res["external_id"] == "S2-12345"
        assert res["has_abstract"] is True
        assert "abstract" in res["fields_retrieved"]
        assert "created_at" in res
        assert "expires_at" in res

    def test_cache_ttl_expiration(self, tmp_path):
        db_path = tmp_path / "test_ttl_cache.db"
        settings = Settings(
            SQLITE_CACHE_DB_PATH=str(db_path),
            CACHE_TTL_DAYS=-1,  # Đã hết hạn ngay lập tức
        )
        CacheManager.reset_instance()
        cache = CacheManager(settings)

        cache.set(
            api_source="crossref",
            lookup_type="doi",
            query="10.1000/expired",
            response_data={"title": "Expired Paper"},
            found=True,
        )

        # Vì expires_at nằm trong quá khứ, get phải trả về None
        res = cache.get("crossref", "doi", "10.1000/expired")
        assert res is None


class TestProviderSafetyToggles:
    """Kiểm tra bật/tắt độc lập từng API provider."""

    def test_all_providers_disabled(self):
        settings = Settings(
            ENABLE_CROSSREF=False,
            ENABLE_SEMANTIC_SCHOLAR=False,
            ENABLE_OPENALEX=False,
            ENABLE_VN_LOCAL=False,
            ENABLE_DOAJ=False,
            ENABLE_CORE=False,
        )
        v_service = VerificationService(settings=settings)
        assert len(v_service._clients) == 0

    def test_only_crossref_enabled(self):
        settings = Settings(
            ENABLE_CROSSREF=True,
            ENABLE_SEMANTIC_SCHOLAR=False,
            ENABLE_OPENALEX=False,
            ENABLE_VN_LOCAL=False,
            ENABLE_DOAJ=False,
            ENABLE_CORE=False,
        )
        v_service = VerificationService(settings=settings)
        assert len(v_service._clients) == 1
        assert v_service._clients[0].source_name == APISource.CROSSREF

    def test_only_semantic_scholar_enabled(self):
        settings = Settings(
            ENABLE_CROSSREF=False,
            ENABLE_SEMANTIC_SCHOLAR=True,
            ENABLE_OPENALEX=False,
            ENABLE_VN_LOCAL=False,
            ENABLE_DOAJ=False,
            ENABLE_CORE=False,
        )
        v_service = VerificationService(settings=settings)
        assert len(v_service._clients) == 1
        assert v_service._clients[0].source_name == APISource.SEMANTIC_SCHOLAR


class TestRateLimitAnd429Backoff:
    """Kiểm tra xử lý mã phản hồi 429 và đọc header Retry-After."""

    @patch("backend.app.modules.validator.crossref_client.requests.get")
    def test_crossref_respects_retry_after(self, mock_get):
        settings = Settings(HTTP_MAX_RETRIES=2)
        client = CrossRefClient(settings=settings)

        mock_resp_429 = MagicMock()
        mock_resp_429.status_code = 429
        mock_resp_429.headers = {"Retry-After": "1"}

        mock_resp_200 = MagicMock()
        mock_resp_200.status_code = 200
        mock_resp_200.json.return_value = {
            "message": {
                "title": ["Test Work"],
                "author": [{"family": "Smith"}],
                "issued": {"date-parts": [[2020]]},
                "DOI": "10.1000/test",
            }
        }

        mock_get.side_effect = [mock_resp_429, mock_resp_200]

        record = client.search_by_doi("10.1000/test")
        assert record is not None
        assert record.title == "Test Work"
        assert record.attribution == "Crossref (Metadata CC0)"
        assert mock_get.call_count == 2

    @patch("backend.app.modules.validator.openalex_client.requests.get")
    def test_openalex_respects_retry_after(self, mock_get):
        settings = Settings(HTTP_MAX_RETRIES=2)
        client = OpenAlexClient(settings=settings)

        mock_resp_429 = MagicMock()
        mock_resp_429.status_code = 429
        mock_resp_429.headers = {"Retry-After": "1"}

        mock_resp_200 = MagicMock()
        mock_resp_200.status_code = 200
        mock_resp_200.json.return_value = {
            "id": "https://openalex.org/W123",
            "doi": "https://doi.org/10.1000/test",
            "title": "OpenAlex Paper",
            "publication_year": 2021,
            "authorships": [],
        }

        mock_get.side_effect = [mock_resp_429, mock_resp_200]

        record = client.search_by_doi("10.1000/test")
        assert record is not None
        assert record.title == "OpenAlex Paper"
        assert record.attribution == "OpenAlex (Catalog Data CC0)"
        assert mock_get.call_count == 2


class TestDataMinimization:
    """Kiểm tra nguyên tắc chỉ tra cứu on-demand, không gửi essay body/claims."""

    def test_only_bibliographic_data_sent_to_verify(self):
        settings = Settings(ENABLE_CROSSREF=True, ENABLE_SEMANTIC_SCHOLAR=False, ENABLE_OPENALEX=False)
        mock_crossref = MagicMock(spec=CrossRefClient)
        mock_crossref.source_name = APISource.CROSSREF
        mock_crossref.search_by_doi.return_value = ExternalPaperRecord(
            source=APISource.CROSSREF,
            title="Attention Is All You Need",
            authors=["Vaswani, A."],
            year=2017,
            doi="10.5555/3295222.3295349",
            attribution="Crossref (Metadata CC0)",
        )

        service = VerificationService(
            settings=settings,
            crossref=mock_crossref,
        )

        ref = ReferenceEntry(
            ref_id="1",
            raw_text="Vaswani et al., 2017. Attention is all you need.",
            title="Attention is all you need",
            authors=["Vaswani, A."],
            year=2017,
            doi="10.5555/3295222.3295349",
        )

        service.verify_reference(ref)

        # Chỉ search bằng DOI, không gửi claims hay bất kỳ text nào khác
        mock_crossref.search_by_doi.assert_called_once_with("10.5555/3295222.3295349")


class TestGatedLiveAPICall:
    """
    Phép thử nhỏ gọi API thật khi được bật rõ ràng.
    KHÔNG BAO GIỜ bulk crawl. Giới hạn đúng 1 request tra cứu DOI thực tế.
    Mặc định bị SKIP trừ khi ENABLE_LIVE_API_TEST=true trong môi trường.
    """

    @pytest.mark.skipif(
        os.getenv("ENABLE_LIVE_API_TEST", "false").lower() not in ("true", "1"),
        reason="Chỉ chạy khi cờ an toàn ENABLE_LIVE_API_TEST=true được bật rõ ràng.",
    )
    def test_live_single_doi_crossref_lookup(self):
        """Thử nghiệm trực tiếp 1 DOI duy nhất trên CrossRef với polite pool."""
        settings = Settings(
            CROSSREF_MAILTO="compliance-test@vericite.org",
            HTTP_TIMEOUT=10,
        )
        client = CrossRefClient(settings=settings)

        # DOI kinh điển (Nature DNA structure hoặc tương tự)
        known_doi = "10.1038/nature12373"
        record = client.search_by_doi(known_doi)

        assert record is not None
        assert record.doi.lower() == known_doi.lower()
        assert record.title != ""
        assert record.attribution == "Crossref (Metadata CC0)"
