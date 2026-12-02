"""Tests for SIMULATION-INFRA-002.1: the Mission Service logs each step result.

The rejection comes from a stubbed Simulation Service response, so the log
line is verified before the Simulation Service rejects moves itself.
"""

import logging

from src.mission.app import app, get_command_client, get_simulation_client


class SingleMoveCommandClient:
    def parse(self, commands):
        return ["MOVE_FORWARD"]


class OutOfBoundsSimulationClient:
    """Stub Simulation Service that refuses every move as OUT_OF_BOUNDS."""

    def move(self, rover, operation, plateau, occupied_positions):
        return {"rover": dict(rover), "rejection": "OUT_OF_BOUNDS"}


def test_simulation_infra_002_1_s1_given_rejected_move_when_commands_submitted_then_info_log_has_operation_rover_and_out_of_bounds(
    client_with_repo, caplog, reset_app_logger
):
    """SIMULATION-INFRA-002.1-S1: a rejected move produces an INFO line with operation, rover index and OUT_OF_BOUNDS."""
    # GIVEN: a session with Rover 0 at 0 0 S and a stubbed OUT_OF_BOUNDS answer
    client, _repo = client_with_repo
    client.post(
        "/api/v1/session",
        json={
            "plateau": {"width": 5, "height": 5},
            "rovers": [{"x": 0, "y": 0, "heading": "S"}],
        },
    )
    app.dependency_overrides[get_command_client] = lambda: SingleMoveCommandClient()
    app.dependency_overrides[get_simulation_client] = (
        lambda: OutOfBoundsSimulationClient()
    )

    # WHEN
    with caplog.at_level(logging.INFO, logger="src.mission.app"):
        response = client.post(
            "/api/v1/session/commands", json={"rover_index": 0, "commands": "M"}
        )

    # THEN
    assert response.status_code == 200
    step_lines = [
        record.getMessage()
        for record in caplog.records
        if record.levelno == logging.INFO and "OUT_OF_BOUNDS" in record.getMessage()
    ]
    assert step_lines, "expected an INFO step-result line with OUT_OF_BOUNDS"
    assert "MOVE_FORWARD" in step_lines[0]
    assert "rover 0" in step_lines[0]
