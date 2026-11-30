"""Shared pytest fixtures for tests/mission/."""

import pytest
from fastapi.testclient import TestClient

from src.mission.app import app, get_repository
from src.mission.repository import InMemorySessionRepository


@pytest.fixture()
def client_with_repo():
    """Yield (TestClient, InMemorySessionRepository) with a fresh isolated repo.

    Clears app.dependency_overrides after each test so tests are independent.
    """
    repo = InMemorySessionRepository()
    app.dependency_overrides[get_repository] = lambda: repo
    client = TestClient(app)
    yield client, repo
    app.dependency_overrides.clear()
