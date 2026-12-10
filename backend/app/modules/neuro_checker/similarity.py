"""
Similarity Module — Pipeline tính Cosine Similarity giữa claim và abstract.

Tầng 3 của pipeline Neuro-Symbolic: sau khi Tầng 2 xác nhận nguồn tồn tại,
module này kiểm tra xem nội dung trích dẫn (claim) có thực sự liên quan
đến nội dung nguồn gốc (abstract) hay không.

Phát hiện lỗi Type 3: Trích dẫn sai ngữ cảnh.

Hỗ trợ:
- Cosine similarity toàn bộ abstract
- Chunked similarity cho abstract dài (lấy max score)
- Tự động nhận diện Tiếng Việt / đa ngôn ngữ và định tuyến sang
  Multilingual Sentence-BERT (`paraphrase-multilingual-MiniLM-L12-v2`)
  hỗ trợ đối sánh đơn ngữ (Việt - Việt) và xuyên ngôn ngữ (Việt - Anh)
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


# ─── Language Detection Helper ────────────────────────────────────────────────

VIETNAMESE_DIACRITICS = set(
    "àáảãạâầấẩẫậăằắẳẵặèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ"
    "ÀÁẢÃẠÂẦẤẨẪẬĂẰẮẲẴẶÈÉẺẼẸÊỀẾỂỄỆÌÍỈĨỊÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢÙÚỦŨỤƯỪỨỬỮỰỲÝỶỸỴĐ"
)


def _detect_language(text: str) -> Tuple[str, Optional[str]]:
    """
    Phát hiện ngôn ngữ của văn bản (tiếng Việt, đa ngôn ngữ phi Latinh, hoặc tiếng Anh)
    để kích hoạt định tuyến sang mô hình Multilingual Sentence-BERT và ghi nhận thông tin.
    """
    if not text:
        return "en", None

    # Kiểm tra ký tự tiếng Việt
    if any(c in VIETNAMESE_DIACRITICS for c in text):
        return "vi", (
            "Phát hiện văn bản chứa tiếng Việt. Hệ thống tự động định tuyến sang mô hình "
            "Multilingual Sentence-BERT (paraphrase-multilingual-MiniLM-L12-v2) để đối sánh "
            "ngữ nghĩa tiếng Việt và xuyên ngôn ngữ Việt - Anh."
        )

    # Kiểm tra ký tự phi Latinh (CJK, Cyrillic, Arabic...)
    non_ascii_count = sum(1 for c in text if ord(c) > 127)
    if non_ascii_count / max(1, len(text)) > 0.15:
        return "other", (
            "Phát hiện văn bản chứa nhiều ký tự phi Latinh. Hệ thống tự động kích hoạt "
            "Multilingual Sentence-BERT để đánh giá độ tương đồng ngữ nghĩa đa ngôn ngữ."
        )

    return "en", None


# ─── Result Models ────────────────────────────────────────────────────────────


class SimilarityResult(BaseModel):
    """Kết quả tính cosine similarity cho một cặp (claim, abstract)."""

    claim_text: str = Field(..., description="Câu khẳng định từ thân bài")
    abstract_text: str = Field(..., description="Abstract từ nguồn gốc")
    similarity_score: float = Field(
        ..., description="Cosine similarity score (0.0 – 1.0)"
    )
    verdict: VerificationStatus = Field(
        ..., description="Phán định: VERIFIED / SUSPICIOUS / UNVERIFIABLE"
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
    context_status: str = Field(
        default="NOT_APPLICABLE",
        description="Trạng thái kiểm tra ngữ cảnh (SUPPORTED, TOPIC_RELEVANT, TOPIC_DIVERGENT, UNVERIFIABLE_NO_ABSTRACT, UNVERIFIABLE_NO_CLAIM)",
    )
    is_applicable: bool = Field(
        default=True,
        description="False nếu thiếu claim hoặc abstract để kiểm tra",
    )
    language_detected: Optional[str] = Field(
        default="en",
        description="Ngôn ngữ nhận diện được (en, vi, other)",
    )
    language_warning: Optional[str] = Field(
        default=None,
        description="Thông báo định tuyến đa ngôn ngữ hoặc cảnh báo ngôn ngữ cho claim/abstract",
    )
    multilingual_routed: bool = Field(
        default=False,
        description="True nếu đã định tuyến qua Multilingual Sentence-BERT (paraphrase-multilingual-MiniLM-L12-v2)",
    )


# ─── Sentence Splitting Helper ────────────────────────────────────────────────


def _split_into_sentences(text: str) -> List[str]:
    """
    Tách text thành danh sách câu, bảo vệ các từ viết tắt học thuật thông dụng
    trong cả tiếng Anh và tiếng Việt.
    """
    if not text:
        return []

    # Bảo vệ abbreviations phổ biến (Tiếng Anh & Tiếng Việt học thuật)
    protected = text.strip()
    abbrevs = [
        "et al.", "e.g.", "i.e.", "Fig.", "fig.", "Dr.", "Prof.", "vs.", "Vol.", "No.", "al.",
        "cs.", "tr.", "TS.", "PGS.", "GS.", "ThS.", "CN.", "KS.", "Tp.", "TP.", "ĐH.",
    ]
    for ab in abbrevs:
        protected = re.sub(r"\b" + re.escape(ab), ab.replace(".", "<DOT>"), protected)

    raw_sentences = re.split(
        r"(?<=[.!?])\s+(?=[A-Z\u00C0-\u024F\u1E00-\u1EFF0-9\"'(\[])",
        protected,
    )
    if len(raw_sentences) <= 1:
        raw_sentences = re.split(r"(?<=[.!?])\s+", protected)

    sentences = []
    for s in raw_sentences:
        clean = s.replace("<DOT>", ".").strip()
        if clean and len(clean) > 10:
            sentences.append(clean)
    return sentences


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

    Hỗ trợ tự động chuyển đổi sang Multilingual Sentence-BERT khi phát hiện
    câu khẳng định (claim) hoặc tóm tắt (abstract) bằng Tiếng Việt / đa ngôn ngữ.
    """

    def __init__(
        self,
        embedder: Optional[TextEmbedder] = None,
        settings: Optional[Settings] = None,
    ) -> None:
        self._embedder = embedder or TextEmbedder()
        self._settings = settings or get_settings()
        self._threshold_low = self._settings.SIMILARITY_THRESHOLD
        self._multilingual_threshold_low = getattr(
            self._settings, "MULTILINGUAL_SIMILARITY_THRESHOLD", 0.42
        )
        self._threshold_high = self._settings.SIMILARITY_HIGH_THRESHOLD
        self._multilingual_auto_routing = getattr(
            self._settings, "MULTILINGUAL_AUTO_ROUTING", True
        )

        logger.info(
            "SimilarityChecker initialized | low=%.2f | multi_low=%.2f | high=%.2f | multilingual_routing=%s",
            self._threshold_low,
            self._multilingual_threshold_low,
            self._threshold_high,
            self._multilingual_auto_routing,
        )

    def get_threshold_low_for_language(self, language: str = "en") -> float:
        """Return configured low similarity threshold for the detected language."""
        if (language or "en").lower() != "en":
            return self._multilingual_threshold_low
        return self._threshold_low

    # ─── Core Computation ─────────────────────────────────────────────

    def _encode_texts(
        self,
        texts,
        normalize: bool = True,
        multilingual: bool = False,
    ):
        """
        Gọi embedder.encode với cờ `multilingual` nếu cần.
        Tương thích ngược với các mock embedder trong unit tests không khai báo tham số `multilingual`.
        """
        if multilingual:
            try:
                return self._embedder.encode(
                    texts, normalize=normalize, multilingual=True
                )
            except TypeError:
                return self._embedder.encode(texts, normalize=normalize)
        return self._embedder.encode(texts, normalize=normalize)

    @staticmethod
    def _cosine_similarity(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
        """
        Tính Cosine Similarity giữa 2 vectors.

        Nếu vectors đã normalized (L2 norm = 1), cosine sim = dot product.
        """
        dot = np.dot(vec_a, vec_b)
        return float(np.clip(dot, -1.0, 1.0))

    def _effective_high_threshold(
        self, low: float, threshold_high: Optional[float] = None
    ) -> float:
        base_high = self._threshold_high if threshold_high is None else threshold_high
        return max(base_high, min(0.98, round(low + 0.10, 2)))

    def _classify_score(
        self,
        score: float,
        threshold_low: Optional[float] = None,
        threshold_high: Optional[float] = None,
    ) -> Tuple[VerificationStatus, Optional[ErrorType]]:
        """
        Phân loại score thành verdict:
        - score >= effective_high → VERIFIED (xanh)
        - low <= score < effective_high → SUSPICIOUS (vàng nhạt)
        - score < low → SUSPICIOUS + TYPE_3 (vàng đậm)
        """
        low = self._threshold_low if threshold_low is None else threshold_low
        high = self._effective_high_threshold(low, threshold_high=threshold_high)
        if score >= high:
            return VerificationStatus.VERIFIED, None

        if score >= low:
            return VerificationStatus.SUSPICIOUS, None

        return VerificationStatus.SUSPICIOUS, ErrorType.TYPE_3_CONTEXT

    # ─── Public Methods ───────────────────────────────────────────────

    def compute_similarity(
        self,
        claim: str,
        abstract: str,
        threshold_low: Optional[float] = None,
        threshold_high: Optional[float] = None,
    ) -> SimilarityResult:
        """
        Tính cosine similarity giữa claim và abstract.

        Encode cả claim và abstract thành vectors (tự động định tuyến sang
        Multilingual Sentence-BERT nếu phát hiện Tiếng Việt / đa ngôn ngữ),
        tính cosine similarity, rồi phân loại theo ngưỡng.
        """
        claim_str = (claim or "").strip()
        abstract_str = (abstract or "").strip()

        if not claim_str:
            logger.warning("Empty claim text provided, returning UNVERIFIABLE without Type 3 accusation")
            return SimilarityResult(
                claim_text="",
                abstract_text=abstract_str,
                similarity_score=0.0,
                verdict=VerificationStatus.UNVERIFIABLE,
                error_type=None,
                context_status="UNVERIFIABLE_NO_CLAIM",
                is_applicable=False,
            )

        if not abstract_str:
            logger.warning("Empty abstract provided, returning UNVERIFIABLE without Type 3 accusation")
            return SimilarityResult(
                claim_text=claim_str,
                abstract_text="",
                similarity_score=0.0,
                verdict=VerificationStatus.UNVERIFIABLE,
                error_type=None,
                context_status="UNVERIFIABLE_NO_ABSTRACT",
                is_applicable=False,
            )

        # Detect language
        lang_claim, warn_claim = _detect_language(claim_str)
        lang_abs, warn_abs = _detect_language(abstract_str)
        lang_warning = warn_claim or warn_abs
        detected_lang = lang_claim if lang_claim != "en" else lang_abs
        use_multilingual = bool(
            detected_lang != "en" and self._multilingual_auto_routing
        )

        # Encode (cả claim và abstract đều dùng chung không gian vector đa ngôn ngữ khi use_multilingual=True)
        claim_vec = self._encode_texts(
            claim_str, normalize=True, multilingual=use_multilingual
        )
        abstract_vec = self._encode_texts(
            abstract_str, normalize=True, multilingual=use_multilingual
        )

        # Cosine similarity
        score = self._cosine_similarity(claim_vec, abstract_vec)
        low_thr = (
            threshold_low
            if threshold_low is not None
            else self.get_threshold_low_for_language(detected_lang)
        )
        verdict, error_type = self._classify_score(
            score, threshold_low=low_thr, threshold_high=threshold_high
        )

        context_status = "TOPIC_RELEVANT" if score >= low_thr else "TOPIC_DIVERGENT"

        logger.debug(
            "Similarity: %.4f | verdict=%s | status=%s | lang=%s | multilingual=%s | claim='%s…'",
            score,
            verdict.value,
            context_status,
            detected_lang,
            use_multilingual,
            claim_str[:50],
        )

        return SimilarityResult(
            claim_text=claim_str,
            abstract_text=abstract_str,
            similarity_score=round(score, 4),
            verdict=verdict,
            error_type=error_type,
            best_matching_chunk=abstract_str,
            chunk_scores=[round(score, 4)],
            context_status=context_status,
            is_applicable=True,
            language_detected=detected_lang,
            language_warning=lang_warning,
            multilingual_routed=use_multilingual,
        )

    def compute_similarity_chunked(
        self,
        claim: str,
        abstract: str,
        chunk_size: int = 3,
        threshold_low: Optional[float] = None,
        threshold_high: Optional[float] = None,
    ) -> SimilarityResult:
        """
        Cosine similarity với chunked abstract.

        Cho abstract dài: chia thành chunks (theo câu),
        tính similarity với mỗi chunk, lấy max score và trích xuất best_matching_chunk.
        """
        claim_str = (claim or "").strip()
        abstract_str = (abstract or "").strip()

        if not claim_str or not abstract_str:
            return self.compute_similarity(
                claim_str, abstract_str, threshold_low=threshold_low, threshold_high=threshold_high
            )

        sentences = _split_into_sentences(abstract_str)
        if len(sentences) <= chunk_size:
            result = self.compute_similarity(
                claim_str, abstract_str, threshold_low=threshold_low, threshold_high=threshold_high
            )
            result.best_matching_chunk = abstract_str
            result.chunk_scores = [result.similarity_score]
            return result

        chunks = _chunk_sentences(sentences, chunk_size)
        if not chunks:
            return self.compute_similarity(
                claim_str, abstract_str, threshold_low=threshold_low, threshold_high=threshold_high
            )

        # Detect language
        lang_claim, warn_claim = _detect_language(claim_str)
        lang_abs, warn_abs = _detect_language(abstract_str)
        lang_warning = warn_claim or warn_abs
        detected_lang = lang_claim if lang_claim != "en" else lang_abs
        use_multilingual = bool(
            detected_lang != "en" and self._multilingual_auto_routing
        )

        # Encode claim
        claim_vec = self._encode_texts(
            claim_str, normalize=True, multilingual=use_multilingual
        )

        # Encode tất cả chunks cùng lúc (batch)
        chunk_vecs = self._encode_texts(
            chunks, normalize=True, multilingual=use_multilingual
        )

        # Tính similarity cho mỗi chunk
        scores = []
        for chunk_vec in chunk_vecs:
            score = self._cosine_similarity(claim_vec, chunk_vec)
            scores.append(round(score, 4))

        # Lấy max score
        max_score = max(scores)
        max_idx = scores.index(max_score)
        best_chunk = chunks[max_idx]

        low_thr = (
            threshold_low
            if threshold_low is not None
            else self.get_threshold_low_for_language(detected_lang)
        )
        verdict, error_type = self._classify_score(
            max_score, threshold_low=low_thr, threshold_high=threshold_high
        )
        context_status = "TOPIC_RELEVANT" if max_score >= low_thr else "TOPIC_DIVERGENT"

        logger.debug(
            "Chunked similarity: max=%.4f (chunk %d/%d) | verdict=%s | lang=%s | multilingual=%s",
            max_score,
            max_idx + 1,
            len(chunks),
            verdict.value,
            detected_lang,
            use_multilingual,
        )

        return SimilarityResult(
            claim_text=claim_str,
            abstract_text=abstract_str,
            similarity_score=max_score,
            verdict=verdict,
            error_type=error_type,
            best_matching_chunk=best_chunk,
            chunk_scores=scores,
            context_status=context_status,
            is_applicable=True,
            language_detected=detected_lang,
            language_warning=lang_warning,
            multilingual_routed=use_multilingual,
        )

    def batch_check(
        self,
        pairs: List[Tuple[str, str]],
        use_chunked: bool = True,
        chunk_size: int = 3,
    ) -> List[SimilarityResult]:
        """
        Batch process nhiều cặp (claim, abstract).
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
