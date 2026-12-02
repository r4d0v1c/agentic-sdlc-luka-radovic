"""Tests for SIMULATION-BE-001.2: Mission Service simulation loop.

POST /api/v1/session/commands: iterate the Operation list from the parse
phase, call POST /api/v1/simulation/move once per operation, record each
result as a Step, save the session, and return updated rover states plus
the new steps (Chapter 6.2 steps 5-8).
"""

from fastapi.testclient import TestClient

from src.mission.app import (
    app,
    get_command_client,
    get_repository,
    get_simulation_client,
)
from src.mission.domain import Rover, Session
from src.mission.repository import InMemorySessionRepository
from src.simulation import domain as sim_domain

KATA_OPERATIONS = [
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


class StubCommandClient:
    """Returns the operation list of LMLMLMLMM."""

    def __init__(self, operations):
        self.operations = operations
        self.parse_calls = []

    def parse(self, commands):
        self.parse_calls.append(commands)
        return self.operations


class RecordingSimulationClient:
    """Stub that applies the real domain rules and records every call."""

    def __init__(self):
        self.calls = []

    def move(self, rover, operation, plateau, occupied_positions):
        self.calls.append(
            {
                "rover": dict(rover),
                "operation": operation,
                "plateau": dict(plateau),
                "occupied_positions": list(occupied_positions),
            }
        )
        result = sim_domain.apply_operation(
            rover=sim_domain.Rover(
                x=rover["x"], y=rover["y"], heading=rover["heading"]
            ),
            operation=operation,
            plateau=sim_domain.Plateau(
                width=plateau["width"], height=plateau["height"]
            ),
            occupied_positions=frozenset(
                sim_domain.Position(x=p["x"], y=p["y"]) for p in occupied_positions
            ),
        )
        return {
            "rover": {
                "x": result.rover.x,
                "y": result.rover.y,
                "heading": result.rover.heading,
            },
            "rejection": result.rejection,
        }


def _active_session_repo(rovers=None, plateau=None):
    repo = InMemorySessionRepository()
    if rovers is None:
        rovers = [Rover(x=1, y=2, heading="N"), Rover(x=3, y=3, heading="E")]
    if plateau is None:
        plateau = {"width": 5, "height": 5}
    session = Session(
        plateau=plateau,
        initial_rovers=list(rovers),
        rovers=list(rovers),
        history=[],
    )
    repo.save(session)
    return repo


def _post_commands(client, rover_index=0, commands="LMLMLMLMM"):
    return client.post(
        "/api/v1/session/commands",
        json={"rover_index": rover_index, "commands": commands},
    )


def test_simulation_be_001_2_s1_given_active_session_when_simulation_loop_runs_then_9_calls_9_steps_and_final_state_1_3_n():
    """SIMULATION-BE-001.2-S1: Simulation loop for the kata example produces the correct final state and 9 steps."""
    # GIVEN
    repo = _active_session_repo()
    command_client = StubCommandClient(KATA_OPERATIONS)
    simulation_client = RecordingSimulationClient()
    app.dependency_overrides[get_repository] = lambda: repo
    app.dependency_overrides[get_command_client] = lambda: command_client
    app.dependency_overrides[get_simulation_client] = lambda: simulation_client
    client = TestClient(app)

    try:
        # WHEN
        response = _post_commands(client, rover_index=0, commands="LMLMLMLMM")

        # THEN
        assert response.status_code == 200
        body = response.json()

        # The Simulation Service is called exactly 9 times
        assert len(simulation_client.calls) == 9

        # Rover 0 state in the session is 1 3 N
        session = repo.load()
        assert (session.rovers[0].x, session.rovers[0].y) == (1, 3)
        assert session.rovers[0].heading == "N"

        # Rover 1 unchanged at 3 3 E
        assert (session.rovers[1].x, session.rovers[1].y) == (3, 3)
        assert session.rovers[1].heading == "E"

        # The session history has 9 new Step records with rover_index 0
        assert len(session.history) == 9
        for step in session.history:
            assert step["rover_index"] == 0
            assert step["rejection"] is None
        # The operations recorded match the parse result
        assert [s["operation"] for s in session.history] == KATA_OPERATIONS

        # The final Step shows the kata result
        final = session.history[-1]
        assert final["resulting_position"] == {"x": 1, "y": 3}
        assert final["resulting_heading"] == "N"

        # HTTP 200 with updated rover states and the 9 new steps
        assert body["rovers"][0] == {"x": 1, "y": 3, "heading": "N"}
        assert body["rovers"][1] == {"x": 3, "y": 3, "heading": "E"}
        assert len(body["steps"]) == 9
        assert body["steps"][-1]["rejection"] is None

        # InMemorySessionRepository holds the updated session
        reloaded = repo.load()
        assert (reloaded.rovers[0].x, reloaded.rovers[0].y) == (1, 3)
        assert len(reloaded.history) == 9
    finally:
        app.dependency_overrides.clear()


def test_simulation_be_001_2_s2_given_two_rovers_when_move_called_then_occupied_positions_exclude_moving_rover():
    """SIMULATION-BE-001.2-S2: occupied_positions contains Rover 1 (3 3) but not Rover 0 (1 2)."""
    # GIVEN
    repo = _active_session_repo()
    command_client = StubCommandClient(["MOVE_FORWARD"])
    simulation_client = RecordingSimulationClient()
    app.dependency_overrides[get_repository] = lambda: repo
    app.dependency_overrides[get_command_client] = lambda: command_client
    app.dependency_overrides[get_simulation_client] = lambda: simulation_client
    client = TestClient(app)

    try:
        # WHEN
        response = _post_commands(client, rover_index=0, commands="M")

        # THEN
        assert response.status_code == 200
        assert len(simulation_client.calls) == 1
        call = simulation_client.calls[0]
        assert {"x": 3, "y": 3} in call["occupied_positions"]
        assert {"x": 1, "y": 2} not in call["occupied_positions"]
        assert call["occupied_positions"] == [{"x": 3, "y": 3}]
    finally:
        app.dependency_overrides.clear()


def test_simulation_be_001_2_s3_given_completed_kata_loop_when_history_inspected_then_every_step_carries_full_resulting_state():
    """SIMULATION-BE-001.2-S3: Every Step record contains the full resulting state."""
    # GIVEN
    repo = _active_session_repo()
    command_client = StubCommandClient(KATA_OPERATIONS)
    simulation_client = RecordingSimulationClient()
    app.dependency_overrides[get_repository] = lambda: repo
    app.dependency_overrides[get_command_client] = lambda: command_client
    app.dependency_overrides[get_simulation_client] = lambda: simulation_client
    client = TestClient(app)

    try:
        # WHEN
        response = _post_commands(client, rover_index=0, commands="LMLMLMLMM")
        assert response.status_code == 200

        # THEN: every Step has non-null rover_index, operation,
        # resulting_position and resulting_heading
        history = repo.load().history
        assert len(history) == 9
        for step in history:
            assert step["rover_index"] == 0
            assert step["operation"] in (
                "TURN_LEFT",
                "TURN_RIGHT",
                "MOVE_FORWARD",
            )
            assert set(step["resulting_position"]) == {"x", "y"}
            assert step["resulting_heading"] in ("N", "E", "S", "W")
            assert step["rejection"] is None

        # The final Step shows the kata result
        final = history[-1]
        assert final["resulting_position"] == {"x": 1, "y": 3}
        assert final["resulting_heading"] == "N"
    finally:
        app.dependency_overrides.clear()
