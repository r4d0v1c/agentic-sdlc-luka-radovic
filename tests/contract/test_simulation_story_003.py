"""End-to-end checks for SIMULATION-STORY-003 against the running runtime container."""

import httpx
import pytest

from tests.contract.settings import GATEWAY_URL

pytestmark = pytest.mark.contract


def start_session(rovers):
    response = httpx.post(
        f"{GATEWAY_URL}/api/v1/session",
        json={"plateau": {"width": 5, "height": 5}, "rovers": rovers},
    )
    assert response.status_code == 200


def send_commands(rover_index, commands):
    return httpx.post(
        f"{GATEWAY_URL}/api/v1/session/commands",
        json={"rover_index": rover_index, "commands": commands},
    )


def test_simulation_story_003_s1_given_rover_1_ahead_when_rover_0_moves_then_it_stays_and_the_step_is_a_collision():
    """SIMULATION-STORY-003-S1: MOVE_FORWARD rejected when the target cell holds another rover (QS-02)."""
    # GIVEN
    start_session([{"x": 2, "y": 2, "heading": "N"}, {"x": 2, "y": 3, "heading": "N"}])

    # WHEN
    response = send_commands(0, "M")

    # THEN
    assert response.status_code == 200
    body = response.json()
    assert body["rovers"][0] == {"x": 2, "y": 2, "heading": "N"}
    assert body["steps"][0]["rejection"] == "COLLISION"


def test_simulation_story_003_s2_given_rovers_side_by_side_when_rover_0_moves_east_then_collision():
    """SIMULATION-STORY-003-S2: MOVE_FORWARD rejected when two rovers stand on adjacent cells horizontally."""
    # GIVEN
    start_session([{"x": 1, "y": 3, "heading": "E"}, {"x": 2, "y": 3, "heading": "N"}])

    # WHEN
    response = send_commands(0, "M")

    # THEN
    assert response.status_code == 200
    body = response.json()
    assert body["rovers"][0] == {"x": 1, "y": 3, "heading": "E"}
    assert body["steps"][0]["rejection"] == "COLLISION"


def test_simulation_story_003_s3_given_rover_1_ahead_when_ml_submitted_then_collision_step_then_turn_to_w():
    """SIMULATION-STORY-003-S3: the rejected collision step is recorded and the next operation still runs."""
    # GIVEN
    start_session([{"x": 2, "y": 2, "heading": "N"}, {"x": 2, "y": 3, "heading": "N"}])

    # WHEN
    response = send_commands(0, "ML")

    # THEN
    assert response.status_code == 200
    body = response.json()
    assert body["rovers"][0] == {"x": 2, "y": 2, "heading": "W"}
    assert [step["rejection"] for step in body["steps"]] == ["COLLISION", None]


def test_simulation_story_003_s4_given_rejected_rover_0_when_rover_1_moves_then_rover_1_moves_and_rover_0_is_unaffected():
    """SIMULATION-STORY-003-S4: Rover 1 is not affected by the rejected collision move of Rover 0."""
    # GIVEN
    start_session([{"x": 2, "y": 2, "heading": "N"}, {"x": 2, "y": 3, "heading": "N"}])
    first = send_commands(0, "M")

    # WHEN
    second = send_commands(1, "M")

    # THEN
    assert first.status_code == 200
    assert first.json()["steps"][0]["rejection"] == "COLLISION"
    assert second.status_code == 200
    body = second.json()
    assert body["rovers"][0] == {"x": 2, "y": 2, "heading": "N"}
    assert body["rovers"][1] == {"x": 2, "y": 4, "heading": "N"}
    assert body["steps"][0]["rejection"] is None
