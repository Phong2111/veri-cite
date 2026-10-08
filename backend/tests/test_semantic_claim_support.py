"""
Test suite toàn diện cho Semantic Similarity & Claim Support Assessment trong VeriCite.

Bao gồm các kịch bản:
1. Claim được hỗ trợ (Supported claim -> High similarity + NLI Entailment -> VERIFIED)
2. Mâu thuẫn có độ trùng lặp từ vựng cao (High lexical overlap contradiction -> High Cosine nhưng NLI Contradiction -> SUSPICIOUS TYPE_3)
3. Claim không liên quan (Irrelevant claim -> Low Cosine < threshold -> SUSPICIOUS TYPE_3)
4. Abstract dài / Chunk selection (Chunked similarity trích xuất đúng best_matching_chunk làm tiền đề NLI)
5. Thiếu dữ liệu tra cứu / Không có abstract từ provider (Empty abstract -> UNVERIFIABLE_NO_ABSTRACT, không tự phán TYPE_3)
6. Thiếu claim từ parser (Empty claim -> UNVERIFIABLE_NO_CLAIM, không tự phán TYPE_3)
7. Ngôn ngữ ngoài phạm vi tối ưu của model (Vietnamese language detection -> metadata warning)
8. Tính nhất quán của cấu hình ngưỡng giữa Backend Settings, Decision Engine và Report Schemas
"""

import pytest
from unittest.mock import MagicMock

from backend.app.core.config import Settings
from backend.app.core.constants import ErrorType, VerificationStatus, APISource
from backend.app.modules.decision_engine.rules import (
    DecisionInput,
    NeuroSymbolicRuleEngine,
)
from backend.app.modules.decision_engine import DecisionEngine
from backend.app.modules.neuro_checker.nli_checker import NLIChecker, NLIResult
from backend.app.modules.neuro_checker.similarity import SimilarityChecker, SimilarityResult
from backend.app.modules.validator.verification_service import VerificationResult, ExternalPaperRecord
from backend.app.schemas.citation import ReferenceEntry, InTextCitation
from backend.app.api.deps import transform_report_to_response


@pytest.fixture
def test_settings():
    return Settings(
        SIMILARITY_THRESHOLD=0.45,
        SIMILARITY_HIGH_THRESHOLD=0.65,
        NLI_ENABLED=True,
    )


@pytest.fixture
def mock_embedder():
    from backend.app.modules.neuro_checker.embedder import TextEmbedder
    embedder = MagicMock(spec=TextEmbedder)
    embedder.embedding_dim = 384
    return embedder


@pytest.fixture
def sample_reference():
    return ReferenceEntry(
        ref_id="1",
        raw_text="Vaswani et al. (2017). Attention Is All You Need. NeurIPS.",
        title="Attention Is All You Need",
        authors=["Vaswani, A.", "Shazeer, N."],
        year=2017,
        doi="10.48550/arXiv.1706.03762",
    )


@pytest.fixture
def sample_verification_result():
    return VerificationResult(
        ref_id="1",
        status=VerificationStatus.VERIFIED,
        confidence=0.98,
        sources_checked=[APISource.CROSSREF],
        matched_record=ExternalPaperRecord(
            title="Attention Is All You Need",
            authors=["Vaswani, A.", "Shazeer, N."],
            year=2017,
            doi="10.48550/arXiv.1706.03762",
            source=APISource.CROSSREF,
        ),
    )


# ═══════════════════════════════════════════════════════════════════════════════
# 1. Supported Claim
# ═══════════════════════════════════════════════════════════════════════════════

def test_claim_entailment_supported(test_settings, sample_reference, sample_verification_result):
    """Claim được abstract hỗ trợ rõ ràng -> VERIFIED."""
    rule_engine = NeuroSymbolicRuleEngine(settings=test_settings)

    sim_res = SimilarityResult(
        claim_text="The Transformer relies entirely on an attention mechanism without recurrence.",
        abstract_text="We propose the Transformer, a model architecture eschewing recurrence and entirely relying on an attention mechanism.",
        similarity_score=0.78,
        verdict=VerificationStatus.VERIFIED,
        is_applicable=True,
        context_status="VERIFIED",
    )
    nli_res = NLIResult(
        label="entailment",
        entailment_prob=0.92,
        neutral_prob=0.06,
        contradiction_prob=0.02,
        is_supported=True,
    )

    decision_input = DecisionInput(
        reference=sample_reference,
        verification_result=sample_verification_result,
        similarity_result=sim_res,
        nli_result=nli_res,
    )

    decision = rule_engine.evaluate(decision_input)
    assert decision.verdict == VerificationStatus.VERIFIED
    assert decision.error_type is None
    assert decision.rule_id == NeuroSymbolicRuleEngine.RULE_VERIFIED
    assert decision.confidence >= 0.95


# ═══════════════════════════════════════════════════════════════════════════════
# 2. High Lexical Overlap Contradiction (Cosine cao != Đúng)
# ═══════════════════════════════════════════════════════════════════════════════

def test_claim_contradiction_high_lexical_overlap(test_settings, sample_reference, sample_verification_result):
    """
    CRITICAL: Claim có độ tương đồng từ vựng/cosine cao (0.72) nhưng nội dung khẳng định
    đảo ngược kết luận của bài báo.
    Hệ thống KHÔNG được coi cosine cao là bằng chứng claim đúng, mà phải dựa vào NLI để phát hiện contradiction!
    """
    rule_engine = NeuroSymbolicRuleEngine(settings=test_settings)

    sim_res = SimilarityResult(
        claim_text="Vaswani demonstrated that attention mechanisms fail and recurrent models are strictly superior.",
        abstract_text="We propose the Transformer, based solely on attention mechanisms, dispensing with recurrence entirely.",
        similarity_score=0.72,  # Cao do trùng nhiều từ vựng chuyên ngành!
        verdict=VerificationStatus.VERIFIED,  # Nếu chỉ nhìn cosine thì tưởng pass
        is_applicable=True,
        context_status="VERIFIED",
    )
    # NLI Cross-Encoder phát hiện mâu thuẫn trực tiếp
    nli_res = NLIResult(
        label="contradiction",
        entailment_prob=0.05,
        neutral_prob=0.15,
        contradiction_prob=0.80,
        is_supported=False,
    )

    decision_input = DecisionInput(
        reference=sample_reference,
        verification_result=sample_verification_result,
        similarity_result=sim_res,
        nli_result=nli_res,
    )

    decision = rule_engine.evaluate(decision_input)
    # Phải phát hiện SUSPICIOUS TYPE_3_CONTEXT thay vì cho qua
    assert decision.verdict == VerificationStatus.SUSPICIOUS
    assert decision.error_type == ErrorType.TYPE_3_CONTEXT
    assert decision.rule_id == NeuroSymbolicRuleEngine.RULE_CONTEXT_MISMATCH
    assert "mâu thuẫn" in decision.primary_reason.lower()


# ═══════════════════════════════════════════════════════════════════════════════
# 3. Off-topic Claim (Low Cosine)
# ═══════════════════════════════════════════════════════════════════════════════

def test_claim_unrelated_low_cosine(test_settings, sample_reference, sample_verification_result):
    """Claim nói về chủ đề hoàn toàn không liên quan -> Cosine < 0.45 -> SUSPICIOUS TYPE_3."""
    rule_engine = NeuroSymbolicRuleEngine(settings=test_settings)

    sim_res = SimilarityResult(
        claim_text="Recent studies in quantum cryogenic refrigeration demonstrate 45% lower thermal leakage.",
        abstract_text="We propose the Transformer, based solely on attention mechanisms.",
        similarity_score=0.18,  # Dưới ngưỡng 0.45
        verdict=VerificationStatus.SUSPICIOUS,
        error_type=ErrorType.TYPE_3_CONTEXT,
        is_applicable=True,
        context_status="LOW_SIMILARITY",
    )
    nli_res = NLIResult(
        label="neutral",
        entailment_prob=0.10,
        neutral_prob=0.85,
        contradiction_prob=0.05,
        is_supported=False,
    )

    decision_input = DecisionInput(
        reference=sample_reference,
        verification_result=sample_verification_result,
        similarity_result=sim_res,
        nli_result=nli_res,
    )

    decision = rule_engine.evaluate(decision_input)
    assert decision.verdict == VerificationStatus.SUSPICIOUS
    assert decision.error_type == ErrorType.TYPE_3_CONTEXT
    assert decision.rule_id == NeuroSymbolicRuleEngine.RULE_CONTEXT_MISMATCH


# ═══════════════════════════════════════════════════════════════════════════════
# 4. Long Abstract Chunk Selection
# ═══════════════════════════════════════════════════════════════════════════════

def test_long_abstract_chunk_selection(mock_embedder, test_settings):
    """
    Abstract dài gồm nhiều đoạn/câu với chủ đề khác nhau.
    Chunked similarity phải tìm ra đoạn khớp nhất (best_matching_chunk).
    """
    import numpy as np

    # Giả lập embedder trả về vector gần với claim nhất cho chunk 2
    def custom_encode(texts, normalize=True, batch_size=32):
        if isinstance(texts, str):
            if "attention mechanism" in texts.lower():
                return np.array([1.0, 0.0, 0.0], dtype=np.float32)
            return np.array([0.0, 1.0, 0.0], dtype=np.float32)
        res = []
        for t in texts:
            if "attention mechanism" in t.lower():
                res.append(np.array([1.0, 0.0, 0.0], dtype=np.float32))
            else:
                res.append(np.array([0.0, 1.0, 0.0], dtype=np.float32))
        return np.array(res)

    mock_embedder.encode = custom_encode
    checker = SimilarityChecker(embedder=mock_embedder, settings=test_settings)

    long_abstract = (
        "Deep learning architectures historically relied heavily on recurrent neural networks. "
        "These models suffer from sequential computation bottlenecks during backpropagation. "
        "In this work, we propose the Transformer which dispenses with recurrence entirely. "
        "The model relies solely on self-attention mechanisms to draw global dependencies. "
        "Experiments on WMT 2014 translation benchmarks demonstrate superior BLEU scores."
    )

    result = checker.compute_similarity_chunked(
        claim="Self-attention mechanisms allow drawing global input-output dependencies.",
        abstract=long_abstract,
        chunk_size=2,
    )

    assert result.is_applicable is True
    assert result.best_matching_chunk is not None
    assert "attention" in result.best_matching_chunk.lower()
    assert result.similarity_score > 0.5


# ═══════════════════════════════════════════════════════════════════════════════
# 5. Missing Abstract from Provider (Không được tự phán TYPE_3)
# ═══════════════════════════════════════════════════════════════════════════════

def test_missing_abstract_provider_does_not_trigger_type_3(test_settings, sample_reference, sample_verification_result):
    """
    Khi API (ví dụ CrossRef) không trả về abstract:
    Hệ thống KHÔNG được phán TYPE_3_CONTEXT.
    Nguồn tồn tại thật -> VERIFIED, với ghi chú rõ ràng về việc không có abstract để đối soát.
    """
    rule_engine = NeuroSymbolicRuleEngine(settings=test_settings)

    # SimilarityChecker trả về UNVERIFIABLE_NO_ABSTRACT
    sim_res = SimilarityResult(
        claim_text="Transformers improve machine translation results.",
        abstract_text="",
        similarity_score=0.0,
        verdict=VerificationStatus.UNVERIFIABLE,
        error_type=None,
        is_applicable=False,
        context_status="UNVERIFIABLE_NO_ABSTRACT",
    )

    decision_input = DecisionInput(
        reference=sample_reference,
        verification_result=sample_verification_result,
        similarity_result=sim_res,
        nli_result=None,
    )

    decision = rule_engine.evaluate(decision_input)
    # Tuyệt đối không phán SUSPICIOUS / TYPE_3
    assert decision.verdict == VerificationStatus.VERIFIED
    assert decision.error_type is None
    assert decision.rule_id == NeuroSymbolicRuleEngine.RULE_VERIFIED
    assert "tóm tắt (abstract)" in decision.primary_reason or "abstract" in decision.primary_reason


# ═══════════════════════════════════════════════════════════════════════════════
# 6. Missing Claim from Parser (Không được tự phán TYPE_3)
# ═══════════════════════════════════════════════════════════════════════════════

def test_missing_claim_does_not_trigger_type_3(test_settings, sample_reference, sample_verification_result):
    """Khi bài viết trích dẫn không có câu khẳng định (in-text citation trơ trọi) -> không phán TYPE_3."""
    rule_engine = NeuroSymbolicRuleEngine(settings=test_settings)

    sim_res = SimilarityResult(
        claim_text="",
        abstract_text="We propose the Transformer model.",
        similarity_score=0.0,
        verdict=VerificationStatus.UNVERIFIABLE,
        error_type=None,
        is_applicable=False,
        context_status="UNVERIFIABLE_NO_CLAIM",
    )

    decision_input = DecisionInput(
        reference=sample_reference,
        verification_result=sample_verification_result,
        similarity_result=sim_res,
        nli_result=None,
    )

    decision = rule_engine.evaluate(decision_input)
    assert decision.verdict == VerificationStatus.VERIFIED
    assert decision.error_type is None
    assert "câu khẳng định" in decision.primary_reason


# ═══════════════════════════════════════════════════════════════════════════════
# 7. Non-English Language Detection & Warning
# ═══════════════════════════════════════════════════════════════════════════════

def test_vietnamese_language_detection(mock_embedder, test_settings):
    """Phát hiện tiếng Việt và gán language_warning để cảnh báo người dùng."""
    import numpy as np
    mock_embedder.encode = lambda texts, **kw: np.array([0.5, 0.5, 0.5]) if isinstance(texts, str) else np.array([[0.5, 0.5, 0.5]] * len(texts))
    checker = SimilarityChecker(embedder=mock_embedder, settings=test_settings)

    res = checker.compute_similarity(
        claim="Mô hình Transformer loại bỏ hoàn toàn các lớp mạng tái hồi RNN.",
        abstract="Chúng tôi đề xuất kiến trúc Transformer chỉ dựa trên cơ chế tự chú ý.",
    )

    assert res.language_detected == "vi"
    assert res.language_warning is not None
    assert "tiếng Việt" in res.language_warning


# ═══════════════════════════════════════════════════════════════════════════════
# 8. Report Schema & API Response Field Consistency
# ═══════════════════════════════════════════════════════════════════════════════

def test_report_and_api_response_preserves_thresholds_and_nli(test_settings, sample_reference, sample_verification_result):
    """
    Kiểm tra luồng từ DecisionEngine -> DocumentVerificationReport -> transform_report_to_response:
    Các trường similarityThreshold, nliEntailmentProb, nliContradictionProb, contextStatus phải được truyền đầy đủ,
    không hardcode 0.50 hay bỏ sót.
    """
    engine = DecisionEngine(settings=test_settings)

    sim_res = SimilarityResult(
        claim_text="Attention improves sequence modeling.",
        abstract_text="Attention improves sequence modeling significantly.",
        similarity_score=0.88,
        verdict=VerificationStatus.VERIFIED,
        is_applicable=True,
        context_status="VERIFIED",
    )
    nli_res = NLIResult(
        label="entailment",
        entailment_prob=0.91,
        neutral_prob=0.07,
        contradiction_prob=0.02,
        is_supported=True,
    )

    in_text = InTextCitation(
        citation_id="CIT_1",
        marker="[1]",
        claim_sentence="Attention improves sequence modeling.",
        matched_ref_id="1",
    )

    decision_input = DecisionInput(
        reference=sample_reference,
        in_text_citations=[in_text],
        verification_result=sample_verification_result,
        similarity_result=sim_res,
        nli_result=nli_res,
    )

    cit_report = engine.process_citation(decision_input)
    assert cit_report.similarity_threshold == 0.45
    assert cit_report.similarity_high_threshold == 0.65
    assert cit_report.nli_entailment_prob == 0.91
    assert cit_report.nli_contradiction_prob == 0.02
    assert cit_report.context_status == "VERIFIED"

    doc_report = engine.aggregate_document_report(
        citations=[cit_report],
        filename="test.pdf",
    )

    api_resp = transform_report_to_response(
        doc_report=doc_report,
        filename="test.pdf",
        file_size_str="120 KB",
    )

    assert len(api_resp.citations) == 1
    cit_resp = api_resp.citations[0]
    assert cit_resp.similarityThreshold == 0.45
    assert cit_resp.similarityHighThreshold == 0.65
    assert cit_resp.nliEntailmentProb == 0.91
    assert cit_resp.nliContradictionProb == 0.02
    assert cit_resp.contextStatus == "VERIFIED"
