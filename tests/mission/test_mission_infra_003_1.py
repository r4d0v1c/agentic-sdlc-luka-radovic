"""Tests for MISSION-INFRA-003.1: history requests are observable in docker logs.

The status code comes from the endpoint, and the uvicorn access log line that
carries it reaches the container output through supervisord.
"""

from tests.mission.runtime_config import supervisord_program


def mission_access_log_reaches_docker_logs():
    mission = supervisord_program("mission")
    return "stdout_logfile=/dev/stdout" in mission and "--no-access-log" not in mission


def test_mission_infra_003_1_s1_given_active_session_when_history_fetched_then_200_reaches_the_access_log(
    client_with_repo,
):
    """MISSION-INFRA-003.1-S1: a history fetch is logged with status 200."""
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
    response = client.get("/api/v1/session/history")

    # THEN
    assert response.status_code == 200
    assert mission_access_log_reaches_docker_logs()


def test_mission_infra_003_1_s2_given_no_session_when_history_fetched_then_404_reaches_the_access_log(
    client_with_repo,
):
    """MISSION-INFRA-003.1-S2: a history fetch without a session is logged with status 404."""
    # GIVEN: an empty repository
    client, _repo = client_with_repo

    # WHEN
    response = client.get("/api/v1/session/history")

    # THEN
    assert response.status_code == 404
    assert mission_access_log_reaches_docker_logs()
