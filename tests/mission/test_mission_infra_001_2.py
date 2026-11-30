"""Tests for MISSION-INFRA-001.2: In-memory session data store.

Verifies that session state persists within a running process and that
GET /api/v1/session/history returns the correct response.
"""


def test_mission_infra_001_2_s1_given_session_created_when_get_history_then_200_empty_history(
    client_with_repo,
):
    """MISSION-INFRA-001.2-S1: Session persists within a running container."""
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
    assert response.json() == {"history": []}


def test_mission_infra_001_2_s2_given_no_session_when_get_history_then_404_session_not_found(
    client_with_repo,
):
    """MISSION-INFRA-001.2-S2: Session is lost after container restart.

    The live restart check is manual (docker compose restart mission then
    GET /api/v1/session/history returns 404). This test covers the equivalent
    in-process behavior: an empty repository returns 404 SESSION_NOT_FOUND.
    """
    # GIVEN: empty repository (no session created)
    client, _repo = client_with_repo

    # WHEN
    response = client.get("/api/v1/session/history")

    # THEN
    assert response.status_code == 404
    assert response.json() == {"error": "SESSION_NOT_FOUND"}
