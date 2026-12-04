"""Tests for COMMAND-INFRA-001.3: No event bus (synchronous REST only).

Verifies that the Command Service participates in no asynchronous messaging
and that the four-process boundary defined by ADR-009 and ADR-011 is
maintained (ADR-009 explicitly rejects a message broker).
"""

from tests.mission.runtime_config import read_dockerfile, read_supervisord_conf


def test_command_infra_001_3_s1_given_config_files_when_checked_then_no_broker_process():
    """COMMAND-INFRA-001.3-S1: Command parsing involves no asynchronous messaging.

    Static assertion: supervisord.conf and the Dockerfile reference no message
    broker. ADR-009 explicitly rejects a message broker; ADR-011 defines
    the four-process boundary (nginx, Mission, Command, Simulation only).
    """
    # GIVEN
    sup = read_supervisord_conf()
    dockerfile = read_dockerfile()

    # WHEN / THEN
    broker_markers = ["rabbitmq", "kafka", "redis", "nats", "activemq", "celery"]
    for marker in broker_markers:
        assert (
            marker not in sup.lower()
        ), f"supervisord.conf must not reference a broker process ({marker})"
        assert (
            marker not in dockerfile.lower()
        ), f"Dockerfile must not reference a broker image ({marker})"
