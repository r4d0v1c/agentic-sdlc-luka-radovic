"""Shared pytest fixtures for tests/mission/."""

import logging

import pytest
from fastapi.testclient import TestClient

from src.mission.app import app, get_repository
from src.mission.repository import InMemorySessionRepository

APP_LOGGER = "src.mission.app"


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


@pytest.fixture(autouse=False)
def reset_app_logger():
    """Reset the src.mission.app logger to NOTSET before and after each test.

    This ensures that configure_logging() calls in one test do not bleed
    into subsequent tests via the persistent logger state.
    """
    log = logging.getLogger(APP_LOGGER)
    log.setLevel(logging.NOTSET)
    yield
    log.setLevel(logging.NOTSET)
