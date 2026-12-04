#!/usr/bin/env bash
# Pre-commit hook: run the same Docker checks as CI for what is staged.
# Wired via .pre-commit-config.yaml; never edit that config.
set -euo pipefail

STAGED_ALL=$(git diff --cached --name-only --diff-filter=AM 2>/dev/null || true)

# ---------------------------------------------------------------------------
# Backend: src/, tests/, docker/, Dockerfile or requirements.txt staged
# ---------------------------------------------------------------------------
STAGED_BACKEND=$(printf '%s\n' "$STAGED_ALL" \
  | grep -E '(^src/|^tests/|^docker/|^Dockerfile$|^requirements\.txt$)' || true)

if [ -n "$STAGED_BACKEND" ]; then
  echo "🐳 Backend: building --target test from root Dockerfile..."

  if ! docker build --target test -t mars-rover-test . -q; then
    echo "❌ Backend Docker build failed. Fix the build before committing."
    exit 1
  fi

  if ! docker run --rm mars-rover-test; then
    echo "❌ Backend tests failed. Fix tests before committing."
    exit 1
  fi

  echo "✅ Backend tests passed."
fi

# ---------------------------------------------------------------------------
# Frontend: frontend/ or Dockerfile staged
# ---------------------------------------------------------------------------
STAGED_FRONTEND=$(printf '%s\n' "$STAGED_ALL" \
  | grep -E '(^frontend/|^Dockerfile$)' || true)

if [ -n "$STAGED_FRONTEND" ]; then
  echo "🐳 Frontend: building --target frontend-test from root Dockerfile..."

  if ! docker build --target frontend-test -t mars-rover-frontend-test . -q; then
    echo "❌ Frontend Docker build failed. Fix the build before committing."
    exit 1
  fi

  if ! docker run --rm mars-rover-frontend-test; then
    echo "❌ Frontend tests failed. Fix tests before committing."
    exit 1
  fi

  echo "✅ Frontend tests passed."
fi

# ---------------------------------------------------------------------------
# End-to-end: only when the Dockerfile has a 'runtime' stage.
# Triggered when src/, frontend/, docker/, tests/contract/, Dockerfile or
# requirements.txt are staged.
# ---------------------------------------------------------------------------
if grep -qE '^FROM .+ AS runtime$' Dockerfile 2>/dev/null; then
  STAGED_E2E=$(printf '%s\n' "$STAGED_ALL" \
    | grep -E '(^src/|^frontend/|^docker/|^tests/contract/|^Dockerfile$|^requirements\.txt$)' || true)

  if [ -n "$STAGED_E2E" ]; then
    E2E_CONTAINER="mars-rover-e2e-precommit-$$"

    cleanup() {
      echo "Removing e2e container..."
      docker rm -f "$E2E_CONTAINER" >/dev/null 2>&1 || true
    }
    trap cleanup EXIT

    echo "🐳 E2E: building runtime image..."
    if ! docker build --target runtime -t mars-rover . -q; then
      echo "❌ Runtime Docker build failed. Fix the build before committing."
      exit 1
    fi

    echo "🐳 E2E: starting mars-rover on port 8080..."
    docker run -d --name "$E2E_CONTAINER" -p 8080:8080 mars-rover

    echo "Waiting for http://localhost:8080/ ..."
    READY=0
    for i in $(seq 1 30); do
      if curl -sf http://localhost:8080/ >/dev/null 2>&1; then
        READY=1
        break
      fi
      sleep 1
    done

    if [ "$READY" -eq 0 ]; then
      echo "❌ Service did not become ready within 30 s."
      docker logs "$E2E_CONTAINER" || true
      exit 1
    fi

    if ! docker run --rm --network host mars-rover-test \
        pytest tests/contract -m contract -v; then
      echo "❌ Contract tests failed."
      docker logs "$E2E_CONTAINER" || true
      exit 1
    fi

    echo "✅ E2E / contract tests passed."
  fi
fi
