from fastapi.testclient import TestClient


def get_client():
    from src.mission.app import app

    return TestClient(app)


def test_mission_be_001_1_s1_given_no_session_when_post_session_then_session_created_with_empty_history():
    """MISSION-BE-001.1-S1: Endpoint creates session and returns confirmed state."""
    client = get_client()

    # GIVEN
    request_body = {
        "plateau": {"width": 5, "height": 5},
        "rovers": [
            {"x": 1, "y": 2, "heading": "N"},
            {"x": 3, "y": 3, "heading": "E"},
        ],
    }

    # WHEN
    response = client.post("/api/v1/session", json=request_body)

    # THEN
    assert response.status_code == 200
    body = response.json()
    assert body["plateau"] == {"width": 5, "height": 5}
    assert body["rovers"] == [
        {"x": 1, "y": 2, "heading": "N"},
        {"x": 3, "y": 3, "heading": "E"},
    ]
    assert body["history"] == []

    # The repository stores a Session where initial_rovers equals rovers
    # and history is empty (third THEN of the scenario)
    from src.mission.app import get_repository

    session = get_repository().load()
    assert session.initial_rovers == session.rovers
    assert session.rovers[0].x == 1
    assert session.rovers[0].y == 2
    assert session.rovers[0].heading == "N"
    assert session.rovers[1].x == 3
    assert session.rovers[1].y == 3
    assert session.rovers[1].heading == "E"
    assert session.history == []
