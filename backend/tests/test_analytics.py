import pytest

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from models import Incident


def create_test_incident(
    client,
    headers,
    category_id,
    title="Test network incident"
):

    response = client.post(
        "/incidents/",
        headers=headers,
        json={
            "title": title,
            "description": (
                "Unable to connect to the office network."
            ),
            "category_id": category_id,
            "impact": "medium",
            "urgency": "medium"
        }
    )

    assert response.status_code == 201

    return response.json()["id"]


def test_empty_dashboard(api):

    client, users, headers, category_id = api

    response = client.get(
        "/analytics/dashboard",
        headers=headers["admin"]
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_incidents"] == 0
    assert data["active_incidents"] == 0
    assert data["completed_incidents"] == 0
    assert data["overdue_incidents"] == 0
    assert data["sla_compliance_rate"] is None
    assert data["average_resolution_hours"] is None


def test_dashboard_incident_count(api):

    client, users, headers, category_id = api

    create_test_incident(
        client,
        headers["employee"],
        category_id
    )

    response = client.get(
        "/analytics/dashboard",
        headers=headers["admin"]
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_incidents"] == 1
    assert data["active_incidents"] == 1
    assert data["by_status"]["open"] == 1
    assert data["by_priority"]["medium"] == 1

    assert any(
        item["category"] == "Network"
        and item["count"] == 1
        for item in data["by_category"]
    )


def test_employee_dashboard_access_control(api):

    client, users, headers, category_id = api

    create_test_incident(
        client,
        headers["employee"],
        category_id,
        "Employee network incident"
    )

    create_test_incident(
        client,
        headers["other_employee"],
        category_id,
        "Other employee network incident"
    )

    response = client.get(
        "/analytics/dashboard",
        headers=headers["employee"]
    )

    assert response.status_code == 200
    assert response.json()["total_incidents"] == 1

    admin_response = client.get(
        "/analytics/dashboard",
        headers=headers["admin"]
    )

    assert admin_response.status_code == 200
    assert admin_response.json()["total_incidents"] == 2


def test_overdue_and_due_soon_incidents(api, connection):

    client, users, headers, category_id = api

    overdue_id = create_test_incident(
        client,
        headers["employee"],
        category_id,
        "Overdue network incident"
    )

    due_soon_id = create_test_incident(
        client,
        headers["employee"],
        category_id,
        "Due soon network incident"
    )

    now = datetime.now(timezone.utc)

    with Session(
        bind=connection,
        join_transaction_mode="create_savepoint"
    ) as db:

        overdue = db.get(Incident, overdue_id)
        overdue.deadline = now - timedelta(hours=1)
        overdue.created_at = now - timedelta(hours=10)

        due_soon = db.get(Incident, due_soon_id)
        due_soon.deadline = now + timedelta(hours=2)

        db.commit()

    overdue_response = client.get(
        "/analytics/overdue",
        headers=headers["admin"]
    )

    assert overdue_response.status_code == 200

    overdue_ids = [
        item["id"]
        for item in overdue_response.json()
    ]

    assert overdue_id in overdue_ids
    assert due_soon_id not in overdue_ids

    due_soon_response = client.get(
        "/analytics/due-soon",
        headers=headers["admin"]
    )

    assert due_soon_response.status_code == 200

    due_soon_ids = [
        item["id"]
        for item in due_soon_response.json()
    ]

    assert due_soon_id in due_soon_ids
    assert overdue_id not in due_soon_ids

    dashboard = client.get(
        "/analytics/dashboard",
        headers=headers["admin"]
    )

    assert dashboard.status_code == 200

    assert dashboard.json()["overdue_incidents"] == 1
    assert dashboard.json()["due_soon_incidents"] == 1


def test_sla_compliance_rate(api, connection):

    client, users, headers, category_id = api

    within_id = create_test_incident(
        client,
        headers["employee"],
        category_id,
        "Incident resolved within SLA"
    )

    late_id = create_test_incident(
        client,
        headers["employee"],
        category_id,
        "Incident resolved after SLA"
    )

    now = datetime.now(timezone.utc)

    with Session(
        bind=connection,
        join_transaction_mode="create_savepoint"
    ) as db:

        within = db.get(Incident, within_id)

        within.status = "resolved"
        within.created_at = now - timedelta(hours=10)
        within.deadline = now - timedelta(hours=6)
        within.resolved_at = now - timedelta(hours=8)

        late = db.get(Incident, late_id)

        late.status = "resolved"
        late.created_at = now - timedelta(hours=10)
        late.deadline = now - timedelta(hours=6)
        late.resolved_at = now - timedelta(hours=4)

        db.commit()

    response = client.get(
        "/analytics/dashboard",
        headers=headers["admin"]
    )

    assert response.status_code == 200

    data = response.json()

    assert data["completed_incidents"] == 2
    assert data["resolved_within_sla"] == 1
    assert data["resolved_after_sla"] == 1
    assert data["sla_compliance_rate"] == 50.0
    assert data["average_resolution_hours"] == 4.0
    assert data["overdue_incidents"] == 0


@pytest.mark.parametrize(
    "endpoint",
    [
        "/analytics/dashboard",
        "/analytics/overdue",
        "/analytics/due-soon"
    ]
)
def test_analytics_requires_authentication(api, endpoint):

    client, users, headers, category_id = api

    response = client.get(endpoint)

    assert response.status_code == 401