#!/usr/bin/env bash
# ─── Idempotent deploy helper executed on the Azure VM ──────────────────────
# Invoked automatically by GitHub Actions via `az vm run-command invoke`
# (and optionally during the 07:30 VN scheduled startup to roll out overnight builds).

set -euo pipefail

APP_DIR="/opt/vericite"
COMPOSE_FILE="${APP_DIR}/docker-compose.prod.yml"
IMAGE_OVERRIDE="${1:-}"

if [ ! -f "${COMPOSE_FILE}" ]; then
  echo "[ERROR] ${COMPOSE_FILE} not found. Run one-time VM setup first." >&2
  exit 1
fi

cd "${APP_DIR}"

if [ -n "${IMAGE_OVERRIDE}" ]; then
  export VERICITE_BACKEND_IMAGE="${IMAGE_OVERRIDE}"
fi

echo "==> Pulling latest VeriCite images..."
docker compose -f "${COMPOSE_FILE}" pull

echo "==> Recreating containers..."
docker compose -f "${COMPOSE_FILE}" up -d --remove-orphans

echo "==> Pruning dangling Docker images to preserve disk space..."
docker image prune -f >/dev/null 2>&1 || true

echo "==> Waiting for FastAPI /health endpoint (up to 180s for model pre-warming)..."
for i in $(seq 1 36); do
  if curl -fsS http://127.0.0.1:8000/health >/dev/null 2>&1; then
    echo "[OK] Backend healthy after $((i * 5))s: $(curl -fsS http://127.0.0.1:8000/health)"
    docker compose -f "${COMPOSE_FILE}" ps
    exit 0
  fi
  sleep 5
done

echo "[ERROR] Backend did not become healthy within 180s. Recent logs:" >&2
docker logs --tail 60 vericite-backend >&2 || true
exit 1
