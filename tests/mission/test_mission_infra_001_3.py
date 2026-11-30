"""Tests for MISSION-INFRA-001.3: No event bus (synchronous REST only).

Verifies that docker-compose.yml contains no message broker service and
that the five-container boundary defined by ADR-009 is maintained.
"""

import pytest


def _compose_text():
    with open("docker-compose.yml") as f:
        return f.read()


def test_mission_infra_001_3_s1_given_compose_file_when_checked_then_no_broker_service():
    """MISSION-INFRA-001.3-S1: Session creation involves no asynchronous messaging.

    Static assertion: docker-compose.yml defines no message broker container.
    ADR-009 explicitly rejects a message broker for all inter-service
    communication; the absence is verified by checking that no known broker
    image name appears in the compose file.
    """
    # GIVEN
    compose = _compose_text()

    # WHEN / THEN
    # No RabbitMQ, Redis (used as broker), Kafka, or similar broker images
    broker_markers = ["rabbitmq", "kafka", "redis", "nats", "activemq", "celery"]
    for marker in broker_markers:
        assert (
            marker not in compose.lower()
        ), f"docker-compose.yml must not reference a broker service ({marker})"


@pytest.mark.skip(
    reason="needs COMMAND/SIMULATION/FRONTEND stories - five-container count"
    " cannot be verified until all services are defined in docker-compose.yml"
)
def test_mission_infra_001_3_s1_given_running_stack_when_compose_ps_then_exactly_five_containers():
    """MISSION-INFRA-001.3-S1: docker compose ps shows exactly five containers.

    Skipped until command, simulation, and frontend services are added to
    docker-compose.yml (COMMAND-INFRA-001.1, SIMULATION-INFRA-001.1,
    frontend story). At that point remove the skip and implement the live
    check via subprocess or a static count of services in docker-compose.yml.
    """
    pass
