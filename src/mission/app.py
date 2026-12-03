import logging
import os
from abc import ABC, abstractmethod
from contextlib import asynccontextmanager
from typing import Literal

import httpx
from fastapi import Depends, FastAPI, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from src.mission.domain import (
    CommandRejectedError,
    DownstreamError,
    OverlappingRoversError,
    Rover,
    RoverOutOfBoundsError,
    ServiceUnavailableError,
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


def post_to_service(
    http: httpx.Client, service: str, url: str, payload: dict
) -> httpx.Response:
    """POST to a downstream service; a failed connection is ServiceUnavailableError."""
    try:
        return http.post(url, json=payload)
    except httpx.TransportError as exc:
        raise ServiceUnavailableError(service) from exc


def ensure_ok(service: str, response: httpx.Response) -> None:
    """A non-2xx downstream response becomes DownstreamError (Chapter 8.3)."""
    if response.is_error:
        raise DownstreamError(service, response.status_code, response.text)


class CommandClient(ABC):
    """Port: translates a command string to an ordered Operation list."""

    @abstractmethod
    def parse(self, commands: str) -> list[str]:
        raise NotImplementedError


class HttpCommandClient(CommandClient):
    """Adapter: calls POST /api/v1/commands/parse on the Command Service."""

    def __init__(self, base_url: str, http_client: httpx.Client | None = None) -> None:
        self._base_url = base_url
        self._http = http_client or httpx

    def parse(self, commands: str) -> list[str]:
        response = post_to_service(
            self._http,
            "Command Service",
            f"{self._base_url}/api/v1/commands/parse",
            {"commands": commands},
        )
        if response.status_code == 422:
            body = response.json()
            raise CommandRejectedError(body["error"], body["detail"])
        ensure_ok("Command Service", response)
        return response.json()["operations"]


_command_client = HttpCommandClient(
    base_url=os.environ.get("COMMAND_SERVICE_URL", "http://127.0.0.1:8001")
)


def get_command_client() -> CommandClient:
    """FastAPI dependency: returns the active CommandClient."""
    return _command_client


class SimulationClient(ABC):
    """Port: applies a single Operation to a Rover on the Simulation Service."""

    @abstractmethod
    def move(
        self,
        rover: dict,
        operation: str,
        plateau: dict,
        occupied_positions: list[dict],
    ) -> dict:
        raise NotImplementedError


class HttpSimulationClient(SimulationClient):
    """Adapter: calls POST /api/v1/simulation/move on the Simulation Service."""

    def __init__(self, base_url: str, http_client: httpx.Client | None = None) -> None:
        self._base_url = base_url
        self._http = http_client or httpx

    def move(self, rover, operation, plateau, occupied_positions):
        response = post_to_service(
            self._http,
            "Simulation Service",
            f"{self._base_url}/api/v1/simulation/move",
            {
                "rover": rover,
                "operation": operation,
                "plateau": plateau,
                "occupied_positions": occupied_positions,
            },
        )
        ensure_ok("Simulation Service", response)
        return response.json()


_simulation_client = HttpSimulationClient(
    base_url=os.environ.get("SIMULATION_SERVICE_URL", "http://127.0.0.1:8002")
)


def get_simulation_client() -> SimulationClient:
    """FastAPI dependency: returns the active SimulationClient."""
    return _simulation_client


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


@app.exception_handler(CommandRejectedError)
def command_rejected_handler(request, exc: CommandRejectedError):
    return JSONResponse(
        status_code=422,
        content={"error": exc.error, "detail": exc.detail},
    )


@app.exception_handler(ServiceUnavailableError)
def service_unavailable_handler(request, exc: ServiceUnavailableError):
    logger.warning("%s", exc)
    return JSONResponse(
        status_code=503,
        content={"error": "SERVICE_UNAVAILABLE", "detail": str(exc)},
    )


@app.exception_handler(DownstreamError)
def downstream_error_handler(request, exc: DownstreamError):
    logger.warning("%s: %s", exc, exc.body)
    return JSONResponse(
        status_code=502,
        content={"error": "BAD_GATEWAY", "detail": str(exc)},
    )


@app.exception_handler(SessionNotFoundError)
def session_not_found_handler(request, exc: SessionNotFoundError):
    return JSONResponse(
        status_code=404,
        content={"error": "SESSION_NOT_FOUND"},
    )


@app.exception_handler(Exception)
def internal_error_handler(request, exc: Exception):
    """Unhandled exceptions answer 500 without a stack trace (Chapter 8.3)."""
    return JSONResponse(
        status_code=500,
        content={"error": "INTERNAL_ERROR", "detail": "Unexpected server error"},
    )


def rover_json(rover: Rover) -> dict:
    return {"x": rover.x, "y": rover.y, "heading": rover.heading}


@app.get("/api/v1/session/history")
def get_history(
    repo: SessionRepository = Depends(get_repository),
) -> dict:
    """Return the replay data of the active session (MISSION-BE-003.1)."""
    session = repo.load()
    return {
        "initial_rovers": [rover_json(r) for r in session.initial_rovers],
        "history": session.history,
    }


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


@app.delete("/api/v1/session", status_code=204)
def reset_session(repo: SessionRepository = Depends(get_repository)) -> Response:
    """Remove the active session (MISSION-STORY-004); 404 when there is none."""
    repo.delete()
    logger.info("Session reset")
    return Response(status_code=204)


@app.post("/api/v1/session/commands")
def submit_commands(
    body: CommandsRequestSchema,
    repo: SessionRepository = Depends(get_repository),
    command_client: CommandClient = Depends(get_command_client),
    simulation_client: SimulationClient = Depends(get_simulation_client),
) -> dict:
    """Execute the full command cycle: parse, simulate, record, save.

    COMMAND-BE-001.2 (parse phase) and SIMULATION-BE-001.2 (simulation loop,
    Chapter 6.2 steps 5-8).
    """
    session = repo.load()  # raises SessionNotFoundError if no session
    logger.info("Command string received for rover %d", body.rover_index)
    operations = command_client.parse(body.commands)

    new_steps: list[dict] = []
    for operation in operations:
        moving = session.rovers[body.rover_index]
        # Occupied positions of all rovers except the moving one (Chapter 5.2)
        occupied = [
            {"x": r.x, "y": r.y}
            for index, r in enumerate(session.rovers)
            if index != body.rover_index
        ]
        result = simulation_client.move(
            rover_json(moving),
            operation,
            session.plateau,
            occupied,
        )
        updated = result["rover"]
        session.rovers[body.rover_index] = Rover(
            x=updated["x"], y=updated["y"], heading=updated["heading"]
        )
        step = {
            "rover_index": body.rover_index,
            "operation": operation,
            "resulting_position": {"x": updated["x"], "y": updated["y"]},
            "resulting_heading": updated["heading"],
            "rejection": result.get("rejection"),
        }
        session.history.append(step)
        new_steps.append(step)
        logger.info(
            "Step result: rover %d %s rejection %s",
            body.rover_index,
            operation,
            step["rejection"],
        )

    repo.save(session)
    return {
        "operations": operations,
        "rovers": [rover_json(r) for r in session.rovers],
        "steps": new_steps,
    }
