import pytest

from datetime import datetime, timezone

from incident_service import (
    calculate_priority,
    calculate_deadline,
    is_valid_transition
)


@pytest.mark.parametrize(
    "impact, urgency, expected",
    [
        ("high", "high", "critical"),
        ("high", "medium", "high"),
        ("high", "low", "medium"),

        ("medium", "high", "high"),
        ("medium", "medium", "medium"),
        ("medium", "low", "low"),

        ("low", "high", "medium"),
        ("low", "medium", "low"),
        ("low", "low", "low")
    ]
)
def test_priority_calculation(
    impact,
    urgency,
    expected
):

    assert calculate_priority(
        impact,
        urgency
    ) == expected


@pytest.mark.parametrize(
    "priority, expected_hours",
    [
        ("critical", 4),
        ("high", 8),
        ("medium", 24),
        ("low", 48)
    ]
)
def test_sla_deadline(
    priority,
    expected_hours
):

    before = datetime.now(timezone.utc)

    deadline = calculate_deadline(priority)

    after = datetime.now(timezone.utc)

    minimum = (
        deadline - after
    ).total_seconds() / 3600

    maximum = (
        deadline - before
    ).total_seconds() / 3600

    assert minimum <= expected_hours <= maximum


@pytest.mark.parametrize(
    "current_status, new_status, expected",
    [
        ("open", "assigned", True),
        ("assigned", "in_progress", True),
        ("in_progress", "resolved", True),
        ("resolved", "closed", True),

        ("open", "resolved", False),
        ("assigned", "closed", False),
        ("closed", "open", False),
        ("resolved", "in_progress", False)
    ]
)
def test_status_transition(
    current_status,
    new_status,
    expected
):

    assert is_valid_transition(
        current_status,
        new_status
    ) == expected