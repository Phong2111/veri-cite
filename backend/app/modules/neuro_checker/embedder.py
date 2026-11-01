"""
TextEmbedder — Wrapper cho sentence-transformers model.

Lazy-load model ``all-MiniLM-L6-v2`` (384 dimensions, ~80MB)
lần đầu gọi và cache instance. Hỗ trợ batch encoding
và LRU in-memory cache cho texts đã encode.

Model info:
- Name: sentence-transformers/all-MiniLM-L6-v2
- Dimensions: 384
- Max sequence length: 256 tokens
- Speed: ~14,000 sentences/sec trên GPU, ~400/sec trên CPU
"""

import hashlib
from functools import lru_cache
from typing import List, Optional, Union

import numpy as np

from backend.app.core.config import Settings, get_settings
from backend.app.core.logging import get_logger

logger = get_logger(__name__)

# Lazy import để tránh load torch khi không cần
_SentenceTransformer = None


def _import_sentence_transformer():
    """Lazy import sentence_transformers."""
    global _SentenceTransformer
    if _SentenceTransformer is None:
        from sentence_transformers import SentenceTransformer
        _SentenceTransformer = SentenceTransformer
    return _SentenceTransformer


class TextEmbedder:
    """
    Singleton wrapper cho sentence-transformers model.

    Sử dụng:
        embedder = TextEmbedder()
        vector = embedder.encode("This is a claim about attention mechanisms")
        vectors = embedder.encode(["text1", "text2", "text3"])

    Lazy loading: model chỉ được tải lần đầu gọi ``encode()``.
    """

    _instance: Optional["TextEmbedder"] = None
    _model = None

    def __new__(cls, settings: Optional[Settings] = None) -> "TextEmbedder":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, settings: Optional[Settings] = None) -> None:
        if self._initialized:
            return
        self._settings = settings or get_settings()
        self._model_name = self._settings.EMBEDDING_MODEL_NAME
        self._embedding_dim: Optional[int] = None
        self._initialized = True

        logger.info(
            "TextEmbedder initialized (model=%s, lazy-load)",
            self._model_name,
        )

    def _load_model(self):
        """Load model lần đầu sử dụng."""
        if self._model is not None:
            return

        logger.info("Loading embedding model: %s ...", self._model_name)
        SentenceTransformer = _import_sentence_transformer()
        try:
            self._model = SentenceTransformer(self._model_name, local_files_only=True)
        except Exception:
            self._model = SentenceTransformer(self._model_name)
        self._embedding_dim = self._model.get_sentence_embedding_dimension()
        logger.info(
            "Model loaded | dim=%d | max_seq_length=%d",
            self._embedding_dim,
            self._model.max_seq_length,
        )

    @property
    def embedding_dim(self) -> int:
        """Chiều embedding vector (384 cho MiniLM-L6-v2)."""
        self._load_model()
        return self._embedding_dim  # type: ignore

    @property
    def model(self):
        """Truy cập model (auto-load nếu chưa có)."""
        self._load_model()
        return self._model

    # ─── Text Preprocessing ───────────────────────────────────────────

    @staticmethod
    def _preprocess(text: str) -> str:
        """
        Tiền xử lý text trước khi encode:
        - Strip whitespace
        - Truncate quá dài (giữ 1000 ký tự đầu ~ 256 tokens)
        """
        text = text.strip()
        if len(text) > 1000:
            text = text[:1000]
        return text

    # ─── Encoding ─────────────────────────────────────────────────────

    def encode(
        self,
        texts: Union[str, List[str]],
        normalize: bool = True,
        batch_size: int = 32,
    ) -> np.ndarray:
        """
        Encode text(s) thành embedding vectors.

        Args:
            texts: Một chuỗi hoặc danh sách chuỗi.
            normalize: Normalize vectors thành unit length (L2 norm = 1).
                       Giúp cosine similarity = dot product.
            batch_size: Batch size cho encoding.

        Returns:
            numpy array shape:
            - (dim,) nếu input là str
            - (n, dim) nếu input là List[str]
        """
        self._load_model()

        single_input = isinstance(texts, str)
        if single_input:
            texts = [texts]

        # Preprocess
        processed = [self._preprocess(t) for t in texts]

        # Encode
        embeddings = self._model.encode(
            processed,
            batch_size=batch_size,
            normalize_embeddings=normalize,
            show_progress_bar=False,
        )

        if single_input:
            return embeddings[0]

        return np.array(embeddings)

    # ─── Cache-friendly Encoding ──────────────────────────────────────

    def encode_single_cached(self, text: str, normalize: bool = True) -> np.ndarray:
        """
        Encode một text đơn với LRU cache.

        Cache dựa trên hash của text, giúp tránh re-encode
        cùng một abstract/claim nhiều lần.
        """
        return self._encode_cached(text, normalize)

    @lru_cache(maxsize=512)
    def _encode_cached(self, text: str, normalize: bool = True) -> np.ndarray:
        """Internal cached encode."""
        return self.encode(text, normalize=normalize)

    # ─── Utility ──────────────────────────────────────────────────────

    @classmethod
    def reset_instance(cls) -> None:
        """Reset singleton (chỉ dùng trong testing)."""
        cls._instance = None
        cls._model = None
