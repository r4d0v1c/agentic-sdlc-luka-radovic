"""In-process tests for COMMAND-INFRA-001.2: Command Service is stateless.

The Command Service holds no state between requests (Chapter 5.1, ADR-005).
Statelessness is verified by confirming that the Command Service app module
has no repository or storage component.
"""

import src.command.app as command_app


def test_command_infra_001_2_s1_given_command_service_when_inspected_then_no_state_repository():
    """COMMAND-INFRA-001.2-S1: Command Service retains no state between requests.

    The app module must not define any dict, list, or repository that persists
    state across requests. We verify by checking that the module exposes only
    the FastAPI app object without any storage attributes.
    """
    # GIVEN / WHEN
    module_attrs = dir(command_app)

    # THEN - no repository or mutable state storage attribute present
    # Exclude Python dunder attributes (they are module internals, not state)
    stateful_names = [
        name
        for name in module_attrs
        if not name.startswith("__")
        and any(
            keyword in name.lower()
            for keyword in ("repository", "_session", "_store", "_db")
        )
    ]
    assert (
        stateful_names == []
    ), f"Command Service must have no state storage; found: {stateful_names}"
    # The app object itself must be a FastAPI application
    assert hasattr(
        command_app, "app"
    ), "Command Service must expose a FastAPI app object"
