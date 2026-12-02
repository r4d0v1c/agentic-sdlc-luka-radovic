"""Tests for MISSION-BE-003.1: GET /api/v1/session/history returns the replay data."""

from fastapi.testclient import TestClient

from src.mission.app import app, get_repository
from src.mission.domain import Rover
from src.mission.repository import InMemorySessionRepository
from tests.mission.doubles import active_session_repo, submit_commands


def get_history(repo):
    app.dependency_overrides[get_repository] = lambda: repo
    try:
        return TestClient(app).get("/api/v1/session/history")
    finally:
        app.dependency_overrides.clear()


def test_mission_be_003_1_s1_given_new_session_when_history_fetched_then_initial_rovers_and_empty_history():
    """MISSION-BE-003.1-S1: returns initial_rovers and an empty history after session creation."""
    # GIVEN: Rover 0 at 1 2 N and Rover 1 at 3 3 E, no commands yet
    repo = active_session_repo()

    # WHEN
    response = get_history(repo)

    # THEN
    assert response.status_code == 200
    assert response.json() == {
        "initial_rovers": [
            {"x": 1, "y": 2, "heading": "N"},
            {"x": 3, "y": 3, "heading": "E"},
        ],
        "history": [],
    }


def test_mission_be_003_1_s2_given_lmlmlmlmm_submitted_when_history_fetched_then_9_steps_ending_at_1_3_n():
    """MISSION-BE-003.1-S2: returns the full step history after commands were submitted."""
    # GIVEN: Rover 0 at 1 2 N ran LMLMLMLMM
    repo = active_session_repo(rovers=[Rover(x=1, y=2, heading="N")])
    operations = ["TURN_LEFT", "MOVE_FORWARD"] * 4 + ["MOVE_FORWARD"]
    submit_commands(repo, operations, "LMLMLMLMM")

    # WHEN
    response = get_history(repo)

    # THEN
    assert response.status_code == 200
    body = response.json()
    assert body["initial_rovers"] == [{"x": 1, "y": 2, "heading": "N"}]
    assert len(body["history"]) == 9
    assert body["history"][-1] == {
        "rover_index": 0,
        "operation": "MOVE_FORWARD",
        "resulting_position": {"x": 1, "y": 3},
        "resulting_heading": "N",
        "rejection": None,
    }


def test_mission_be_003_1_s3_given_rejected_move_when_history_fetched_then_the_step_carries_out_of_bounds():
    """MISSION-BE-003.1-S3: returns history including rejected steps."""
    # GIVEN: Rover 0 at 0 0 S ran M, which leaves the plateau
    repo = active_session_repo(rovers=[Rover(x=0, y=0, heading="S")])
    submit_commands(repo, ["MOVE_FORWARD"], "M")

    # WHEN
    response = get_history(repo)

    # THEN
    assert response.status_code == 200
    [step] = response.json()["history"]
    assert step["rejection"] == "OUT_OF_BOUNDS"
    assert step["resulting_position"] == {"x": 0, "y": 0}


def test_mission_be_003_1_s4_given_no_session_when_history_fetched_then_404_session_not_found():
    """MISSION-BE-003.1-S4: returns 404 when no active session exists."""
    # GIVEN
    repo = InMemorySessionRepository()

    # WHEN
    response = get_history(repo)

    # THEN
    assert response.status_code == 404
    assert response.json() == {"error": "SESSION_NOT_FOUND"}
