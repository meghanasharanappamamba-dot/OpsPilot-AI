def test_successful_login(api):

    client, users, headers, category_id = api

    response = client.post(

        "/auth/login",

        data={
            "username": "testemployee@example.com",
            "password": "TestingOnly@2026!"
        }

    )

    assert response.status_code == 200

    assert "access_token" in response.json()

    assert response.json()["token_type"] == "bearer"


def test_invalid_password(api):

    client, users, headers, category_id = api

    response = client.post(

        "/auth/login",

        data={
            "username": "testemployee@example.com",
            "password": "incorrectpassword"
        }

    )

    assert response.status_code == 401


def test_unauthenticated_profile(api):

    client, users, headers, category_id = api

    response = client.get("/auth/me")

    assert response.status_code == 401


def test_employee_profile(api):

    client, users, headers, category_id = api

    response = client.get(

        "/auth/me",

        headers=headers["employee"]

    )

    assert response.status_code == 200

    assert response.json()["role"] == "employee"

    assert "password_hash" not in response.json()


def test_employee_cannot_view_all_users(api):

    client, users, headers, category_id = api

    response = client.get(

        "/auth/users",

        headers=headers["employee"]

    )

    assert response.status_code == 403


def test_admin_can_view_users(api):

    client, users, headers, category_id = api

    response = client.get(

        "/auth/users",

        headers=headers["admin"]

    )

    assert response.status_code == 200

    assert len(response.json()) >= 4