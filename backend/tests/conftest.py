import pytest

from fastapi.testclient import TestClient

from sqlalchemy import create_engine

from sqlalchemy.orm import Session

from database import (
    DATABASE_URL,
    Base,
    get_db
)

from main import app

from models import User, Category

from security import (
    hash_password,
    create_access_token
)


TEST_DATABASE_NAME = "opspilot_test_db"

TEST_PASSWORD = "TestingOnly@2026!"


@pytest.fixture(scope="session")
def test_engine():

    if DATABASE_URL.database == TEST_DATABASE_NAME:

        raise RuntimeError(
            "Main database configuration must remain separate"
        )

    test_url = DATABASE_URL.set(
        database=TEST_DATABASE_NAME
    )

    engine = create_engine(
        test_url,
        pool_pre_ping=True
    )

    Base.metadata.create_all(bind=engine)

    yield engine

    engine.dispose()


@pytest.fixture(scope="session")
def password_hash():

    return hash_password(TEST_PASSWORD)


@pytest.fixture
def connection(test_engine):

    with test_engine.connect() as conn:

        transaction = conn.begin()

        try:

            yield conn

        finally:

            if transaction.is_active:

                transaction.rollback()


@pytest.fixture
def api(connection, password_hash):

    with Session(
        bind=connection,
        join_transaction_mode="create_savepoint"
    ) as db:

        users = {}

        for role in [
            "admin",
            "engineer",
            "employee"
        ]:

            user = User(
                name=f"Test {role}",
                email=f"test{role}@example.com",
                password_hash=password_hash,
                role=role,
                is_active=True
            )

            db.add(user)

            db.flush()

            users[role] = user.id


        other_employee = User(
            name="Other Employee",
            email="otheremployee@example.com",
            password_hash=password_hash,
            role="employee",
            is_active=True
        )

        db.add(other_employee)

        db.flush()

        users["other_employee"] = other_employee.id


        category = Category(
            name="Network",
            description="Network test category"
        )

        db.add(category)

        db.flush()

        category_id = category.id

        db.commit()


    def override_get_db():

        with Session(
            bind=connection,
            join_transaction_mode="create_savepoint"
        ) as db:

            yield db


    app.dependency_overrides[get_db] = override_get_db


    headers = {

        role: {

            "Authorization":
                f"Bearer {create_access_token(user_id)}"

        }

        for role, user_id in users.items()

    }


    try:

        with TestClient(app) as client:

            yield client, users, headers, category_id

    finally:

        app.dependency_overrides.pop(
            get_db,
            None
        )