"""
Unit tests cho Tầng 3 — Neuro Similarity Checker.

Tests cover:
- TextEmbedder encoding
- SimilarityChecker cosine similarity
- Chunked similarity
- Threshold classification
- NLI Checker
- Batch processing

Lưu ý: Tests này require sentence-transformers model.
Model sẽ được tải lần đầu chạy test (~80MB).
"""

from typing import List
from unittest.mock import MagicMock, patch

import numpy as np
import pytest

from backend.app.core.config import Settings
from backend.app.core.constants import ErrorType, VerificationStatus


# ═══════════════════════════════════════════════════════════════════════════════
# Fixtures
# ═══════════════════════════════════════════════════════════════════════════════


@pytest.fixture
def test_settings():
    """Settings cho testing."""
    return Settings(
        SQLITE_CACHE_DB_PATH="data/test_neuro_cache.db",
        EMBEDDING_MODEL_NAME="sentence-transformers/all-MiniLM-L6-v2",
        SIMILARITY_THRESHOLD=0.45,
        SIMILARITY_HIGH_THRESHOLD=0.65,
        NLI_ENABLED=False,  # Disable NLI cho unit tests mặc định
    )


@pytest.fixture
def mock_embedder():
    """Mock TextEmbedder để tránh load model thật trong unit tests."""
    from backend.app.modules.neuro_checker.embedder import TextEmbedder

    embedder = MagicMock(spec=TextEmbedder)

    def mock_encode(texts, normalize=True, batch_size=32):
        """Generate deterministic mock embeddings."""
        if isinstance(texts, str):
            # Single text → return 1D array
            np.random.seed(hash(texts) % (2**31))
            vec = np.random.randn(384).astype(np.float32)
            if normalize:
                vec = vec / np.linalg.norm(vec)
            return vec
        else:
            # List of texts → return 2D array
            vecs = []
            for t in texts:
                np.random.seed(hash(t) % (2**31))
                vec = np.random.randn(384).astype(np.float32)
                if normalize:
                    vec = vec / np.linalg.norm(vec)
                vecs.append(vec)
            return np.array(vecs)

    embedder.encode = mock_encode
    embedder.embedding_dim = 384
    return embedder


@pytest.fixture
def similarity_checker(mock_embedder, test_settings):
    """SimilarityChecker với mock embedder."""
    from backend.app.modules.neuro_checker.similarity import SimilarityChecker

    return SimilarityChecker(embedder=mock_embedder, settings=test_settings)


# ═══════════════════════════════════════════════════════════════════════════════
# TextEmbedder Tests (with mocked model)
# ═══════════════════════════════════════════════════════════════════════════════


class TestTextEmbedder:
    """Tests cho TextEmbedder (chủ yếu test interface, không load model thật)."""

    def test_encode_single_text(self, mock_embedder):
        """Encode single text → vector 1D shape (384,)."""
        vec = mock_embedder.encode("Hello world")
        assert vec.shape == (384,)
        assert isinstance(vec, np.ndarray)

    def test_encode_multiple_texts(self, mock_embedder):
        """Encode list of texts → 2D array shape (n, 384)."""
        vecs = mock_embedder.encode(["Text 1", "Text 2", "Text 3"])
        assert vecs.shape == (3, 384)

    def test_encode_normalized(self, mock_embedder):
        """Normalized vectors phải có L2 norm ≈ 1."""
        vec = mock_embedder.encode("Test text", normalize=True)
        norm = np.linalg.norm(vec)
        assert abs(norm - 1.0) < 0.01

    def test_encode_deterministic(self, mock_embedder):
        """Cùng text → cùng vector."""
        vec1 = mock_embedder.encode("Same text")
        vec2 = mock_embedder.encode("Same text")
        np.testing.assert_array_almost_equal(vec1, vec2)

    def test_encode_different_texts_different_vectors(self, mock_embedder):
        """Text khác → vector khác."""
        vec1 = mock_embedder.encode("Text A")
        vec2 = mock_embedder.encode("Text B")
        # Vectors should not be identical
        assert not np.allclose(vec1, vec2)


# ═══════════════════════════════════════════════════════════════════════════════
# SimilarityChecker Tests
# ═══════════════════════════════════════════════════════════════════════════════


class TestSimilarityChecker:
    """Tests cho Cosine Similarity pipeline."""

    def test_cosine_similarity_identical(self):
        """Vectors giống hệt → cosine sim = 1.0."""
        from backend.app.modules.neuro_checker.similarity import SimilarityChecker

        vec = np.array([1.0, 0.0, 0.0])
        score = SimilarityChecker._cosine_similarity(vec, vec)
        assert abs(score - 1.0) < 0.001

    def test_cosine_similarity_orthogonal(self):
        """Vectors vuông góc → cosine sim = 0.0."""
        from backend.app.modules.neuro_checker.similarity import SimilarityChecker

        vec_a = np.array([1.0, 0.0, 0.0])
        vec_b = np.array([0.0, 1.0, 0.0])
        score = SimilarityChecker._cosine_similarity(vec_a, vec_b)
        assert abs(score) < 0.001

    def test_cosine_similarity_opposite(self):
        """Vectors ngược hướng → cosine sim = -1.0."""
        from backend.app.modules.neuro_checker.similarity import SimilarityChecker

        vec_a = np.array([1.0, 0.0, 0.0])
        vec_b = np.array([-1.0, 0.0, 0.0])
        score = SimilarityChecker._cosine_similarity(vec_a, vec_b)
        assert abs(score - (-1.0)) < 0.001

    def test_compute_similarity_returns_result(self, similarity_checker):
        """compute_similarity phải trả về SimilarityResult đầy đủ."""
        result = similarity_checker.compute_similarity(
            claim="Attention mechanisms improve translation quality",
            abstract="The Transformer model uses attention to improve translation",
        )

        assert result.claim_text != ""
        assert result.abstract_text != ""
        # Mock embeddings are random → cosine can be negative
        assert -1.0 <= result.similarity_score <= 1.0
        assert result.verdict in (
            VerificationStatus.VERIFIED,
            VerificationStatus.SUSPICIOUS,
        )

    def test_compute_similarity_empty_input(self, similarity_checker):
        """Empty claim → score = 0, UNVERIFIABLE, no false Type 3."""
        result = similarity_checker.compute_similarity("", "Some abstract")

        assert result.similarity_score == 0.0
        assert result.verdict == VerificationStatus.UNVERIFIABLE
        assert result.error_type is None
        assert result.is_applicable is False
        assert result.context_status == "UNVERIFIABLE_NO_CLAIM"

    def test_compute_similarity_empty_abstract(self, similarity_checker):
        """Empty abstract → score = 0, UNVERIFIABLE, no false Type 3."""
        result = similarity_checker.compute_similarity("Some claim", "")

        assert result.similarity_score == 0.0
        assert result.verdict == VerificationStatus.UNVERIFIABLE
        assert result.error_type is None
        assert result.is_applicable is False
        assert result.context_status == "UNVERIFIABLE_NO_ABSTRACT"

    def test_language_detection(self, similarity_checker):
        """Kiểm tra nhận diện ngôn ngữ tiếng Việt và tiếng Anh."""
        res_vi = similarity_checker.compute_similarity(
            "Cơ chế self-attention giúp mô hình hội tụ tốt hơn",
            "Mô hình Transformer sử dụng kiến trúc chú ý đa đầu",
        )
        assert res_vi.language_detected == "vi"
        assert res_vi.language_warning is not None
        assert "tiếng Việt" in res_vi.language_warning

        res_en = similarity_checker.compute_similarity(
            "Self-attention mechanism improves convergence",
            "The Transformer architecture uses multi-head attention",
        )
        assert res_en.language_detected == "en"
        assert res_en.language_warning is None

    def test_threshold_classification_high(self, similarity_checker):
        """Score >= threshold_high → VERIFIED."""
        verdict, error_type = similarity_checker._classify_score(0.70)
        assert verdict == VerificationStatus.VERIFIED
        assert error_type is None

    def test_threshold_classification_mid(self, similarity_checker):
        """threshold_low <= score < threshold_high → SUSPICIOUS (no error type)."""
        verdict, error_type = similarity_checker._classify_score(0.50)
        assert verdict == VerificationStatus.SUSPICIOUS
        assert error_type is None

    def test_threshold_classification_low(self, similarity_checker):
        """Score < threshold_low → SUSPICIOUS + TYPE_3."""
        verdict, error_type = similarity_checker._classify_score(0.30)
        assert verdict == VerificationStatus.SUSPICIOUS
        assert error_type == ErrorType.TYPE_3_CONTEXT


# ═══════════════════════════════════════════════════════════════════════════════
# Chunked Similarity Tests
# ═══════════════════════════════════════════════════════════════════════════════


class TestChunkedSimilarity:
    """Tests cho chunked similarity với abstract dài."""

    def test_sentence_splitting(self):
        """Tách text thành câu."""
        from backend.app.modules.neuro_checker.similarity import _split_into_sentences

        text = "This is sentence one. This is sentence two. And this is three."
        sentences = _split_into_sentences(text)
        assert len(sentences) == 3

    def test_sentence_splitting_empty(self):
        """Empty text → empty list."""
        from backend.app.modules.neuro_checker.similarity import _split_into_sentences

        assert _split_into_sentences("") == []

    def test_chunk_sentences(self):
        """Gom câu thành chunks."""
        from backend.app.modules.neuro_checker.similarity import _chunk_sentences

        sentences = ["Sent 1.", "Sent 2.", "Sent 3.", "Sent 4.", "Sent 5."]
        chunks = _chunk_sentences(sentences, chunk_size=3)

        assert len(chunks) >= 2
        assert "Sent 1" in chunks[0]

    def test_chunked_similarity_short_abstract(self, similarity_checker):
        """Abstract ngắn → không chunk, dùng full similarity."""
        result = similarity_checker.compute_similarity_chunked(
            claim="Test claim",
            abstract="Short abstract here.",
            chunk_size=3,
        )

        # Mock embeddings are random → cosine can be negative
        assert -1.0 <= result.similarity_score <= 1.0
        assert result.best_matching_chunk is not None

    def test_chunked_similarity_long_abstract(self, similarity_checker):
        """Abstract dài → chia chunks, lấy max score."""
        long_abstract = ". ".join(
            [f"This is sentence number {i} about different topics" for i in range(10)]
        )

        result = similarity_checker.compute_similarity_chunked(
            claim="Test claim about topics",
            abstract=long_abstract,
            chunk_size=3,
        )

        # Mock embeddings are random → cosine can be negative
        assert -1.0 <= result.similarity_score <= 1.0
        assert result.chunk_scores is not None
        assert len(result.chunk_scores) > 1

    def test_chunked_similarity_empty_abstract(self, similarity_checker):
        """Empty abstract → score = 0, UNVERIFIABLE."""
        result = similarity_checker.compute_similarity_chunked(
            claim="Some claim", abstract=""
        )
        assert result.similarity_score == 0.0
        assert result.verdict == VerificationStatus.UNVERIFIABLE
        assert result.is_applicable is False
        assert result.error_type is None


# ═══════════════════════════════════════════════════════════════════════════════
# Batch Processing Tests
# ═══════════════════════════════════════════════════════════════════════════════


class TestBatchProcessing:
    """Tests cho batch processing."""

    def test_batch_check(self, similarity_checker):
        """Batch check nhiều cặp."""
        pairs = [
            ("Claim 1 about AI", "Abstract about artificial intelligence"),
            ("Claim 2 about biology", "Abstract about molecular biology"),
            ("Claim 3 about math", "Abstract about mathematical proofs"),
        ]

        results = similarity_checker.batch_check(pairs, use_chunked=False)
        assert len(results) == 3
        for r in results:
            # Cosine similarity range: [-1, 1] (mock embeddings can produce negative)
            assert -1.0 <= r.similarity_score <= 1.0

    def test_batch_check_empty(self, similarity_checker):
        """Batch check empty list → empty results."""
        results = similarity_checker.batch_check([])
        assert results == []


# ═══════════════════════════════════════════════════════════════════════════════
# NLI Checker Tests
# ═══════════════════════════════════════════════════════════════════════════════


class TestNLIChecker:
    """Tests cho NLI Checker (disabled mode)."""

    def test_nli_disabled_returns_neutral(self, test_settings):
        """NLI disabled → trả về neutral mặc định."""
        from backend.app.modules.neuro_checker.nli_checker import NLIChecker

        NLIChecker.reset_instance()
        checker = NLIChecker(test_settings)

        result = checker.check_entailment(
            premise="Some abstract text",
            hypothesis="Some claim",
        )

        assert result.label == "neutral"
        assert result.is_supported is False
        assert abs(result.entailment_prob - 0.33) < 0.01

        NLIChecker.reset_instance()

    def test_nli_is_available(self, test_settings):
        """is_available phản ánh NLI_ENABLED setting."""
        from backend.app.modules.neuro_checker.nli_checker import NLIChecker

        NLIChecker.reset_instance()

        test_settings.NLI_ENABLED = False
        checker = NLIChecker(test_settings)
        assert checker.is_available is False

        NLIChecker.reset_instance()


# ═══════════════════════════════════════════════════════════════════════════════
# Integration-style Tests (with real model — optional, slow)
# ═══════════════════════════════════════════════════════════════════════════════


@pytest.mark.slow
class TestIntegrationWithRealModel:
    """
    Integration tests sử dụng model thật.

    Đánh dấu @pytest.mark.slow — chỉ chạy khi:
        pytest -m slow backend/tests/test_neuro.py

    Lần chạy đầu sẽ tải model (~80MB).
    """

    @pytest.fixture(scope="class")
    def real_embedder(self):
        from backend.app.modules.neuro_checker.embedder import TextEmbedder

        TextEmbedder.reset_instance()
        embedder = TextEmbedder()
        yield embedder
        TextEmbedder.reset_instance()

    @pytest.fixture(scope="class")
    def real_checker(self, real_embedder):
        from backend.app.modules.neuro_checker.similarity import SimilarityChecker

        return SimilarityChecker(embedder=real_embedder)

    def test_related_claim_abstract_high_score(self, real_checker):
        """Claim liên quan → score cao."""
        result = real_checker.compute_similarity(
            claim="The Transformer model relies entirely on self-attention mechanisms",
            abstract=(
                "We propose a new simple network architecture, the Transformer, "
                "based solely on attention mechanisms, dispensing with recurrence "
                "and convolutions entirely."
            ),
        )
        assert result.similarity_score > 0.4

    def test_unrelated_claim_abstract_low_score(self, real_checker):
        """Claim không liên quan → score thấp."""
        result = real_checker.compute_similarity(
            claim="The global economy is expected to grow by 3% next year",
            abstract=(
                "We propose a new simple network architecture, the Transformer, "
                "based solely on attention mechanisms."
            ),
        )
        assert result.similarity_score < 0.3

    def test_chunked_vs_full_on_long_abstract(self, real_checker):
        """Chunked similarity phải >= full similarity cho long abstract."""
        claim = "Transfer learning from large pretrained models is effective"
        abstract = (
            "Natural language processing has seen remarkable advances. "
            "Computer vision models have also improved significantly. "
            "Transfer learning from large pretrained models has proven "
            "extremely effective for downstream tasks. "
            "We demonstrate state-of-the-art results on several benchmarks. "
            "Our experiments show consistent improvements across domains."
        )

        full_result = real_checker.compute_similarity(claim, abstract)
        chunked_result = real_checker.compute_similarity_chunked(
            claim, abstract, chunk_size=2
        )

        # Chunked max score should be >= full score (or close)
        assert chunked_result.similarity_score >= full_result.similarity_score - 0.05
