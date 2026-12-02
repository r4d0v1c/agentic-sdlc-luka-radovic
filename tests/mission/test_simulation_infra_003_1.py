"""Tests for SIMULATION-INFRA-003.1: the step-result log line carries COLLISION.

The rejection comes from a stubbed Simulation Service response, so the log
line is verified before the Simulation Service detects collisions itself.
"""

import logging

from src.mission.app import app, get_command_client, get_simulation_client
from tests.mission.doubles import RejectingSimulationClient, StubCommandClient


def test_simulation_infra_003_1_s1_given_collision_when_commands_submitted_then_info_log_has_operation_rover_and_collision(
    client_with_repo, caplog, reset_app_logger
):
    """SIMULATION-INFRA-003.1-S1: a COLLISION rejection produces an INFO line with operation, rover index and COLLISION."""
    # GIVEN: Rover 0 at 2 2 N, Rover 1 at 2 3 N and a stubbed COLLISION answer
    client, _repo = client_with_repo
    client.post(
        "/api/v1/session",
        json={
            "plateau": {"width": 5, "height": 5},
            "rovers": [
                {"x": 2, "y": 2, "heading": "N"},
                {"x": 2, "y": 3, "heading": "N"},
            ],
        },
    )
    app.dependency_overrides[get_command_client] = lambda: StubCommandClient(
        ["MOVE_FORWARD"]
    )
    app.dependency_overrides[get_simulation_client] = lambda: RejectingSimulationClient(
        "COLLISION"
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
        if record.levelno == logging.INFO and "COLLISION" in record.getMessage()
    ]
    assert step_lines, "expected an INFO step-result line with COLLISION"
    assert "MOVE_FORWARD" in step_lines[0]
    assert "rover 0" in step_lines[0]
