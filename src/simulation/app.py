"""Simulation Service API entry point.

Stateless FastAPI application (Chapter 5.1, ADR-005): every request is
computed purely from its body, nothing is stored between requests.
"""

from typing import Literal

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from src.simulation.domain import (
    Plateau,
    Position,
    Rover,
    apply_operation,
)

app = FastAPI()


@app.exception_handler(Exception)
def internal_error_handler(request, exc: Exception):
    """Unhandled exceptions answer 500 without a stack trace (Chapter 8.3)."""
    return JSONResponse(
        status_code=500,
        content={"error": "INTERNAL_ERROR", "detail": "Unexpected server error"},
    )


class RoverSchema(BaseModel):
    x: int
    y: int
    heading: Literal["N", "E", "S", "W"]


class PlateauSchema(BaseModel):
    width: int
    height: int


class PositionSchema(BaseModel):
    x: int
    y: int


class MoveRequestSchema(BaseModel):
    rover: RoverSchema
    operation: Literal["MOVE_FORWARD", "TURN_LEFT", "TURN_RIGHT"]
    plateau: PlateauSchema
    occupied_positions: list[PositionSchema]


class MoveResponseSchema(BaseModel):
    rover: RoverSchema
    rejection: str | None


@app.post("/api/v1/simulation/move", response_model=MoveResponseSchema)
def move(body: MoveRequestSchema) -> dict:
    """Apply a single Operation to a Rover (SIMULATION-BE-001.1)."""
    result = apply_operation(
        rover=Rover(x=body.rover.x, y=body.rover.y, heading=body.rover.heading),
        operation=body.operation,
        plateau=Plateau(width=body.plateau.width, height=body.plateau.height),
        occupied_positions=frozenset(
            Position(x=p.x, y=p.y) for p in body.occupied_positions
        ),
    )
    return {
        "rover": {
            "x": result.rover.x,
            "y": result.rover.y,
            "heading": result.rover.heading,
        },
        "rejection": result.rejection,
    }
