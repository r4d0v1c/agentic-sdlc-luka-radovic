"""Tests for MISSION-INFRA-004.1: DELETE /api/v1/session is observable in docker logs.

The status code comes from the endpoint, and the uvicorn access log line that
carries it reaches the container output through supervisord.
"""

import logging

from tests.mission.runtime_config import mission_access_log_reaches_docker_logs


def test_mission_infra_004_1_s1_given_active_session_when_reset_then_204_and_session_reset_is_logged(
    client_with_repo, caplog, reset_app_logger
):
    """MISSION-INFRA-004.1-S1: a successful reset produces an access log line and an INFO "Session reset" line."""
    # GIVEN
    client, _repo = client_with_repo
    client.post(
        "/api/v1/session",
        json={
            "plateau": {"width": 5, "height": 5},
            "rovers": [{"x": 1, "y": 2, "heading": "N"}],
        },
    )

    # WHEN
    with caplog.at_level(logging.INFO, logger="src.mission.app"):
        response = client.delete("/api/v1/session")

    # THEN
    assert response.status_code == 204
    assert any(
        record.levelno == logging.INFO and "Session reset" in record.getMessage()
        for record in caplog.records
    )
    assert mission_access_log_reaches_docker_logs()


def test_mission_infra_004_1_s2_given_no_session_when_reset_then_404_reaches_the_access_log(
    client_with_repo,
):
    """MISSION-INFRA-004.1-S2: a reset without a session is logged with status 404."""
    # GIVEN: an empty repository
    client, _repo = client_with_repo

    # WHEN
    response = client.delete("/api/v1/session")

    # THEN
    assert response.status_code == 404
    assert mission_access_log_reaches_docker_logs()
