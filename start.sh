#!/usr/bin/env bash
# Mars Rover kata: checks the prerequisites, builds the image and runs the kata.
#
#   ./start.sh            build and start the kata on http://localhost:8080
#   ./start.sh test       run backend, frontend and end-to-end tests in Docker
#   ./start.sh logs       follow the logs of the running kata
#   ./start.sh stop       stop and remove the running kata
#
# PORT=9090 ./start.sh   uses another host port.
set -euo pipefail

cd "$(dirname "$0")"

IMAGE="mars-rover"
CONTAINER="mars-rover"
PORT="${PORT:-8080}"

info() { printf '\033[1;34m==>\033[0m %s\n' "$1"; }
fail() {
  printf '\033[1;31merror:\033[0m %s\n' "$1" >&2
  exit 1
}

require_docker() {
  command -v docker >/dev/null 2>&1 ||
    fail "Docker is not installed. Install Docker Desktop or Docker Engine: https://docs.docker.com/get-docker/"
  docker info >/dev/null 2>&1 ||
    fail "Docker is installed but not running, or your user cannot reach it. Start Docker and try again."
}

wait_until_ready() {
  local container="$1"
  for _ in $(seq 1 60); do
    if docker exec "$container" python -c \
      "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/')" >/dev/null 2>&1; then
      return 0
    fi
    sleep 1
  done
  docker logs "$container" >&2 || true
  fail "The kata did not answer within 60 seconds (logs above)."
}

start() {
  require_docker
  info "Building the kata image ($IMAGE)"
  docker build -t "$IMAGE" .
  docker rm -f "$CONTAINER" >/dev/null 2>&1 || true
  info "Starting the kata on port $PORT"
  docker run -d --name "$CONTAINER" -p "$PORT:8080" "$IMAGE" >/dev/null ||
    fail "Could not start the container. Is port $PORT already in use? Try PORT=9090 ./start.sh"
  wait_until_ready "$CONTAINER"
  info "Mars Rover is running at http://localhost:$PORT"
  info "Stop it with ./start.sh stop"
}

run_tests() {
  require_docker
  info "Backend tests (pytest)"
  docker build -q --target test -t mars-rover-test . >/dev/null
  docker run --rm mars-rover-test

  info "Frontend tests (Vitest)"
  docker build -q --target frontend-test -t mars-rover-frontend-test . >/dev/null
  docker run --rm mars-rover-frontend-test

  info "End-to-end tests against the running kata"
  docker build -q -t "$IMAGE" . >/dev/null
  E2E_CONTAINER="mars-rover-e2e-$$"
  trap 'docker rm -f "$E2E_CONTAINER" >/dev/null 2>&1 || true' EXIT
  docker run -d --name "$E2E_CONTAINER" -p "$PORT:8080" "$IMAGE" >/dev/null ||
    fail "Could not start the container for the end-to-end tests. Is port $PORT free?"
  wait_until_ready "$E2E_CONTAINER"
  docker run --rm --network host -e GATEWAY_URL="http://localhost:$PORT" \
    -e FRONTEND_URL="http://localhost:$PORT" mars-rover-test pytest tests/contract -m contract -v
  info "All tests passed"
}

case "${1:-start}" in
  start) start ;;
  test) run_tests ;;
  logs)
    require_docker
    docker logs -f "$CONTAINER"
    ;;
  stop)
    require_docker
    if docker ps -a --format '{{.Names}}' | grep -qx "$CONTAINER"; then
      docker rm -f "$CONTAINER" >/dev/null
      info "Stopped"
    else
      info "The kata was not running"
    fi
    ;;
  *) fail "Unknown command '$1'. Use: start, test, logs or stop" ;;
esac
