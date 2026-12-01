"""Tests for MISSION-INFRA-001.3: No event bus (synchronous REST only).

Verifies that the runtime configuration contains no message broker process
and that the four-process boundary defined by ADR-009 and ADR-011 is
maintained (nginx, Mission, Command, Simulation - no broker).
"""


def _supervisord_conf() -> str:
    with open("docker/supervisord.conf") as f:
        return f.read()


def _root_dockerfile() -> str:
    with open("Dockerfile") as f:
        return f.read()


def test_mission_infra_001_3_s1_given_config_files_when_checked_then_no_broker_process():
    """MISSION-INFRA-001.3-S1: Session creation involves no asynchronous messaging.

    Static assertion: supervisord.conf and the Dockerfile reference no message
    broker. ADR-009 explicitly rejects a message broker for all inter-service
    communication; ADR-011 defines the four-process boundary.
    """
    # GIVEN
    sup = _supervisord_conf()
    dockerfile = _root_dockerfile()

    # WHEN / THEN
    broker_markers = ["rabbitmq", "kafka", "redis", "nats", "activemq", "celery"]
    for marker in broker_markers:
        assert (
            marker not in sup.lower()
        ), f"supervisord.conf must not reference a broker process ({marker})"
        assert (
            marker not in dockerfile.lower()
        ), f"Dockerfile must not reference a broker image ({marker})"
