# Stage 1: frontend-test
# Runs Vitest against the frontend source (Chapter 7.1, ADR-007, MISSION-INFRA-001.5-S2)
FROM node:20-alpine AS frontend-test

WORKDIR /app

COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci

COPY frontend/ ./

CMD ["npx", "vitest", "run"]

# Stage 2: frontend-build
# Compiles the React SPA for embedding in the runtime image (Chapter 7.1, ADR-003)
FROM node:20-alpine AS frontend-build

WORKDIR /app

COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci

COPY frontend/ ./

# VITE_API_BASE_URL is empty: SPA and API share the same origin via nginx
RUN VITE_API_BASE_URL="" npm run build

# Stage 3: test
# Runs pytest against the backend tests excluding contract tests (MISSION-INFRA-001.5-S1)
FROM python:3.12-slim AS test

WORKDIR /app

COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ src/
COPY tests/ tests/
COPY docker/ docker/
COPY Dockerfile Dockerfile

CMD ["pytest", "tests/", "-m", "not contract", "-v", "--tb=short"]

# Stage 4: runtime  <-- DEFAULT stage (ADR-011, Chapter 7.1)
# Single container: supervisord runs nginx on 8080 and Mission uvicorn on 127.0.0.1:8000
FROM python:3.12-slim AS runtime

RUN apt-get update && apt-get install -y --no-install-recommends \
    nginx \
    supervisor \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ src/

# Compiled SPA from frontend-build stage
COPY --from=frontend-build /app/dist /usr/share/nginx/html

# Runtime configuration
COPY docker/nginx.conf /etc/nginx/nginx.conf
COPY docker/supervisord.conf /etc/supervisor/conf.d/supervisord.conf

ENV LOG_LEVEL=INFO
ENV UVICORN_HOST=127.0.0.1
ENV UVICORN_PORT=8000
ENV COMMAND_SERVICE_URL=http://127.0.0.1:8001
ENV SIMULATION_SERVICE_URL=http://127.0.0.1:8002
ENV PYTHONPATH=/app

EXPOSE 8080

CMD ["supervisord", "-c", "/etc/supervisor/conf.d/supervisord.conf"]
