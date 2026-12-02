"""Tests for SIMULATION-BE-003.1: the Simulation Service rejects moves onto an occupied cell."""

from fastapi.testclient import TestClient

from src.simulation.app import app

client = TestClient(app)


def move(rover, operation, occupied_positions):
    return client.post(
        "/api/v1/simulation/move",
        json={
            "rover": rover,
            "operation": operation,
            "plateau": {"width": 5, "height": 5},
            "occupied_positions": occupied_positions,
        },
    )


def test_simulation_be_003_1_s1_given_rover_2_2_n_and_2_3_occupied_when_move_forward_then_rover_unchanged_and_collision():
    """SIMULATION-BE-003.1-S1: MOVE_FORWARD north from (2,2) is rejected when (2,3) is occupied (QS-02)."""
    # GIVEN
    rover = {"x": 2, "y": 2, "heading": "N"}

    # WHEN
    response = move(rover, "MOVE_FORWARD", [{"x": 2, "y": 3}])

    # THEN
    assert response.status_code == 200
    assert response.json() == {"rover": rover, "rejection": "COLLISION"}
