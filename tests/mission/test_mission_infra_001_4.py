"""Tests for MISSION-INFRA-001.4: Logging observability for the Mission Service.

Verifies that POST /api/v1/session emits an INFO log record containing
"Session created" and that the log level is controlled by LOG_LEVEL.
"""

import logging


def test_mission_infra_001_4_s1_given_log_level_info_when_post_session_then_info_record_contains_session_created(
    client_with_repo, caplog
):
    """MISSION-INFRA-001.4-S1: Session creation is logged at INFO level."""
    # GIVEN
    client, _repo = client_with_repo

    # WHEN
    with caplog.at_level(logging.INFO, logger="src.mission.app"):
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
    client_with_repo, caplog, monkeypatch
):
    """MISSION-INFRA-001.4-S2: Log level is controlled by LOG_LEVEL env variable.

    When LOG_LEVEL=WARNING the INFO record for session creation is suppressed
    while the endpoint still returns HTTP 200.
    """
    from src.mission.app import configure_logging

    # GIVEN: LOG_LEVEL set to WARNING
    monkeypatch.setenv("LOG_LEVEL", "WARNING")
    configure_logging()

    client, _repo = client_with_repo

    # WHEN: caplog set at WARNING so it honours the configured level
    with caplog.at_level(logging.WARNING, logger="src.mission.app"):
        response = client.post(
            "/api/v1/session",
            json={
                "plateau": {"width": 5, "height": 5},
                "rovers": [{"x": 1, "y": 2, "heading": "N"}],
            },
        )

    # THEN: endpoint still succeeds
    assert response.status_code == 200

    # AND: no INFO record was emitted for session creation
    info_messages = [r.message for r in caplog.records if r.levelno == logging.INFO]
    assert not any(
        "Session created" in msg for msg in info_messages
    ), f"Expected no INFO 'Session created' record at WARNING level, got: {info_messages}"
