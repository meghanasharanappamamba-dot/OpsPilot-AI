import pytest


@pytest.mark.parametrize(
    "role",
    ["admin", "engineer", "employee"]
)
def test_authenticated_user_can_view_categories(api, role):

    client, users, headers, category_id = api

    response = client.get(
        "/categories/",
        headers=headers[role]
    )

    assert response.status_code == 200

    categories = response.json()

    assert any(
        category["name"] == "Network"
        for category in categories
    )


def test_admin_can_create_category(api):

    client, users, headers, category_id = api

    response = client.post(
        "/categories/",
        headers=headers["admin"],
        json={
            "name": "Hardware",
            "description": "Hardware related incidents"
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Hardware"


def test_duplicate_category(api):

    client, users, headers, category_id = api

    response = client.post(
        "/categories/",
        headers=headers["admin"],
        json={
            "name": "Network",
            "description": "Duplicate category"
        }
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "Category already exists"
    )


@pytest.mark.parametrize(
    "role",
    ["employee", "engineer"]
)
def test_non_admin_cannot_create_category(api, role):

    client, users, headers, category_id = api

    response = client.post(
        "/categories/",
        headers=headers[role],
        json={
            "name": "Software",
            "description": "Software incidents"
        }
    )

    assert response.status_code == 403


def test_invalid_category_name(api):

    client, users, headers, category_id = api

    response = client.post(
        "/categories/",
        headers=headers["admin"],
        json={
            "name": "   ",
            "description": "Invalid category"
        }
    )

    assert response.status_code == 422


def test_category_name_whitespace_removed(api):

    client, users, headers, category_id = api

    response = client.post(
        "/categories/",
        headers=headers["admin"],
        json={
            "name": "  Database  ",
            "description": "Database incidents"
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Database"


def test_unauthenticated_user_cannot_view_categories(api):

    client, users, headers, category_id = api

    response = client.get("/categories/")

    assert response.status_code == 401