"""
Similarity Module — Pipeline tính Cosine Similarity giữa claim và abstract.

Tầng 3 của pipeline Neuro-Symbolic: sau khi Tầng 2 xác nhận nguồn tồn tại,
module này kiểm tra xem nội dung trích dẫn (claim) có thực sự liên quan
đến nội dung nguồn gốc (abstract) hay không.

Phát hiện lỗi Type 3: Trích dẫn sai ngữ cảnh.

Hỗ trợ:
- Cosine similarity toàn bộ abstract
- Chunked similarity cho abstract dài (lấy max score)
- Batch processing
"""

import re
from typing import List, Optional, Tuple

import numpy as np
from pydantic import BaseModel, Field

from backend.app.core.config import Settings, get_settings
from backend.app.core.constants import ErrorType, VerificationStatus
from backend.app.core.logging import get_logger
from backend.app.modules.neuro_checker.embedder import TextEmbedder

logger = get_logger(__name__)


# ─── Result Models ────────────────────────────────────────────────────────────


class SimilarityResult(BaseModel):
    """Kết quả tính cosine similarity cho một cặp (claim, abstract)."""

    claim_text: str = Field(..., description="Câu khẳng định từ thân bài")
    abstract_text: str = Field(..., description="Abstract từ nguồn gốc")
    similarity_score: float = Field(
        ..., description="Cosine similarity score (0.0 – 1.0)"
    )
    verdict: VerificationStatus = Field(
        ..., description="Phán định: VERIFIED / SUSPICIOUS"
    )
    error_type: Optional[ErrorType] = Field(
        default=None,
        description="TYPE_3 nếu nghi ngờ trích dẫn sai ngữ cảnh",
    )
    best_matching_chunk: Optional[str] = Field(
        default=None,
        description="Đoạn abstract gần nhất với claim",
    )
    chunk_scores: Optional[List[float]] = Field(
        default=None,
        description="Similarity scores cho từng chunk abstract",
    )


# ─── Sentence Splitting Helper ────────────────────────────────────────────────


def _split_into_sentences(text: str) -> List[str]:
    """
    Tách text thành danh sách câu.

    Sử dụng regex đơn giản: tách theo dấu chấm, chấm hỏi, chấm than
    theo sau bởi khoảng trắng hoặc cuối chuỗi.
    """
    if not text:
        return []

    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    return [s.strip() for s in sentences if s.strip() and len(s.strip()) > 10]


def _chunk_sentences(sentences: List[str], chunk_size: int = 3) -> List[str]:
    """
    Gom câu thành chunks, mỗi chunk gồm ``chunk_size`` câu liên tiếp.

    Chunking giúp giữ ngữ cảnh cục bộ khi abstract dài.
    Sử dụng sliding window với overlap = 1 câu.
    """
    if not sentences:
        return []

    if len(sentences) <= chunk_size:
        return [" ".join(sentences)]

    chunks = []
    step = max(1, chunk_size - 1)  # Overlap 1 sentence
    for i in range(0, len(sentences), step):
        chunk = " ".join(sentences[i : i + chunk_size])
        if chunk:
            chunks.append(chunk)

    return chunks


# ─── SimilarityChecker ────────────────────────────────────────────────────────


class SimilarityChecker:
    """
    Tính Cosine Similarity giữa claim sentence và abstract.

    Sử dụng:
        checker = SimilarityChecker()
        result = checker.compute_similarity(
            claim="Attention mechanism was first proposed for NLP tasks",
            abstract="We propose a new architecture, the Transformer, based solely on attention mechanisms..."
        )
        print(result.similarity_score)  # 0.67
        print(result.verdict)           # VERIFIED
    """

    def __init__(
        self,
        embedder: Optional[TextEmbedder] = None,
        settings: Optional[Settings] = None,
    ) -> None:
        self._embedder = embedder or TextEmbedder()
        self._settings = settings or get_settings()
        self._threshold_low = self._settings.SIMILARITY_THRESHOLD
        self._threshold_high = self._settings.SIMILARITY_HIGH_THRESHOLD

        logger.info(
            "SimilarityChecker initialized | low=%.2f | high=%.2f",
            self._threshold_low,
            self._threshold_high,
        )

    # ─── Core Computation ─────────────────────────────────────────────

    @staticmethod
    def _cosine_similarity(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
        """
        Tính Cosine Similarity giữa 2 vectors.

        Nếu vectors đã normalized (L2 norm = 1), cosine sim = dot product.
        """
        # Nếu đã normalized, chỉ cần dot product
        dot = np.dot(vec_a, vec_b)

        # Clamp to [-1, 1] để tránh floating point issues
        return float(np.clip(dot, -1.0, 1.0))

    def _classify_score(
        self, score: float
    ) -> Tuple[VerificationStatus, Optional[ErrorType]]:
        """
        Phân loại score thành verdict:
        - score >= threshold_high → VERIFIED (xanh)
        - threshold_low <= score < threshold_high → SUSPICIOUS (vàng nhạt)
        - score < threshold_low → SUSPICIOUS + TYPE_3 (vàng đậm)
        """
        if score >= self._threshold_high:
            return VerificationStatus.VERIFIED, None

        if score >= self._threshold_low:
            return VerificationStatus.SUSPICIOUS, None

        return VerificationStatus.SUSPICIOUS, ErrorType.TYPE_3_CONTEXT

    # ─── Public Methods ───────────────────────────────────────────────

    def compute_similarity(
        self, claim: str, abstract: str
    ) -> SimilarityResult:
        """
        Tính cosine similarity giữa claim và abstract.

        Encode cả claim và abstract thành vectors, tính cosine similarity,
        rồi phân loại theo ngưỡng.

        Args:
            claim: Câu khẳng định chứa trích dẫn (từ thân bài).
            abstract: Abstract từ nguồn gốc (từ API).

        Returns:
            SimilarityResult với score và verdict.
        """
        if not claim or not abstract:
            logger.warning("Empty claim or abstract, returning score=0")
            return SimilarityResult(
                claim_text=claim or "",
                abstract_text=abstract or "",
                similarity_score=0.0,
                verdict=VerificationStatus.SUSPICIOUS,
                error_type=ErrorType.TYPE_3_CONTEXT,
            )

        # Encode
        claim_vec = self._embedder.encode(claim, normalize=True)
        abstract_vec = self._embedder.encode(abstract, normalize=True)

        # Cosine similarity
        score = self._cosine_similarity(claim_vec, abstract_vec)
        verdict, error_type = self._classify_score(score)

        logger.debug(
            "Similarity: %.4f | verdict=%s | claim='%s…'",
            score,
            verdict.value,
            claim[:50],
        )

        return SimilarityResult(
            claim_text=claim,
            abstract_text=abstract,
            similarity_score=round(score, 4),
            verdict=verdict,
            error_type=error_type,
        )

    def compute_similarity_chunked(
        self,
        claim: str,
        abstract: str,
        chunk_size: int = 3,
    ) -> SimilarityResult:
        """
        Cosine similarity với chunked abstract.

        Cho abstract dài: chia thành chunks (theo câu),
        tính similarity với mỗi chunk, lấy max score.

        Giúp handle trường hợp claim chỉ liên quan đến
        một phần cụ thể của abstract.

        Args:
            claim: Câu khẳng định.
            abstract: Abstract (có thể dài).
            chunk_size: Số câu mỗi chunk.

        Returns:
            SimilarityResult với max score và best matching chunk.
        """
        if not claim or not abstract:
            return SimilarityResult(
                claim_text=claim or "",
                abstract_text=abstract or "",
                similarity_score=0.0,
                verdict=VerificationStatus.SUSPICIOUS,
                error_type=ErrorType.TYPE_3_CONTEXT,
            )

        # Tách abstract thành chunks
        sentences = _split_into_sentences(abstract)

        if len(sentences) <= chunk_size:
            # Abstract ngắn → không cần chunk, dùng full similarity
            result = self.compute_similarity(claim, abstract)
            result.best_matching_chunk = abstract
            result.chunk_scores = [result.similarity_score]
            return result

        chunks = _chunk_sentences(sentences, chunk_size)
        if not chunks:
            return self.compute_similarity(claim, abstract)

        # Encode claim
        claim_vec = self._embedder.encode(claim, normalize=True)

        # Encode tất cả chunks cùng lúc (batch)
        chunk_vecs = self._embedder.encode(chunks, normalize=True)

        # Tính similarity cho mỗi chunk
        scores = []
        for chunk_vec in chunk_vecs:
            score = self._cosine_similarity(claim_vec, chunk_vec)
            scores.append(round(score, 4))

        # Lấy max score
        max_score = max(scores)
        max_idx = scores.index(max_score)
        best_chunk = chunks[max_idx]

        verdict, error_type = self._classify_score(max_score)

        logger.debug(
            "Chunked similarity: max=%.4f (chunk %d/%d) | verdict=%s",
            max_score,
            max_idx + 1,
            len(chunks),
            verdict.value,
        )

        return SimilarityResult(
            claim_text=claim,
            abstract_text=abstract,
            similarity_score=max_score,
            verdict=verdict,
            error_type=error_type,
            best_matching_chunk=best_chunk,
            chunk_scores=scores,
        )

    def batch_check(
        self,
        pairs: List[Tuple[str, str]],
        use_chunked: bool = True,
        chunk_size: int = 3,
    ) -> List[SimilarityResult]:
        """
        Batch process nhiều cặp (claim, abstract).

        Args:
            pairs: List of (claim, abstract) tuples.
            use_chunked: Sử dụng chunked similarity cho abstract dài.
            chunk_size: Số câu mỗi chunk.

        Returns:
            List of SimilarityResult.
        """
        logger.info("Batch checking %d claim-abstract pairs", len(pairs))
        results = []

        for claim, abstract in pairs:
            if use_chunked:
                result = self.compute_similarity_chunked(
                    claim, abstract, chunk_size
                )
            else:
                result = self.compute_similarity(claim, abstract)
            results.append(result)

        # Log statistics
        scores = [r.similarity_score for r in results]
        if scores:
            logger.info(
                "Batch complete | mean=%.3f | min=%.3f | max=%.3f",
                sum(scores) / len(scores),
                min(scores),
                max(scores),
            )

        return results
