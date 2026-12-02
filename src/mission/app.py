import logging
import os
from abc import ABC, abstractmethod
from contextlib import asynccontextmanager
from typing import Literal

import httpx
from fastapi import Depends, FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from src.mission.domain import (
    OverlappingRoversError,
    Rover,
    RoverOutOfBoundsError,
    Session,
    SessionNotFoundError,
)
from src.mission.repository import InMemorySessionRepository, SessionRepository

logger = logging.getLogger(__name__)


class PlateauSchema(BaseModel):
    width: int
    height: int


class RoverSchema(BaseModel):
    x: int
    y: int
    heading: Literal["N", "E", "S", "W"]


class SessionRequestSchema(BaseModel):
    plateau: PlateauSchema
    rovers: list[RoverSchema]


class CommandsRequestSchema(BaseModel):
    rover_index: int
    commands: str


def configure_logging() -> None:
    """Configure logging level from the LOG_LEVEL environment variable."""
    level = os.environ.get("LOG_LEVEL", "INFO").upper()
    numeric = getattr(logging, level, logging.INFO)
    logging.basicConfig(level=numeric)
    # Set directly on this module's logger so the level takes effect even
    # when basicConfig is a no-op (already called) in the test environment.
    logging.getLogger(__name__).setLevel(numeric)


@asynccontextmanager
async def lifespan(fastapi_app: FastAPI):
    configure_logging()
    yield


app = FastAPI(lifespan=lifespan)

# Module-level singleton - the real repository used in production.
_repository = InMemorySessionRepository()


def get_repository() -> SessionRepository:
    """FastAPI dependency: returns the active SessionRepository."""
    return _repository


class CommandClient(ABC):
    """Port: translates a command string to an ordered Operation list."""

    @abstractmethod
    def parse(self, commands: str) -> list[str]:
        raise NotImplementedError


class HttpCommandClient(CommandClient):
    """Adapter: calls POST /api/v1/commands/parse on the Command Service."""

    def __init__(self, base_url: str) -> None:
        self._base_url = base_url

    def parse(self, commands: str) -> list[str]:
        response = httpx.post(
            f"{self._base_url}/api/v1/commands/parse",
            json={"commands": commands},
        )
        response.raise_for_status()
        return response.json()["operations"]


_command_client = HttpCommandClient(
    base_url=os.environ.get("COMMAND_SERVICE_URL", "http://127.0.0.1:8001")
)


def get_command_client() -> CommandClient:
    """FastAPI dependency: returns the active CommandClient."""
    return _command_client


@app.exception_handler(OverlappingRoversError)
def overlapping_rovers_handler(request, exc: OverlappingRoversError):
    return JSONResponse(
        status_code=422,
        content={
            "error": "OVERLAPPING_ROVERS",
            "detail": "Two or more rovers share the same initial cell",
        },
    )


@app.exception_handler(RoverOutOfBoundsError)
def rover_out_of_bounds_handler(request, exc: RoverOutOfBoundsError):
    return JSONResponse(
        status_code=422,
        content={
            "error": "ROVER_OUT_OF_BOUNDS",
            "detail": str(exc),
        },
    )


@app.exception_handler(SessionNotFoundError)
def session_not_found_handler(request, exc: SessionNotFoundError):
    return JSONResponse(
        status_code=404,
        content={"error": "SESSION_NOT_FOUND"},
    )


@app.get("/api/v1/session/history")
def get_history(
    repo: SessionRepository = Depends(get_repository),
) -> dict:
    """Return the full step history for the active session (MISSION-INFRA-001.2-S1)."""
    session = repo.load()
    return {"history": session.history}


def is_on_plateau(rover: Rover, plateau: dict) -> bool:
    """Bounds are inclusive: the plateau spans 0..width and 0..height."""
    return 0 <= rover.x <= plateau["width"] and 0 <= rover.y <= plateau["height"]


@app.post("/api/v1/session")
def create_session(
    body: SessionRequestSchema,
    repo: SessionRepository = Depends(get_repository),
) -> dict:
    """Create the active session (MISSION-BE-001.1-S1 through S4)."""
    plateau = body.plateau.model_dump()
    rovers = [Rover(x=r.x, y=r.y, heading=r.heading) for r in body.rovers]

    for index, rover in enumerate(rovers):
        if not is_on_plateau(rover, plateau):
            raise RoverOutOfBoundsError(
                index, rover.x, rover.y, plateau["width"], plateau["height"]
            )

    positions = [(r.x, r.y) for r in rovers]
    if len(positions) != len(set(positions)):
        raise OverlappingRoversError()

    session = Session(
        plateau=plateau,
        initial_rovers=list(rovers),
        rovers=list(rovers),
        history=[],
    )
    repo.save(session)
    logger.info("Session created")
    return {
        "plateau": plateau,
        "rovers": [r.model_dump() for r in body.rovers],
        "history": [],
    }


@app.post("/api/v1/session/commands")
def submit_commands(
    body: CommandsRequestSchema,
    repo: SessionRepository = Depends(get_repository),
    command_client: CommandClient = Depends(get_command_client),
) -> dict:
    """Parse phase: load session and get Operation list from Command Service.

    COMMAND-BE-001.2.
    """
    repo.load()  # raises SessionNotFoundError if no session
    logger.info("Command string received for rover %d", body.rover_index)
    _operations = command_client.parse(body.commands)
    # Simulation loop is covered in SIMULATION-STORY-001.
    # For now, return the operations so the parse phase is verifiable.
    return {"operations": _operations}
