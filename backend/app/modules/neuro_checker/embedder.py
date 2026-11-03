"""
TextEmbedder — Wrapper cho sentence-transformers model (Monolingual & Multilingual).

Hỗ trợ cơ chế Dual-Model Lazy Loading:
1. Primary (English): ``sentence-transformers/all-MiniLM-L6-v2`` (384 dimensions, ~80MB)
2. Multilingual (Vietnamese & 50+ languages, Cross-lingual Vi <-> En):
   ``sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`` (384 dimensions)

Hỗ trợ batch encoding, tự động chuyển đổi mô hình theo ngôn ngữ (`multilingual=True`),
cùng cơ chế graceful fallback khi chạy offline và LRU in-memory cache.
"""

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
    Singleton wrapper cho sentence-transformers model (hỗ trợ đa ngôn ngữ Tiếng Việt - Tiếng Anh).

    Sử dụng:
        embedder = TextEmbedder()
        vector = embedder.encode("This is a claim about attention mechanisms")
        vi_vector = embedder.encode("Mô hình Transformer sử dụng cơ chế tự chú ý", multilingual=True)

    Lazy loading: model chỉ được tải lần đầu gọi ``encode()``.
    """

    _instance: Optional["TextEmbedder"] = None
    _model = None
    _multilingual_model = None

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
        self._multilingual_model_name = getattr(
            self._settings,
            "MULTILINGUAL_EMBEDDING_MODEL_NAME",
            "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        )
        self._embedding_dim: Optional[int] = None
        self._multilingual_fallback_active: bool = False
        self._initialized = True

        logger.info(
            "TextEmbedder initialized (primary=%s, multilingual=%s, lazy-load)",
            self._model_name,
            self._multilingual_model_name,
        )

    def _load_model(self):
        """Load primary model lần đầu sử dụng."""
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

    def _load_multilingual_model(self):
        """
        Load multilingual Sentence-BERT model lần đầu khi gặp văn bản Tiếng Việt / đa ngôn ngữ.
        Nếu môi trường không có mạng và chưa cache local model đa ngôn ngữ,
        tự động fallback an toàn về primary model để không làm gián đoạn pipeline.
        """
        if self._multilingual_model is not None:
            return

        logger.info(
            "Loading multilingual embedding model: %s ...",
            self._multilingual_model_name,
        )
        SentenceTransformer = _import_sentence_transformer()
        try:
            self._multilingual_model = SentenceTransformer(
                self._multilingual_model_name, local_files_only=True
            )
            self._multilingual_fallback_active = False
            logger.info(
                "Multilingual model loaded (local cache) | model=%s",
                self._multilingual_model_name,
            )
        except Exception:
            try:
                self._multilingual_model = SentenceTransformer(
                    self._multilingual_model_name
                )
                self._multilingual_fallback_active = False
                logger.info(
                    "Multilingual model downloaded & loaded | model=%s",
                    self._multilingual_model_name,
                )
            except Exception as exc:
                logger.warning(
                    "Could not load multilingual model '%s' (%s). Falling back to primary model '%s'.",
                    self._multilingual_model_name,
                    exc,
                    self._model_name,
                )
                self._load_model()
                self._multilingual_model = self._model
                self._multilingual_fallback_active = True

    @property
    def embedding_dim(self) -> int:
        """Chiều embedding vector (384 cho cả MiniLM-L6-v2 và paraphrase-multilingual-MiniLM-L12-v2)."""
        self._load_model()
        return self._embedding_dim  # type: ignore

    @property
    def model(self):
        """Truy cập primary model (auto-load nếu chưa có)."""
        self._load_model()
        return self._model

    @property
    def multilingual_model(self):
        """Truy cập multilingual model (auto-load nếu chưa có)."""
        self._load_multilingual_model()
        return self._multilingual_model

    def get_active_model_name(self, multilingual: bool = False) -> str:
        """Trả về tên model thực tế được sử dụng."""
        if multilingual and not self._multilingual_fallback_active:
            return self._multilingual_model_name
        return self._model_name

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
        multilingual: bool = False,
    ) -> np.ndarray:
        """
        Encode text(s) thành embedding vectors.

        Args:
            texts: Một chuỗi hoặc danh sách chuỗi.
            normalize: Normalize vectors thành unit length (L2 norm = 1).
                       Giúp cosine similarity = dot product.
            batch_size: Batch size cho encoding.
            multilingual: Nếu True, định tuyến sang mô hình Multilingual Sentence-BERT
                          (hỗ trợ tiếng Việt và đối sánh xuyên ngôn ngữ Việt - Anh).

        Returns:
            numpy array shape:
            - (dim,) nếu input là str
            - (n, dim) nếu input là List[str]
        """
        if multilingual:
            self._load_multilingual_model()
            active_model = self._multilingual_model
        else:
            self._load_model()
            active_model = self._model

        single_input = isinstance(texts, str)
        if single_input:
            texts = [texts]

        # Preprocess
        processed = [self._preprocess(t) for t in texts]

        # Encode
        embeddings = active_model.encode(
            processed,
            batch_size=batch_size,
            normalize_embeddings=normalize,
            show_progress_bar=False,
        )

        if single_input:
            return embeddings[0]

        return np.array(embeddings)

    # ─── Cache-friendly Encoding ──────────────────────────────────────

    def encode_single_cached(
        self,
        text: str,
        normalize: bool = True,
        multilingual: bool = False,
    ) -> np.ndarray:
        """
        Encode một text đơn với LRU cache.

        Cache dựa trên (text, normalize, multilingual), giúp tránh re-encode
        cùng một abstract/claim nhiều lần.
        """
        return self._encode_cached(text, normalize, multilingual)

    @lru_cache(maxsize=512)
    def _encode_cached(
        self,
        text: str,
        normalize: bool = True,
        multilingual: bool = False,
    ) -> np.ndarray:
        """Internal cached encode."""
        return self.encode(text, normalize=normalize, multilingual=multilingual)

    # ─── Utility ──────────────────────────────────────────────────────

    @classmethod
    def reset_instance(cls) -> None:
        """Reset singleton (chỉ dùng trong testing)."""
        if cls._instance is not None:
            try:
                cls._instance._encode_cached.cache_clear()
            except Exception:
                pass
        cls._instance = None
        cls._model = None
        cls._multilingual_model = None
