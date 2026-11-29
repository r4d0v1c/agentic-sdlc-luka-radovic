from fastapi import Depends, FastAPI
from fastapi.responses import JSONResponse

from src.mission.domain import OverlappingRoversError, Rover, Session
from src.mission.repository import InMemorySessionRepository, SessionRepository

app = FastAPI()

# Module-level singleton - the real repository used in production.
_repository = InMemorySessionRepository()


def get_repository() -> SessionRepository:
    """FastAPI dependency: returns the active SessionRepository."""
    return _repository


@app.exception_handler(OverlappingRoversError)
def overlapping_rovers_handler(request, exc: OverlappingRoversError):
    return JSONResponse(
        status_code=422,
        content={
            "error": "OVERLAPPING_ROVERS",
            "detail": "Two or more rovers share the same initial cell",
        },
    )


@app.post("/api/v1/session")
def create_session(
    body: dict,
    repo: SessionRepository = Depends(get_repository),
) -> dict:
    """Create the active session (MISSION-BE-001.1-S1, S2, S3)."""
    rovers = [Rover(x=r["x"], y=r["y"], heading=r["heading"]) for r in body["rovers"]]

    positions = [(r.x, r.y) for r in rovers]
    if len(positions) != len(set(positions)):
        raise OverlappingRoversError()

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
