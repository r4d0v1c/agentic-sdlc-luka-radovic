"""Tests for COMMAND-BE-002.2: the Mission Service propagates UNKNOWN_COMMAND to the player.

POST /api/v1/session/commands on the Mission Service; the Command Service is
replaced by an httpx mock transport that answers like the real one.
"""

import httpx
from fastapi.testclient import TestClient

from src.mission.app import (
    HttpCommandClient,
    app,
    get_command_client,
    get_repository,
    get_simulation_client,
)
from src.mission.domain import Rover, Session
from src.mission.repository import InMemorySessionRepository

UNKNOWN_COMMAND_BODY = {
    "error": "UNKNOWN_COMMAND",
    "detail": "Unrecognised character 'X' at position 2",
}


class FailingSimulationClient:
    """The simulation must never run when parsing fails."""

    def move(self, rover, operation, plateau, occupied_positions):
        raise AssertionError("no operation may be applied after a rejected parse")


def test_command_be_002_2_s1_given_command_service_rejects_lmx_when_post_commands_then_422_unknown_command_and_session_unchanged():
    """COMMAND-BE-002.2-S1: Mission Service returns the Command Service 422 unchanged."""
    # GIVEN: an active session with Rover 0 at 1 2 N and a Command Service that rejects LMX
    repo = InMemorySessionRepository()
    rover = Rover(x=1, y=2, heading="N")
    repo.save(
        Session(
            plateau={"width": 5, "height": 5},
            initial_rovers=[rover],
            rovers=[rover],
            history=[],
        )
    )
    transport = httpx.MockTransport(
        lambda request: httpx.Response(422, json=UNKNOWN_COMMAND_BODY)
    )
    command_client = HttpCommandClient(
        "http://command", http_client=httpx.Client(transport=transport)
    )
    app.dependency_overrides[get_repository] = lambda: repo
    app.dependency_overrides[get_command_client] = lambda: command_client
    app.dependency_overrides[get_simulation_client] = lambda: FailingSimulationClient()

    try:
        # WHEN
        response = TestClient(app).post(
            "/api/v1/session/commands", json={"rover_index": 0, "commands": "LMX"}
        )
    finally:
        app.dependency_overrides.clear()

    # THEN
    assert response.status_code == 422
    assert response.json() == UNKNOWN_COMMAND_BODY
    assert repo.load().rovers == [rover]
    assert repo.load().history == []
