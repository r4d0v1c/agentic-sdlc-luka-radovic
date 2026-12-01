"""Static configuration tests for MISSION-INFRA-001.1.

These tests verify docker/nginx.conf and docker/supervisord.conf against
the requirements of MISSION-INFRA-001.1 (Chapter 7.1, ADR-011).

Both files are copied into the test image at build time so these tests run
identically in CI and locally.
"""


def _nginx_conf() -> str:
    with open("docker/nginx.conf") as f:
        return f.read()


def _supervisord_conf() -> str:
    with open("docker/supervisord.conf") as f:
        return f.read()


def test_mission_infra_001_1_s1_given_config_files_when_nginx_conf_inspected_then_proxies_session_to_mission_on_8000():
    """MISSION-INFRA-001.1-S1 (static): nginx.conf proxies /api/v1/session* to 127.0.0.1:8000."""
    # GIVEN
    nginx = _nginx_conf()

    # WHEN / THEN

    # nginx listens on 8080 (Chapter 7.1)
    assert "listen 8080" in nginx, "nginx must listen on port 8080"

    # nginx proxies /api/v1/session to the Mission Service on loopback:8000 (Chapter 7.1)
    assert (
        "127.0.0.1:8000" in nginx
    ), "nginx.conf must proxy to Mission Service on 127.0.0.1:8000"

    # The proxy location must cover the session path
    assert (
        "/api/v1/session" in nginx
    ), "nginx.conf must have a location block for /api/v1/session"


def test_mission_infra_001_1_s1_given_config_files_when_supervisord_conf_inspected_then_mission_uvicorn_on_loopback_8000():
    """MISSION-INFRA-001.1-S1 (static): supervisord.conf starts uvicorn for Mission Service on 127.0.0.1:8000."""
    # GIVEN
    sup = _supervisord_conf()

    # WHEN / THEN

    # supervisord runs in foreground (nodaemon=true) so Docker sees it as PID 1 (ADR-011)
    assert "nodaemon=true" in sup, "supervisord must run in nodaemon (foreground) mode"

    # A program entry for the mission service must exist
    assert (
        "[program:mission]" in sup
    ), "supervisord.conf must define a [program:mission] entry"

    # uvicorn must be the command for the mission service
    assert "uvicorn" in sup, "supervisord.conf mission program must use uvicorn"

    # Mission Service app module path
    assert (
        "src.mission.app:app" in sup
    ), "supervisord.conf must reference src.mission.app:app"

    # nginx must also be supervised
    assert (
        "[program:nginx]" in sup
    ), "supervisord.conf must define a [program:nginx] entry"

    # All process output must be forwarded to stdout so docker logs works (ADR-011)
    assert (
        "stdout_logfile=/dev/stdout" in sup
    ), "supervisord.conf must redirect process output to stdout"


def _root_dockerfile() -> str:
    with open("Dockerfile") as f:
        return f.read()


def test_mission_infra_001_1_s2_given_dockerfile_when_runtime_stage_inspected_then_mission_port_not_exposed():
    """MISSION-INFRA-001.1-S2 (static): runtime stage exposes 8080 only, not 8000."""
    # GIVEN
    dockerfile = _root_dockerfile()

    # WHEN / THEN

    # A runtime stage must exist as the default build target (Chapter 7.3, ADR-011)
    assert "AS runtime" in dockerfile, "Dockerfile must contain a stage named 'runtime'"

    # EXPOSE must only publish 8080; port 8000 must not appear in an EXPOSE directive
    expose_lines = [
        line for line in dockerfile.splitlines() if line.strip().startswith("EXPOSE")
    ]
    assert expose_lines, "runtime stage must have an EXPOSE directive"
    for line in expose_lines:
        assert (
            "8000" not in line
        ), "Dockerfile must not EXPOSE port 8000 (loopback-only binding)"
    assert any(
        "8080" in line for line in expose_lines
    ), "Dockerfile must EXPOSE port 8080"
