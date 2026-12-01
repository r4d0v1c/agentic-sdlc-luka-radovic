# Stage 1: frontend-test
# Runs Vitest against the frontend source (Chapter 7.1, ADR-007)
FROM node:20-alpine AS frontend-test

WORKDIR /app

COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci

COPY frontend/ ./

CMD ["npx", "vitest", "run"]

# Stage 2: test  <-- kept LAST so `docker build -t kata-tests .` still runs pytest (Chapter 7.1, 7.2)
# Runs pytest against the backend tests excluding contract tests
FROM python:3.12-slim AS test

WORKDIR /app

COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ src/
COPY tests/ tests/
COPY docker-compose.yml docker-compose.yml
COPY gateway/ gateway/
COPY services/ services/
COPY Dockerfile Dockerfile

CMD ["pytest", "tests/", "-m", "not contract", "-v", "--tb=short"]
