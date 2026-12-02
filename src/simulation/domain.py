"""Simulation domain logic.

Applies a single Operation to a Rover on a Plateau, given the occupied
positions of all other rovers (Chapter 5.2). Pure domain code, no
framework or I/O dependencies (Chapter 8.6).
"""

from dataclasses import dataclass, replace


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
_TURNS = {
    "TURN_LEFT": {"N": "W", "W": "S", "S": "E", "E": "N"},
    "TURN_RIGHT": {"N": "E", "E": "S", "S": "W", "W": "N"},
}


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

    A move that would leave the plateau (bounds 0..width and 0..height) is
    rejected with OUT_OF_BOUNDS, and a move onto a cell occupied by another
    rover with COLLISION; in both cases the rover stays where it is.
    """
    if operation == "MOVE_FORWARD":
        dx, dy = _HEADING_DELTAS[rover.heading]
        target = replace(rover, x=rover.x + dx, y=rover.y + dy)
        if not (0 <= target.x <= plateau.width and 0 <= target.y <= plateau.height):
            return MoveResult(rover=rover, rejection="OUT_OF_BOUNDS")
        if Position(x=target.x, y=target.y) in occupied_positions:
            return MoveResult(rover=rover, rejection="COLLISION")
        return MoveResult(rover=target, rejection=None)
    if operation in _TURNS:
        heading = _TURNS[operation][rover.heading]
        return MoveResult(rover=replace(rover, heading=heading), rejection=None)
    raise ValueError(f"Unknown operation: {operation}")
