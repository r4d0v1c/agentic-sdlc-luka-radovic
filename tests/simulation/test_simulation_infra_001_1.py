"""Static configuration tests for SIMULATION-INFRA-001.1.

These tests verify docker/nginx.conf and docker/supervisord.conf against
the requirements of SIMULATION-INFRA-001.1 (Chapter 7.1, ADR-011):
a uvicorn process for the Simulation Service on 127.0.0.1:8002, proxied
by nginx under /api/v1/simulation*, with output forwarded to stdout.
"""

from tests.mission.runtime_config import (
    read_dockerfile,
    read_nginx_conf,
    read_supervisord_conf,
)


def test_simulation_infra_001_1_s1_given_config_files_when_inspected_then_simulation_uvicorn_on_loopback_8002():
    """SIMULATION-INFRA-001.1-S1: supervisord starts the Simulation Service on 127.0.0.1:8002 and nginx proxies /api/v1/simulation*."""
    # GIVEN
    sup = read_supervisord_conf()
    nginx = read_nginx_conf()

    # WHEN / THEN

    # A program entry for the simulation service must exist
    assert (
        "[program:simulation]" in sup
    ), "supervisord.conf must define a [program:simulation] entry"

    # uvicorn must be the command, referencing src.simulation.app:app
    assert "uvicorn" in sup, "supervisord.conf simulation program must use uvicorn"
    assert (
        "src.simulation.app:app" in sup
    ), "supervisord.conf must reference src.simulation.app:app"

    # Bound to the loopback on port 8002 (Chapter 8.5, ADR-011)
    assert (
        "--port 8002" in sup
    ), "supervisord.conf simulation program must bind port 8002"
    assert (
        "127.0.0.1" in sup
    ), "supervisord.conf simulation program must bind to 127.0.0.1"

    # Output forwarded to stdout so docker logs works (ADR-011)
    assert (
        "stdout_logfile=/dev/stdout" in sup
    ), "supervisord.conf must redirect process output to stdout"

    # nginx proxies /api/v1/simulation* to the Simulation Service (Chapter 7.1)
    assert (
        "/api/v1/simulation" in nginx
    ), "nginx.conf must have a location block for /api/v1/simulation"
    assert (
        "127.0.0.1:8002" in nginx
    ), "nginx.conf must proxy to the Simulation Service on 127.0.0.1:8002"


def test_simulation_infra_001_1_s2_given_dockerfile_when_runtime_stage_inspected_then_simulation_port_not_exposed():
    """SIMULATION-INFRA-001.1-S2: runtime stage must not expose port 8002."""
    # GIVEN
    dockerfile = read_dockerfile()

    # WHEN / THEN
    expose_lines = [
        line for line in dockerfile.splitlines() if line.strip().startswith("EXPOSE")
    ]
    assert expose_lines, "runtime stage must have an EXPOSE directive"
    for line in expose_lines:
        assert (
            "8002" not in line
        ), "Dockerfile must not EXPOSE port 8002 (loopback-only binding)"
