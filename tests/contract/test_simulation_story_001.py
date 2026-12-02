"""End-to-end checks for SIMULATION-STORY-001 against the running runtime container.

Build and start the container first:
    docker build -t mars-rover .
    docker run -d --name mars-rover-e2e -p 8080:8080 mars-rover

Then run from a mars-rover-test container on the host network:
    docker run --rm --network host -v "$PWD":/app -w /app mars-rover-test \\
        pytest tests/contract -m contract -v
"""

import httpx
import pytest

from tests.contract.settings import GATEWAY_URL

pytestmark = pytest.mark.contract


def post_session(rovers):
    return httpx.post(
        f"{GATEWAY_URL}/api/v1/session",
        json={
            "plateau": {"width": 5, "height": 5},
            "rovers": rovers,
        },
    )


def post_commands(rover_index, commands):
    return httpx.post(
        f"{GATEWAY_URL}/api/v1/session/commands",
        json={"rover_index": rover_index, "commands": commands},
    )


TWO_KATA_ROVERS = [
    {"x": 1, "y": 2, "heading": "N"},
    {"x": 3, "y": 3, "heading": "E"},
]


def test_simulation_story_001_s1_given_active_session_when_rover_0_submits_lmlmlmlmm_then_final_position_1_3_n():
    """SIMULATION-STORY-001-S1: Rover 0 completes LMLMLMLMM from 1 2 N and ends at 1 3 N."""
    # GIVEN
    assert post_session(TWO_KATA_ROVERS).status_code == 200

    # WHEN
    response = post_commands(0, "LMLMLMLMM")

    # THEN
    assert response.status_code == 200
    body = response.json()
    assert body["rovers"][0] == {"x": 1, "y": 3, "heading": "N"}
    assert len(body["steps"]) == 9
    assert all(step["rejection"] is None for step in body["steps"])


def test_simulation_story_001_s2_given_active_session_when_rover_1_submits_mmrmmrmrrm_then_final_position_5_1_e():
    """SIMULATION-STORY-001-S2: Rover 1 completes MMRMMRMRRM from 3 3 E and ends at 5 1 E."""
    # GIVEN
    assert post_session(TWO_KATA_ROVERS).status_code == 200

    # WHEN
    response = post_commands(1, "MMRMMRMRRM")

    # THEN
    assert response.status_code == 200
    body = response.json()
    assert body["rovers"][1] == {"x": 5, "y": 1, "heading": "E"}
    assert len(body["steps"]) == 10
    assert all(step["rejection"] is None for step in body["steps"])


def test_simulation_story_001_s3_given_rover_2_2_n_when_submits_m_then_final_position_2_3_n():
    """SIMULATION-STORY-001-S3: Single MOVE_FORWARD increments y when heading is N."""
    # GIVEN
    assert post_session([{"x": 2, "y": 2, "heading": "N"}]).status_code == 200

    # WHEN
    response = post_commands(0, "M")

    # THEN
    assert response.status_code == 200
    body = response.json()
    assert body["rovers"][0] == {"x": 2, "y": 3, "heading": "N"}
    assert len(body["steps"]) == 1
    assert body["steps"][0]["rejection"] is None


def test_simulation_story_001_s4_given_rover_2_2_n_when_submits_l_then_final_heading_w():
    """SIMULATION-STORY-001-S4: TURN_LEFT rotates the heading counter-clockwise to W."""
    # GIVEN
    assert post_session([{"x": 2, "y": 2, "heading": "N"}]).status_code == 200

    # WHEN
    response = post_commands(0, "L")

    # THEN
    assert response.status_code == 200
    body = response.json()
    assert body["rovers"][0] == {"x": 2, "y": 2, "heading": "W"}
    assert len(body["steps"]) == 1
    assert body["steps"][0]["rejection"] is None


def test_simulation_story_001_s5_given_rover_2_2_n_when_submits_r_then_final_heading_e():
    """SIMULATION-STORY-001-S5: TURN_RIGHT rotates the heading clockwise to E."""
    # GIVEN
    assert post_session([{"x": 2, "y": 2, "heading": "N"}]).status_code == 200

    # WHEN
    response = post_commands(0, "R")

    # THEN
    assert response.status_code == 200
    body = response.json()
    assert body["rovers"][0] == {"x": 2, "y": 2, "heading": "E"}
    assert len(body["steps"]) == 1
    assert body["steps"][0]["rejection"] is None


def test_simulation_story_001_s6_given_official_kata_sample_when_both_command_strings_submitted_then_1_3_n_and_5_1_e():
    """SIMULATION-STORY-001-S6: Official kata sample, two rovers on plateau 5 5 (QS-01)."""
    # GIVEN
    assert post_session(TWO_KATA_ROVERS).status_code == 200

    # WHEN
    first = post_commands(0, "LMLMLMLMM")
    second = post_commands(1, "MMRMMRMRRM")

    # THEN
    assert first.status_code == 200
    assert second.status_code == 200

    # Rover 0 final position and heading: 1 3 N
    body = second.json()
    assert body["rovers"][0] == {"x": 1, "y": 3, "heading": "N"}
    # Rover 1 final position and heading: 5 1 E
    assert body["rovers"][1] == {"x": 5, "y": 1, "heading": "E"}

    # All 9 steps for Rover 0 and all 10 steps for Rover 1 have rejection null
    first_steps = first.json()["steps"]
    second_steps = second.json()["steps"]
    assert len(first_steps) == 9
    assert len(second_steps) == 10
    assert all(step["rejection"] is None for step in first_steps + second_steps)

    # The step history holds both submissions (9 + 10 = 19 steps)
    history = httpx.get(f"{GATEWAY_URL}/api/v1/session/history")
    assert history.status_code == 200
    assert len(history.json()["history"]) == 19
