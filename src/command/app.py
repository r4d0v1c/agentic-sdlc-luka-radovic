from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from src.command.domain import UnknownCommandError, parse_commands

app = FastAPI()


class ParseRequest(BaseModel):
    commands: str


@app.exception_handler(UnknownCommandError)
def unknown_command_handler(request, exc: UnknownCommandError):
    return JSONResponse(
        status_code=422,
        content={
            "error": "UNKNOWN_COMMAND",
            "detail": str(exc),
        },
    )


@app.exception_handler(Exception)
def internal_error_handler(request, exc: Exception):
    """Unhandled exceptions answer 500 without a stack trace (Chapter 8.3)."""
    return JSONResponse(
        status_code=500,
        content={"error": "INTERNAL_ERROR", "detail": "Unexpected server error"},
    )


@app.post("/api/v1/commands/parse")
def parse(body: ParseRequest) -> dict:
    """Translate command string to Operation list (COMMAND-BE-001.1)."""
    operations = parse_commands(body.commands)
    return {"operations": [op.value for op in operations]}
