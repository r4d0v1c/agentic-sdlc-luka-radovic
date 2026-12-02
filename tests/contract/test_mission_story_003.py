"""End-to-end checks for MISSION-STORY-003 against the running runtime container.

The replay itself runs in the browser from the fetched history (Chapter 6.5);
these checks verify the history the replay is built from.
"""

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
    response = httpx.post(
        f"{GATEWAY_URL}/api/v1/session/commands",
        json={"rover_index": rover_index, "commands": commands},
    )
    assert response.status_code == 200


def fetch_history():
    return httpx.get(f"{GATEWAY_URL}/api/v1/session/history")


def position(step):
    return {**step["resulting_position"], "heading": step["resulting_heading"]}


def test_mission_story_003_s1_given_the_official_kata_sample_when_history_fetched_then_19_steps_replay_to_1_3_n_and_5_1_e():
    """MISSION-STORY-003-S1: the player replays the official kata sample step by step."""
    # GIVEN
    initial = [{"x": 1, "y": 2, "heading": "N"}, {"x": 3, "y": 3, "heading": "E"}]
    start_session(initial)
    send_commands(0, "LMLMLMLMM")
    send_commands(1, "MMRMMRMRRM")

    # WHEN
    response = fetch_history()

    # THEN
    assert response.status_code == 200
    body = response.json()
    assert body["initial_rovers"] == initial
    assert len(body["history"]) == 19
    assert position(body["history"][8]) == {"x": 1, "y": 3, "heading": "N"}
    assert position(body["history"][18]) == {"x": 5, "y": 1, "heading": "E"}


def test_mission_story_003_s2_given_mm_submitted_when_history_fetched_then_each_step_holds_the_state_to_step_back_to():
    """MISSION-STORY-003-S2: every step carries the full state, so Previous Step can re-derive the grid."""
    # GIVEN
    start_session([{"x": 2, "y": 2, "heading": "N"}])
    send_commands(0, "MM")

    # WHEN
    response = fetch_history()

    # THEN
    assert response.status_code == 200
    history = response.json()["history"]
    assert [position(step) for step in history] == [
        {"x": 2, "y": 3, "heading": "N"},
        {"x": 2, "y": 4, "heading": "N"},
    ]


def test_mission_story_003_s3_given_a_rejected_move_when_history_fetched_then_the_step_is_marked_out_of_bounds():
    """MISSION-STORY-003-S3: a rejected step stays in the history with its rejection for the replay indicator."""
    # GIVEN
    start_session([{"x": 0, "y": 0, "heading": "S"}])
    send_commands(0, "M")

    # WHEN
    response = fetch_history()

    # THEN
    assert response.status_code == 200
    [step] = response.json()["history"]
    assert step["rejection"] == "OUT_OF_BOUNDS"
    assert position(step) == {"x": 0, "y": 0, "heading": "S"}


def test_mission_story_003_s4_given_no_session_when_history_fetched_then_404_session_not_found():
    """MISSION-STORY-003-S4: fetching the history without a session returns 404."""
    # GIVEN: the session is reset, so none exists
    httpx.delete(f"{GATEWAY_URL}/api/v1/session")

    # WHEN
    response = fetch_history()

    # THEN
    assert response.status_code == 404
    assert response.json() == {"error": "SESSION_NOT_FOUND"}
