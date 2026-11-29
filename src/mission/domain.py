from dataclasses import dataclass, field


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
