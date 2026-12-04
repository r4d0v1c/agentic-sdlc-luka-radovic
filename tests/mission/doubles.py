"""Test doubles shared by the Mission Service tests of the simulation loop."""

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


class StubCommandClient:
    """Returns the operation list of LMLMLMLMM."""

    def __init__(self, operations):
        self.operations = operations
        self.parse_calls = []

    def parse(self, commands):
        self.parse_calls.append(commands)
        return self.operations


class RejectingSimulationClient:
    """Stub Simulation Service that refuses every move with the given reason."""

    def __init__(self, rejection):
        self.rejection = rejection

    def move(self, rover, operation, plateau, occupied_positions):
        return {"rover": dict(rover), "rejection": self.rejection}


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


def active_session_repo(rovers=None, plateau=None):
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


def submit_commands(repo, operations, commands, rover_index=0):
    """POST the commands with stubbed parsing and the real simulation rules.

    Returns the response and the recording Simulation Service double.
    """
    simulation_client = RecordingSimulationClient()
    app.dependency_overrides[get_repository] = lambda: repo
    app.dependency_overrides[get_command_client] = lambda: StubCommandClient(operations)
    app.dependency_overrides[get_simulation_client] = lambda: simulation_client
    try:
        response = TestClient(app).post(
            "/api/v1/session/commands",
            json={"rover_index": rover_index, "commands": commands},
        )
    finally:
        app.dependency_overrides.clear()
    return response, simulation_client
