"""Contract tests for SIMULATION-INFRA-001.1 against the running runtime container.

Run against a freshly built image:
    docker build -t mars-rover .
    docker run -d --name mars-rover-e2e -p 8080:8080 mars-rover
    docker run --rm --network host -v "$PWD":/app -w /app mars-rover-test \\
        pytest tests/contract/test_simulation_infra_001_1.py -m contract -v
"""

import socket

import httpx
import pytest

from tests.contract.settings import GATEWAY_URL

pytestmark = pytest.mark.contract


def test_simulation_infra_001_1_s1_given_runtime_container_when_move_called_via_gateway_then_200():
    """SIMULATION-INFRA-001.1-S1: Simulation Service is reachable through nginx (proxied to 127.0.0.1:8002)."""
    # GIVEN
    probe_body = {
        "rover": {"x": 1, "y": 2, "heading": "N"},
        "operation": "MOVE_FORWARD",
        "plateau": {"width": 5, "height": 5},
        "occupied_positions": [],
    }

    # WHEN
    response = httpx.post(f"{GATEWAY_URL}/api/v1/simulation/move", json=probe_body)

    # THEN
    assert response.status_code == 200
    assert response.json()["rover"] == {"x": 1, "y": 3, "heading": "N"}


def test_simulation_infra_001_1_s2_given_running_container_when_tcp_to_8002_from_host_then_connection_refused():
    """SIMULATION-INFRA-001.1-S2: Simulation Service port 8002 is not reachable from the host."""
    # GIVEN / WHEN
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(1)
    result = sock.connect_ex(("localhost", 8002))
    sock.close()

    # THEN: connection refused (non-zero result) confirms loopback-only binding
    assert result != 0, "Port 8002 should not be reachable from the host"
