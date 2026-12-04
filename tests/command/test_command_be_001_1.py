"""Tests for COMMAND-BE-001.1: Command Parser translates command string into Operation list.

POST /api/v1/commands/parse on the Command Service (127.0.0.1:8001).
"""

from fastapi.testclient import TestClient

from src.command.app import app

client = TestClient(app)


def test_command_be_001_1_s1_given_multi_char_command_when_post_parse_then_200_and_operation_list():
    """COMMAND-BE-001.1-S1: Parse a multi-character command string."""
    # GIVEN
    request_body = {"commands": "LMLMLMLMM"}

    # WHEN
    response = client.post("/api/v1/commands/parse", json=request_body)

    # THEN
    assert response.status_code == 200
    assert response.json()["operations"] == [
        "TURN_LEFT",
        "MOVE_FORWARD",
        "TURN_LEFT",
        "MOVE_FORWARD",
        "TURN_LEFT",
        "MOVE_FORWARD",
        "TURN_LEFT",
        "MOVE_FORWARD",
        "MOVE_FORWARD",
    ]


def test_command_be_001_1_s2_given_l_command_when_post_parse_then_turn_left():
    """COMMAND-BE-001.1-S2: Parse the L character."""
    # GIVEN
    request_body = {"commands": "L"}

    # WHEN
    response = client.post("/api/v1/commands/parse", json=request_body)

    # THEN
    assert response.status_code == 200
    assert response.json()["operations"] == ["TURN_LEFT"]


def test_command_be_001_1_s3_given_r_command_when_post_parse_then_turn_right():
    """COMMAND-BE-001.1-S3: Parse the R character."""
    # GIVEN
    request_body = {"commands": "R"}

    # WHEN
    response = client.post("/api/v1/commands/parse", json=request_body)

    # THEN
    assert response.status_code == 200
    assert response.json()["operations"] == ["TURN_RIGHT"]


def test_command_be_001_1_s4_given_m_command_when_post_parse_then_move_forward():
    """COMMAND-BE-001.1-S4: Parse the M character."""
    # GIVEN
    request_body = {"commands": "M"}

    # WHEN
    response = client.post("/api/v1/commands/parse", json=request_body)

    # THEN
    assert response.status_code == 200
    assert response.json()["operations"] == ["MOVE_FORWARD"]


def test_command_be_001_1_s5_given_rml_command_when_post_parse_then_order_preserved():
    """COMMAND-BE-001.1-S5: Preserves the order of operations exactly."""
    # GIVEN
    request_body = {"commands": "RML"}

    # WHEN
    response = client.post("/api/v1/commands/parse", json=request_body)

    # THEN
    assert response.status_code == 200
    assert response.json()["operations"] == ["TURN_RIGHT", "MOVE_FORWARD", "TURN_LEFT"]
