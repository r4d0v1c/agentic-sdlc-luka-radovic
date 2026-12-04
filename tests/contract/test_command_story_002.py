"""End-to-end checks for COMMAND-STORY-002 against the running runtime container.

Build and start the container first:
    docker build -t mars-rover .
    docker run -d --name mars-rover-e2e -p 8080:8080 mars-rover

Then run from a mars-rover-test container on the host network:
    docker run --rm --network host -v "$PWD":/app -w /app mars-rover-test \\
        pytest tests/contract -m contract -v
"""

import httpx
import pytest

from tests.contract.settings import GATEWAY_URL

pytestmark = pytest.mark.contract


def start_session(x, y, heading):
    response = httpx.post(
        f"{GATEWAY_URL}/api/v1/session",
        json={
            "plateau": {"width": 5, "height": 5},
            "rovers": [{"x": x, "y": y, "heading": heading}],
        },
    )
    assert response.status_code == 200


def submit(commands):
    return httpx.post(
        f"{GATEWAY_URL}/api/v1/session/commands",
        json={"rover_index": 0, "commands": commands},
    )


def history():
    return httpx.get(f"{GATEWAY_URL}/api/v1/session/history").json()["history"]


def test_command_story_002_s1_given_rover_1_2_n_when_player_submits_lmx_then_422_with_position_2_and_session_unchanged():
    """COMMAND-STORY-002-S1: Command string with one unknown character at position 2."""
    # GIVEN
    start_session(1, 2, "N")

    # WHEN
    response = submit("LMX")

    # THEN
    assert response.status_code == 422
    assert response.json() == {
        "error": "UNKNOWN_COMMAND",
        "detail": "Unrecognised character 'X' at position 2",
    }
    assert history() == []
    assert submit("").json()["rovers"] == [{"x": 1, "y": 2, "heading": "N"}]


def test_command_story_002_s2_given_rover_0_0_n_when_player_submits_xyz_then_422_with_position_0_and_session_unchanged():
    """COMMAND-STORY-002-S2: Command string consisting entirely of unknown characters."""
    # GIVEN
    start_session(0, 0, "N")

    # WHEN
    response = submit("XYZ")

    # THEN
    assert response.status_code == 422
    assert response.json() == {
        "error": "UNKNOWN_COMMAND",
        "detail": "Unrecognised character 'X' at position 0",
    }
    assert history() == []


def test_command_story_002_s3_given_rover_2_2_n_when_player_submits_lm2m_then_422_and_no_operation_is_applied():
    """COMMAND-STORY-002-S3: Unknown character in the middle of an otherwise valid string."""
    # GIVEN
    start_session(2, 2, "N")

    # WHEN
    response = submit("LM2M")

    # THEN
    assert response.status_code == 422
    assert response.json() == {
        "error": "UNKNOWN_COMMAND",
        "detail": "Unrecognised character '2' at position 2",
    }
    assert history() == []
    assert submit("").json()["rovers"] == [{"x": 2, "y": 2, "heading": "N"}]


def test_command_story_002_s4_given_lx_was_rejected_when_player_submits_lm_then_200_and_rover_at_1_2_w():
    """COMMAND-STORY-002-S4: Valid command string is accepted after a rejected one."""
    # GIVEN
    start_session(2, 2, "N")
    assert submit("LX").status_code == 422

    # WHEN
    response = submit("LM")

    # THEN
    assert response.status_code == 200
    assert response.json()["rovers"] == [{"x": 1, "y": 2, "heading": "W"}]
