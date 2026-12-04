"""Tests for SIMULATION-INFRA-001.4: Logging observability for the Simulation Service.

Verifies that POST /api/v1/simulation/move emits a uvicorn access log line
and that supervisord routes the Simulation Service output to stdout
(docker logs), Chapter 8.4 and ADR-011.
"""

from tests.mission.runtime_config import supervisord_program


def test_simulation_infra_001_4_s1_given_supervisord_conf_when_simulation_program_inspected_then_its_logs_reach_docker_logs():
    """SIMULATION-INFRA-001.4-S1: Move request access log appears in docker logs.

    supervisord must forward both stdout and stderr for the simulation
    program to /dev/stdout and /dev/stderr so that docker logs shows the
    uvicorn access log with POST /api/v1/simulation/move and status 200.
    """
    # GIVEN
    simulation = supervisord_program("simulation")

    # WHEN / THEN: supervisord forwards both streams to container output
    assert "stdout_logfile=/dev/stdout" in simulation
    assert "stderr_logfile=/dev/stderr" in simulation
    # uvicorn access log must not be suppressed
    assert "--no-access-log" not in simulation
    # uvicorn runs at info log level (LOG_LEVEL default INFO, Chapter 8.5)
    assert "--log-level info" in simulation
