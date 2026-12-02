"""Simulation domain logic.

Applies a single Operation to a Rover on a Plateau, given the occupied
positions of all other rovers (Chapter 5.2). Pure domain code, no
framework or I/O dependencies (Chapter 8.6).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Rover:
    x: int
    y: int
    heading: str


@dataclass(frozen=True)
class Position:
    x: int
    y: int


@dataclass(frozen=True)
class Plateau:
    width: int
    height: int


# Heading deltas for MOVE_FORWARD (Chapter 1.1 kata rules)
_HEADING_DELTAS = {
    "N": (0, 1),
    "E": (1, 0),
    "S": (0, -1),
    "W": (-1, 0),
}

# Counter-clockwise rotation (TURN_LEFT) and clockwise rotation (TURN_RIGHT)
_TURN_LEFT = {"N": "W", "W": "S", "S": "E", "E": "N"}
_TURN_RIGHT = {"N": "E", "E": "S", "S": "W", "W": "N"}


@dataclass(frozen=True)
class MoveResult:
    rover: Rover
    rejection: str | None


def apply_operation(
    rover: Rover,
    operation: str,
    plateau: Plateau,
    occupied_positions: frozenset[Position],
) -> MoveResult:
    """Apply one operation to a rover and return the new immutable state.

    Rejection handling (COLLISION, OUT_OF_BOUNDS) is added by
    SIMULATION-STORY-002 and SIMULATION-STORY-003.
    """
    if operation == "MOVE_FORWARD":
        dx, dy = _HEADING_DELTAS[rover.heading]
        target = Rover(x=rover.x + dx, y=rover.y + dy, heading=rover.heading)
        if not (0 <= target.x <= plateau.width and 0 <= target.y <= plateau.height):
            return MoveResult(rover=rover, rejection="OUT_OF_BOUNDS")
        return MoveResult(rover=target, rejection=None)
    if operation == "TURN_LEFT":
        return MoveResult(
            rover=Rover(x=rover.x, y=rover.y, heading=_TURN_LEFT[rover.heading]),
            rejection=None,
        )
    if operation == "TURN_RIGHT":
        return MoveResult(
            rover=Rover(x=rover.x, y=rover.y, heading=_TURN_RIGHT[rover.heading]),
            rejection=None,
        )
    raise ValueError(f"Unknown operation: {operation}")
