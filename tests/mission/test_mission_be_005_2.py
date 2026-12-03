"""MISSION-BE-005.2-S1: the Mission Service answers an unexpected error with 500.

Chapter 8.3: an unhandled exception returns HTTP 500 INTERNAL_ERROR and no stack
trace reaches the caller.
"""

from fastapi.testclient import TestClient

from src.mission.app import app, get_command_client, get_repository
from tests.mission.doubles import active_session_repo


class BrokenCommandClient:
    def parse(self, commands):
        raise RuntimeError("secret internal failure")


def test_mission_be_005_2_s1_given_command_client_raises_unexpected_error_when_commands_submitted_then_500_internal_error():
    """MISSION-BE-005.2-S1: Mission Service hides an unexpected error."""
    # GIVEN
    repo = active_session_repo()
    app.dependency_overrides[get_repository] = lambda: repo
    app.dependency_overrides[get_command_client] = lambda: BrokenCommandClient()
    client = TestClient(app, raise_server_exceptions=False)

    # WHEN
    try:
        response = client.post(
            "/api/v1/session/commands", json={"rover_index": 0, "commands": "M"}
        )
    finally:
        app.dependency_overrides.clear()

    # THEN
    assert response.status_code == 500
    assert response.json() == {
        "error": "INTERNAL_ERROR",
        "detail": "Unexpected server error",
    }
    assert "secret internal failure" not in response.text
    assert "Traceback" not in response.text
