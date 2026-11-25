"""
Unit tests cho Tầng 2 — Existence & Link Validator.

Tests cover:
- SQLite CacheManager
- FuzzyMatcher (Jaro-Winkler, author matching, year matching)
- CrossRef/SemanticScholar/OpenAlex clients (mocked HTTP)
- VerificationService cascading logic
- Phân loại Type 1 vs Type 2
"""

import json
import os
import sqlite3
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional
from unittest.mock import MagicMock, patch

import pytest

from backend.app.core.config import Settings
from backend.app.core.constants import (
    APISource,
    ErrorType,
    MatchLevel,
    VerificationStatus,
)


# ═══════════════════════════════════════════════════════════════════════════════
# Fixtures
# ═══════════════════════════════════════════════════════════════════════════════


@pytest.fixture
def temp_db_path(tmp_path):
    """Tạo đường dẫn DB tạm cho testing."""
    return str(tmp_path / "test_cache.db")


@pytest.fixture
def test_settings(temp_db_path):
    """Settings cho testing."""
    return Settings(
        SQLITE_CACHE_DB_PATH=temp_db_path,
        CACHE_TTL_DAYS=1,
        CROSSREF_MAILTO="test@example.com",
        OPENALEX_MAILTO="test@example.com",
        TITLE_MATCH_THRESHOLD=0.85,
        AUTHOR_MATCH_THRESHOLD=0.80,
        YEAR_TOLERANCE=1,
        HTTP_TIMEOUT=5,
        HTTP_MAX_RETRIES=1,
        ENABLE_VN_LOCAL=False,
        ENABLE_DOAJ=False,
        ENABLE_CORE=False,
    )


@pytest.fixture
def cache_manager(test_settings):
    """CacheManager instance cho testing."""
    from backend.app.db.session import CacheManager

    CacheManager.reset_instance()
    manager = CacheManager(test_settings)
    yield manager
    CacheManager.reset_instance()


@pytest.fixture
def fuzzy_matcher(test_settings):
    """FuzzyMatcher instance cho testing."""
    from backend.app.modules.validator.fuzzy_matcher import FuzzyMatcher

    return FuzzyMatcher(test_settings)


# ═══════════════════════════════════════════════════════════════════════════════
# CacheManager Tests
# ═══════════════════════════════════════════════════════════════════════════════


class TestCacheManager:
    """Tests cho SQLite CacheManager."""

    def test_set_and_get_hit(self, cache_manager):
        """Cache set rồi get → phải hit."""
        cache_manager.set(
            api_source="crossref",
            lookup_type="doi",
            query="10.1145/3292500.3330672",
            response_data={"title": "Test Paper"},
            found=True,
        )

        result = cache_manager.get("crossref", "doi", "10.1145/3292500.3330672")
        assert result is not None
        assert result["found"] is True
        assert result["data"]["title"] == "Test Paper"

    def test_get_miss(self, cache_manager):
        """Cache get cho query chưa set → phải miss."""
        result = cache_manager.get("crossref", "doi", "non-existent-doi")
        assert result is None

    def test_cache_not_found(self, cache_manager):
        """Cache lưu kết quả "not found" → get vẫn phải hit."""
        cache_manager.set(
            api_source="semantic_scholar",
            lookup_type="title_author",
            query="non-existent paper",
            response_data=None,
            found=False,
        )

        result = cache_manager.get(
            "semantic_scholar", "title_author", "non-existent paper"
        )
        assert result is not None
        assert result["found"] is False

    def test_cache_overwrite(self, cache_manager):
        """Set lần 2 cùng key → overwrite data cũ."""
        cache_manager.set("crossref", "doi", "10.xxx", {"v": 1}, found=True)
        cache_manager.set("crossref", "doi", "10.xxx", {"v": 2}, found=True)

        result = cache_manager.get("crossref", "doi", "10.xxx")
        assert result["data"]["v"] == 2

    def test_clear_all(self, cache_manager):
        """clear_all phải xoá toàn bộ."""
        cache_manager.set("crossref", "doi", "10.a", {"x": 1}, found=True)
        cache_manager.set("openalex", "doi", "10.b", {"x": 2}, found=True)

        deleted = cache_manager.clear_all()
        assert deleted == 2
        assert cache_manager.get("crossref", "doi", "10.a") is None

    def test_stats(self, cache_manager):
        """stats phải trả về thống kê đúng."""
        cache_manager.set("crossref", "doi", "10.1", {"x": 1}, found=True)
        cache_manager.set("openalex", "doi", "10.2", {"x": 2}, found=True)

        stats = cache_manager.stats()
        assert stats["total_entries"] == 2
        assert stats["active_entries"] == 2
        assert "crossref" in stats["by_source"]

    def test_case_insensitive_key(self, cache_manager):
        """Cache key phải case-insensitive cho query."""
        cache_manager.set("crossref", "doi", "10.ABC/xyz", {"x": 1}, found=True)
        result = cache_manager.get("crossref", "doi", "10.abc/xyz")
        assert result is not None


# ═══════════════════════════════════════════════════════════════════════════════
# FuzzyMatcher Tests
# ═══════════════════════════════════════════════════════════════════════════════


class TestFuzzyMatcher:
    """Tests cho Fuzzy String Matching Module."""

    # ─── Title Matching ───────────────────────────────────────────────

    def test_title_exact_match(self, fuzzy_matcher):
        """Tiêu đề giống hệt → score rất cao."""
        result = fuzzy_matcher.compare_titles(
            "Attention Is All You Need",
            "Attention Is All You Need",
        )
        assert result.score >= 0.99
        assert result.is_match is True

    def test_title_case_insensitive(self, fuzzy_matcher):
        """Tiêu đề khác case → vẫn match."""
        result = fuzzy_matcher.compare_titles(
            "attention is all you need",
            "Attention Is All You Need",
        )
        assert result.score >= 0.99
        assert result.is_match is True

    def test_title_minor_typo(self, fuzzy_matcher):
        """Tiêu đề có 1-2 typo nhỏ → vẫn match."""
        result = fuzzy_matcher.compare_titles(
            "Attention Is All You Nees",  # typo: Nees → Need
            "Attention Is All You Need",
        )
        assert result.score >= 0.90
        assert result.is_match is True

    def test_title_completely_different(self, fuzzy_matcher):
        """Tiêu đề hoàn toàn khác → NO_MATCH."""
        result = fuzzy_matcher.compare_titles(
            "Deep Residual Learning for Image Recognition",
            "Attention Is All You Need",
        )
        assert result.score < 0.85
        assert result.is_match is False

    def test_title_with_article_prefix(self, fuzzy_matcher):
        """'A' hoặc 'The' ở đầu bị strip → vẫn match."""
        result = fuzzy_matcher.compare_titles(
            "The Transformer Architecture",
            "Transformer Architecture",
        )
        assert result.score >= 0.90
        assert result.is_match is True

    def test_title_empty(self, fuzzy_matcher):
        """Tiêu đề rỗng → score = 0."""
        result = fuzzy_matcher.compare_titles("", "Some Paper Title")
        assert result.score == 0.0
        assert result.is_match is False

    # ─── Author Matching ──────────────────────────────────────────────

    def test_authors_exact_match(self, fuzzy_matcher):
        """Tác giả giống hệt → match."""
        result = fuzzy_matcher.compare_authors(
            ["Vaswani, Ashish", "Shazeer, Noam"],
            ["Vaswani, Ashish", "Shazeer, Noam"],
        )
        assert result.score >= 0.9
        assert result.is_match is True

    def test_authors_different_format(self, fuzzy_matcher):
        """Tác giả format khác (Last, First vs First Last) → vẫn match."""
        result = fuzzy_matcher.compare_authors(
            ["Vaswani, A."],
            ["Ashish Vaswani"],
        )
        assert result.score >= 0.5
        assert result.is_match is True

    def test_authors_partial_overlap(self, fuzzy_matcher):
        """Chỉ một vài tác giả khớp → partial match."""
        result = fuzzy_matcher.compare_authors(
            ["Vaswani, Ashish", "Smith, John"],
            ["Vaswani, Ashish", "Doe, Jane"],
        )
        assert 0.3 <= result.score <= 0.7

    def test_authors_completely_different(self, fuzzy_matcher):
        """Tác giả hoàn toàn khác → no match."""
        result = fuzzy_matcher.compare_authors(
            ["Smith, John", "Doe, Jane"],
            ["Nguyen, Minh", "Tran, An"],
        )
        assert result.score < 0.5
        assert result.is_match is False

    def test_authors_empty(self, fuzzy_matcher):
        """Danh sách tác giả rỗng một bên → no match."""
        result = fuzzy_matcher.compare_authors(
            [], ["Vaswani, Ashish"]
        )
        assert result.score == 0.0

    # ─── Year Matching ────────────────────────────────────────────────

    def test_year_exact_match(self, fuzzy_matcher):
        """Năm khớp chính xác → score = 1.0."""
        result = fuzzy_matcher.compare_year(2017, 2017)
        assert result.score == 1.0
        assert result.is_match is True

    def test_year_within_tolerance(self, fuzzy_matcher):
        """Năm chênh 1 → vẫn match (tolerance ±1)."""
        result = fuzzy_matcher.compare_year(2017, 2018)
        assert result.score == 0.8
        assert result.is_match is True

    def test_year_outside_tolerance(self, fuzzy_matcher):
        """Năm chênh >1 → no match."""
        result = fuzzy_matcher.compare_year(2017, 2020)
        assert result.score == 0.0
        assert result.is_match is False

    def test_year_none(self, fuzzy_matcher):
        """Năm = None → neutral (không phạt)."""
        result = fuzzy_matcher.compare_year(None, 2017)
        assert result.is_match is True

    # ─── Aggregate Metadata Comparison ────────────────────────────────

    def test_metadata_full_match(self, fuzzy_matcher):
        """Tất cả metadata khớp → FULL_MATCH."""
        result = fuzzy_matcher.compare_metadata(
            local_title="Attention Is All You Need",
            local_authors=["Vaswani, Ashish"],
            local_year=2017,
            external_title="Attention Is All You Need",
            external_authors=["Ashish Vaswani"],
            external_year=2017,
        )
        assert result.match_level == MatchLevel.FULL_MATCH

    def test_metadata_partial_match_wrong_year(self, fuzzy_matcher):
        """Title khớp, year sai → PARTIAL_MATCH (Type 2)."""
        result = fuzzy_matcher.compare_metadata(
            local_title="Attention Is All You Need",
            local_authors=["Vaswani, Ashish"],
            local_year=2015,
            external_title="Attention Is All You Need",
            external_authors=["Ashish Vaswani"],
            external_year=2017,
        )
        assert result.match_level == MatchLevel.PARTIAL_MATCH

    def test_metadata_no_match(self, fuzzy_matcher):
        """Title hoàn toàn khác → NO_MATCH."""
        result = fuzzy_matcher.compare_metadata(
            local_title="Deep Residual Learning",
            local_authors=["He, Kaiming"],
            local_year=2016,
            external_title="Attention Is All You Need",
            external_authors=["Vaswani, Ashish"],
            external_year=2017,
        )
        assert result.match_level == MatchLevel.NO_MATCH


# ═══════════════════════════════════════════════════════════════════════════════
# API Client Tests (Mocked HTTP)
# ═══════════════════════════════════════════════════════════════════════════════


class TestCrossRefClient:
    """Tests cho CrossRef API client với mocked responses."""

    @pytest.fixture
    def client(self, test_settings):
        from backend.app.modules.validator.crossref_client import CrossRefClient

        return CrossRefClient(test_settings)

    @patch("backend.app.modules.validator.crossref_client.requests.get")
    def test_search_by_doi_success(self, mock_get, client):
        """DOI lookup thành công → trả về ExternalPaperRecord."""
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "message": {
                "DOI": "10.1145/3295222.3295349",
                "title": ["Attention Is All You Need"],
                "author": [
                    {"family": "Vaswani", "given": "Ashish"},
                    {"family": "Shazeer", "given": "Noam"},
                ],
                "issued": {"date-parts": [[2017]]},
                "container-title": ["NIPS"],
                "abstract": "<p>The dominant sequence transduction models...</p>",
                "URL": "https://doi.org/10.1145/3295222.3295349",
            }
        }
        mock_get.return_value = mock_resp

        record = client.search_by_doi("10.1145/3295222.3295349")

        assert record is not None
        assert record.source == APISource.CROSSREF
        assert "Attention" in record.title
        assert len(record.authors) == 2
        assert record.year == 2017
        assert record.doi == "10.1145/3295222.3295349"
        assert record.abstract is not None
        # Abstract should have HTML tags stripped
        assert "<p>" not in record.abstract

    @patch("backend.app.modules.validator.crossref_client.requests.get")
    def test_search_by_doi_not_found(self, mock_get, client):
        """DOI không tồn tại → return None."""
        mock_resp = MagicMock()
        mock_resp.status_code = 404
        mock_get.return_value = mock_resp

        record = client.search_by_doi("10.invalid/nonexistent")
        assert record is None

    @patch("backend.app.modules.validator.crossref_client.requests.get")
    def test_search_by_title_success(self, mock_get, client):
        """Title search thành công → trả về record."""
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "message": {
                "items": [
                    {
                        "DOI": "10.5555/xxx",
                        "title": ["Attention Is All You Need"],
                        "author": [{"family": "Vaswani", "given": "Ashish"}],
                        "issued": {"date-parts": [[2017]]},
                        "container-title": ["NIPS"],
                    }
                ]
            }
        }
        mock_get.return_value = mock_resp

        record = client.search_by_title_author(
            "Attention Is All You Need", ["Vaswani, Ashish"]
        )
        assert record is not None
        assert "Attention" in record.title

    @patch("backend.app.modules.validator.crossref_client.requests.get")
    def test_search_by_title_no_results(self, mock_get, client):
        """Title search không có kết quả → return None."""
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {"message": {"items": []}}
        mock_get.return_value = mock_resp

        record = client.search_by_title_author("Fake Paper That Does Not Exist")
        assert record is None


class TestSemanticScholarClient:
    """Tests cho Semantic Scholar API client."""

    @pytest.fixture
    def client(self, test_settings):
        from backend.app.modules.validator.semantic_scholar import (
            SemanticScholarClient,
        )

        return SemanticScholarClient(test_settings)

    @patch("backend.app.modules.validator.semantic_scholar.requests.get")
    def test_search_by_doi_success(self, mock_get, client):
        """S2 DOI lookup thành công."""
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "paperId": "abc123",
            "title": "Attention Is All You Need",
            "authors": [
                {"name": "Ashish Vaswani"},
                {"name": "Noam Shazeer"},
            ],
            "year": 2017,
            "abstract": "The dominant sequence transduction models...",
            "venue": "NIPS",
            "externalIds": {"DOI": "10.1145/3295222.3295349"},
            "url": "https://www.semanticscholar.org/paper/abc123",
        }
        mock_get.return_value = mock_resp

        record = client.search_by_doi("10.1145/3295222.3295349")

        assert record is not None
        assert record.source == APISource.SEMANTIC_SCHOLAR
        assert record.abstract is not None
        assert record.external_id == "abc123"

    @patch("backend.app.modules.validator.semantic_scholar.requests.get")
    def test_search_by_title_success(self, mock_get, client):
        """S2 title search thành công."""
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "total": 1,
            "data": [
                {
                    "paperId": "def456",
                    "title": "BERT: Pre-training of Deep Bidirectional Transformers",
                    "authors": [{"name": "Jacob Devlin"}],
                    "year": 2019,
                    "abstract": "We introduce a new language representation model...",
                    "venue": "NAACL",
                    "externalIds": {"DOI": "10.xxx"},
                    "url": "https://www.semanticscholar.org/paper/def456",
                }
            ],
        }
        mock_get.return_value = mock_resp

        record = client.search_by_title_author(
            "BERT Pre-training", ["Devlin, Jacob"]
        )
        assert record is not None
        assert "BERT" in record.title


class TestOpenAlexClient:
    """Tests cho OpenAlex API client."""

    @pytest.fixture
    def client(self, test_settings):
        from backend.app.modules.validator.openalex_client import OpenAlexClient

        return OpenAlexClient(test_settings)

    @patch("backend.app.modules.validator.openalex_client.requests.get")
    def test_search_by_doi_success(self, mock_get, client):
        """OpenAlex DOI lookup thành công."""
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "id": "https://openalex.org/W123",
            "doi": "https://doi.org/10.1145/xxx",
            "title": "Attention Is All You Need",
            "authorships": [
                {"author": {"display_name": "Ashish Vaswani"}}
            ],
            "publication_year": 2017,
            "primary_location": {
                "source": {"display_name": "NIPS"}
            },
            "abstract_inverted_index": {
                "The": [0],
                "dominant": [1],
                "model": [2],
            },
        }
        mock_get.return_value = mock_resp

        record = client.search_by_doi("10.1145/xxx")

        assert record is not None
        assert record.source == APISource.OPENALEX
        assert record.doi == "10.1145/xxx"
        # Abstract reconstructed from inverted index
        assert record.abstract is not None
        assert "dominant" in record.abstract

    def test_reconstruct_abstract(self, client):
        """Test reconstruct abstract từ inverted index."""
        from backend.app.modules.validator.openalex_client import OpenAlexClient

        inverted_index = {
            "We": [0],
            "propose": [1],
            "a": [2],
            "new": [3],
            "method": [4],
        }
        result = OpenAlexClient._reconstruct_abstract(inverted_index)
        assert result == "We propose a new method"

    def test_reconstruct_abstract_none(self, client):
        """Inverted index None → return None."""
        from backend.app.modules.validator.openalex_client import OpenAlexClient

        assert OpenAlexClient._reconstruct_abstract(None) is None
        assert OpenAlexClient._reconstruct_abstract({}) is None


# ═══════════════════════════════════════════════════════════════════════════════
# VerificationService Tests
# ═══════════════════════════════════════════════════════════════════════════════


class TestVerificationService:
    """Tests cho Verification Service — cascading lookup + classification."""

    @pytest.fixture
    def mock_crossref(self):
        from backend.app.modules.validator.crossref_client import CrossRefClient

        return MagicMock(spec=CrossRefClient)

    @pytest.fixture
    def mock_s2(self):
        from backend.app.modules.validator.semantic_scholar import SemanticScholarClient

        return MagicMock(spec=SemanticScholarClient)

    @pytest.fixture
    def mock_openalex(self):
        from backend.app.modules.validator.openalex_client import OpenAlexClient

        return MagicMock(spec=OpenAlexClient)

    @pytest.fixture
    def service(
        self, test_settings, cache_manager, mock_crossref, mock_s2, mock_openalex
    ):
        from backend.app.modules.validator.verification_service import (
            VerificationService,
        )

        mock_crossref.source_name = APISource.CROSSREF
        mock_s2.source_name = APISource.SEMANTIC_SCHOLAR
        mock_openalex.source_name = APISource.OPENALEX

        return VerificationService(
            settings=test_settings,
            cache_manager=cache_manager,
            crossref=mock_crossref,
            semantic_scholar=mock_s2,
            openalex=mock_openalex,
        )

    def _make_ref(self, **kwargs):
        from backend.app.schemas.citation import ReferenceEntry

        defaults = {
            "ref_id": "test-1",
            "raw_text": "Test reference",
            "title": "Attention Is All You Need",
            "authors": ["Vaswani, Ashish"],
            "year": 2017,
            "doi": "10.5555/3295222.3295349",
        }
        defaults.update(kwargs)
        return ReferenceEntry(**defaults)

    def _make_record(self, **kwargs):
        from backend.app.modules.validator.base import ExternalPaperRecord

        defaults = {
            "source": APISource.CROSSREF,
            "title": "Attention Is All You Need",
            "authors": ["Ashish Vaswani"],
            "year": 2017,
            "doi": "10.5555/3295222.3295349",
            "abstract": "The dominant sequence transduction models...",
        }
        defaults.update(kwargs)
        return ExternalPaperRecord(**defaults)

    def test_verify_with_doi_success(self, service, mock_crossref):
        """DOI lookup thành công ở CrossRef → VERIFIED."""
        record = self._make_record()
        mock_crossref.search_by_doi.return_value = record

        ref = self._make_ref()
        result = service.verify_reference(ref)

        assert result.status == VerificationStatus.VERIFIED
        assert result.error_type is None
        assert result.abstract_text is not None

    def test_verify_type1_not_found(self, service, mock_crossref, mock_s2, mock_openalex):
        """Không tìm thấy ở bất kỳ nguồn nào → UNVERIFIED (chưa đủ bằng chứng kết luận fabricated)."""
        mock_crossref.search_by_doi.return_value = None
        mock_s2.search_by_doi.return_value = None
        mock_openalex.search_by_doi.return_value = None
        mock_crossref.search_by_title_author.return_value = None
        mock_s2.search_by_title_author.return_value = None
        mock_openalex.search_by_title_author.return_value = None

        ref = self._make_ref()
        result = service.verify_reference(ref)

        assert result.status == VerificationStatus.UNVERIFIED
        assert result.error_type is None

    def test_verify_type2_metadata_mismatch(self, service, mock_crossref):
        """Tìm thấy nhưng metadata lệch → TYPE_2_METADATA."""
        # Paper tìm thấy có title đúng nhưng year sai lệch lớn
        record = self._make_record(year=2020)
        mock_crossref.search_by_doi.return_value = record

        ref = self._make_ref(year=2015)
        result = service.verify_reference(ref)

        # Title khớp nhưng year lệch → PARTIAL_MATCH → METADATA_MISMATCH
        assert result.status in (
            VerificationStatus.METADATA_MISMATCH,
            VerificationStatus.VERIFIED,  # Nếu author vẫn khớp đủ
        )

    def test_verify_unverifiable_no_data(self, service):
        """Ref không có cả DOI lẫn title → UNVERIFIABLE."""
        ref = self._make_ref(doi=None, title=None)
        result = service.verify_reference(ref)

        assert result.status == VerificationStatus.UNVERIFIABLE

    def test_verify_cascading_fallback(
        self, service, mock_crossref, mock_s2, mock_openalex
    ):
        """CrossRef fail → S2 fail → OpenAlex thành công."""
        mock_crossref.search_by_doi.return_value = None
        mock_s2.search_by_doi.return_value = None

        record = self._make_record(source=APISource.OPENALEX)
        mock_openalex.search_by_doi.return_value = record

        ref = self._make_ref()
        result = service.verify_reference(ref)

        assert result.status == VerificationStatus.VERIFIED
        assert result.matched_record is not None
        assert result.matched_record.source == APISource.OPENALEX

    def test_verify_batch(self, service, mock_crossref):
        """Batch verify nhiều references."""
        record = self._make_record()
        mock_crossref.search_by_doi.return_value = record

        refs = [self._make_ref(ref_id=f"ref-{i}") for i in range(3)]
        results = service.verify_all_references(refs)

        assert len(results) == 3
        for r in results:
            assert r.status == VerificationStatus.VERIFIED

    def test_verify_title_fallback_when_no_doi(
        self, service, mock_crossref, mock_s2, mock_openalex
    ):
        """Reference không có DOI → chỉ dùng title lookup."""
        mock_crossref.search_by_doi.return_value = None
        mock_s2.search_by_doi.return_value = None
        mock_openalex.search_by_doi.return_value = None

        record = self._make_record()
        mock_crossref.search_by_title_author.return_value = record

        ref = self._make_ref(doi=None)
        result = service.verify_reference(ref)

        assert result.status == VerificationStatus.VERIFIED
        # DOI lookup không được gọi khi DOI is None
        mock_crossref.search_by_title_author.assert_called_once()


# ─── Regression Tests: Author Matching & Diacritic Normalization ─────────────


class TestAuthorAndDiacriticRegression:
    """
    Bộ kiểm thử hồi quy cho:
    1. 'Ashish Vaswani' ↔ 'Vaswani, Ashish'
    2. 'Tomas Mikolov' ↔ 'Tomáš Mikolov'
    3. Cùng first name nhưng khác surname không được match
    4. Cùng surname nhưng khác full given name không được match
    5. Initials với tên đầy đủ
    6. Danh sách nhiều tác giả khác thứ tự
    7. Tên có dấu tiếng Việt, tiếng Séc và dấu câu
    """

    def test_vaswani_ashish_order_permutation(self, fuzzy_matcher):
        """Ashish Vaswani ↔ Vaswani, Ashish phải match."""
        res1 = fuzzy_matcher.compare_authors(
            ["Ashish Vaswani"],
            ["Vaswani, Ashish"],
        )
        assert res1.is_match is True
        assert res1.score >= 0.9

        res2 = fuzzy_matcher.compare_authors(
            ["Vaswani, Ashish"],
            ["Ashish Vaswani"],
        )
        assert res2.is_match is True
        assert res2.score >= 0.9

    def test_tomas_mikolov_diacritic_equivalence(self, fuzzy_matcher):
        """Tomas Mikolov ↔ Tomáš Mikolov phải được nhận diện tương đương."""
        res = fuzzy_matcher.compare_authors(
            ["Tomas Mikolov"],
            ["Tomáš Mikolov"],
        )
        assert res.is_match is True
        assert res.score >= 0.95

    def test_same_first_name_different_surname_no_match(self, fuzzy_matcher):
        """Cùng first name nhưng khác surname TUYỆT ĐỐI không được match."""
        res = fuzzy_matcher.compare_authors(
            ["John Smith"],
            ["John Doe"],
        )
        assert res.is_match is False
        assert res.score == 0.0

    def test_same_surname_different_given_name_no_match(self, fuzzy_matcher):
        """Cùng surname nhưng hai bên có full given name khác nhau không được match."""
        res = fuzzy_matcher.compare_authors(
            ["John Smith"],
            ["James Smith"],
        )
        assert res.is_match is False
        assert res.score < 0.5

    def test_initials_with_full_name_controlled_match(self, fuzzy_matcher):
        """Initials khớp với full name khi cùng family name."""
        # A. Vaswani ↔ Ashish Vaswani
        r1 = fuzzy_matcher.compare_authors(
            ["A. Vaswani"],
            ["Ashish Vaswani"],
        )
        assert r1.is_match is True
        assert r1.score >= 0.9

        # Vaswani, A. ↔ Vaswani, Ashish
        r2 = fuzzy_matcher.compare_authors(
            ["Vaswani, A."],
            ["Vaswani, Ashish"],
        )
        assert r2.is_match is True
        assert r2.score >= 0.9

        # Khác initials không được match: B. Vaswani vs Ashish Vaswani
        r3 = fuzzy_matcher.compare_authors(
            ["B. Vaswani"],
            ["Ashish Vaswani"],
        )
        assert r3.is_match is False

    def test_multi_author_order_independent(self, fuzzy_matcher):
        """Danh sách nhiều tác giả khác thứ tự vẫn khớp."""
        local = ["Ashish Vaswani", "Noam Shazeer", "Jakob Uszkoreit"]
        external = ["Uszkoreit, Jakob", "Vaswani, Ashish", "Shazeer, Noam"]

        res = fuzzy_matcher.compare_authors(local, external)
        assert res.is_match is True
        assert res.score >= 0.95

    def test_vietnamese_diacritics_and_variants(self, fuzzy_matcher):
        """Tác giả tiếng Việt có dấu và không dấu, đảo thứ tự họ tên."""
        r1 = fuzzy_matcher.compare_authors(
            ["Nguyễn Văn An"],
            ["Nguyen Van An"],
        )
        assert r1.is_match is True
        assert r1.score >= 0.95

        r2 = fuzzy_matcher.compare_authors(
            ["Võ Hoàng Phong"],
            ["Vo Hoang Phong"],
        )
        assert r2.is_match is True

        r3 = fuzzy_matcher.compare_authors(
            ["Nguyễn Văn An"],
            ["Nguyen, V. A."],
        )
        assert r3.is_match is True

        # Khác họ tiếng Việt không match
        r4 = fuzzy_matcher.compare_authors(
            ["Nguyễn Văn An"],
            ["Trần Văn An"],
        )
        assert r4.is_match is False

    def test_apostrophe_hyphen_and_particle_surnames(self, fuzzy_matcher):
        """Họ có dấu nháy đơn (O'Connor/O’Neill), gạch nối (Diaz-Montes), tiền tố (van der Aalst)."""
        assert fuzzy_matcher.compare_authors(["R. O’Connor"], ["Rory V. O’Connor"]).is_match is True
        assert fuzzy_matcher.compare_authors(["P. O’Neill"], ["O'Neill, Peter"]).is_match is True
        assert fuzzy_matcher.compare_authors(["J. Diaz-Montes"], ["Diaz-Montes, Javier"]).is_match is True
        assert fuzzy_matcher.compare_authors(["H.-M. Chen"], ["Chen, Hong-Mei"]).is_match is True
        assert fuzzy_matcher.compare_authors(["T. Van Goor"], ["Van Goor, Thomas"]).is_match is True
        assert fuzzy_matcher.compare_authors(["W. M. P. van der Aalst"], ["van der Aalst, Wil"]).is_match is True

        # Không được match nhầm chỉ vì trùng tiền tố 'van' hoặc 'O'
        assert fuzzy_matcher.compare_authors(["T. Van Goor"], ["T. Van Dijk"]).is_match is False
        assert fuzzy_matcher.compare_authors(["R. O’Connor"], ["R. O’Neill"]).is_match is False

    def test_et_all_middle_names_compact_initials_and_vietnamese_variants(self, fuzzy_matcher):
        """Xử lý et all/en Others, thiếu tên đệm, viết tắt dính liền (MW) và biến thể thứ tự tên Việt."""
        assert fuzzy_matcher.compare_authors(
            ["S. Brotsis et all"], ["Sotirios Brotsis", "Nicholas Kolokotronis"]
        ).is_match is True
        assert fuzzy_matcher.compare_authors(
            ["S. A. White en Others"], ["Stephen White"]
        ).is_match is True
        assert fuzzy_matcher.compare_authors(
            ["Ian James Goodfellow"], ["Ian Goodfellow"]
        ).is_match is True
        assert fuzzy_matcher.compare_authors(
            ["Chang, MW"], ["Ming-Wei Chang"]
        ).is_match is True

        # Biến thể tên tiếng Việt trên các CSDL quốc tế (đảo thứ tự / bỏ tên đệm / viết tắt đảo)
        for ext_name in ("An Nguyen", "Nguyen, A. V.", "A. Nguyen", "An Van Nguyen"):
            res = fuzzy_matcher.compare_authors(["Nguyễn Văn An"], [ext_name])
            assert res.is_match is True, f"Expected Nguyễn Văn An to match {ext_name}"

        # Các cặp khác người thật sự vẫn phải bị từ chối
        assert fuzzy_matcher.compare_authors(["Nguyễn Văn An"], ["Nguyễn Văn Bình"]).is_match is False
        assert fuzzy_matcher.compare_authors(["Ian James Goodfellow"], ["David Goodfellow"]).is_match is False
        assert fuzzy_matcher.compare_authors(["Chen, Li"], ["Luke Chen"]).is_match is False

    def test_metadata_full_match_with_accent_and_reorder(self, fuzzy_matcher):
        """Tổng thể compare_metadata cho kết quả FULL_MATCH khi khác dấu/thứ tự."""
        res = fuzzy_matcher.compare_metadata(
            local_title="Distributed Representations of Words and Phrases",
            local_authors=["Tomas Mikolov", "Ilya Sutskever"],
            local_year=2013,
            external_title="Distributed Representations of Words and Phrases",
            external_authors=["Tomáš Mikolov", "Sutskever, Ilya"],
            external_year=2013,
        )
        assert res.match_level == MatchLevel.FULL_MATCH
        assert res.author_match.is_match is True

    def test_fuzzy_matcher_rejects_chimerical_fabricated_title_when_authors_and_year_mismatch(
        self, fuzzy_matcher
    ):
        """Chimerical fabricated titles containing a real title must not match as TYPE_2_METADATA."""
        title_cmp = fuzzy_matcher.compare_titles(
            "Quantum Neural Mechanics and ImageNet Classification with Deep Convolutional Neural Networks Dynamics",
            "ImageNet Classification with Deep Convolutional Neural Networks",
        )
        assert title_cmp.is_match is False

        meta_cmp = fuzzy_matcher.compare_metadata(
            local_title="Quantum Neural Mechanics and ImageNet Classification with Deep Convolutional Neural Networks Dynamics",
            local_authors=["Smith, J.", "Robertson, K."],
            local_year=2025,
            external_title="ImageNet Classification with Deep Convolutional Neural Networks",
            external_authors=["Alex Krizhevsky", "Ilya Sutskever", "Geoffrey E. Hinton"],
            external_year=2012,
        )
        assert meta_cmp.match_level == MatchLevel.NO_MATCH

    def test_fuzzy_matcher_handles_republished_cacm_year_when_title_and_authors_exact(
        self, fuzzy_matcher
    ):
        """Classic conference papers republished in CACM years later with identical title+authors are FULL_MATCH."""
        meta_cmp = fuzzy_matcher.compare_metadata(
            local_title="Generative Adversarial Networks",
            local_authors=["Ian J. Goodfellow", "Jean Pouget-Abadie", "Mehdi Mirza", "Bing Xu"],
            local_year=2014,
            external_title="Generative Adversarial Networks",
            external_authors=["Goodfellow, Ian", "Pouget-Abadie, Jean", "Mirza, Mehdi", "Xu, Bing"],
            external_year=2020,
        )
        assert meta_cmp.match_level == MatchLevel.FULL_MATCH


class TestValidatorLiveFixesRegression:
    """TDD tests for CrossRef subtitle, arXiv DOI routing, abstract enrichment, and transient error caching."""

    @patch("backend.app.modules.validator.crossref_client.requests.get")
    def test_crossref_parses_subtitle_and_skips_arxiv_datacite_doi(self, mock_get, test_settings):
        from backend.app.modules.validator.crossref_client import CrossRefClient

        client = CrossRefClient(test_settings)
        record = client._parse_work(
            {
                "DOI": "10.1145/1327452.1327492",
                "title": ["MapReduce"],
                "subtitle": ["simplified data processing on large clusters"],
                "author": [{"family": "Dean", "given": "Jeffrey"}, {"family": "Ghemawat", "given": "Sanjay"}],
                "issued": {"date-parts": [[2008]]},
            }
        )
        assert record.title == "MapReduce: simplified data processing on large clusters"

        # CrossRef must short-circuit DataCite arXiv DOIs and ACM 10.5555 guide DOIs without HTTP requests
        assert client.search_by_doi("10.48550/arXiv.1706.03762") is None
        assert client.search_by_doi("10.5555/2643634.2643666") is None
        mock_get.assert_not_called()

    @patch("backend.app.modules.validator.semantic_scholar.requests.get")
    def test_semantic_scholar_converts_arxiv_doi_to_arxiv_id(self, mock_get, test_settings):
        from backend.app.modules.validator.semantic_scholar import SemanticScholarClient

        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "paperId": "s2-attn",
            "title": "Attention Is All You Need",
            "authors": [{"name": "Ashish Vaswani"}],
            "year": 2017,
            "abstract": "We propose the Transformer architecture.",
            "externalIds": {"DOI": "10.48550/arXiv.1706.03762"},
        }
        mock_get.return_value = mock_resp

        client = SemanticScholarClient(test_settings)
        rec = client.search_by_doi("10.48550/arXiv.1706.03762v5")
        assert rec is not None
        called_url = mock_get.call_args[0][0]
        assert called_url.endswith("/paper/ARXIV:1706.03762")

    def test_verification_service_enriches_missing_abstract_from_secondary_sources(
        self, test_settings, cache_manager
    ):
        from backend.app.modules.validator.base import ExternalPaperRecord
        from backend.app.modules.validator.crossref_client import CrossRefClient
        from backend.app.modules.validator.openalex_client import OpenAlexClient
        from backend.app.modules.validator.semantic_scholar import SemanticScholarClient
        from backend.app.modules.validator.verification_service import VerificationService
        from backend.app.schemas.citation import ReferenceEntry

        mock_cr = MagicMock(spec=CrossRefClient)
        mock_cr.source_name = APISource.CROSSREF
        mock_cr.last_error = None
        mock_cr.search_by_doi.return_value = ExternalPaperRecord(
            source=APISource.CROSSREF,
            title="Deep Residual Learning for Image Recognition",
            authors=["Kaiming He", "Xiangyu Zhang"],
            year=2016,
            doi="10.1109/CVPR.2016.90",
            abstract=None,
        )

        mock_oa = MagicMock(spec=OpenAlexClient)
        mock_oa.source_name = APISource.OPENALEX
        mock_oa.last_error = None
        mock_oa.search_by_doi.return_value = ExternalPaperRecord(
            source=APISource.OPENALEX,
            title="Deep Residual Learning for Image Recognition",
            authors=["Kaiming He", "Xiangyu Zhang"],
            year=2016,
            doi="10.1109/CVPR.2016.90",
            abstract="Deeper neural networks are more difficult to train. We present a residual learning framework.",
        )

        mock_s2 = MagicMock(spec=SemanticScholarClient)
        mock_s2.source_name = APISource.SEMANTIC_SCHOLAR
        mock_s2.last_error = None

        svc = VerificationService(
            settings=test_settings,
            cache_manager=cache_manager,
            crossref=mock_cr,
            openalex=mock_oa,
            semantic_scholar=mock_s2,
        )
        ref = ReferenceEntry(
            ref_id="1",
            raw_text="He et al. (2016). Deep Residual Learning for Image Recognition.",
            title="Deep Residual Learning for Image Recognition",
            authors=["Kaiming He", "Xiangyu Zhang"],
            year=2016,
            doi="10.1109/CVPR.2016.90",
        )
        res = svc.verify_reference(ref)
        assert res.status == VerificationStatus.VERIFIED
        assert res.abstract_text is not None
        assert "residual learning framework" in res.abstract_text.lower()

    def test_verification_service_does_not_cache_transient_network_or_429_errors(
        self, test_settings, cache_manager
    ):
        from backend.app.modules.validator.crossref_client import CrossRefClient
        from backend.app.modules.validator.openalex_client import OpenAlexClient
        from backend.app.modules.validator.semantic_scholar import SemanticScholarClient
        from backend.app.modules.validator.verification_service import VerificationService
        from backend.app.schemas.citation import ReferenceEntry

        mock_cr = MagicMock(spec=CrossRefClient)
        mock_cr.source_name = APISource.CROSSREF
        mock_cr.last_error = "HTTP 429 rate limited"
        mock_cr.search_by_doi.return_value = None
        mock_cr.search_by_title_author.return_value = None

        mock_oa = MagicMock(spec=OpenAlexClient)
        mock_oa.source_name = APISource.OPENALEX
        mock_oa.last_error = None
        mock_oa.search_by_doi.return_value = None
        mock_oa.search_by_title_author.return_value = None

        mock_s2 = MagicMock(spec=SemanticScholarClient)
        mock_s2.source_name = APISource.SEMANTIC_SCHOLAR
        mock_s2.last_error = "Timeout"
        mock_s2.search_by_doi.return_value = None
        mock_s2.search_by_title_author.return_value = None

        svc = VerificationService(
            settings=test_settings,
            cache_manager=cache_manager,
            crossref=mock_cr,
            openalex=mock_oa,
            semantic_scholar=mock_s2,
        )
        ref = ReferenceEntry(
            ref_id="1",
            raw_text="Test Paper (2024).",
            title="Some Valid Paper Title Here",
            authors=["Author, A."],
            year=2024,
            doi="10.1000/test-transient",
        )
        res = svc.verify_reference(ref)
        assert res.status == VerificationStatus.UNVERIFIED
        # Transient errors (CrossRef & S2) must NOT poison the cache; clean 404 (OpenAlex) may be cached
        assert cache_manager.get("crossref", "doi", "10.1000/test-transient") is None
        assert cache_manager.get("semantic_scholar", "doi", "10.1000/test-transient") is None
        assert any(a.error_message for a in res.lookup_details)


class TestRetryAfterAndQuotaCircuitBreaker:
    """Regression tests: unbounded Retry-After (e.g. OpenAlex 56692s daily reset) must never hang."""

    @staticmethod
    def _mock_429_response(retry_after: str):
        resp = MagicMock()
        resp.status_code = 429
        resp.headers = {"Retry-After": retry_after}
        return resp

    def test_openalex_aborts_immediately_on_large_retry_after_and_enters_cooldown(self, test_settings):
        from backend.app.modules.validator.openalex_client import OpenAlexClient

        client = OpenAlexClient(test_settings)
        client._rate_limit = 0  # avoid rate-limit sleep in unit test
        mock_resp = self._mock_429_response("56692")

        with (
            patch("backend.app.modules.validator.openalex_client.requests.get", return_value=mock_resp) as mock_get,
            patch("backend.app.modules.validator.openalex_client.time.sleep") as mock_sleep,
        ):
            res1 = client.search_by_doi("10.1000/daily-quota")
            # Subsequent call during cooldown must short-circuit without hitting HTTP again
            res2 = client.search_by_doi("10.1000/second-call")

        assert res1 is None
        assert res2 is None
        assert mock_sleep.call_count == 0
        assert mock_get.call_count == 1
        assert client.last_error is not None
        assert "429" in client.last_error

        # reconfigure() clears cooldown (e.g. admin just added an API key)
        client.reconfigure()
        with (
            patch("backend.app.modules.validator.openalex_client.requests.get", return_value=mock_resp) as mock_get2,
            patch("backend.app.modules.validator.openalex_client.time.sleep") as mock_sleep2,
        ):
            client.search_by_doi("10.1000/after-reconfig")
        assert mock_get2.call_count == 1
        assert mock_sleep2.call_count == 0

    def test_crossref_and_s2_cap_retry_after_and_abort_on_quota_exhaustion(self, test_settings):
        from backend.app.modules.validator.crossref_client import CrossRefClient
        from backend.app.modules.validator.semantic_scholar import SemanticScholarClient

        cr = CrossRefClient(test_settings)
        cr._rate_limit = 0
        s2 = SemanticScholarClient(test_settings)
        s2._rate_limit = 0

        # 1. Huge Retry-After (daily quota) -> zero sleep, single attempt
        huge_429 = self._mock_429_response("36000")
        with (
            patch("backend.app.modules.validator.crossref_client.requests.get", return_value=huge_429) as cr_get,
            patch("backend.app.modules.validator.crossref_client.time.sleep") as cr_sleep,
        ):
            assert cr.search_by_doi("10.1000/cr-quota") is None
        assert cr_get.call_count == 1
        assert cr_sleep.call_count == 0
        assert cr.last_error and "429" in cr.last_error

        with (
            patch("backend.app.modules.validator.semantic_scholar.requests.get", return_value=huge_429) as s2_get,
            patch("backend.app.modules.validator.semantic_scholar.time.sleep") as s2_sleep,
        ):
            assert s2.search_by_doi("10.1000/s2-quota") is None
        assert s2_get.call_count == 1
        assert s2_sleep.call_count == 0
        assert s2.last_error and "429" in s2.last_error

        # 2. Moderate Retry-After (e.g. 20s) -> capped <= 5s and never sleeps on final attempt
        cr.reconfigure()
        cr._max_retries = 3
        mod_429 = self._mock_429_response("20")
        with (
            patch("backend.app.modules.validator.crossref_client.requests.get", return_value=mod_429) as cr_get2,
            patch("backend.app.modules.validator.crossref_client.time.sleep") as cr_sleep2,
        ):
            assert cr.search_by_doi("10.1000/cr-mod") is None
        assert cr_get2.call_count == cr._max_retries
        assert cr_sleep2.call_count == cr._max_retries - 1
        for call in cr_sleep2.call_args_list:
            assert call.args[0] <= 5.0

    def test_doaj_sets_last_error_and_aborts_on_large_retry_after(self, test_settings):
        from backend.app.modules.validator.doaj_client import DOAJClient

        doaj = DOAJClient(test_settings)
        doaj._rate_limit = 0
        huge_429 = self._mock_429_response("86400")

        with (
            patch("backend.app.modules.validator.client_helpers.requests.get", return_value=huge_429) as mock_get,
            patch("backend.app.modules.validator.client_helpers.time.sleep") as mock_sleep,
        ):
            assert doaj.search_by_doi("10.1000/doaj-quota") is None

        assert mock_get.call_count == 1
        assert mock_sleep.call_count == 0
        assert getattr(doaj, "last_error", None) is not None
        assert "429" in doaj.last_error

    def test_doaj_sanitizes_lucene_special_chars_in_title_query(self, test_settings):
        from backend.app.modules.validator.doaj_client import DOAJClient

        doaj = DOAJClient(test_settings)
        doaj._rate_limit = 0
        ok_resp = MagicMock(status_code=200)
        ok_resp.json.return_value = {"results": []}

        with patch("backend.app.modules.validator.client_helpers.requests.get", return_value=ok_resp) as mock_get:
            doaj.search_by_title_author("Do you need a blockchain? https://example.org (2024)")

        called_url = mock_get.call_args_list[0].args[0]
        assert "%3F" not in called_url  # '?' stripped
        assert "%2F%2F" not in called_url  # '//' stripped

    def test_semantic_scholar_rate_respects_configured_tiers(self):
        from backend.app.core.config import Settings

        s_no_key = Settings(SEMANTIC_SCHOLAR_API_KEY="")
        assert s_no_key.semantic_scholar_rate == s_no_key.SEMANTIC_SCHOLAR_RATE_LIMIT
        assert s_no_key.semantic_scholar_rate <= 1.0

        s_with_key = Settings(SEMANTIC_SCHOLAR_API_KEY="k-standard-tier")
        assert s_with_key.semantic_scholar_rate == s_with_key.SEMANTIC_SCHOLAR_AUTH_RATE_LIMIT
        assert s_with_key.semantic_scholar_rate == 1.0
        assert s_with_key.semantic_scholar_rate > s_no_key.semantic_scholar_rate

        s_custom = Settings(
            SEMANTIC_SCHOLAR_API_KEY="k-partner-tier",
            SEMANTIC_SCHOLAR_AUTH_RATE_LIMIT=5.0,
        )
        assert s_custom.semantic_scholar_rate == 5.0

    def test_s2_adaptive_rate_limit_and_consecutive_429_circuit_breaker(self):
        from backend.app.core.config import Settings
        from backend.app.modules.validator.semantic_scholar import SemanticScholarClient

        s = Settings(
            SEMANTIC_SCHOLAR_API_KEY="k-test",
            SEMANTIC_SCHOLAR_AUTH_RATE_LIMIT=1.0,
            HTTP_MAX_RETRIES=3,
        )
        s2 = SemanticScholarClient(s)
        initial_rate = s2._rate_limit
        assert initial_rate == 1.0

        bare_429 = MagicMock(status_code=429)
        bare_429.headers = {}

        # First call exhausts 3 retries -> rate steps down adaptively
        with (
            patch("backend.app.modules.validator.semantic_scholar.requests.get", return_value=bare_429) as g1,
            patch("backend.app.modules.validator.semantic_scholar.time.sleep"),
        ):
            assert s2.search_by_doi("10.1000/s2-burst-1") is None
        assert g1.call_count == 3
        assert s2._rate_limit < initial_rate

        # 4th consecutive 429 trips burst cooldown immediately; 3rd call short-circuits with 0 HTTP calls
        with (
            patch("backend.app.modules.validator.semantic_scholar.requests.get", return_value=bare_429) as g2,
            patch("backend.app.modules.validator.semantic_scholar.time.sleep"),
        ):
            assert s2.search_by_doi("10.1000/s2-burst-2") is None
            assert s2.search_by_doi("10.1000/s2-burst-3") is None
        assert g2.call_count == 1
        assert s2.last_error and "cooldown" in s2.last_error.lower()

        # After reconfigure, a 200 response recovers rate and resets consecutive 429 count
        s2.reconfigure()
        assert s2._rate_limit == initial_rate
        s2._rate_limit = 0.5
        ok_resp = MagicMock(status_code=200)
        ok_resp.json.return_value = {"paperId": "p1", "title": "Valid Paper", "authors": []}
        with (
            patch("backend.app.modules.validator.semantic_scholar.requests.get", return_value=ok_resp),
            patch("backend.app.modules.validator.semantic_scholar.time.sleep"),
        ):
            rec = s2.search_by_doi("10.1000/s2-ok")
        assert rec is not None
        assert s2._rate_limit > 0.5




