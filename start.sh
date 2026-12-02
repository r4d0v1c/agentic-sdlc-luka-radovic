#!/usr/bin/env bash
# Mars Rover kata: checks the prerequisites, builds the image and runs the kata.
#
#   ./start.sh            build and start the kata on http://localhost:8080
#                         (on Linux also adds a Mars Rover icon to the Desktop)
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

desktop_dir() {
  local dir=""
  if command -v xdg-user-dir >/dev/null 2>&1; then
    dir="$(xdg-user-dir DESKTOP 2>/dev/null || true)"
  fi
  if [ -z "$dir" ] || [ "$dir" = "$HOME" ]; then
    dir="$HOME/Desktop"
  fi
  printf '%s' "$dir"
}

# Linux desktops only: adds a Mars Rover launcher that opens the kata in the
# default browser. Skipped quietly anywhere else.
install_desktop_icon() {
  local desktop icon_dir icon launcher
  desktop="$(desktop_dir)"
  if [ "$(uname -s)" != "Linux" ] || [ ! -d "$desktop" ] || ! command -v xdg-open >/dev/null 2>&1; then
    return 0
  fi

  icon_dir="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
  icon="$icon_dir/mars-rover.svg"
  launcher="$desktop/mars-rover.desktop"
  mkdir -p "$icon_dir"

  cat >"$icon" <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">
  <defs>
    <radialGradient id="planet" cx="38%" cy="32%" r="70%">
      <stop offset="0" stop-color="#ffb08a"/>
      <stop offset="0.45" stop-color="#e4572e"/>
      <stop offset="1" stop-color="#7a2412"/>
    </radialGradient>
  </defs>
  <rect width="128" height="128" rx="28" fill="#0e1016"/>
  <circle cx="64" cy="60" r="40" fill="url(#planet)"/>
  <circle cx="48" cy="46" r="7" fill="#7a2412" opacity="0.35"/>
  <circle cx="78" cy="70" r="10" fill="#7a2412" opacity="0.3"/>
  <rect x="38" y="92" width="52" height="16" rx="5" fill="#f2b84b"/>
  <rect x="50" y="84" width="28" height="10" rx="3" fill="#1e2230"/>
  <circle cx="44" cy="110" r="6" fill="#171a23"/>
  <circle cx="64" cy="110" r="6" fill="#171a23"/>
  <circle cx="84" cy="110" r="6" fill="#171a23"/>
</svg>
SVG

  cat >"$launcher" <<DESKTOP
[Desktop Entry]
Type=Application
Version=1.0
Name=Mars Rover
Comment=Open Mars Rover Mission Control in the browser
Exec=xdg-open http://localhost:$PORT
Icon=$icon
Terminal=false
Categories=Education;
DESKTOP
  chmod +x "$launcher"
  # GNOME asks before running untrusted launchers; mark ours as trusted.
  if command -v gio >/dev/null 2>&1; then
    gio set "$launcher" metadata::trusted true >/dev/null 2>&1 || true
  fi
  info "Desktop icon: $launcher"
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
  install_desktop_icon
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
