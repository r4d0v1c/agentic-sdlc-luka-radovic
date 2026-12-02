"""Tests for MISSION-BE-003.1: GET /api/v1/session/history returns the replay data."""

from fastapi.testclient import TestClient

from src.mission.app import app, get_repository
from tests.mission.doubles import active_session_repo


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
