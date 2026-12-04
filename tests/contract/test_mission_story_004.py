"""End-to-end checks for MISSION-STORY-004 against the running runtime container."""

import httpx
import pytest

from tests.contract.settings import GATEWAY_URL

pytestmark = pytest.mark.contract

SESSION_URL = f"{GATEWAY_URL}/api/v1/session"


def start_session(plateau, rovers):
    response = httpx.post(SESSION_URL, json={"plateau": plateau, "rovers": rovers})
    assert response.status_code == 200
    return response


def test_mission_story_004_s1_given_session_with_history_when_reset_then_204_and_the_session_is_gone():
    """MISSION-STORY-004-S1: resetting an active session clears it."""
    # GIVEN
    start_session(
        {"width": 5, "height": 5},
        [{"x": 1, "y": 2, "heading": "N"}, {"x": 3, "y": 3, "heading": "E"}],
    )
    httpx.post(f"{SESSION_URL}/commands", json={"rover_index": 0, "commands": "M"})

    # WHEN
    response = httpx.delete(SESSION_URL)

    # THEN
    assert response.status_code == 204
    assert httpx.get(f"{SESSION_URL}/history").status_code == 404


def test_mission_story_004_s2_given_no_session_when_reset_then_404_session_not_found():
    """MISSION-STORY-004-S2: a reset without a session returns 404."""
    # GIVEN: whatever session exists is reset first
    httpx.delete(SESSION_URL)

    # WHEN
    response = httpx.delete(SESSION_URL)

    # THEN
    assert response.status_code == 404
    assert response.json() == {"error": "SESSION_NOT_FOUND"}


def test_mission_story_004_s3_given_a_reset_session_when_history_fetched_then_404_session_not_found():
    """MISSION-STORY-004-S3: after a reset, the history is gone."""
    # GIVEN
    start_session({"width": 5, "height": 5}, [{"x": 1, "y": 2, "heading": "N"}])
    assert httpx.delete(SESSION_URL).status_code == 204

    # WHEN
    response = httpx.get(f"{SESSION_URL}/history")

    # THEN
    assert response.status_code == 404
    assert response.json() == {"error": "SESSION_NOT_FOUND"}


def test_mission_story_004_s4_given_a_reset_session_when_a_new_session_is_created_on_3_3_then_only_the_new_one_exists():
    """MISSION-STORY-004-S4: after a reset, a new session can be created on a different plateau."""
    # GIVEN
    start_session({"width": 5, "height": 5}, [{"x": 1, "y": 2, "heading": "N"}])
    assert httpx.delete(SESSION_URL).status_code == 204

    # WHEN
    response = start_session(
        {"width": 3, "height": 3}, [{"x": 0, "y": 0, "heading": "N"}]
    )

    # THEN
    assert response.json() == {
        "plateau": {"width": 3, "height": 3},
        "rovers": [{"x": 0, "y": 0, "heading": "N"}],
        "history": [],
    }
