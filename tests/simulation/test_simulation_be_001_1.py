"""Tests for SIMULATION-BE-001.1: Simulation Service applies a single Operation.

POST /api/v1/simulation/move on the Simulation Service (127.0.0.1:8002).
"""

from fastapi.testclient import TestClient

from src.simulation.app import app

client = TestClient(app)


def test_simulation_be_001_1_s1_given_rover_1_2_n_when_move_forward_then_rover_1_3_n():
    """SIMULATION-BE-001.1-S1: MOVE_FORWARD from 1 2 N moves rover to 1 3 N."""
    # GIVEN
    request_body = {
        "rover": {"x": 1, "y": 2, "heading": "N"},
        "operation": "MOVE_FORWARD",
        "plateau": {"width": 5, "height": 5},
        "occupied_positions": [],
    }

    # WHEN
    response = client.post("/api/v1/simulation/move", json=request_body)

    # THEN
    assert response.status_code == 200
    assert response.json() == {
        "rover": {"x": 1, "y": 3, "heading": "N"},
        "rejection": None,
    }


def test_simulation_be_001_1_s2_given_rover_2_2_n_when_turn_left_then_rover_2_2_w():
    """SIMULATION-BE-001.1-S2: TURN_LEFT from N rotates rover to face W, position unchanged."""
    # GIVEN
    request_body = {
        "rover": {"x": 2, "y": 2, "heading": "N"},
        "operation": "TURN_LEFT",
        "plateau": {"width": 5, "height": 5},
        "occupied_positions": [],
    }

    # WHEN
    response = client.post("/api/v1/simulation/move", json=request_body)

    # THEN
    assert response.status_code == 200
    assert response.json() == {
        "rover": {"x": 2, "y": 2, "heading": "W"},
        "rejection": None,
    }


def test_simulation_be_001_1_s3_given_rover_2_2_n_when_turn_right_then_rover_2_2_e():
    """SIMULATION-BE-001.1-S3: TURN_RIGHT from N rotates rover to face E, position unchanged."""
    # GIVEN
    request_body = {
        "rover": {"x": 2, "y": 2, "heading": "N"},
        "operation": "TURN_RIGHT",
        "plateau": {"width": 5, "height": 5},
        "occupied_positions": [],
    }

    # WHEN
    response = client.post("/api/v1/simulation/move", json=request_body)

    # THEN
    assert response.status_code == 200
    assert response.json() == {
        "rover": {"x": 2, "y": 2, "heading": "E"},
        "rejection": None,
    }
