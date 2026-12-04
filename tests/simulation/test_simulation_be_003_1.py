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


def test_simulation_be_003_1_s2_given_rover_1_3_e_and_2_3_occupied_when_move_forward_then_rover_unchanged_and_collision():
    """SIMULATION-BE-003.1-S2: MOVE_FORWARD east is rejected when the east cell is occupied."""
    # GIVEN
    rover = {"x": 1, "y": 3, "heading": "E"}

    # WHEN
    response = move(rover, "MOVE_FORWARD", [{"x": 2, "y": 3}])

    # THEN
    assert response.status_code == 200
    assert response.json() == {"rover": rover, "rejection": "COLLISION"}


def test_simulation_be_003_1_s3_given_another_cell_occupied_when_move_forward_then_rover_moves():
    """SIMULATION-BE-003.1-S3: MOVE_FORWARD is accepted when the target cell is not occupied."""
    # GIVEN
    rover = {"x": 2, "y": 2, "heading": "N"}

    # WHEN
    response = move(rover, "MOVE_FORWARD", [{"x": 3, "y": 3}])

    # THEN
    assert response.status_code == 200
    assert response.json() == {
        "rover": {"x": 2, "y": 3, "heading": "N"},
        "rejection": None,
    }


def test_simulation_be_003_1_s4_given_north_cell_occupied_when_turn_left_then_turn_is_never_rejected():
    """SIMULATION-BE-003.1-S4: turn commands are never rejected for collision."""
    # GIVEN
    rover = {"x": 2, "y": 2, "heading": "N"}

    # WHEN
    response = move(rover, "TURN_LEFT", [{"x": 2, "y": 3}])

    # THEN
    assert response.status_code == 200
    assert response.json() == {
        "rover": {"x": 2, "y": 2, "heading": "W"},
        "rejection": None,
    }


def test_simulation_be_003_1_s5_given_no_occupied_positions_when_move_forward_then_rover_moves():
    """SIMULATION-BE-003.1-S5: empty occupied_positions never triggers a collision."""
    # GIVEN
    rover = {"x": 2, "y": 2, "heading": "N"}

    # WHEN
    response = move(rover, "MOVE_FORWARD", [])

    # THEN
    assert response.status_code == 200
    assert response.json() == {
        "rover": {"x": 2, "y": 3, "heading": "N"},
        "rejection": None,
    }
