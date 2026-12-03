"""MISSION-BE-005.1: Mission Service HTTP Client maps downstream failures.

Chapter 8.3: connection refused or timeout -> ServiceUnavailableError -> 503;
any other non-2xx response -> DownstreamError -> 502.
"""

import httpx
import pytest
from fastapi.testclient import TestClient

from src.mission.app import (
    HttpCommandClient,
    HttpSimulationClient,
    app,
    get_command_client,
    get_repository,
    get_simulation_client,
)
from tests.mission.doubles import StubCommandClient, active_session_repo


def refusing(request: httpx.Request) -> httpx.Response:
    raise httpx.ConnectError("connection refused", request=request)


def failing(request: httpx.Request) -> httpx.Response:
    return httpx.Response(500, text="Internal Server Error")


def http_client(handler) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler))


@pytest.fixture()
def submit():
    """Wire the given command and simulation clients and submit M for Rover 0."""

    def _submit(command_client, simulation_client):
        repo = active_session_repo()
        app.dependency_overrides[get_repository] = lambda: repo
        app.dependency_overrides[get_command_client] = lambda: command_client
        app.dependency_overrides[get_simulation_client] = lambda: simulation_client
        response = TestClient(app).post(
            "/api/v1/session/commands", json={"rover_index": 0, "commands": "M"}
        )
        return response, repo

    yield _submit
    app.dependency_overrides.clear()


def unused_simulation_client() -> HttpSimulationClient:
    return HttpSimulationClient("http://simulation", http_client(failing))


def test_mission_be_005_1_s1_given_command_service_refuses_connection_when_commands_submitted_then_503_service_unavailable(
    submit,
):
    """MISSION-BE-005.1-S1: Unreachable Command Service returns 503."""
    # GIVEN
    command_client = HttpCommandClient("http://command", http_client(refusing))

    # WHEN
    response, _ = submit(command_client, unused_simulation_client())

    # THEN
    assert response.status_code == 503
    assert response.json() == {
        "error": "SERVICE_UNAVAILABLE",
        "detail": "Command Service is unavailable",
    }


def test_mission_be_005_1_s2_given_command_service_answers_500_when_commands_submitted_then_502_bad_gateway(
    submit,
):
    """MISSION-BE-005.1-S2: Command Service error other than 422 returns 502."""
    # GIVEN
    command_client = HttpCommandClient("http://command", http_client(failing))

    # WHEN
    response, _ = submit(command_client, unused_simulation_client())

    # THEN
    assert response.status_code == 502
    assert response.json() == {
        "error": "BAD_GATEWAY",
        "detail": "Command Service answered with status 500",
    }


def test_mission_be_005_1_s3_given_simulation_service_refuses_connection_when_commands_submitted_then_503_service_unavailable(
    submit,
):
    """MISSION-BE-005.1-S3: Unreachable Simulation Service returns 503."""
    # GIVEN
    simulation_client = HttpSimulationClient("http://simulation", http_client(refusing))

    # WHEN
    response, _ = submit(StubCommandClient(["MOVE_FORWARD"]), simulation_client)

    # THEN
    assert response.status_code == 503
    assert response.json() == {
        "error": "SERVICE_UNAVAILABLE",
        "detail": "Simulation Service is unavailable",
    }


def test_mission_be_005_1_s4_given_simulation_service_answers_500_when_commands_submitted_then_502_bad_gateway(
    submit,
):
    """MISSION-BE-005.1-S4: Simulation Service error returns 502."""
    # GIVEN
    simulation_client = HttpSimulationClient("http://simulation", http_client(failing))

    # WHEN
    response, _ = submit(StubCommandClient(["MOVE_FORWARD"]), simulation_client)

    # THEN
    assert response.status_code == 502
    assert response.json() == {
        "error": "BAD_GATEWAY",
        "detail": "Simulation Service answered with status 500",
    }
