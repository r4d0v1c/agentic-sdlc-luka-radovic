#!/usr/bin/env bash
set -e

# Run tests inside Docker before committing

STAGED_ALL=$(git diff --cached --name-only --diff-filter=AM)

# Backend: only when source, test, or build files are staged
STAGED=$(echo "$STAGED_ALL" | grep -E '(^src/|^tests/|^Dockerfile$|^requirements\.txt$)' || true)

if [ -f "Dockerfile" ] && [ -n "$STAGED" ]; then
    echo "🐳 Building Docker image and running tests..."

    if ! docker build -t kata-tests-precommit . -q > /dev/null 2>&1; then
        echo "❌ Docker build failed. Fix the build before committing."
        exit 1
    fi

    if ! docker run --rm kata-tests-precommit; then
        echo "❌ Tests failed inside Docker. Fix tests before committing."
        exit 1
    fi

    echo "✅ All tests passed."
fi

# Frontend: only when frontend files are staged
STAGED_FRONTEND=$(echo "$STAGED_ALL" | grep -E '^frontend/' || true)

if [ -f "frontend/Dockerfile" ] && [ -n "$STAGED_FRONTEND" ]; then
    echo "🐳 Building frontend test image and running Vitest..."

    if ! docker build --target test -t kata-frontend-tests-precommit frontend -q > /dev/null 2>&1; then
        echo "❌ Frontend Docker build failed. Fix the build before committing."
        exit 1
    fi

    if ! docker run --rm kata-frontend-tests-precommit; then
        echo "❌ Frontend tests failed inside Docker. Fix tests before committing."
        exit 1
    fi

    echo "✅ All frontend tests passed."
fi
