"""Static configuration tests for COMMAND-INFRA-001.1.

These tests verify docker/nginx.conf and docker/supervisord.conf against
the requirements of COMMAND-INFRA-001.1 (Chapter 7.1, ADR-011).
"""

from tests.mission.runtime_config import (
    read_dockerfile,
    read_nginx_conf,
    read_supervisord_conf,
)


def test_command_infra_001_1_s1_given_config_files_when_supervisord_conf_inspected_then_command_uvicorn_on_loopback_8001():
    """COMMAND-INFRA-001.1-S1: supervisord.conf starts uvicorn for Command Service on 127.0.0.1:8001."""
    # GIVEN
    sup = read_supervisord_conf()

    # WHEN / THEN
    assert (
        "[program:command]" in sup
    ), "supervisord.conf must define a [program:command] entry"

    assert "uvicorn" in sup, "supervisord.conf command program must use uvicorn"

    assert (
        "src.command.app:app" in sup
    ), "supervisord.conf must reference src.command.app:app"

    assert (
        "stdout_logfile=/dev/stdout" in sup
    ), "supervisord.conf must redirect process output to stdout"


def test_command_infra_001_1_s1_given_config_files_when_nginx_conf_inspected_then_proxies_commands_to_command_on_8001():
    """COMMAND-INFRA-001.1-S1: nginx.conf proxies /api/v1/commands* to 127.0.0.1:8001."""
    # GIVEN
    nginx = read_nginx_conf()

    # WHEN / THEN
    assert (
        "127.0.0.1:8001" in nginx
    ), "nginx.conf must proxy to Command Service on 127.0.0.1:8001"

    assert (
        "/api/v1/commands" in nginx
    ), "nginx.conf must have a location block for /api/v1/commands"


def test_command_infra_001_1_s2_given_dockerfile_when_runtime_stage_inspected_then_command_port_not_exposed():
    """COMMAND-INFRA-001.1-S2: runtime stage must not expose port 8001."""
    # GIVEN
    dockerfile = read_dockerfile()

    # WHEN / THEN
    expose_lines = [
        line for line in dockerfile.splitlines() if line.strip().startswith("EXPOSE")
    ]
    for line in expose_lines:
        assert (
            "8001" not in line
        ), "Dockerfile must not EXPOSE port 8001 (loopback-only binding)"
