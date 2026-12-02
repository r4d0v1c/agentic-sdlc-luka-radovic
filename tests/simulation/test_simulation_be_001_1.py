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


def test_simulation_be_001_1_s4_given_rover_0_0_n_when_turn_left_four_times_then_heading_n_again():
    """SIMULATION-BE-001.1-S4: Four TURN_LEFT calls return the rover to its original heading."""
    # GIVEN
    request_body = {
        "rover": {"x": 0, "y": 0, "heading": "N"},
        "operation": "TURN_LEFT",
        "plateau": {"width": 5, "height": 5},
        "occupied_positions": [],
    }
    expected_headings = ["W", "S", "E", "N"]

    # WHEN: four calls, each using the heading returned by the previous call
    for expected in expected_headings:
        response = client.post("/api/v1/simulation/move", json=request_body)

        # THEN
        assert response.status_code == 200
        body = response.json()
        assert body["rover"]["heading"] == expected
        assert body["rover"]["x"] == 0
        assert body["rover"]["y"] == 0
        assert body["rejection"] is None
        request_body["rover"]["heading"] = expected


def test_simulation_be_001_1_s5_given_rover_2_2_n_when_move_forward_then_rover_2_3_n():
    """SIMULATION-BE-001.1-S5: MOVE_FORWARD heading N increments y by 1."""
    # GIVEN
    request_body = {
        "rover": {"x": 2, "y": 2, "heading": "N"},
        "operation": "MOVE_FORWARD",
        "plateau": {"width": 5, "height": 5},
        "occupied_positions": [],
    }

    # WHEN
    response = client.post("/api/v1/simulation/move", json=request_body)

    # THEN
    assert response.status_code == 200
    assert response.json() == {
        "rover": {"x": 2, "y": 3, "heading": "N"},
        "rejection": None,
    }


def test_simulation_be_001_1_s6_given_rover_2_2_e_when_move_forward_then_rover_3_2_e():
    """SIMULATION-BE-001.1-S6: MOVE_FORWARD heading E increments x by 1."""
    # GIVEN
    request_body = {
        "rover": {"x": 2, "y": 2, "heading": "E"},
        "operation": "MOVE_FORWARD",
        "plateau": {"width": 5, "height": 5},
        "occupied_positions": [],
    }

    # WHEN
    response = client.post("/api/v1/simulation/move", json=request_body)

    # THEN
    assert response.status_code == 200
    assert response.json() == {
        "rover": {"x": 3, "y": 2, "heading": "E"},
        "rejection": None,
    }


def test_simulation_be_001_1_s7_given_rover_2_2_s_when_move_forward_then_rover_2_1_s():
    """SIMULATION-BE-001.1-S7: MOVE_FORWARD heading S decrements y by 1."""
    # GIVEN
    request_body = {
        "rover": {"x": 2, "y": 2, "heading": "S"},
        "operation": "MOVE_FORWARD",
        "plateau": {"width": 5, "height": 5},
        "occupied_positions": [],
    }

    # WHEN
    response = client.post("/api/v1/simulation/move", json=request_body)

    # THEN
    assert response.status_code == 200
    assert response.json() == {
        "rover": {"x": 2, "y": 1, "heading": "S"},
        "rejection": None,
    }


def test_simulation_be_001_1_s8_given_rover_2_2_w_when_move_forward_then_rover_1_2_w():
    """SIMULATION-BE-001.1-S8: MOVE_FORWARD heading W decrements x by 1."""
    # GIVEN
    request_body = {
        "rover": {"x": 2, "y": 2, "heading": "W"},
        "operation": "MOVE_FORWARD",
        "plateau": {"width": 5, "height": 5},
        "occupied_positions": [],
    }

    # WHEN
    response = client.post("/api/v1/simulation/move", json=request_body)

    # THEN
    assert response.status_code == 200
    assert response.json() == {
        "rover": {"x": 1, "y": 2, "heading": "W"},
        "rejection": None,
    }
