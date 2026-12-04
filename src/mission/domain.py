from dataclasses import dataclass, field


class OverlappingRoversError(Exception):
    """Raised when two or more rovers share the same initial cell."""


class RoverOutOfBoundsError(Exception):
    """Raised when a rover's initial position is outside the plateau."""

    def __init__(self, index: int, x: int, y: int, width: int, height: int) -> None:
        self.index = index
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        message = (
            f"Rover {index} position ({x}, {y}) is outside "
            f"the plateau ({width}, {height})"
        )
        super().__init__(message)


class SessionNotFoundError(Exception):
    """Raised when no active session exists in the repository."""


class CommandRejectedError(Exception):
    """Raised when the Command Service rejects a command string (HTTP 422)."""

    def __init__(self, error: str, detail: str) -> None:
        self.error = error
        self.detail = detail
        super().__init__(detail)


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


class ServiceUnavailableError(Exception):
    """Raised when a downstream service refuses the connection or times out."""

    def __init__(self, service: str) -> None:
        self.service = service
        super().__init__(f"{service} is unavailable")


class DownstreamError(Exception):
    """Raised when a downstream service answers with an unexpected non-2xx status."""

    def __init__(self, service: str, status: int, body: str) -> None:
        self.service = service
        self.status = status
        self.body = body
        super().__init__(f"{service} answered with status {status}")
