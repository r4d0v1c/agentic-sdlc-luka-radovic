"""Command Parser domain logic.

Translates a raw command string of L, R, M characters into an ordered list
of Operation values (Chapter 5.2, COMMAND-BE-001.1).
"""

from enum import Enum


class Operation(str, Enum):
    TURN_LEFT = "TURN_LEFT"
    TURN_RIGHT = "TURN_RIGHT"
    MOVE_FORWARD = "MOVE_FORWARD"


_CHAR_TO_OPERATION: dict[str, Operation] = {
    "L": Operation.TURN_LEFT,
    "R": Operation.TURN_RIGHT,
    "M": Operation.MOVE_FORWARD,
}


class UnknownCommandError(Exception):
    """Raised when a command string contains an unrecognised character."""

    def __init__(self, char: str, position: int) -> None:
        self.char = char
        self.position = position
        super().__init__(f"Unrecognised character '{char}' at position {position}")


def parse_commands(commands: str) -> list[Operation]:
    """Translate every character in commands into the matching Operation.

    Raises UnknownCommandError on the first character outside L, R, M.
    """
    operations: list[Operation] = []
    for position, char in enumerate(commands):
        operation = _CHAR_TO_OPERATION.get(char)
        if operation is None:
            raise UnknownCommandError(char, position)
        operations.append(operation)
    return operations
