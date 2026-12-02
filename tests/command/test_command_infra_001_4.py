"""Tests for COMMAND-INFRA-001.4: Logging observability for the Command Service.

Verifies that POST /api/v1/commands/parse emits a uvicorn access log line
and that supervisord routes the Command Service output to stdout (docker logs).
"""

from tests.mission.runtime_config import supervisord_program


def test_command_infra_001_4_s1_given_supervisord_conf_when_command_program_inspected_then_its_logs_reach_docker_logs():
    """COMMAND-INFRA-001.4-S1: Command Service access log appears in docker logs.

    supervisord must forward both stdout and stderr for the command program
    to /dev/stdout and /dev/stderr so that docker logs shows the uvicorn
    access log (Chapter 8.4, ADR-011).
    """
    # GIVEN
    command = supervisord_program("command")

    # WHEN / THEN: supervisord forwards both streams to container output
    assert "stdout_logfile=/dev/stdout" in command
    assert "stderr_logfile=/dev/stderr" in command
    # uvicorn access log must not be suppressed
    assert "--no-access-log" not in command
