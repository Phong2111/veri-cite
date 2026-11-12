# ─── VeriCite Frontend ──────────────────────────────────────────────────────
# Node 20 alpine for Vite dev server
# Hot-reload via Vite HMR (Hot Module Replacement)
# ────────────────────────────────────────────────────────────────────────────

FROM node:20-alpine

ENV NODE_ENV=development

WORKDIR /app

# Install dependencies first (cached layer)
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund && npm cache clean --force

# Copy application code (will be overridden by volume mount in dev)
COPY . .

EXPOSE 5173

# Run Vite dev server with HMR enabled, binding to 0.0.0.0
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
