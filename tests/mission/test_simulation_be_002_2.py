"""Tests for SIMULATION-BE-002.2: the Mission Service records OUT_OF_BOUNDS steps.

The Simulation Service is a test double that applies the real domain rules,
so the rejection is the one the Simulation Service would return.
"""

from fastapi.testclient import TestClient

from src.mission.app import (
    app,
    get_command_client,
    get_repository,
    get_simulation_client,
)
from src.mission.domain import Rover
from tests.mission.test_simulation_be_001_2 import (
    RecordingSimulationClient,
    StubCommandClient,
    _active_session_repo,
)


def test_simulation_be_002_2_s1_given_rover_0_0_s_when_m_submitted_then_step_out_of_bounds_and_rover_unchanged():
    """SIMULATION-BE-002.2-S1: a rejected move is recorded and the rover state stays unchanged."""
    # GIVEN: plateau 5 5 with Rover 0 at 0 0 S
    repo = _active_session_repo(rovers=[Rover(x=0, y=0, heading="S")])
    simulation_client = RecordingSimulationClient()
    app.dependency_overrides[get_repository] = lambda: repo
    app.dependency_overrides[get_command_client] = lambda: StubCommandClient(
        ["MOVE_FORWARD"]
    )
    app.dependency_overrides[get_simulation_client] = lambda: simulation_client
    client = TestClient(app)

    try:
        # WHEN
        response = client.post(
            "/api/v1/session/commands", json={"rover_index": 0, "commands": "M"}
        )

        # THEN
        assert response.status_code == 200
        assert len(simulation_client.calls) == 1
        session = repo.load()
        assert session.rovers[0] == Rover(x=0, y=0, heading="S")
        assert session.history == [
            {
                "rover_index": 0,
                "operation": "MOVE_FORWARD",
                "resulting_position": {"x": 0, "y": 0},
                "resulting_heading": "S",
                "rejection": "OUT_OF_BOUNDS",
            }
        ]
        body = response.json()
        assert body["rovers"][0] == {"x": 0, "y": 0, "heading": "S"}
        assert body["steps"][0]["rejection"] == "OUT_OF_BOUNDS"
    finally:
        app.dependency_overrides.clear()


def test_simulation_be_002_2_s2_given_rover_0_0_s_when_mr_submitted_then_rejected_step_then_turn_to_w():
    """SIMULATION-BE-002.2-S2: a rejected step followed by a valid step, both recorded in order."""
    # GIVEN: plateau 5 5 with Rover 0 at 0 0 S
    repo = _active_session_repo(rovers=[Rover(x=0, y=0, heading="S")])
    simulation_client = RecordingSimulationClient()
    app.dependency_overrides[get_repository] = lambda: repo
    app.dependency_overrides[get_command_client] = lambda: StubCommandClient(
        ["MOVE_FORWARD", "TURN_RIGHT"]
    )
    app.dependency_overrides[get_simulation_client] = lambda: simulation_client
    client = TestClient(app)

    try:
        # WHEN
        response = client.post(
            "/api/v1/session/commands", json={"rover_index": 0, "commands": "MR"}
        )

        # THEN
        assert response.status_code == 200
        assert len(simulation_client.calls) == 2
        session = repo.load()
        assert session.rovers[0] == Rover(x=0, y=0, heading="W")
        assert [step["rejection"] for step in session.history] == [
            "OUT_OF_BOUNDS",
            None,
        ]
        assert [step["resulting_heading"] for step in session.history] == ["S", "W"]
    finally:
        app.dependency_overrides.clear()
