"""Tests for COMMAND-BE-001.2: Mission Service loads the session and calls Command Service.

POST /api/v1/session/commands on the Mission Service (127.0.0.1:8000).
Parse phase only - the simulation loop is covered in SIMULATION-STORY-001.
"""

from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from src.mission.app import (
    app,
    get_command_client,
    get_repository,
    get_simulation_client,
)
from src.mission.domain import Rover, Session
from src.mission.repository import InMemorySessionRepository


class UnchangedSimulationClient:
    """Stub Simulation Service: returns the rover unchanged, no rejection."""

    def move(self, rover, operation, plateau, occupied_positions):
        return {"rover": dict(rover), "rejection": None}


def _active_session_repo(rovers=None, plateau=None):
    """Return InMemorySessionRepository with an active session."""
    repo = InMemorySessionRepository()
    if rovers is None:
        rovers = [Rover(x=1, y=2, heading="N")]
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


def _stub_command_client(operations):
    """Return a stub command client that always returns the given operation list."""
    stub = MagicMock()
    stub.parse.return_value = operations
    return stub


def test_command_be_001_2_s1_given_active_session_when_post_commands_with_valid_string_then_command_service_called():
    """COMMAND-BE-001.2-S1: Mission Service loads session and receives Operation list from Command Service."""
    # GIVEN
    repo = _active_session_repo()
    operations = [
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
    command_client = _stub_command_client(operations)
    app.dependency_overrides[get_repository] = lambda: repo
    app.dependency_overrides[get_command_client] = lambda: command_client
    app.dependency_overrides[get_simulation_client] = (
        lambda: UnchangedSimulationClient()
    )
    client = TestClient(app)

    request_body = {"rover_index": 0, "commands": "LMLMLMLMM"}

    try:
        # WHEN
        response = client.post("/api/v1/session/commands", json=request_body)

        # THEN
        assert response.status_code == 200
        # Command Service was called with the raw command string
        command_client.parse.assert_called_once_with("LMLMLMLMM")
    finally:
        app.dependency_overrides.clear()


def test_command_be_001_2_s2_given_no_session_when_post_commands_then_404_session_not_found():
    """COMMAND-BE-001.2-S2: Returns 404 when no session exists."""
    # GIVEN
    repo = InMemorySessionRepository()
    app.dependency_overrides[get_repository] = lambda: repo
    client = TestClient(app)
    request_body = {"rover_index": 0, "commands": "M"}

    try:
        # WHEN
        response = client.post("/api/v1/session/commands", json=request_body)

        # THEN
        assert response.status_code == 404
        assert response.json() == {"error": "SESSION_NOT_FOUND"}
    finally:
        app.dependency_overrides.clear()
