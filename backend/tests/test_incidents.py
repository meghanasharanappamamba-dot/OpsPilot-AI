def create_test_incident(api):

    client, users, headers, category_id = api

    response = client.post(

        "/incidents/",

        headers=headers["employee"],

        json={
            "title": "Office network unavailable",

            "description":
                "Employees cannot connect "
                "to the company network.",

            "category_id": category_id,

            "impact": "high",

            "urgency": "high"
        }

    )

    assert response.status_code == 201

    return response.json()


def test_incident_creation(api):

    incident = create_test_incident(api)

    assert incident["priority"] == "critical"

    assert incident["status"] == "open"

    assert incident["assigned_to"] is None

    assert incident["deadline"] is not None


def test_incident_access_control(api):

    client, users, headers, category_id = api

    incident = create_test_incident(api)

    incident_id = incident["id"]

    response = client.get(

        f"/incidents/{incident_id}",

        headers=headers["other_employee"]

    )

    assert response.status_code == 404

    admin_response = client.get(

        f"/incidents/{incident_id}",

        headers=headers["admin"]

    )

    assert admin_response.status_code == 200


def test_employee_cannot_assign_incident(api):

    client, users, headers, category_id = api

    incident = create_test_incident(api)

    response = client.patch(

        f"/incidents/{incident['id']}/assign",

        headers=headers["employee"],

        json={
            "engineer_id": users["engineer"]
        }

    )

    assert response.status_code == 403


def test_invalid_status_transition(api):

    client, users, headers, category_id = api

    incident = create_test_incident(api)

    response = client.patch(

        f"/incidents/{incident['id']}/status",

        headers=headers["admin"],

        json={
            "status": "resolved",
            "resolution":
                "Example network issue resolved."
        }

    )

    assert response.status_code == 409


def test_complete_incident_lifecycle(api):

    client, users, headers, category_id = api

    incident = create_test_incident(api)

    incident_id = incident["id"]


    # Assign incident

    response = client.patch(

        f"/incidents/{incident_id}/assign",

        headers=headers["admin"],

        json={
            "engineer_id": users["engineer"]
        }

    )

    assert response.status_code == 200

    assert response.json()["status"] == "assigned"


    # Start investigation

    response = client.patch(

        f"/incidents/{incident_id}/status",

        headers=headers["engineer"],

        json={
            "status": "in_progress"
        }

    )

    assert response.status_code == 200

    assert response.json()["status"] == "in_progress"


    # Resolve incident

    response = client.patch(

        f"/incidents/{incident_id}/status",

        headers=headers["engineer"],

        json={
            "status": "resolved",

            "resolution":
                "Corrected the DNS configuration "
                "and verified network connectivity."
        }

    )

    assert response.status_code == 200

    assert response.json()["status"] == "resolved"

    assert response.json()["resolved_at"] is not None


    # Close incident

    response = client.patch(

        f"/incidents/{incident_id}/status",

        headers=headers["employee"],

        json={
            "status": "closed"
        }

    )

    assert response.status_code == 200

    assert response.json()["status"] == "closed"


    # Verify activity history

    response = client.get(

        f"/incidents/{incident_id}/updates",

        headers=headers["employee"]

    )

    assert response.status_code == 200

    assert len(response.json()) == 5