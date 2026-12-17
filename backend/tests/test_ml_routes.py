import pytest

from unittest.mock import Mock

from datetime import datetime, timezone

from sqlalchemy.orm import Session

import ml_routes

from models import Incident, User


def create_incident(
    api,
    title="Office network failure"
):

    client, users, headers, category_id = api

    response = client.post(
        "/incidents/",
        headers=headers["employee"],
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


@pytest.fixture
def suggestion_payload():

    return {
        "title": "Network connection failed",
        "description": (
            "Unable to access the office network."
        )
    }


def mock_classifier(
    monkeypatch,
    category="Network",
    nnz=2
):

    model = Mock()

    vectorizer = Mock()

    vectorizer.transform.return_value.nnz = nnz

    model.named_steps = {
        "tfidf": vectorizer
    }

    model.predict.return_value = [category]

    model.predict_proba.return_value = [
        [0.8, 0.2]
    ]

    monkeypatch.setattr(
        ml_routes,
        "get_classifier",
        lambda: model
    )

    return model


# CATEGORY SUGGESTION TESTS


def test_category_suggestion(
    api,
    monkeypatch,
    suggestion_payload
):

    client, users, headers, category_id = api

    mock_classifier(monkeypatch)

    response = client.post(
        "/ml/suggest-category",
        headers=headers["employee"],
        json=suggestion_payload
    )

    assert response.status_code == 200

    data = response.json()

    assert data["category"] == "Network"
    assert data["category_id"] == category_id
    assert data["model_score"] == 0.8


def test_unrecognizable_incident(
    api,
    monkeypatch,
    suggestion_payload
):

    client, users, headers, category_id = api

    mock_classifier(
        monkeypatch,
        nnz=0
    )

    response = client.post(
        "/ml/suggest-category",
        headers=headers["employee"],
        json=suggestion_payload
    )

    assert response.status_code == 200

    data = response.json()

    assert data["category"] is None
    assert data["category_id"] is None
    assert data["model_score"] is None


def test_predicted_category_missing(
    api,
    monkeypatch,
    suggestion_payload
):

    client, users, headers, category_id = api

    mock_classifier(
        monkeypatch,
        category="UnknownCategory"
    )

    response = client.post(
        "/ml/suggest-category",
        headers=headers["employee"],
        json=suggestion_payload
    )

    assert response.status_code == 200

    assert response.json()["category"] is None
    assert response.json()["category_id"] is None


def test_classifier_unavailable(
    api,
    monkeypatch,
    suggestion_payload
):

    client, users, headers, category_id = api

    def unavailable():

        raise FileNotFoundError()

    monkeypatch.setattr(
        ml_routes,
        "get_classifier",
        unavailable
    )

    response = client.post(
        "/ml/suggest-category",
        headers=headers["employee"],
        json=suggestion_payload
    )

    assert response.status_code == 503


def test_classifier_cache(monkeypatch):

    loader = Mock()

    ml_routes.get_classifier.cache_clear()

    monkeypatch.setattr(
        ml_routes,
        "load_model",
        loader
    )

    try:

        first = ml_routes.get_classifier()
        second = ml_routes.get_classifier()

        assert first is second

        loader.assert_called_once()

    finally:

        ml_routes.get_classifier.cache_clear()


# SIMILAR RESOLUTION TESTS


def test_employee_cannot_view_resolutions(api):

    client, users, headers, category_id = api

    incident_id = create_incident(api)

    response = client.get(
        f"/ml/incidents/{incident_id}/similar-resolutions",
        headers=headers["employee"]
    )

    assert response.status_code == 403


def test_resolution_incident_not_found(api):

    client, users, headers, category_id = api

    response = client.get(
        "/ml/incidents/999999/similar-resolutions",
        headers=headers["admin"]
    )

    assert response.status_code == 404


def test_no_previous_resolutions(api):

    client, users, headers, category_id = api

    incident_id = create_incident(api)

    response = client.get(
        f"/ml/incidents/{incident_id}/similar-resolutions",
        headers=headers["admin"]
    )

    assert response.status_code == 200
    assert response.json()["searched_count"] == 0
    assert response.json()["matches"] == []


@pytest.mark.parametrize(
    "has_match",
    [True, False]
)
def test_similar_resolution_search(
    api,
    connection,
    monkeypatch,
    has_match
):

    client, users, headers, category_id = api

    current_id = create_incident(api)

    previous_id = create_incident(
        api,
        "Previous network failure"
    )

    with Session(
        bind=connection,
        join_transaction_mode="create_savepoint"
    ) as db:

        incident = db.get(
            Incident,
            previous_id
        )

        incident.status = "resolved"

        incident.resolution = (
            "Restarted the office network router."
        )

        incident.resolved_at = datetime.now(
            timezone.utc
        )

        db.commit()

    ranked = (
        [{"index": 0, "similarity": 0.90}]
        if has_match
        else []
    )

    monkeypatch.setattr(
        ml_routes,
        "rank_similar_incidents",
        lambda *args, **kwargs: ranked
    )

    response = client.get(
        f"/ml/incidents/{current_id}/similar-resolutions",
        headers=headers["admin"]
    )

    assert response.status_code == 200

    data = response.json()

    assert data["searched_count"] == 1

    if has_match:

        assert len(data["matches"]) == 1

        match = data["matches"][0]

        assert match["incident_id"] == previous_id
        assert match["similarity"] == 0.90

    else:

        assert data["matches"] == []


def test_semantic_model_unavailable(
    api,
    connection,
    monkeypatch
):

    client, users, headers, category_id = api

    current_id = create_incident(api)
    previous_id = create_incident(api)

    with Session(
        bind=connection,
        join_transaction_mode="create_savepoint"
    ) as db:

        incident = db.get(
            Incident,
            previous_id
        )

        incident.status = "resolved"
        incident.resolution = "Restarted router."

        incident.resolved_at = datetime.now(
            timezone.utc
        )

        db.commit()

    def unavailable(*args, **kwargs):

        raise RuntimeError()

    monkeypatch.setattr(
        ml_routes,
        "rank_similar_incidents",
        unavailable
    )

    response = client.get(
        f"/ml/incidents/{current_id}/similar-resolutions",
        headers=headers["admin"]
    )

    assert response.status_code == 503


# ENGINEER RECOMMENDATION TESTS


def test_engineer_recommendation(api):

    client, users, headers, category_id = api

    incident_id = create_incident(api)

    response = client.get(
        f"/ml/incidents/{incident_id}/recommend-engineers",
        headers=headers["admin"]
    )

    assert response.status_code == 200

    data = response.json()

    assert data["ranking_basis"] == "workload_only"

    assert len(data["recommendations"]) == 1

    engineer = data["recommendations"][0]

    assert engineer["engineer_id"] == users["engineer"]
    assert engineer["active_incidents"] == 0
    assert engineer["score"] == 100.0


def test_engineer_workload(api, connection):

    client, users, headers, category_id = api

    current_id = create_incident(api)
    assigned_id = create_incident(api)

    with Session(
        bind=connection,
        join_transaction_mode="create_savepoint"
    ) as db:

        incident = db.get(
            Incident,
            assigned_id
        )

        incident.status = "assigned"
        incident.assigned_to = users["engineer"]

        db.commit()

    response = client.get(
        f"/ml/incidents/{current_id}/recommend-engineers",
        headers=headers["admin"]
    )

    assert response.status_code == 200

    engineer = response.json()["recommendations"][0]

    assert engineer["active_incidents"] == 1
    assert engineer["score"] == 50.0


def test_no_available_engineers(api, connection):

    client, users, headers, category_id = api

    incident_id = create_incident(api)

    with Session(
        bind=connection,
        join_transaction_mode="create_savepoint"
    ) as db:

        engineer = db.get(
            User,
            users["engineer"]
        )

        engineer.is_active = False

        db.commit()

    response = client.get(
        f"/ml/incidents/{incident_id}/recommend-engineers",
        headers=headers["admin"]
    )

    assert response.status_code == 200
    assert response.json()["recommendations"] == []


def test_engineer_recommendation_not_found(api):

    client, users, headers, category_id = api

    response = client.get(
        "/ml/incidents/999999/recommend-engineers",
        headers=headers["admin"]
    )

    assert response.status_code == 404


def test_ineligible_incident(api, connection):

    client, users, headers, category_id = api

    incident_id = create_incident(api)

    with Session(
        bind=connection,
        join_transaction_mode="create_savepoint"
    ) as db:

        incident = db.get(
            Incident,
            incident_id
        )

        incident.status = "in_progress"
        incident.assigned_to = users["engineer"]

        db.commit()

    response = client.get(
        f"/ml/incidents/{incident_id}/recommend-engineers",
        headers=headers["admin"]
    )

    assert response.status_code == 409


@pytest.mark.parametrize(
    "role",
    ["employee", "engineer"]
)
def test_non_admin_cannot_recommend_engineers(
    api,
    role
):

    client, users, headers, category_id = api

    incident_id = create_incident(api)

    response = client.get(
        f"/ml/incidents/{incident_id}/recommend-engineers",
        headers=headers[role]
    )

    assert response.status_code == 403