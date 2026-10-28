"""
NLI Checker — Natural Language Inference bổ trợ cho cosine similarity.

Sử dụng cross-encoder NLI model để phân loại cặp (claim, abstract)
thành: entailment / neutral / contradiction.

Chỉ được gọi khi cosine similarity score nằm trong "vùng xám"
(giữa threshold_low và threshold_high) để tăng độ chính xác
phân loại.

Model: cross-encoder/nli-MiniLM2-L6-H768 (~80MB)
Labels: contradiction (0), entailment (1), neutral (2)
"""

from typing import Optional

import numpy as np
from pydantic import BaseModel, Field

from backend.app.core.config import Settings, get_settings
from backend.app.core.logging import get_logger

logger = get_logger(__name__)

# Lazy import
_CrossEncoder = None


def _import_cross_encoder():
    global _CrossEncoder
    if _CrossEncoder is None:
        from sentence_transformers import CrossEncoder
        _CrossEncoder = CrossEncoder
    return _CrossEncoder


# ─── Result Model ─────────────────────────────────────────────────────────────


class NLIResult(BaseModel):
    """Kết quả Natural Language Inference."""

    label: str = Field(
        ..., description="Nhãn dự đoán: entailment / neutral / contradiction"
    )
    entailment_prob: float = Field(
        ..., description="Xác suất entailment (0–1)"
    )
    contradiction_prob: float = Field(
        ..., description="Xác suất contradiction (0–1)"
    )
    neutral_prob: float = Field(
        ..., description="Xác suất neutral (0–1)"
    )
    is_supported: bool = Field(
        ...,
        description="True nếu claim được hỗ trợ bởi abstract",
    )


# ─── NLI Checker ──────────────────────────────────────────────────────────────


class NLIChecker:
    """
    Natural Language Inference checker sử dụng cross-encoder.

    Dùng để bổ trợ cosine similarity khi score nằm trong vùng xám.
    Phân loại claim-abstract thành: entailment / neutral / contradiction.

    Sử dụng:
        checker = NLIChecker()
        result = checker.check_entailment(
            premise="We propose the Transformer architecture...",
            hypothesis="Transformers were proposed for computer vision tasks"
        )
        print(result.label)  # "contradiction" hoặc "neutral"
    """

    _instance: Optional["NLIChecker"] = None
    _model = None

    # Label mapping cho cross-encoder/nli-MiniLM2-L6-H768
    _LABELS = ["contradiction", "entailment", "neutral"]

    def __new__(cls, settings: Optional[Settings] = None) -> "NLIChecker":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, settings: Optional[Settings] = None) -> None:
        if self._initialized:
            return
        self._settings = settings or get_settings()
        self._model_name = self._settings.NLI_MODEL_NAME
        self._enabled = self._settings.NLI_ENABLED
        self._initialized = True

        logger.info(
            "NLIChecker initialized (model=%s, enabled=%s, lazy-load)",
            self._model_name,
            self._enabled,
        )

    def _load_model(self):
        """Load cross-encoder model lần đầu sử dụng."""
        if self._model is not None:
            return

        if not self._enabled:
            logger.info("NLI checker disabled — skipping model load")
            return

        logger.info("Loading NLI model: %s ...", self._model_name)
        CrossEncoder = _import_cross_encoder()
        try:
            self._model = CrossEncoder(self._model_name, local_files_only=True)
        except Exception:
            self._model = CrossEncoder(self._model_name)
        logger.info("NLI model loaded")

    @property
    def is_available(self) -> bool:
        """Kiểm tra NLI checker có sẵn sàng không."""
        return self._enabled

    def check_entailment(
        self, premise: str, hypothesis: str
    ) -> NLIResult:
        """
        Kiểm tra mối quan hệ NLI giữa premise và hypothesis.

        Args:
            premise: Văn bản nguồn (abstract).
            hypothesis: Câu khẳng định (claim).

        Returns:
            NLIResult với xác suất cho mỗi label.
        """
        premise_str = (premise or "").strip()
        hypothesis_str = (hypothesis or "").strip()

        if not premise_str or not hypothesis_str:
            return NLIResult(
                label="neutral",
                entailment_prob=0.0,
                contradiction_prob=0.0,
                neutral_prob=1.0,
                is_supported=False,
            )

        if not self._enabled:
            # Trả về neutral mặc định nếu disabled
            return NLIResult(
                label="neutral",
                entailment_prob=0.33,
                contradiction_prob=0.33,
                neutral_prob=0.34,
                is_supported=False,
            )

        self._load_model()

        if self._model is None:
            return NLIResult(
                label="neutral",
                entailment_prob=0.33,
                contradiction_prob=0.33,
                neutral_prob=0.34,
                is_supported=False,
            )

        # Truncate inputs nếu quá dài (hỗ trợ context dài hơn 512 ký tự)
        premise_input = premise_str[:1000]
        hypothesis_input = hypothesis_str[:400]

        # Cross-encoder expects (premise, hypothesis)
        scores = self._model.predict(
            [(premise_input, hypothesis_input)],
            apply_softmax=True,
        )

        probs = scores[0]

        # Map scores to labels
        label_idx = int(np.argmax(probs))
        label = self._LABELS[label_idx]

        result = NLIResult(
            label=label,
            entailment_prob=float(probs[1]),     # entailment index
            contradiction_prob=float(probs[0]),   # contradiction index
            neutral_prob=float(probs[2]),          # neutral index
            is_supported=label == "entailment",
        )

        logger.debug(
            "NLI: %s | ent=%.3f con=%.3f neu=%.3f | claim='%s…'",
            result.label,
            result.entailment_prob,
            result.contradiction_prob,
            result.neutral_prob,
            hypothesis[:40],
        )

        return result

    @classmethod
    def reset_instance(cls) -> None:
        """Reset singleton (testing only)."""
        cls._instance = None
        cls._model = None
