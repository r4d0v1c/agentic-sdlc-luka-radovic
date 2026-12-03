"""MISSION-STORY-005: clear errors when a service fails.

Verified in process with the real HTTP adapters: the failing service is a
closed port on this machine, a working Command Service is the real app. The
running container cannot stop one of its own services from the outside.
"""

import socket

import pytest
from fastapi.testclient import TestClient

from src.command.app import app as command_app
from src.mission.app import (
    HttpCommandClient,
    HttpSimulationClient,
    app,
    get_command_client,
    get_repository,
    get_simulation_client,
)
from src.mission.domain import Rover
from tests.mission.doubles import active_session_repo


def closed_port_url() -> str:
    """URL of a local port nothing listens on."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    return f"http://127.0.0.1:{port}"


@pytest.fixture()
def mission():
    """Mission Service with a session (Rover 0 at 1 2 N) and the given adapters."""

    def _wire(command_client, simulation_client):
        repo = active_session_repo(rovers=[Rover(x=1, y=2, heading="N")])
        app.dependency_overrides[get_repository] = lambda: repo
        app.dependency_overrides[get_command_client] = lambda: command_client
        app.dependency_overrides[get_simulation_client] = lambda: simulation_client
        return TestClient(app), repo

    yield _wire
    app.dependency_overrides.clear()


def test_mission_story_005_s1_given_command_service_down_when_player_submits_m_then_503_and_session_unchanged(
    mission,
):
    """MISSION-STORY-005-S1: Command Service is unreachable."""
    # GIVEN
    client, repo = mission(
        HttpCommandClient(closed_port_url()), HttpSimulationClient(closed_port_url())
    )

    # WHEN
    response = client.post(
        "/api/v1/session/commands", json={"rover_index": 0, "commands": "M"}
    )

    # THEN
    assert response.status_code == 503
    assert response.json() == {
        "error": "SERVICE_UNAVAILABLE",
        "detail": "Command Service is unavailable",
    }
    assert repo.load().rovers == [Rover(x=1, y=2, heading="N")]
    assert client.get("/api/v1/session/history").json()["history"] == []


def test_mission_story_005_s2_given_simulation_service_down_when_player_submits_m_then_503_and_session_unchanged(
    mission,
):
    """MISSION-STORY-005-S2: Simulation Service is unreachable."""
    # GIVEN: the real Command Service works, the Simulation Service is down
    working_command = HttpCommandClient("http://testserver", TestClient(command_app))
    client, repo = mission(working_command, HttpSimulationClient(closed_port_url()))

    # WHEN
    response = client.post(
        "/api/v1/session/commands", json={"rover_index": 0, "commands": "M"}
    )

    # THEN
    assert response.status_code == 503
    assert response.json() == {
        "error": "SERVICE_UNAVAILABLE",
        "detail": "Simulation Service is unavailable",
    }
    assert repo.load().rovers == [Rover(x=1, y=2, heading="N")]
    assert client.get("/api/v1/session/history").json()["history"] == []
