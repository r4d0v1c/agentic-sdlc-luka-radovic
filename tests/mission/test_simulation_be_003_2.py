"""Tests for SIMULATION-BE-003.2: the Mission Service records COLLISION steps.

The Simulation Service is a test double that applies the real domain rules,
so the rejection is the one the Simulation Service would return.
"""

from src.mission.domain import Rover
from tests.mission.doubles import active_session_repo, submit_commands


def test_simulation_be_003_2_s1_given_rover_1_ahead_when_m_submitted_then_collision_step_and_rover_unchanged():
    """SIMULATION-BE-003.2-S1: a rejected collision move is recorded and the rover state stays unchanged (QS-02)."""
    # GIVEN: Rover 0 at 2 2 N and Rover 1 at 2 3 N
    repo = active_session_repo(
        rovers=[Rover(x=2, y=2, heading="N"), Rover(x=2, y=3, heading="N")]
    )

    # WHEN
    response, simulation_client = submit_commands(repo, ["MOVE_FORWARD"], "M")

    # THEN
    assert response.status_code == 200
    assert simulation_client.calls[0]["occupied_positions"] == [{"x": 2, "y": 3}]
    session = repo.load()
    assert session.rovers[0] == Rover(x=2, y=2, heading="N")
    assert session.history == [
        {
            "rover_index": 0,
            "operation": "MOVE_FORWARD",
            "resulting_position": {"x": 2, "y": 2},
            "resulting_heading": "N",
            "rejection": "COLLISION",
        }
    ]
    body = response.json()
    assert body["rovers"][0] == {"x": 2, "y": 2, "heading": "N"}
    assert body["steps"][0]["rejection"] == "COLLISION"


def test_simulation_be_003_2_s2_given_rover_1_ahead_when_ml_submitted_then_collision_step_then_turn_to_w():
    """SIMULATION-BE-003.2-S2: a rejected collision step followed by a valid step, both recorded in order."""
    # GIVEN: Rover 0 at 2 2 N and Rover 1 at 2 3 N
    repo = active_session_repo(
        rovers=[Rover(x=2, y=2, heading="N"), Rover(x=2, y=3, heading="N")]
    )

    # WHEN
    response, simulation_client = submit_commands(
        repo, ["MOVE_FORWARD", "TURN_LEFT"], "ML"
    )

    # THEN
    assert response.status_code == 200
    assert len(simulation_client.calls) == 2
    session = repo.load()
    assert session.rovers == [
        Rover(x=2, y=2, heading="W"),
        Rover(x=2, y=3, heading="N"),
    ]
    assert [step["rejection"] for step in session.history] == ["COLLISION", None]
