"""End-to-end checks for MISSION-STORY-001 against a running stack.

Start the stack first: `docker compose up --build -d`. Then run from the host network:
`docker run --rm --network host -v "$PWD":/app -w /app kata-tests pytest tests/contract -m contract -v`

The browser part of each scenario (Plateau Form, Grid View) is covered by the
Vitest tests in frontend/src; these tests verify the same flow through the
real API Gateway and Mission Service.
"""

import os

import httpx
import pytest

GATEWAY_URL = os.environ.get("GATEWAY_URL", "http://localhost:8080")
FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:3000")
FRONTEND_ORIGIN = "http://localhost:3000"

pytestmark = pytest.mark.contract


def post_session(body):
    return httpx.post(
        f"{GATEWAY_URL}/api/v1/session", json=body, headers={"Origin": FRONTEND_ORIGIN}
    )


def test_mission_story_001_s1_given_no_session_when_player_submits_two_rovers_then_session_confirmed_via_gateway():
    """MISSION-STORY-001-S1: Create a session with two rovers on a 5x5 plateau."""
    # GIVEN
    body = {
        "plateau": {"width": 5, "height": 5},
        "rovers": [
            {"x": 1, "y": 2, "heading": "N"},
            {"x": 3, "y": 3, "heading": "E"},
        ],
    }

    # WHEN
    response = post_session(body)

    # THEN
    assert response.status_code == 200
    assert response.json() == {**body, "history": []}
    assert response.headers["access-control-allow-origin"] == FRONTEND_ORIGIN


def test_mission_story_001_s2_given_existing_session_when_player_submits_new_one_then_it_replaces_the_old_session():
    """MISSION-STORY-001-S2: Create a session replacing an existing session."""
    # GIVEN
    first = {
        "plateau": {"width": 3, "height": 3},
        "rovers": [{"x": 0, "y": 0, "heading": "N"}],
    }
    assert post_session(first).status_code == 200
    second = {
        "plateau": {"width": 5, "height": 5},
        "rovers": [{"x": 1, "y": 2, "heading": "N"}],
    }

    # WHEN
    response = post_session(second)

    # THEN
    assert response.status_code == 200
    assert response.json() == {**second, "history": []}
    history = httpx.get(f"{GATEWAY_URL}/api/v1/session/history")
    assert history.status_code == 200
    assert history.json() == {"history": []}


def test_mission_story_001_s3_given_two_rovers_in_one_cell_when_player_submits_then_422_overlapping_rovers_and_session_kept():
    """MISSION-STORY-001-S3: Reject session creation when two rovers share a cell."""
    # GIVEN
    valid = {
        "plateau": {"width": 5, "height": 5},
        "rovers": [{"x": 1, "y": 2, "heading": "N"}],
    }
    assert post_session(valid).status_code == 200
    overlapping = {
        "plateau": {"width": 5, "height": 5},
        "rovers": [
            {"x": 2, "y": 2, "heading": "N"},
            {"x": 2, "y": 2, "heading": "E"},
        ],
    }

    # WHEN
    response = post_session(overlapping)

    # THEN
    assert response.status_code == 422
    assert response.json() == {
        "error": "OVERLAPPING_ROVERS",
        "detail": "Two or more rovers share the same initial cell",
    }
    assert httpx.get(f"{GATEWAY_URL}/api/v1/session/history").status_code == 200


def test_mission_story_001_s4_given_rover_outside_plateau_when_player_submits_then_422_rover_out_of_bounds():
    """MISSION-STORY-001-S4: Reject session creation when a rover is outside the plateau."""
    # GIVEN
    body = {
        "plateau": {"width": 3, "height": 3},
        "rovers": [{"x": 5, "y": 5, "heading": "N"}],
    }

    # WHEN
    response = post_session(body)

    # THEN
    assert response.status_code == 422
    assert response.json() == {
        "error": "ROVER_OUT_OF_BOUNDS",
        "detail": "Rover 0 position (5, 5) is outside the plateau (3, 3)",
    }


def test_mission_story_001_frontend_given_stack_running_when_opening_port_3000_then_the_react_app_is_served():
    """MISSION-STORY-001 (E2E): the Plateau Form app is reachable at localhost:3000."""
    # WHEN
    response = httpx.get(FRONTEND_URL)

    # THEN
    assert response.status_code == 200
    assert '<div id="root">' in response.text
