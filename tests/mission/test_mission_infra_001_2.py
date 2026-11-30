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
