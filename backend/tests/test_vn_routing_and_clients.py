"""Offline tests for VNLocalClient, DOAJClient, COREClient, OpenAlex VN fix, and language+DOI routing."""

from unittest.mock import MagicMock, patch

from backend.app.core.config import Settings
from backend.app.core.constants import APISource, VerificationStatus
from backend.app.db.session import CacheManager
from backend.app.db.vn_index_store import VNIndexRecord, VNIndexStore
from backend.app.modules.validator.base import ExternalPaperRecord
from backend.app.modules.validator.client_helpers import extract_search_surname
from backend.app.modules.validator.core_client import COREClient
from backend.app.modules.validator.doaj_client import DOAJClient
from backend.app.modules.validator.openalex_client import OpenAlexClient
from backend.app.modules.validator.verification_service import VerificationService
from backend.app.modules.validator.vn_local_client import VNLocalClient
from backend.app.schemas.citation import ReferenceEntry


def _make_mock_client(source: APISource, call_log: list[str], hit_on: str | None = None):
    client = MagicMock()
    client.source_name = source
    client.is_configured = True

    def _by_doi(doi: str):
        call_log.append(f"{source.value}:doi")
        if hit_on == source.value:
            return ExternalPaperRecord(
                source=source,
                title="Attention Is All You Need",
                authors=["Ashish Vaswani"],
                year=2017,
                doi=doi,
            )
        return None

    def _by_title(title: str, authors=None):
        call_log.append(f"{source.value}:title")
        if hit_on == source.value:
            return ExternalPaperRecord(
                source=source,
                title=title,
                authors=list(authors or ["Nguyễn Văn An"]),
                year=2024,
            )
        return None

    client.search_by_doi.side_effect = _by_doi
    client.search_by_title_author.side_effect = _by_title
    return client


def test_openalex_vietnamese_surname_extraction_fix():
    assert extract_search_surname("Lê Hoàng Minh") == "Lê"
    assert extract_search_surname("Nguyễn Văn An") == "Nguyễn"
    assert extract_search_surname("Đặng Thu Hà") == "Đặng"
    assert extract_search_surname("Le Hoang Minh") == "Le"
    assert extract_search_surname("Ashish Vaswani") == "Vaswani"
    assert extract_search_surname("Vaswani, A.") == "Vaswani"

    client = OpenAlexClient(Settings(OPENALEX_MAILTO="test@example.com", OPENALEX_RATE_LIMIT=100))
    with patch.object(client, "_request", return_value={"results": []}) as mock_req:
        client.search_by_title_author(
            "Nghiên cứu học sâu tiếng Việt",
            authors=["Lê Hoàng Minh"],
        )
        first_call_params = mock_req.call_args_list[0][1]["params"]
        assert "raw_author_name.search:Lê" in first_call_params["filter"]


def test_vn_local_client_bilingual_and_missing_db_graceful(tmp_path):
    missing_path = tmp_path / "does_not_exist.db"
    settings = Settings(SQLITE_VN_INDEX_DB_PATH=str(missing_path))
    local_missing = VNLocalClient(settings)
    assert local_missing.search_by_title_author("Bất kỳ tiêu đề tiếng Việt nào") is None
    # Read lookup must not create an empty stray DB file
    assert not missing_path.exists()

    store = VNIndexStore(tmp_path / "vn.db")
    store.upsert_records([
        VNIndexRecord(
            oai_identifier="oai:vjol:55",
            source_repo="vjol",
            title="Ứng dụng trí tuệ nhân tạo trong phân tích dữ liệu y tế",
            alt_title="Applying Artificial Intelligence in Medical Data Analytics",
            authors=["Nguyễn Văn An", "Trần Thị Bình"],
            year=2024,
            doi="10.31276/vjst.2024.55",
            journal="Tạp chí Khoa học",
            abstract="Tóm tắt bài báo về trí tuệ nhân tạo.",
            url="https://vjol.info.vn/index.php/jst/article/view/55",
        )
    ])
    local = VNLocalClient(settings, store=store)

    doi_hit = local.search_by_doi("10.31276/VJST.2024.55")
    assert doi_hit is not None
    assert doi_hit.source == APISource.VJOL_LOCAL
    assert doi_hit.attribution == "OAI-PMH:vjol"

    # English citation referencing bilingual VJOL record resolves alt_title cleanly
    bi_hit = local.search_by_title_author(
        "Applying Artificial Intelligence in Medical Data Analytics",
        authors=["Nguyen Van An"],
    )
    assert bi_hit is not None
    assert bi_hit.title == "Applying Artificial Intelligence in Medical Data Analytics"


def test_doaj_client_parses_bibjson_and_handles_missing(tmp_path):
    settings = Settings(HTTP_MAX_RETRIES=1, DOAJ_RATE_LIMIT=100)
    client = DOAJClient(settings)

    sample_payload = {
        "results": [
            {
                "id": "doaj-rec-1",
                "bibjson": {
                    "title": "Nghiên cứu chuyển đổi số doanh nghiệp vừa và nhỏ",
                    "author": [{"name": "Phạm Minh Tuấn"}],
                    "year": "2023",
                    "journal": {"title": "Tạp chí Kinh tế số"},
                    "abstract": "Bài viết phân tích mô hình chuyển đổi số.",
                    "identifier": [{"type": "doi", "id": "10.9999/doaj.2023.1"}],
                    "link": [{"type": "fulltext", "url": "https://doaj.org/article/1"}],
                },
            }
        ]
    }
    resp = MagicMock(status_code=200)
    resp.json.return_value = sample_payload

    with patch("backend.app.modules.validator.client_helpers.requests.get", return_value=resp):
        rec = client.search_by_title_author("Nghiên cứu chuyển đổi số doanh nghiệp vừa và nhỏ")
        assert rec is not None
        assert rec.source == APISource.DOAJ
        assert rec.doi == "10.9999/doaj.2023.1"
        assert rec.venue == "Tạp chí Kinh tế số"
        assert rec.year == 2023


def test_core_client_requires_api_key_and_parses_works():
    unconfigured = COREClient(Settings(CORE_API_KEY="", CORE_RATE_LIMIT=100))
    assert not unconfigured.is_configured
    assert unconfigured.search_by_doi("10.1234/abc") is None
    assert unconfigured.search_by_title_author("Some valid paper title") is None

    configured = COREClient(Settings(CORE_API_KEY="secret-core-key", CORE_RATE_LIMIT=100))
    assert configured.is_configured

    resp = MagicMock(status_code=200)
    resp.json.return_value = {
        "results": [
            {
                "id": 98765,
                "doi": "10.1000/core.1",
                "title": "Vietnamese NLP Survey",
                "authors": [{"name": "Tran Thi Mai"}],
                "yearPublished": 2024,
                "abstract": "Survey on Vietnamese NLP datasets.",
                "downloadUrl": "https://core.ac.uk/download/pdf/98765.pdf",
                "journals": [{"title": "Open NLP Journal"}],
            }
        ]
    }
    with patch("backend.app.modules.validator.client_helpers.requests.get", return_value=resp) as mock_get:
        rec = configured.search_by_title_author("Vietnamese NLP Survey", authors=["Tran Thi Mai"])
        assert rec is not None
        assert rec.source == APISource.CORE
        assert rec.venue == "Open NLP Journal"
        assert mock_get.call_args[1]["headers"]["Authorization"] == "Bearer secret-core-key"


def test_language_and_doi_aware_routing_order(tmp_path):
    settings = Settings(
        SQLITE_CACHE_DB_PATH=str(tmp_path / "cache.db"),
        SQLITE_VN_INDEX_DB_PATH=str(tmp_path / "vn.db"),
        ENABLE_VN_LOCAL=True,
        ENABLE_CROSSREF=True,
        ENABLE_OPENALEX=True,
        ENABLE_DOAJ=True,
        ENABLE_CORE=True,
        ENABLE_SEMANTIC_SCHOLAR=True,
        CORE_API_KEY="test-key",
    )
    CacheManager.reset_instance()
    try:
        cache = CacheManager(settings)

        def build_service(hit_on: str | None = None):
            calls: list[str] = []
            svc = VerificationService(
                settings=settings,
                cache_manager=cache,
                vn_local=_make_mock_client(APISource.VJOL_LOCAL, calls, hit_on),
                crossref=_make_mock_client(APISource.CROSSREF, calls, hit_on),
                openalex=_make_mock_client(APISource.OPENALEX, calls, hit_on),
                doaj=_make_mock_client(APISource.DOAJ, calls, hit_on),
                core=_make_mock_client(APISource.CORE, calls, hit_on),
                semantic_scholar=_make_mock_client(APISource.SEMANTIC_SCHOLAR, calls, hit_on),
            )
            return svc, calls

        # 1) Vietnamese citation WITHOUT DOI -> vjol_local -> openalex -> crossref -> doaj -> core -> semantic_scholar
        svc_vi, calls_vi = build_service(hit_on=None)
        vi_ref = ReferenceEntry(
            ref_id="vi-1",
            raw_text="Nguyễn Văn An (2024). Nghiên cứu mô hình ngôn ngữ lớn tiếng Việt.",
            title="Nghiên cứu mô hình ngôn ngữ lớn tiếng Việt",
            authors=["Nguyễn Văn An"],
            year=2024,
        )
        svc_vi.verify_reference(vi_ref)
        assert calls_vi == [
            "vjol_local:title",
            "openalex:title",
            "crossref:title",
            "doaj:title",
            "core:title",
            "semantic_scholar:title",
        ]

        # 2) Vietnamese hit in local VN index stops immediately (zero external calls!)
        svc_vi_hit, calls_vi_hit = build_service(hit_on="vjol_local")
        res_hit = svc_vi_hit.verify_reference(vi_ref)
        assert res_hit.status == VerificationStatus.VERIFIED
        assert calls_vi_hit == ["vjol_local:title"]

        # 3) English citation WITHOUT DOI -> crossref -> openalex -> semantic_scholar -> vjol_local -> doaj -> core
        svc_en, calls_en = build_service(hit_on=None)
        en_ref = ReferenceEntry(
            ref_id="en-1",
            raw_text="Smith (2024). Deep Neural Architectures for Protein Folding.",
            title="Deep Neural Architectures for Protein Folding",
            authors=["John Smith"],
            year=2024,
        )
        svc_en.verify_reference(en_ref)
        assert calls_en == [
            "crossref:title",
            "openalex:title",
            "semantic_scholar:title",
            "vjol_local:title",
            "doaj:title",
            "core:title",
        ]

        # 4) DOI citation checks local index + CrossRef/OpenAlex cleanly before S2
        svc_doi, calls_doi = build_service(hit_on=None)
        doi_ref = ReferenceEntry(
            ref_id="doi-1",
            raw_text="Vaswani (2017)",
            title="Attention Is All You Need",
            authors=["Ashish Vaswani"],
            year=2017,
            doi="10.5555/3295222.3295349",
        )
        svc_doi.verify_reference(doi_ref)
        doi_phase = [c for c in calls_doi if c.endswith(":doi")]
        assert doi_phase == [
            "vjol_local:doi",
            "crossref:doi",
            "openalex:doi",
            "doaj:doi",
            "core:doi",
            "semantic_scholar:doi",
        ]
    finally:
        CacheManager.reset_instance()
