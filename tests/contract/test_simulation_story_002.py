"""End-to-end checks for SIMULATION-STORY-002 against the running runtime container."""

import httpx
import pytest

from tests.contract.settings import GATEWAY_URL

pytestmark = pytest.mark.contract


def start_session(rover):
    response = httpx.post(
        f"{GATEWAY_URL}/api/v1/session",
        json={"plateau": {"width": 5, "height": 5}, "rovers": [rover]},
    )
    assert response.status_code == 200


def send_commands(commands):
    return httpx.post(
        f"{GATEWAY_URL}/api/v1/session/commands",
        json={"rover_index": 0, "commands": commands},
    )


def test_simulation_story_002_s1_given_rover_0_0_s_when_m_submitted_then_rover_stays_and_step_out_of_bounds():
    """SIMULATION-STORY-002-S1: MOVE_FORWARD rejected at the south edge facing S."""
    # GIVEN
    start_session({"x": 0, "y": 0, "heading": "S"})

    # WHEN
    response = send_commands("M")

    # THEN
    assert response.status_code == 200
    body = response.json()
    assert body["rovers"][0] == {"x": 0, "y": 0, "heading": "S"}
    assert body["steps"][0]["rejection"] == "OUT_OF_BOUNDS"


def test_simulation_story_002_s2_given_rover_2_5_n_when_m_submitted_then_rover_stays_and_step_out_of_bounds():
    """SIMULATION-STORY-002-S2: MOVE_FORWARD rejected at the north edge facing N."""
    # GIVEN
    start_session({"x": 2, "y": 5, "heading": "N"})

    # WHEN
    response = send_commands("M")

    # THEN
    assert response.status_code == 200
    body = response.json()
    assert body["rovers"][0] == {"x": 2, "y": 5, "heading": "N"}
    assert body["steps"][0]["rejection"] == "OUT_OF_BOUNDS"


def test_simulation_story_002_s3_given_rover_5_2_e_when_m_submitted_then_rover_stays_and_step_out_of_bounds():
    """SIMULATION-STORY-002-S3: MOVE_FORWARD rejected at the east edge facing E."""
    # GIVEN
    start_session({"x": 5, "y": 2, "heading": "E"})

    # WHEN
    response = send_commands("M")

    # THEN
    assert response.status_code == 200
    body = response.json()
    assert body["rovers"][0] == {"x": 5, "y": 2, "heading": "E"}
    assert body["steps"][0]["rejection"] == "OUT_OF_BOUNDS"


def test_simulation_story_002_s4_given_rover_0_0_s_when_mr_submitted_then_rejected_step_is_recorded_and_turn_succeeds():
    """SIMULATION-STORY-002-S4: a rejected move is recorded and the next operation still runs."""
    # GIVEN
    start_session({"x": 0, "y": 0, "heading": "S"})

    # WHEN
    response = send_commands("MR")

    # THEN
    assert response.status_code == 200
    body = response.json()
    assert body["rovers"][0] == {"x": 0, "y": 0, "heading": "W"}
    assert [step["rejection"] for step in body["steps"]] == ["OUT_OF_BOUNDS", None]
