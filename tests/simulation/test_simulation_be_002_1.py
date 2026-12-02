"""Tests for SIMULATION-BE-002.1: the Simulation Service rejects moves off the plateau.

Bounds are inclusive: a plateau "5 5" spans x 0..5 and y 0..5 (Chapter 5).
"""

from fastapi.testclient import TestClient

from src.simulation.app import app

client = TestClient(app)


def move(rover, operation):
    return client.post(
        "/api/v1/simulation/move",
        json={
            "rover": rover,
            "operation": operation,
            "plateau": {"width": 5, "height": 5},
            "occupied_positions": [],
        },
    )


def test_simulation_be_002_1_s1_given_rover_0_0_s_when_move_forward_then_rover_unchanged_and_out_of_bounds():
    """SIMULATION-BE-002.1-S1: MOVE_FORWARD south from (0,0) on plateau 5 5 is rejected."""
    # GIVEN
    rover = {"x": 0, "y": 0, "heading": "S"}

    # WHEN
    response = move(rover, "MOVE_FORWARD")

    # THEN
    assert response.status_code == 200
    assert response.json() == {"rover": rover, "rejection": "OUT_OF_BOUNDS"}


def test_simulation_be_002_1_s2_given_rover_2_5_n_when_move_forward_then_rover_unchanged_and_out_of_bounds():
    """SIMULATION-BE-002.1-S2: MOVE_FORWARD north from (2,5) on plateau 5 5 is rejected."""
    # GIVEN: the rover stands on the top row (y = height)
    rover = {"x": 2, "y": 5, "heading": "N"}

    # WHEN
    response = move(rover, "MOVE_FORWARD")

    # THEN
    assert response.status_code == 200
    assert response.json() == {"rover": rover, "rejection": "OUT_OF_BOUNDS"}


def test_simulation_be_002_1_s3_given_rover_5_2_e_when_move_forward_then_rover_unchanged_and_out_of_bounds():
    """SIMULATION-BE-002.1-S3: MOVE_FORWARD east from (5,2) on plateau 5 5 is rejected."""
    # GIVEN: the rover stands on the right column (x = width)
    rover = {"x": 5, "y": 2, "heading": "E"}

    # WHEN
    response = move(rover, "MOVE_FORWARD")

    # THEN
    assert response.status_code == 200
    assert response.json() == {"rover": rover, "rejection": "OUT_OF_BOUNDS"}


def test_simulation_be_002_1_s4_given_rover_0_0_s_when_turn_left_then_rover_faces_e_and_no_rejection():
    """SIMULATION-BE-002.1-S4: turn commands at the boundary are never rejected."""
    # GIVEN: the rover stands in the corner facing off the plateau
    rover = {"x": 0, "y": 0, "heading": "S"}

    # WHEN
    response = move(rover, "TURN_LEFT")

    # THEN
    assert response.status_code == 200
    assert response.json() == {
        "rover": {"x": 0, "y": 0, "heading": "E"},
        "rejection": None,
    }
