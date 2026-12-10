"""
Regression tests for bilingual (VI / EN) support across:
1. Per-user `language` setting persistence, isolation, validation, and SQLite migration.
2. On-the-fly XAI localization in `GET /api/v1/reports/{id}?lang=vi|en`.
3. Bilingual PDF export in `GET /api/v1/reports/{id}/export-pdf?mode=...&lang=vi|en`.
4. `ExplanationGenerator` Vietnamese & English output helpers.
"""

from contextlib import asynccontextmanager
import sqlite3

import fitz  # PyMuPDF
import pytest
from fastapi.testclient import TestClient

from backend.app.core.config import get_settings
from backend.app.core.constants import ErrorType, VerificationStatus
from backend.app.core.security import create_access_token
from backend.app.db.document_store import DocumentStore
from backend.app.modules.decision_engine.explainability import ExplanationGenerator
from backend.app.modules.decision_engine.rules import DecisionInput, RuleDecision
from backend.app.schemas.api_response import (
    AnalysisReportResponse,
    CitationResponse,
    DocumentListItem,
    SearchAttemptResponse,
)
from backend.app.schemas.citation import ReferenceEntry
from backend.app.services import runtime_config
from backend.app.services.job_manager import JobManager
from backend.main import create_app


@pytest.fixture(autouse=True)
def clean_env(tmp_path, monkeypatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "SQLITE_DOCS_DB_PATH", str(tmp_path / "docs.db"))
    monkeypatch.setattr(settings, "SQLITE_CACHE_DB_PATH", str(tmp_path / "cache.db"))
    monkeypatch.setattr(settings, "SQLITE_VN_INDEX_DB_PATH", str(tmp_path / "vn.db"))
    monkeypatch.setattr(settings, "PREWARM_MODELS", False)

    managed = {k: getattr(settings, k) for k in runtime_config._MANAGED_KEYS}
    high_before = settings.SIMILARITY_HIGH_THRESHOLD
    monkeypatch.setattr(runtime_config, "_env_defaults", dict(managed))

    DocumentStore.reset_instance()
    JobManager.reset_instance()
    store = DocumentStore(settings)
    yield store

    for key, value in managed.items():
        setattr(settings, key, value)
    settings.SIMILARITY_HIGH_THRESHOLD = high_before
    JobManager.reset_instance()
    DocumentStore.reset_instance()


@pytest.fixture
def client():
    @asynccontextmanager
    async def _lifespan(app):
        from backend.app.api.deps import get_document_store

        runtime_config.apply_runtime_settings(get_document_store().get_system_settings())
        yield

    app = create_app(lifespan_override=_lifespan)
    with TestClient(app) as c:
        yield c


def _auth(token: str):
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def lecturer_token(clean_env):
    return create_access_token(
        data={"sub": "user-002", "email": "lecturer@university.edu", "role": "lecturer"}
    )


@pytest.fixture
def student_token(clean_env):
    return create_access_token(
        data={"sub": "user-003", "email": "student@university.edu", "role": "student"}
    )


def _seed_multirule_report(
    store: DocumentStore, report_id: str = "rep-i18n-001"
) -> AnalysisReportResponse:
    doc = DocumentListItem(
        id=report_id,
        filename="bilingual_test_essay.pdf",
        fileSize="1.2 MB",
        uploadDate="2026-12-10",
        status="COMPLETED",
        totalCitations=7,
        verified=1,
        suspicious=2,
        hallucinated=2,
        integrityScore=57,
    )
    citations = [
        CitationResponse(
            id="cit-1",
            ref_id="1",
            marker="[1]",
            citationText="Fake Author (2024). Hallucinated Deep Learning Paper.",
            title="Hallucinated Deep Learning Paper",
            authors=["Fake Author"],
            year=2024,
            status="HALLUCINATED",
            confidence=0.95,
            decisionRule="RULE_01_FABRICATED",
            explanation="STORED_RAW_EXPLANATION_1",
            searchAttempts=[
                SearchAttemptResponse(source="crossref", status="NOT_FOUND"),
                SearchAttemptResponse(source="openalex", status="NOT_FOUND"),
            ],
        ),
        CitationResponse(
            id="cit-2",
            ref_id="2",
            marker="[99]",
            citationText="[99]",
            title="Unknown Reference [99]",
            status="HALLUCINATED",
            confidence=0.92,
            decisionRule="RULE_02_GHOST_FORWARD",
            explanation="STORED_RAW_EXPLANATION_2",
        ),
        CitationResponse(
            id="cit-3",
            ref_id="3",
            marker="[3]",
            citationText="Anonymous note without metadata.",
            title="Anonymous note",
            status="UNVERIFIABLE",
            confidence=0.5,
            decisionRule="RULE_03_UNVERIFIABLE",
            explanation="STORED_RAW_EXPLANATION_3",
        ),
        CitationResponse(
            id="cit-4",
            ref_id="4",
            marker="[4]",
            citationText="Vaswani et al. (2019). Attention Is All You Need.",
            title="Attention Is All You Need",
            authors=["Vaswani"],
            matchedPrimaryAuthor="Ashish Vaswani",
            matchedAuthors=["Ashish Vaswani", "Noam Shazeer"],
            year=2019,
            apiSource="crossref",
            existenceVerified=True,
            metadataSimilarity=0.72,
            status="METADATA_MISMATCH",
            confidence=0.84,
            decisionRule="RULE_04_METADATA_MISMATCH",
            explanation="STORED_RAW_EXPLANATION_4",
        ),
        CitationResponse(
            id="cit-5",
            ref_id="5",
            marker="[5]",
            citationText="Brown et al. (2020). Language Models are Few-Shot Learners.",
            title="Language Models are Few-Shot Learners",
            apiSource="semantic_scholar",
            existenceVerified=True,
            claimSentence="Brown et al. (2020) proved that transformers cannot perform few-shot learning.",
            semanticSimilarity=0.41,
            nliLabel="contradiction",
            nliContradictionProb=0.88,
            languageWarning="Phát hiện văn bản tiếng Việt / đa ngôn ngữ: dùng Multilingual SBERT.",
            status="SUSPICIOUS",
            confidence=0.86,
            decisionRule="RULE_05_CONTEXT_MISMATCH",
            explanation="STORED_RAW_EXPLANATION_5",
        ),
        CitationResponse(
            id="cit-6",
            ref_id="6",
            marker="[6]",
            citationText="Devlin et al. (2019). BERT.",
            title="BERT",
            status="SUSPICIOUS",
            confidence=0.75,
            decisionRule="RULE_06_ORPHAN",
            explanation="STORED_RAW_EXPLANATION_6",
        ),
        CitationResponse(
            id="cit-7",
            ref_id="7",
            marker="[7]",
            citationText="He et al. (2016). Deep Residual Learning for Image Recognition.",
            title="Deep Residual Learning for Image Recognition",
            year=2016,
            apiSource="openalex",
            existenceVerified=True,
            semanticSimilarity=0.89,
            nliLabel="entailment",
            nliEntailmentProb=0.91,
            contextStatus="VERIFIED",
            status="VERIFIED",
            confidence=0.96,
            decisionRule="RULE_07_VERIFIED",
            explanation="STORED_RAW_EXPLANATION_7",
        ),
    ]
    report = AnalysisReportResponse(
        id=report_id,
        documentId=report_id,
        filename=doc.filename,
        fileSize=doc.fileSize,
        uploadDate=doc.uploadDate,
        status="COMPLETED",
        integrityScore=57,
        totalCitations=7,
        verified=1,
        suspicious=2,
        hallucinated=2,
        metadataMismatch=1,
        unverifiable=1,
        citations=citations,
        createdAt="2026-12-10T08:00:00Z",
    )
    store.save_document(doc, user_id="user-002")
    store.save_report(report)
    return report


# ─── 1. User language setting persistence, isolation & migration ──────────────


def test_user_language_setting_persistence_isolation_reset_and_validation(
    client, lecturer_token, student_token
):
    # Default is Vietnamese ('vi')
    get_res = client.get("/api/v1/settings", headers=_auth(lecturer_token))
    assert get_res.status_code == 200
    assert get_res.json()["language"] == "vi"

    # Lecturer switches to English ('en')
    put_res = client.put(
        "/api/v1/settings",
        headers=_auth(lecturer_token),
        json={"language": "en", "similarityThreshold": 0.71},
    )
    assert put_res.status_code == 200
    assert put_res.json()["language"] == "en"
    assert put_res.json()["similarityThreshold"] == pytest.approx(0.71)

    # Student remains isolated on 'vi'
    stu_res = client.get("/api/v1/settings", headers=_auth(student_token))
    assert stu_res.status_code == 200
    assert stu_res.json()["language"] == "vi"

    # Persists across DocumentStore restart
    DocumentStore.reset_instance()
    after_restart = client.get("/api/v1/settings", headers=_auth(lecturer_token))
    assert after_restart.status_code == 200
    assert after_restart.json()["language"] == "en"

    # Resetting analysis preferences preserves the user's chosen UI language
    reset_res = client.put(
        "/api/v1/settings",
        headers=_auth(lecturer_token),
        json={"resetToDefaults": True},
    )
    assert reset_res.status_code == 200
    assert reset_res.json()["language"] == "en"

    # Invalid language code is rejected with 422
    bad_res = client.put(
        "/api/v1/settings",
        headers=_auth(lecturer_token),
        json={"language": "fr"},
    )
    assert bad_res.status_code == 422


def test_user_settings_language_column_migrates_legacy_db(tmp_path):
    """Older SQLite DBs created before `language` existed should migrate idempotently."""
    db_path = tmp_path / "legacy.db"
    conn = sqlite3.connect(db_path)
    conn.execute(
        """
        CREATE TABLE user_settings (
            user_id TEXT PRIMARY KEY,
            citation_style TEXT,
            similarity_threshold REAL,
            notify_on_complete INTEGER,
            email_notification INTEGER,
            updated_at TEXT NOT NULL
        );
        """
    )
    conn.execute(
        "INSERT INTO user_settings VALUES ('user-legacy', 'APA', 0.65, 1, 1, '2026-01-01T00:00:00Z')"
    )
    conn.commit()
    conn.close()

    settings = get_settings()
    settings.SQLITE_DOCS_DB_PATH = str(db_path)
    DocumentStore.reset_instance()
    store = DocumentStore(settings)

    prefs = store.get_user_settings("user-legacy")
    assert prefs["language"] == "vi"
    store.update_user_settings("user-legacy", {"language": "en"})
    assert store.get_user_settings("user-legacy")["language"] == "en"


# ─── 2. On-the-fly report localization (`GET /reports/{id}?lang=vi|en`) ───────


def test_get_report_on_the_fly_localization_preserves_storage(
    client, clean_env, lecturer_token
):
    _seed_multirule_report(clean_env, "rep-i18n-001")

    # Backward compatibility: omitting ?lang returns stored strings unchanged
    raw_res = client.get("/api/v1/reports/rep-i18n-001", headers=_auth(lecturer_token))
    assert raw_res.status_code == 200
    raw_body = raw_res.json()
    assert raw_body["citations"][0]["explanation"] == "STORED_RAW_EXPLANATION_1"

    # ?lang=en localizes all 7 decision rules + per-citation languageWarning to English
    en_res = client.get("/api/v1/reports/rep-i18n-001?lang=en", headers=_auth(lecturer_token))
    assert en_res.status_code == 200
    en_body = en_res.json()
    en_by_id = {c["id"]: c for c in en_body["citations"]}
    assert "Source not found" in en_by_id["cit-1"]["explanation"]
    assert "Forward ghost citation" in en_by_id["cit-2"]["explanation"]
    assert "could not be verified" in en_by_id["cit-3"]["explanation"]
    assert "bibliographic metadata diverges" in en_by_id["cit-4"]["explanation"]
    assert "contradiction" in en_by_id["cit-5"]["explanation"].lower()
    assert "Non-English / Vietnamese text detected" in (en_by_id["cit-5"]["languageWarning"] or "")
    assert "Orphan reference" in en_by_id["cit-6"]["explanation"]
    assert "Valid and reliable citation" in en_by_id["cit-7"]["explanation"]
    assert "NLI entailment (91%)" in en_by_id["cit-7"]["explanation"]

    # ?lang=vi localizes all 7 decision rules + languageWarning to Vietnamese
    vi_res = client.get("/api/v1/reports/rep-i18n-001?lang=vi", headers=_auth(lecturer_token))
    assert vi_res.status_code == 200
    vi_body = vi_res.json()
    vi_by_id = {c["id"]: c for c in vi_body["citations"]}
    assert "không tồn tại" in vi_by_id["cit-1"]["explanation"]
    assert "Trích dẫn ma" in vi_by_id["cit-2"]["explanation"]
    assert "chưa thể xác minh" in vi_by_id["cit-3"]["explanation"]
    assert "sai lệch" in vi_by_id["cit-4"]["explanation"]
    assert "mâu thuẫn" in vi_by_id["cit-5"]["explanation"].lower()
    assert "tiếng Việt" in (vi_by_id["cit-5"]["languageWarning"] or "")
    assert "mồ côi" in vi_by_id["cit-6"]["explanation"]
    assert "Trích dẫn hợp lệ" in vi_by_id["cit-7"]["explanation"]

    # Raw stored report in SQLite must NOT be mutated by on-the-fly localization
    stored_again = clean_env.get_report("rep-i18n-001")
    assert stored_again is not None
    assert stored_again.citations[0].explanation == "STORED_RAW_EXPLANATION_1"

    # Invalid lang query param rejected
    bad_lang = client.get("/api/v1/reports/rep-i18n-001?lang=jp", headers=_auth(lecturer_token))
    assert bad_lang.status_code == 422


# ─── 3. Bilingual PDF export (`GET /reports/{id}/export-pdf?lang=vi|en`) ──────


def _extract_pdf_text(pdf_bytes: bytes) -> str:
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    try:
        return "\n".join(page.get_text("text") for page in doc)
    finally:
        doc.close()


def test_export_pdf_bilingual_summary_and_full(client, clean_env, lecturer_token):
    _seed_multirule_report(clean_env, "rep-pdf-i18n")

    # English summary PDF
    en_sum = client.get(
        "/api/v1/reports/rep-pdf-i18n/export-pdf?mode=summary&lang=en",
        headers=_auth(lecturer_token),
    )
    assert en_sum.status_code == 200
    assert en_sum.headers["content-type"].startswith("application/pdf")
    en_sum_text = _extract_pdf_text(en_sum.content)
    assert "EXECUTIVE SUMMARY" in en_sum_text
    assert "Page 1 /" in en_sum_text
    assert "Source not found" in en_sum_text
    assert "BẢN TÓM TẮT" not in en_sum_text
    assert "Trang 1 /" not in en_sum_text

    # Vietnamese full audit PDF
    vi_full = client.get(
        "/api/v1/reports/rep-pdf-i18n/export-pdf?mode=full&lang=vi",
        headers=_auth(lecturer_token),
    )
    assert vi_full.status_code == 200
    assert vi_full.headers["content-type"].startswith("application/pdf")
    vi_full_text = _extract_pdf_text(vi_full.content)
    assert "KIỂM ĐỊNH TOÀN BỘ" in vi_full_text
    assert "Trang 1 /" in vi_full_text
    assert "Trích dẫn hợp lệ" in vi_full_text
    assert "COMPLETE AUDIT TRAIL" not in vi_full_text
    assert "Page 1 /" not in vi_full_text

    # Default export without ?lang preserves Vietnamese default
    default_res = client.get(
        "/api/v1/reports/rep-pdf-i18n/export-pdf?mode=summary",
        headers=_auth(lecturer_token),
    )
    assert default_res.status_code == 200
    default_text = _extract_pdf_text(default_res.content)
    assert "BẢN TÓM TẮT" in default_text
    assert "Trang 1 /" in default_text


# ─── 4. ExplanationGenerator direct unit checks ───────────────────────────────


def test_explanation_generator_bilingual_methods():
    gen = ExplanationGenerator()
    ref = ReferenceEntry(ref_id="ref-1", raw_text="Unknown (2025). Fake.", title="Fake")
    decision = RuleDecision(
        verdict=VerificationStatus.HALLUCINATED,
        error_type=ErrorType.TYPE_1_FABRICATED,
        confidence_score=0.95,
        primary_reason="not found",
        rule_id="RULE_01_FABRICATED",
        rule_name="Fabricated Citation",
    )
    inp = DecisionInput(reference=ref)

    vi_exp = gen.generate_citation_explanation(decision, inp, lang="vi")
    en_exp = gen.generate_citation_explanation(decision, inp, lang="en")
    assert "không tồn tại" in vi_exp
    assert "Source not found" in en_exp

    vi_rec = gen.generate_recommendation(decision, lang="vi")
    en_rec = gen.generate_recommendation(decision, lang="en")
    assert "cung cấp file PDF" in vi_rec
    assert "Request the original PDF" in en_rec

    vi_summary = gen.generate_executive_summary(10, 9, 1, 0, 0, 0, 0, 0, 88.0, lang="vi")
    en_summary = gen.generate_executive_summary(10, 9, 1, 0, 0, 0, 0, 0, 88.0, lang="en")
    assert "liêm chính học thuật TỐT" in vi_summary
    assert "GOOD academic integrity" in en_summary
