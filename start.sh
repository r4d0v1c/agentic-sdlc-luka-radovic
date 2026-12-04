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
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#151a2b"/>
      <stop offset="1" stop-color="#0b0d14"/>
    </linearGradient>
    <radialGradient id="mars" cx="36%" cy="30%" r="75%">
      <stop offset="0" stop-color="#ffc19c"/>
      <stop offset="0.35" stop-color="#f08a4b"/>
      <stop offset="0.7" stop-color="#c8461f"/>
      <stop offset="1" stop-color="#5e1a0b"/>
    </radialGradient>
    <radialGradient id="glow" cx="50%" cy="50%" r="50%">
      <stop offset="0.6" stop-color="#e4572e" stop-opacity="0.45"/>
      <stop offset="1" stop-color="#e4572e" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ground" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#b8643d"/>
      <stop offset="1" stop-color="#6e2a14"/>
    </linearGradient>
    <linearGradient id="panel" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#3b6fd8"/>
      <stop offset="1" stop-color="#1c3577"/>
    </linearGradient>
    <clipPath id="tile"><rect width="256" height="256" rx="56"/></clipPath>
  </defs>
  <g clip-path="url(#tile)">
    <rect width="256" height="256" fill="url(#sky)"/>
    <g fill="#fff">
      <circle cx="30" cy="34" r="1.6" opacity="0.8"/>
      <circle cx="214" cy="28" r="1.3" opacity="0.7"/>
      <circle cx="226" cy="96" r="1.8" opacity="0.6"/>
      <circle cx="22" cy="112" r="1.2" opacity="0.6"/>
      <circle cx="60" cy="18" r="1" opacity="0.5"/>
      <circle cx="190" cy="62" r="1" opacity="0.5"/>
    </g>
    <circle cx="128" cy="96" r="88" fill="url(#glow)"/>
    <circle cx="128" cy="96" r="66" fill="url(#mars)"/>
    <g fill="#6e2010" opacity="0.35">
      <ellipse cx="102" cy="74" rx="11" ry="9"/>
      <ellipse cx="152" cy="108" rx="15" ry="11"/>
      <ellipse cx="118" cy="122" rx="7" ry="5"/>
      <path d="M72 96 q30 -10 60 2 t62 -4 l0 8 q-30 10 -62 2 t-60 0z"/>
    </g>
    <circle cx="128" cy="96" r="66" fill="none" stroke="#ffd2b4" stroke-opacity="0.25" stroke-width="2"/>
    <path d="M0 196 Q64 172 128 186 T256 178 V256 H0Z" fill="url(#ground)"/>
    <path d="M0 214 Q80 198 160 210 T256 206 V256 H0Z" fill="#5a2210" opacity="0.55"/>
    <g transform="translate(70 142)">
      <rect x="60" y="-26" width="4" height="30" fill="#c9ced8"/>
      <rect x="52" y="-36" width="22" height="12" rx="3" fill="#e8e6e3"/>
      <circle cx="68" cy="-30" r="3.5" fill="#1b1f2c"/>
      <line x1="22" y1="4" x2="14" y2="-22" stroke="#c9ced8" stroke-width="2.5"/>
      <circle cx="14" cy="-24" r="4" fill="#f2b84b"/>
      <rect x="4" y="2" width="108" height="10" rx="3" fill="url(#panel)" stroke="#9fb7ff" stroke-width="1"/>
      <g stroke="#9fb7ff" stroke-opacity="0.5" stroke-width="1">
        <line x1="31" y1="2" x2="31" y2="12"/><line x1="58" y1="2" x2="58" y2="12"/><line x1="85" y1="2" x2="85" y2="12"/>
      </g>
      <rect x="14" y="12" width="88" height="22" rx="5" fill="#f2b84b"/>
      <rect x="14" y="26" width="88" height="8" rx="3" fill="#c98f2a"/>
      <path d="M22 34 L36 50 L58 34 L80 50 L94 34" fill="none" stroke="#2a2f40" stroke-width="5" stroke-linejoin="round"/>
      <g fill="#1b1f2c" stroke="#6b7385" stroke-width="3">
        <circle cx="18" cy="54" r="10"/><circle cx="58" cy="54" r="10"/><circle cx="98" cy="54" r="10"/>
      </g>
      <g fill="#9aa0b4"><circle cx="18" cy="54" r="3"/><circle cx="58" cy="54" r="3"/><circle cx="98" cy="54" r="3"/></g>
    </g>
  </g>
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
