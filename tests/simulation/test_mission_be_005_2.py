"""MISSION-BE-005.2-S3: the Simulation Service answers an unexpected error with 500.

Chapter 8.3: an unhandled exception returns HTTP 500 INTERNAL_ERROR and no stack
trace reaches the caller.
"""

from fastapi.testclient import TestClient

from src.simulation import app as simulation_app


def test_mission_be_005_2_s3_given_rules_raise_unexpected_error_when_move_called_then_500_internal_error(
    monkeypatch,
):
    """MISSION-BE-005.2-S3: Simulation Service hides an unexpected error."""

    # GIVEN
    def broken_rules(**kwargs):
        raise RuntimeError("secret internal failure")

    monkeypatch.setattr(simulation_app, "apply_operation", broken_rules)
    client = TestClient(simulation_app.app, raise_server_exceptions=False)

    # WHEN
    response = client.post(
        "/api/v1/simulation/move",
        json={
            "rover": {"x": 1, "y": 2, "heading": "N"},
            "operation": "MOVE_FORWARD",
            "plateau": {"width": 5, "height": 5},
            "occupied_positions": [],
        },
    )

    # THEN
    assert response.status_code == 500
    assert response.json() == {
        "error": "INTERNAL_ERROR",
        "detail": "Unexpected server error",
    }
    assert "secret internal failure" not in response.text
