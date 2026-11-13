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
    _multilingual_model = None

    # Label mapping mặc định cho cross-encoder/nli-MiniLM2-L6-H768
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
        self.reconfigure()
        self._initialized = True

        logger.info(
            "NLIChecker initialized | model=%s | enabled=%s | multilingual_enabled=%s",
            self._model_name,
            self._enabled,
            self._multilingual_enabled,
        )

    def reconfigure(self) -> None:
        """Apply updated NLI enable toggles & model names without dropping loaded instances."""
        prev_en = getattr(self, "_model_name", None)
        prev_multi = getattr(self, "_multilingual_model_name", None)
        self._model_name = self._settings.NLI_MODEL_NAME
        self._enabled = self._settings.NLI_ENABLED
        self._multilingual_enabled = getattr(self._settings, "MULTILINGUAL_NLI_ENABLED", False)
        self._multilingual_model_name = getattr(
            self._settings,
            "MULTILINGUAL_NLI_MODEL_NAME",
            "MoritzLaurer/mDeBERTa-v3-base-mnli-xnli",
        )
        if prev_en and prev_en != self._model_name:
            self._model = None
        if prev_multi and prev_multi != self._multilingual_model_name:
            self._multilingual_model = None

    def _load_model(self):
        """Load cross-encoder model lần đầu sử dụng."""
        if self._model is not None:
            return

        if not self._enabled:
            logger.info("NLI checker disabled — skipping model load")
            return

        if not getattr(self, "_model_name", None):
            return

        logger.info("Loading NLI model: %s ...", self._model_name)
        CrossEncoder = _import_cross_encoder()
        try:
            self._model = CrossEncoder(self._model_name, local_files_only=True)
        except Exception:
            self._model = CrossEncoder(self._model_name)
        logger.info("NLI model loaded")

    def _load_multilingual_model(self):
        """Load optional cross-lingual NLI model (e.g. mDeBERTa-v3 XNLI) on demand."""
        if self._multilingual_model is not None:
            return
        logger.info("Loading multilingual NLI model: %s ...", self._multilingual_model_name)
        CrossEncoder = _import_cross_encoder()
        try:
            self._multilingual_model = CrossEncoder(self._multilingual_model_name, local_files_only=True)
        except Exception:
            self._multilingual_model = CrossEncoder(self._multilingual_model_name)
        logger.info("Multilingual NLI model loaded")

    @property
    def is_available(self) -> bool:
        """Kiểm tra NLI checker có sẵn sàng cho tiếng Anh không."""
        return bool(self._enabled)

    @property
    def is_multilingual_available(self) -> bool:
        """Return True only when optional cross-lingual NLI model is enabled."""
        return bool(self._enabled and self._multilingual_enabled)

    def should_run_for_language(self, language: Optional[str]) -> bool:
        """Return True iff NLI should run for the detected claim/abstract language."""
        if not self._enabled:
            return False
        lang = (language or "en").lower()
        if lang == "en":
            return True
        return bool(self._multilingual_enabled)

    def _resolve_prob_map(self, model, probs) -> dict[str, float]:
        """Map CrossEncoder output probabilities cleanly using model config id2label when present."""
        raw_id2label = getattr(getattr(model, "config", None), "id2label", None)
        if isinstance(raw_id2label, dict) and len(raw_id2label) == len(probs):
            mapped: dict[str, float] = {}
            for idx, prob in enumerate(probs):
                lbl = str(raw_id2label.get(idx, raw_id2label.get(str(idx), ""))).lower()
                if "entail" in lbl:
                    mapped["entailment"] = float(prob)
                elif "contradict" in lbl:
                    mapped["contradiction"] = float(prob)
                elif "neutral" in lbl:
                    mapped["neutral"] = float(prob)
            if len(mapped) == 3:
                return mapped

        # Fallback to nli-MiniLM2 default ordering [contradiction, entailment, neutral]
        return {
            "contradiction": float(probs[0]),
            "entailment": float(probs[1]),
            "neutral": float(probs[2]),
        }

    def check_entailment(
        self, premise: str, hypothesis: str, language: Optional[str] = None
    ) -> NLIResult:
        """
        Kiểm tra mối quan hệ NLI giữa premise và hypothesis.

        Args:
            premise: Văn bản nguồn (abstract).
            hypothesis: Câu khẳng định (claim).
            language: Ngôn ngữ phát hiện ('en', 'vi', ...). Bỏ qua NLI tiếng Anh cho
                ngữ cảnh ngoài tiếng Anh trừ khi MULTILINGUAL_NLI_ENABLED=True.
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

        lang = (language or "en").lower()
        if not self.should_run_for_language(lang):
            return NLIResult(
                label="neutral",
                entailment_prob=0.33,
                contradiction_prob=0.33,
                neutral_prob=0.34,
                is_supported=False,
            )

        use_multi = lang != "en" and self._multilingual_enabled
        if use_multi:
            self._load_multilingual_model()
            active_model = self._multilingual_model
        else:
            self._load_model()
            active_model = self._model

        if active_model is None:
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
        scores = active_model.predict(
            [(premise_input, hypothesis_input)],
            apply_softmax=True,
        )

        probs = scores[0]
        prob_map = self._resolve_prob_map(active_model, probs)
        label = max(prob_map, key=lambda k: prob_map[k])

        result = NLIResult(
            label=label,
            entailment_prob=prob_map["entailment"],
            contradiction_prob=prob_map["contradiction"],
            neutral_prob=prob_map["neutral"],
            is_supported=label == "entailment",
        )

        logger.debug(
            "NLI[%s]: %s | ent=%.3f con=%.3f neu=%.3f | claim='%s…'",
            "multi" if use_multi else "en",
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
        cls._multilingual_model = None
