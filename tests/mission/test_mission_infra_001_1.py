"""Static configuration tests for MISSION-INFRA-001.1.

These tests verify the docker-compose.yml mission service definition and
the gateway nginx configuration against the requirements of
MISSION-INFRA-001.1 (Chapter 7.1, 7.3, ADR-004, ADR-010).

docker-compose.yml, gateway/, and services/ are copied into the kata-tests
image so these tests run identically in CI and locally.
"""

import re


def _compose_text():
    with open("docker-compose.yml") as f:
        return f.read()


def _gateway_config():
    with open("gateway/nginx.conf") as f:
        return f.read()


def _mission_dockerfile():
    with open("services/mission/Dockerfile") as f:
        return f.read()


def _mission_service_block(compose: str) -> str:
    """Extract the lines belonging to the mission service block.

    Starts at the line containing 'mission:' under 'services:' and ends
    just before the next top-level service key (a line that starts with
    two spaces followed by a non-space character and a colon), or at EOF.
    """
    in_services = False
    in_mission = False
    lines = []
    for line in compose.splitlines():
        if line.strip() == "services:":
            in_services = True
            continue
        if not in_services:
            continue
        # Detect top-level service keys: exactly two leading spaces, then word:
        if re.match(r"^  \w", line):
            if re.match(r"^  mission:", line):
                in_mission = True
            else:
                if in_mission:
                    break  # reached the next service
                in_mission = False
        if in_mission:
            lines.append(line)
    return "\n".join(lines)


def test_mission_infra_001_1_s1_given_compose_file_when_mission_service_defined_then_env_and_port_configured():
    """MISSION-INFRA-001.1-S1: mission service starts and is reachable from the gateway."""
    # GIVEN
    compose = _compose_text()
    mission_block = _mission_service_block(compose)
    dockerfile = _mission_dockerfile()
    nginx = _gateway_config()

    # WHEN / THEN

    # --- Dockerfile checks (Chapter 7.3, ADR-010) ---
    # Uses python:3.12-slim base image
    assert "python:3.12-slim" in dockerfile
    # Runs uvicorn
    assert "uvicorn" in dockerfile
    # CMD uses UVICORN_HOST and UVICORN_PORT env vars (shell form)
    assert "UVICORN_HOST" in dockerfile
    assert "UVICORN_PORT" in dockerfile

    # --- docker-compose.yml: build uses services/mission/Dockerfile (Chapter 7.1) ---
    assert "services/mission/Dockerfile" in compose

    # --- gateway publishes 8080:80 (Chapter 7.1) ---
    assert "8080:80" in compose

    # --- mission service block: environment variables (Chapter 8.5) ---
    assert "LOG_LEVEL" in mission_block
    assert "COMMAND_SERVICE_URL" in mission_block
    assert "http://command:8001" in mission_block
    assert "SIMULATION_SERVICE_URL" in mission_block
    assert "http://simulation:8002" in mission_block
    assert "UVICORN_HOST" in mission_block
    assert "UVICORN_PORT" in mission_block
    # Port 8000 value is in the mission env block
    assert "8000" in mission_block

    # --- nginx routes /api/v1/session to mission:8000 (Chapter 7.1) ---
    assert "mission:8000" in nginx

    # --- nginx does NOT reference command: or simulation: upstreams ---
    # (non-existent upstreams cause nginx "host not found" at startup)
    assert (
        "command:" not in nginx
    ), "nginx.conf must not reference command: upstream (host not found at startup)"
    assert (
        "simulation:" not in nginx
    ), "nginx.conf must not reference simulation: upstream (host not found at startup)"

    # --- mission must not publish port 8000 to the host (Chapter 7.1) ---
    assert not re.search(
        r"^\s*-\s*[\"\']?8000:", mission_block, re.MULTILINE
    ), "mission service block must not publish port 8000 to the host"


def test_mission_infra_001_1_s2_given_running_stack_when_direct_mission_port_request_then_connection_refused():
    """MISSION-INFRA-001.1-S2: mission port is not exposed to the host.

    Static assertion: the mission service block in docker-compose.yml has
    no 'ports:' key. The live check (connection refused on localhost:8000)
    is a manual verification step documented alongside this scenario.
    """
    # GIVEN
    compose = _compose_text()
    mission_block = _mission_service_block(compose)

    # WHEN / THEN
    # No 'ports:' key inside the mission service block
    assert (
        "ports:" not in mission_block
    ), "mission service block must not contain a ports: key"


def test_mission_infra_001_1_cors_given_frontend_on_port_3000_when_gateway_configured_then_allows_that_origin_and_answers_preflight():
    """MISSION-INFRA-001.1 (gap): the SPA on :3000 calls the gateway on :8080.

    Chapter 7.1 and 7.2 place the browser calls across two origins, so the
    gateway must send CORS headers and answer the OPTIONS preflight that a
    JSON POST triggers. Static assertion on gateway/nginx.conf.
    """
    # GIVEN
    nginx = _gateway_config()

    # WHEN / THEN
    assert 'Access-Control-Allow-Origin "http://localhost:3000"' in nginx
    assert "Access-Control-Allow-Methods" in nginx
    assert "Access-Control-Allow-Headers" in nginx
    assert "Content-Type" in nginx
    assert "$request_method = OPTIONS" in nginx
    assert "return 204" in nginx
