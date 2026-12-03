"""MISSION-BE-005.2-S2: the Command Service answers an unexpected error with 500.

Chapter 8.3: an unhandled exception returns HTTP 500 INTERNAL_ERROR and no stack
trace reaches the caller.
"""

from fastapi.testclient import TestClient

from src.command import app as command_app


def test_mission_be_005_2_s2_given_parser_raises_unexpected_error_when_parse_called_then_500_internal_error(
    monkeypatch,
):
    """MISSION-BE-005.2-S2: Command Service hides an unexpected error."""

    # GIVEN
    def broken_parser(commands):
        raise RuntimeError("secret internal failure")

    monkeypatch.setattr(command_app, "parse_commands", broken_parser)
    client = TestClient(command_app.app, raise_server_exceptions=False)

    # WHEN
    response = client.post("/api/v1/commands/parse", json={"commands": "M"})

    # THEN
    assert response.status_code == 500
    assert response.json() == {
        "error": "INTERNAL_ERROR",
        "detail": "Unexpected server error",
    }
    assert "secret internal failure" not in response.text
