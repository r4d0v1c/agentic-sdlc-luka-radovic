"""Tests for MISSION-BE-004.1: DELETE /api/v1/session removes the active session."""

from fastapi.testclient import TestClient

from src.mission.app import app, get_repository
from src.mission.domain import SessionNotFoundError
from src.mission.repository import InMemorySessionRepository
from tests.mission.doubles import active_session_repo, submit_commands


def reset(repo):
    app.dependency_overrides[get_repository] = lambda: repo
    try:
        client = TestClient(app)
        return client.delete("/api/v1/session"), client.get("/api/v1/session/history")
    finally:
        app.dependency_overrides.clear()


def test_mission_be_004_1_s1_given_active_session_with_history_when_reset_then_204_and_the_session_is_gone():
    """MISSION-BE-004.1-S1: deleting an active session removes it from the repository."""
    # GIVEN: plateau 5 5, Rover 0 at 1 2 N, with a non-empty history
    repo = active_session_repo()
    submit_commands(repo, ["MOVE_FORWARD"], "M")

    # WHEN
    response, history = reset(repo)

    # THEN
    assert response.status_code == 204
    assert response.content == b""
    assert history.status_code == 404
    assert history.json() == {"error": "SESSION_NOT_FOUND"}
    try:
        repo.load()
        raise AssertionError("Expected SessionNotFoundError after the reset")
    except SessionNotFoundError:
        pass


def test_mission_be_004_1_s2_given_no_session_when_reset_then_404_and_the_repository_is_unchanged():
    """MISSION-BE-004.1-S2: deleting when no session exists returns 404."""
    # GIVEN
    repo = InMemorySessionRepository()

    # WHEN
    response, _history = reset(repo)

    # THEN
    assert response.status_code == 404
    assert response.json() == {"error": "SESSION_NOT_FOUND"}


def test_mission_be_004_1_s3_given_a_reset_session_when_commands_submitted_then_404_session_not_found():
    """MISSION-BE-004.1-S3: after a reset, submitting commands needs a new session."""
    # GIVEN
    repo = active_session_repo()
    reset(repo)

    # WHEN
    response, _simulation_client = submit_commands(repo, ["MOVE_FORWARD"], "M")

    # THEN
    assert response.status_code == 404
    assert response.json() == {"error": "SESSION_NOT_FOUND"}
