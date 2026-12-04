"""In-process tests for SIMULATION-INFRA-001.2: Simulation Service is stateless.

The Simulation Service holds no state between requests (Chapter 5.1, ADR-005):
it receives a move request, computes the result, and returns it. No
repository, dict, or file is written.
"""

import src.simulation.app as simulation_app


def test_simulation_infra_001_2_s1_given_simulation_service_when_inspected_then_no_state_repository():
    """SIMULATION-INFRA-001.2-S1: Simulation Service retains no state between requests.

    The app module must not define any repository or storage attribute that
    persists state across requests. The service computes each result purely
    from the request body, so a restart cannot change its behaviour.
    """
    # GIVEN / WHEN
    module_attrs = dir(simulation_app)

    # THEN - no repository or mutable state storage attribute present
    stateful_names = [
        name
        for name in module_attrs
        if not name.startswith("__")
        and any(
            keyword in name.lower()
            for keyword in ("repository", "_session", "_store", "_db", "_cache")
        )
    ]
    assert (
        stateful_names == []
    ), f"Simulation Service must have no state storage; found: {stateful_names}"

    # The app object itself must be a FastAPI application
    assert hasattr(
        simulation_app, "app"
    ), "Simulation Service must expose a FastAPI app object"
    from fastapi import FastAPI

    assert isinstance(simulation_app.app, FastAPI)
