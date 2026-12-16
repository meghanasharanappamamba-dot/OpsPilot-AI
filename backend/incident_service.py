from datetime import datetime, timedelta, timezone


PRIORITY_MATRIX = {
    "high": {
        "high": "critical",
        "medium": "high",
        "low": "medium"
    },
    "medium": {
        "high": "high",
        "medium": "medium",
        "low": "low"
    },
    "low": {
        "high": "medium",
        "medium": "low",
        "low": "low"
    }
}


SLA_HOURS = {
    "critical": 4,
    "high": 8,
    "medium": 24,
    "low": 48
}


def calculate_priority(impact: str, urgency: str):

    return PRIORITY_MATRIX[impact][urgency]


def calculate_deadline(priority: str):

    return datetime.now(timezone.utc) + timedelta(
        hours=SLA_HOURS[priority]
    )