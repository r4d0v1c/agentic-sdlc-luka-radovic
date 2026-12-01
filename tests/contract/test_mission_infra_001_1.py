"""Contract tests for MISSION-INFRA-001.1 against the running runtime container.

Run against a freshly built image:
    docker build -t mars-rover .
    docker run -d --name mars-rover-e2e -p 8080:8080 mars-rover
    docker run --rm --network host -v "$PWD":/app -w /app mars-rover-test \\
        pytest tests/contract/test_mission_infra_001_1.py -m contract -v
    docker rm -f mars-rover-e2e
"""

import os

import httpx
import pytest

GATEWAY_URL = os.environ.get("GATEWAY_URL", "http://localhost:8080")

pytestmark = pytest.mark.contract


def test_mission_infra_001_1_s1_given_runtime_container_when_post_session_then_200_via_nginx():
    """MISSION-INFRA-001.1-S1: Mission Service is reachable through nginx on port 8080."""
    # GIVEN
    body = {
        "plateau": {"width": 5, "height": 5},
        "rovers": [{"x": 1, "y": 2, "heading": "N"}],
    }

    # WHEN
    response = httpx.post(f"{GATEWAY_URL}/api/v1/session", json=body)

    # THEN
    assert response.status_code == 200
