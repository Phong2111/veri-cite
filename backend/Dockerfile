# ─── VeriCite Backend (Optimized CPU Image) ─────────────────────────────────
# Python 3.11 slim image for FastAPI + CPU PyTorch + Sentence-BERT / NLI models
# Installs CPU-only PyTorch wheel first to save ~2.5GB of unused CUDA libraries
# ────────────────────────────────────────────────────────────────────────────

FROM python:3.11-slim

# Prevent Python from writing .pyc files, enable unbuffered logging, and configure HF cache
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    TOKENIZERS_PARALLELISM=false \
    HF_HOME=/root/.cache/huggingface \
    SENTENCE_TRANSFORMERS_HOME=/root/.cache/huggingface

WORKDIR /app

# Install system dependencies needed by PyMuPDF, numpy, and healthchecks, plus Unicode TrueType fonts
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    curl \
    fonts-dejavu-core \
    fonts-liberation \
    && rm -rf /var/lib/apt/lists/*

# Install CPU-only PyTorch first (prevents sentence-transformers from pulling ~2.5GB NVIDIA CUDA wheels)
COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install torch --index-url https://download.pytorch.org/whl/cpu && \
    pip install -r requirements.txt

# Copy application code (will be overridden by volume mount in dev)
COPY . /app/backend
RUN mkdir -p /app/backend/data /root/.cache/huggingface

EXPOSE 8000

# Run uvicorn with hot-reload, excluding SQLite data & test artifacts from reload watcher
CMD [ \
    "python", "-m", "uvicorn", "backend.main:app", \
    "--host", "0.0.0.0", \
    "--port", "8000", \
    "--reload", \
    "--reload-dir", "backend", \
    "--reload-exclude", "data/*", \
    "--reload-exclude", "tests/*", \
    "--reload-exclude", "**/__pycache__/*" \
]
