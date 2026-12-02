"""Tests for COMMAND-BE-002.1: the Command Parser rejects unrecognised characters.

POST /api/v1/commands/parse on the Command Service (127.0.0.1:8001).
"""

from fastapi.testclient import TestClient

from src.command.app import app

client = TestClient(app)


def test_command_be_002_1_s1_given_lmx_when_post_parse_then_422_unknown_command_at_position_2():
    """COMMAND-BE-002.1-S1: Single unknown character at position 2 triggers 422."""
    # GIVEN
    request_body = {"commands": "LMX"}

    # WHEN
    response = client.post("/api/v1/commands/parse", json=request_body)

    # THEN
    assert response.status_code == 422
    assert response.json() == {
        "error": "UNKNOWN_COMMAND",
        "detail": "Unrecognised character 'X' at position 2",
    }


def test_command_be_002_1_s2_given_zlm_when_post_parse_then_422_unknown_command_at_position_0():
    """COMMAND-BE-002.1-S2: Unknown character at position 0."""
    # GIVEN
    request_body = {"commands": "ZLM"}

    # WHEN
    response = client.post("/api/v1/commands/parse", json=request_body)

    # THEN
    assert response.status_code == 422
    assert response.json() == {
        "error": "UNKNOWN_COMMAND",
        "detail": "Unrecognised character 'Z' at position 0",
    }


def test_command_be_002_1_s3_given_lm2m_when_post_parse_then_422_unknown_command_digit_at_position_2():
    """COMMAND-BE-002.1-S3: Unknown character between valid characters."""
    # GIVEN
    request_body = {"commands": "LM2M"}

    # WHEN
    response = client.post("/api/v1/commands/parse", json=request_body)

    # THEN
    assert response.status_code == 422
    assert response.json() == {
        "error": "UNKNOWN_COMMAND",
        "detail": "Unrecognised character '2' at position 2",
    }


def test_command_be_002_1_s4_given_lowercase_lmr_when_post_parse_then_422_unknown_command_at_position_0():
    """COMMAND-BE-002.1-S4: Lowercase letters are rejected (commands are case-sensitive)."""
    # GIVEN
    request_body = {"commands": "lmr"}

    # WHEN
    response = client.post("/api/v1/commands/parse", json=request_body)

    # THEN
    assert response.status_code == 422
    assert response.json() == {
        "error": "UNKNOWN_COMMAND",
        "detail": "Unrecognised character 'l' at position 0",
    }


def test_command_be_002_1_s5_given_empty_command_string_when_post_parse_then_200_and_no_operations():
    """COMMAND-BE-002.1-S5: Empty command string is accepted as zero operations."""
    # GIVEN
    request_body = {"commands": ""}

    # WHEN
    response = client.post("/api/v1/commands/parse", json=request_body)

    # THEN
    assert response.status_code == 200
    assert response.json() == {"operations": []}
