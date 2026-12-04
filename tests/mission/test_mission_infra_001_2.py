"""In-process tests for MISSION-INFRA-001.2: In-memory session data store.

S1 runs against the container in tests/contract/test_mission_infra_001_2.py.
"""


def test_mission_infra_001_2_s2_given_no_session_when_get_history_then_404_session_not_found(
    client_with_repo,
):
    """MISSION-INFRA-001.2-S2: Session is lost after container restart.

    A newly started container begins with an empty in-memory repository
    (ADR-005), so this in-process test covers the observable: an empty
    repository returns 404 SESSION_NOT_FOUND.
    """
    # GIVEN: empty repository (no session created)
    client, _repo = client_with_repo

    # WHEN
    response = client.get("/api/v1/session/history")

    # THEN
    assert response.status_code == 404
    assert response.json() == {"error": "SESSION_NOT_FOUND"}
