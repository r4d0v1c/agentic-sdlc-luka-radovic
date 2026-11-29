from fastapi import FastAPI

from src.mission.domain import Rover, Session
from src.mission.repository import InMemorySessionRepository

app = FastAPI()
repository = InMemorySessionRepository()


@app.post("/api/v1/session")
def create_session(body: dict) -> dict:
    """Create the active session (MISSION-BE-001.1-S1)."""
    rovers = [Rover(x=r["x"], y=r["y"], heading=r["heading"]) for r in body["rovers"]]
    session = Session(
        plateau=body["plateau"],
        initial_rovers=list(rovers),
        rovers=list(rovers),
        history=[],
    )
    repository.save(session)
    return {
        "plateau": body["plateau"],
        "rovers": body["rovers"],
        "history": [],
    }
