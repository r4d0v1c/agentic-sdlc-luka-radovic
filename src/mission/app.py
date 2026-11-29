from fastapi import Depends, FastAPI

from src.mission.domain import Rover, Session
from src.mission.repository import InMemorySessionRepository, SessionRepository

app = FastAPI()

# Module-level singleton - the real repository used in production.
_repository = InMemorySessionRepository()


def get_repository() -> SessionRepository:
    """FastAPI dependency: returns the active SessionRepository."""
    return _repository


@app.post("/api/v1/session")
def create_session(
    body: dict,
    repo: SessionRepository = Depends(get_repository),
) -> dict:
    """Create the active session (MISSION-BE-001.1-S1)."""
    rovers = [Rover(x=r["x"], y=r["y"], heading=r["heading"]) for r in body["rovers"]]
    session = Session(
        plateau=body["plateau"],
        initial_rovers=list(rovers),
        rovers=list(rovers),
        history=[],
    )
    repo.save(session)
    return {
        "plateau": body["plateau"],
        "rovers": body["rovers"],
        "history": [],
    }
