"""Contract tests for MISSION-INFRA-001.2 against the running runtime container."""

import os

import httpx
import pytest

GATEWAY_URL = os.environ.get("GATEWAY_URL", "http://localhost:8080")

pytestmark = pytest.mark.contract


def test_mission_infra_001_2_s1_given_session_created_in_running_container_when_get_history_then_200_empty_history():
    """MISSION-INFRA-001.2-S1: Session persists within a running container."""
    # GIVEN
    httpx.post(
        f"{GATEWAY_URL}/api/v1/session",
        json={
            "plateau": {"width": 5, "height": 5},
            "rovers": [{"x": 1, "y": 2, "heading": "N"}],
        },
    )

    # WHEN
    response = httpx.get(f"{GATEWAY_URL}/api/v1/session/history")

    # THEN
    assert response.status_code == 200
    assert response.json()["history"] == []
