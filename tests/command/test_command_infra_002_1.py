"""Tests for COMMAND-INFRA-002.1: a rejected parse is visible in the Command Service access log."""

from fastapi.testclient import TestClient

from src.command.app import app
from tests.mission.runtime_config import supervisord_program


def test_command_infra_002_1_s1_given_rejected_parse_of_lmx_when_command_service_answers_then_status_422_is_logged_at_info():
    """COMMAND-INFRA-002.1-S1: rejected parse of LMX is logged with status 422.

    The uvicorn access log writes every request with its status at INFO, so the
    command program must run at --log-level info and supervisord must forward its
    output to the container output (docker logs).
    """
    # GIVEN
    command = supervisord_program("command")

    # WHEN
    response = TestClient(app).post("/api/v1/commands/parse", json={"commands": "LMX"})

    # THEN
    assert response.status_code == 422
    assert "--log-level info" in command
    assert "stdout_logfile=/dev/stdout" in command
