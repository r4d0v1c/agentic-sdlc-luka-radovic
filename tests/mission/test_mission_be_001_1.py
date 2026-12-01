from src.mission.domain import SessionNotFoundError


def test_mission_be_001_1_s1_given_no_session_when_post_session_then_session_created_with_empty_history(
    client_with_repo,
):
    """MISSION-BE-001.1-S1: Endpoint creates session and returns confirmed state."""
    client, repo = client_with_repo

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
    session = repo.load()
    assert session.initial_rovers == session.rovers
    assert session.rovers[0].x == 1
    assert session.rovers[0].y == 2
    assert session.rovers[0].heading == "N"
    assert session.rovers[1].x == 3
    assert session.rovers[1].y == 3
    assert session.rovers[1].heading == "E"
    assert session.history == []


def test_mission_be_001_1_s2_given_existing_session_when_post_session_then_session_replaced(
    client_with_repo,
):
    """MISSION-BE-001.1-S2: Endpoint replaces existing session."""
    client, repo = client_with_repo

    # GIVEN: an active session exists (plateau 3 3, one rover at 0 0 N)
    first_body = {
        "plateau": {"width": 3, "height": 3},
        "rovers": [{"x": 0, "y": 0, "heading": "N"}],
    }
    client.post("/api/v1/session", json=first_body)

    # WHEN: a new session is submitted
    new_body = {
        "plateau": {"width": 5, "height": 5},
        "rovers": [{"x": 1, "y": 2, "heading": "N"}],
    }
    response = client.post("/api/v1/session", json=new_body)

    # THEN
    assert response.status_code == 200
    body = response.json()
    assert body["plateau"] == {"width": 5, "height": 5}
    assert body["rovers"] == [{"x": 1, "y": 2, "heading": "N"}]
    assert body["history"] == []

    # The repository holds only the new session data
    session = repo.load()
    assert session.plateau == {"width": 5, "height": 5}
    assert len(session.rovers) == 1
    assert session.rovers[0].x == 1
    assert session.rovers[0].y == 2
    assert session.rovers[0].heading == "N"


def test_mission_be_001_1_s3_given_overlapping_rovers_when_post_session_then_422_overlapping_rovers(
    client_with_repo,
):
    """MISSION-BE-001.1-S3: Endpoint rejects overlapping initial placements."""
    client, repo = client_with_repo

    # GIVEN: two rovers share the same initial cell (2 2)
    request_body = {
        "plateau": {"width": 5, "height": 5},
        "rovers": [
            {"x": 2, "y": 2, "heading": "N"},
            {"x": 2, "y": 2, "heading": "E"},
        ],
    }

    # WHEN
    response = client.post("/api/v1/session", json=request_body)

    # THEN
    assert response.status_code == 422
    body = response.json()
    assert body["error"] == "OVERLAPPING_ROVERS"
    assert body["detail"] == "Two or more rovers share the same initial cell"

    # Repository is not modified
    try:
        repo.load()
        raise AssertionError(
            "Expected SessionNotFoundError - no session should be stored"
        )
    except SessionNotFoundError:
        pass


def test_mission_be_001_1_s4_given_rover_outside_plateau_when_post_session_then_422_rover_out_of_bounds(
    client_with_repo,
):
    """MISSION-BE-001.1-S4: Endpoint rejects a rover placed outside the plateau."""
    client, repo = client_with_repo

    # GIVEN: plateau 3 3, Rover 0 at (5, 5) which is outside the boundary
    request_body = {
        "plateau": {"width": 3, "height": 3},
        "rovers": [{"x": 5, "y": 5, "heading": "N"}],
    }

    # WHEN
    response = client.post("/api/v1/session", json=request_body)

    # THEN
    assert response.status_code == 422
    body = response.json()
    assert body["error"] == "ROVER_OUT_OF_BOUNDS"
    assert body["detail"] == "Rover 0 position (5, 5) is outside the plateau (3, 3)"

    # Repository is not modified
    try:
        repo.load()
        raise AssertionError(
            "Expected SessionNotFoundError - no session should be stored"
        )
    except SessionNotFoundError:
        pass


def test_mission_be_001_1_schema_given_rover_without_heading_when_post_session_then_422_and_session_not_created(
    client_with_repo,
):
    """MISSION-BE-001.1 (Chapter 8.2): schema validation rejects an incomplete rover with 422."""
    client, repo = client_with_repo

    # GIVEN: the second rover has no heading
    request_body = {
        "plateau": {"width": 5, "height": 5},
        "rovers": [{"x": 1, "y": 2, "heading": "N"}, {"x": 3, "y": 3}],
    }

    # WHEN
    response = client.post("/api/v1/session", json=request_body)

    # THEN
    assert response.status_code == 422
    try:
        repo.load()
        raise AssertionError(
            "Expected SessionNotFoundError - no session should be stored"
        )
    except SessionNotFoundError:
        pass


def test_mission_be_001_1_schema_given_rover_with_null_coordinates_when_post_session_then_422(
    client_with_repo,
):
    """MISSION-BE-001.1 (Chapter 8.2): schema validation rejects null coordinates with 422."""
    client, _repo = client_with_repo

    # GIVEN: an empty form field is serialized by the frontend as null coordinates
    request_body = {
        "plateau": {"width": 5, "height": 5},
        "rovers": [{"x": None, "y": None, "heading": "N"}],
    }

    # WHEN
    response = client.post("/api/v1/session", json=request_body)

    # THEN
    assert response.status_code == 422


def test_mission_be_001_1_schema_given_lowercase_heading_when_post_session_then_422(
    client_with_repo,
):
    """MISSION-BE-001.1 (Chapter 8.2): the heading must be one of N, E, S, W."""
    client, _repo = client_with_repo

    # GIVEN
    request_body = {
        "plateau": {"width": 5, "height": 5},
        "rovers": [{"x": 1, "y": 2, "heading": "n"}],
    }

    # WHEN
    response = client.post("/api/v1/session", json=request_body)

    # THEN
    assert response.status_code == 422


def test_mission_be_001_1_s4_boundary_given_rover_on_plateau_width_when_post_session_then_422_rover_out_of_bounds(
    client_with_repo,
):
    """MISSION-BE-001.1-S4 (boundary): a 5x5 plateau has cells 0 to 4, so coordinate 5 is outside."""
    client, repo = client_with_repo

    # GIVEN: plateau 5 5 and Rover 0 at (5, 5), one cell past the last row and column
    request_body = {
        "plateau": {"width": 5, "height": 5},
        "rovers": [{"x": 5, "y": 5, "heading": "E"}],
    }

    # WHEN
    response = client.post("/api/v1/session", json=request_body)

    # THEN
    assert response.status_code == 422
    assert response.json() == {
        "error": "ROVER_OUT_OF_BOUNDS",
        "detail": "Rover 0 position (5, 5) is outside the plateau (5, 5)",
    }
    try:
        repo.load()
        raise AssertionError(
            "Expected SessionNotFoundError - no session should be stored"
        )
    except SessionNotFoundError:
        pass
