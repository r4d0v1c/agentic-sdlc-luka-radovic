"""Static configuration tests for MISSION-INFRA-001.5.

These tests verify the root Dockerfile multi-stage structure against the
requirements of MISSION-INFRA-001.5 (Chapter 7.1, 7.2, ADR-007, ADR-010).

The root Dockerfile is copied into the test image at build time so these
tests run identically in CI and locally.
"""


def _root_dockerfile() -> str:
    with open("Dockerfile") as f:
        return f.read()


def test_mission_infra_001_5_s1_given_root_dockerfile_when_test_stage_inspected_then_python_base_requirements_and_pytest_cmd():
    """MISSION-INFRA-001.5-S1: test stage uses python:3.12-slim, installs requirements.txt, CMD runs pytest."""
    # GIVEN
    dockerfile = _root_dockerfile()

    # WHEN / THEN

    # A named 'test' stage must exist (Chapter 7.1: "test stage runs pytest")
    assert "AS test" in dockerfile, "Dockerfile must contain a stage named 'test'"

    # The test stage must use python:3.12-slim as its base image (Chapter 7.1)
    # Pattern: FROM python:3.12-slim AS test
    assert (
        "FROM python:3.12-slim AS test" in dockerfile
    ), "test stage must use python:3.12-slim as the base image"

    # It must install from the root requirements.txt (ADR-010)
    # COPY requirements.txt must appear after AS test and before the next FROM
    test_stage_start = dockerfile.index("AS test")
    after_test_stage = dockerfile[test_stage_start:]
    next_from = after_test_stage.find("\nFROM ", 1)
    test_stage_body = (
        after_test_stage[:next_from] if next_from != -1 else after_test_stage
    )
    assert (
        "requirements.txt" in test_stage_body
    ), "test stage must copy and install root requirements.txt"
    assert "pip install" in test_stage_body, "test stage must run pip install"

    # CMD must invoke pytest on tests/ excluding contract tests (Chapter 7.1, 7.2)
    assert "pytest" in test_stage_body, "test stage CMD must invoke pytest"
    assert (
        "not contract" in test_stage_body
    ), "test stage CMD must exclude contract tests with -m 'not contract'"
