"""Tests for MISSION-INFRA-001.4: Logging observability for the Mission Service.

Verifies that POST /api/v1/session emits an INFO log record containing
"Session created" and that the log level is controlled by LOG_LEVEL.
"""

import logging

from src.mission.app import configure_logging

APP_LOGGER = "src.mission.app"


def test_mission_infra_001_4_s1_given_log_level_info_when_post_session_then_info_record_contains_session_created(
    client_with_repo, caplog, monkeypatch, reset_app_logger
):
    """MISSION-INFRA-001.4-S1: Session creation is logged at INFO level."""
    # GIVEN: configure_logging sets the logger's own level to INFO
    monkeypatch.setenv("LOG_LEVEL", "INFO")
    configure_logging()
    # log.level is the directly-assigned value (0 = NOTSET means not set by us)
    assert logging.getLogger(APP_LOGGER).level == logging.INFO

    client, _repo = client_with_repo

    # WHEN
    with caplog.at_level(logging.INFO, logger=APP_LOGGER):
        response = client.post(
            "/api/v1/session",
            json={
                "plateau": {"width": 5, "height": 5},
                "rovers": [{"x": 1, "y": 2, "heading": "N"}],
            },
        )

    # THEN
    assert response.status_code == 200
    info_messages = [r.message for r in caplog.records if r.levelno == logging.INFO]
    assert any(
        "Session created" in msg for msg in info_messages
    ), f"Expected an INFO record containing 'Session created', got: {info_messages}"


def test_mission_infra_001_4_s2_given_log_level_warning_when_post_session_then_no_info_record(
    client_with_repo, caplog, monkeypatch, reset_app_logger
):
    """MISSION-INFRA-001.4-S2: Log level is controlled by LOG_LEVEL env variable.

    When LOG_LEVEL=WARNING the INFO record for session creation is suppressed
    while the endpoint still returns HTTP 200.

    The test does NOT use caplog.at_level so it cannot inadvertently override
    the logger level set by configure_logging(). The log.level assertion
    proves configure_logging() actually changed the logger's own level (not
    just inherited from root), independent of what caplog does.
    """
    # GIVEN: configure_logging sets the logger's own level to WARNING
    monkeypatch.setenv("LOG_LEVEL", "WARNING")
    configure_logging()
    # log.level is NOTSET (0) if configure_logging() did nothing; WARNING (30) if it worked
    assert logging.getLogger(APP_LOGGER).level == logging.WARNING

    client, _repo = client_with_repo

    # WHEN: no caplog.at_level wrapper - caplog captures whatever the logger emits
    response = client.post(
        "/api/v1/session",
        json={
            "plateau": {"width": 5, "height": 5},
            "rovers": [{"x": 1, "y": 2, "heading": "N"}],
        },
    )

    # THEN: endpoint still succeeds
    assert response.status_code == 200

    # AND: no INFO record was emitted (the logger filtered it out at WARNING level)
    info_messages = [r.message for r in caplog.records if r.levelno == logging.INFO]
    assert not any(
        "Session created" in msg for msg in info_messages
    ), f"Expected no INFO 'Session created' record at WARNING level, got: {info_messages}"


def _supervisord_program(name: str) -> str:
    with open("docker/supervisord.conf") as f:
        text = f.read()
    section = text.split(f"[program:{name}]", 1)[1]
    return section.split("\n[", 1)[0]


def test_mission_infra_001_4_s1_given_supervisord_conf_when_mission_program_inspected_then_its_logs_reach_docker_logs():
    """MISSION-INFRA-001.4-S1: Mission access and application logs appear in docker logs."""
    # GIVEN
    mission = _supervisord_program("mission")

    # WHEN / THEN: supervisord forwards both streams to the container output
    assert "stdout_logfile=/dev/stdout" in mission
    assert "stderr_logfile=/dev/stderr" in mission
    assert "--no-access-log" not in mission


def test_mission_infra_001_4_s2_given_container_started_with_log_level_when_supervisord_starts_mission_then_log_level_is_passed_through():
    """MISSION-INFRA-001.4-S2: docker run -e LOG_LEVEL=... controls the mission log level."""
    # GIVEN
    mission = _supervisord_program("mission")
    with open("Dockerfile") as f:
        runtime_stage = f.read().split("AS runtime", 1)[1]

    # WHEN / THEN: the container default is INFO and supervisord forwards the variable
    assert "ENV LOG_LEVEL=INFO" in runtime_stage
    assert 'LOG_LEVEL="%(ENV_LOG_LEVEL)s"' in mission
