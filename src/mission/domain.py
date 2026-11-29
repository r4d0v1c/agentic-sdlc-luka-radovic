from dataclasses import dataclass, field


class OverlappingRoversError(Exception):
    """Raised when two or more rovers share the same initial cell."""


@dataclass(frozen=True)
class Rover:
    x: int
    y: int
    heading: str


@dataclass
class Session:
    plateau: dict
    initial_rovers: list
    rovers: list
    history: list = field(default_factory=list)
