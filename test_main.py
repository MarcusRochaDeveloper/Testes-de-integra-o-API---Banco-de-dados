import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database import Base, get_db
from main import app

TEST_DATABASE_URL = "sqlite:///./test_users.db"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=test_engine)
    session = TestSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def client(db_session):
    def _override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def sample_user():
    return {
        "name": "Maria Silva",
        "email": "maria@example.com",
        "age": 30,
    }


@pytest.fixture()
def another_user():
    return {
        "name": "Joao Santos",
        "email": "joao@example.com",
        "age": 25,
    }


class TestCreateUser:

    def test_create_user_success(self, client, sample_user, db_session):
        response = client.post("/users/", json=sample_user)

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == sample_user["name"]
        assert data["email"] == sample_user["email"]
        assert data["age"] == sample_user["age"]
        assert "id" in data

        from database import User

        user_in_db = db_session.query(User).filter(User.id == data["id"]).first()
        assert user_in_db is not None
        assert user_in_db.name == sample_user["name"]
        assert user_in_db.email == sample_user["email"]

    def test_create_user_without_age(self, client, db_session):
        payload = {"name": "Ana Costa", "email": "ana@example.com"}
        response = client.post("/users/", json=payload)

        assert response.status_code == 201
        data = response.json()
        assert data["age"] is None

    def test_create_user_duplicate_email(self, client, sample_user):
        client.post("/users/", json=sample_user)
        response = client.post("/users/", json=sample_user)

        assert response.status_code == 400
        assert "E-mail ja cadastrado" in response.json()["detail"]

    def test_create_user_invalid_email(self, client):
        payload = {"name": "Teste", "email": "email-invalido", "age": 20}
        response = client.post("/users/", json=payload)

        assert response.status_code == 422

    def test_create_user_empty_name(self, client):
        payload = {"name": "", "email": "teste@example.com", "age": 20}
        response = client.post("/users/", json=payload)

        assert response.status_code == 422

    def test_create_user_missing_required_fields(self, client):
        response = client.post("/users/", json={})

        assert response.status_code == 422

    def test_create_user_negative_age(self, client):
        payload = {"name": "Teste", "email": "teste@example.com", "age": -1}
        response = client.post("/users/", json=payload)

        assert response.status_code == 422

    def test_create_user_age_above_limit(self, client):
        payload = {"name": "Teste", "email": "teste@example.com", "age": 200}
        response = client.post("/users/", json=payload)

        assert response.status_code == 422


class TestReadUsers:

    def test_list_users_empty(self, client):
        response = client.get("/users/")

        assert response.status_code == 200
        assert response.json() == []

    def test_list_users_with_data(self, client, sample_user, another_user):
        client.post("/users/", json=sample_user)
        client.post("/users/", json=another_user)

        response = client.get("/users/")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_list_users_pagination(self, client, sample_user, another_user):
        client.post("/users/", json=sample_user)
        client.post("/users/", json=another_user)

        response = client.get("/users/?skip=0&limit=1")
        data = response.json()
        assert len(data) == 1

        response = client.get("/users/?skip=1&limit=1")
        data = response.json()
        assert len(data) == 1

    def test_get_user_by_id(self, client, sample_user):
        create_response = client.post("/users/", json=sample_user)
        user_id = create_response.json()["id"]

        response = client.get(f"/users/{user_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == user_id
        assert data["name"] == sample_user["name"]

    def test_get_user_not_found(self, client):
        response = client.get("/users/9999")

        assert response.status_code == 404
        assert "Usuario nao encontrado" in response.json()["detail"]


class TestUpdateUser:

    def test_update_user_name(self, client, sample_user, db_session):
        create_response = client.post("/users/", json=sample_user)
        user_id = create_response.json()["id"]

        response = client.put(f"/users/{user_id}", json={"name": "Maria Oliveira"})

        assert response.status_code == 200
        assert response.json()["name"] == "Maria Oliveira"
        assert response.json()["email"] == sample_user["email"]

        from database import User

        db_session.expire_all()
        user_in_db = db_session.query(User).filter(User.id == user_id).first()
        assert user_in_db.name == "Maria Oliveira"

    def test_update_user_email(self, client, sample_user):
        create_response = client.post("/users/", json=sample_user)
        user_id = create_response.json()["id"]

        response = client.put(
            f"/users/{user_id}", json={"email": "maria.nova@example.com"}
        )

        assert response.status_code == 200
        assert response.json()["email"] == "maria.nova@example.com"

    def test_update_user_duplicate_email(self, client, sample_user, another_user):
        client.post("/users/", json=sample_user)
        create_response = client.post("/users/", json=another_user)
        user_id = create_response.json()["id"]

        response = client.put(
            f"/users/{user_id}", json={"email": sample_user["email"]}
        )

        assert response.status_code == 400

    def test_update_user_not_found(self, client):
        response = client.put("/users/9999", json={"name": "Fantasma"})

        assert response.status_code == 404


class TestDeleteUser:

    def test_delete_user_success(self, client, sample_user, db_session):
        create_response = client.post("/users/", json=sample_user)
        user_id = create_response.json()["id"]

        response = client.delete(f"/users/{user_id}")
        assert response.status_code == 204

        from database import User

        db_session.expire_all()
        user_in_db = db_session.query(User).filter(User.id == user_id).first()
        assert user_in_db is None

    def test_delete_user_not_found(self, client):
        response = client.delete("/users/9999")

        assert response.status_code == 404

    def test_delete_user_then_get(self, client, sample_user):
        create_response = client.post("/users/", json=sample_user)
        user_id = create_response.json()["id"]

        client.delete(f"/users/{user_id}")
        response = client.get(f"/users/{user_id}")

        assert response.status_code == 404


class TestFullIntegrationFlow:

    def test_full_crud_cycle(self, client, db_session):
        payload = {"name": "Carlos Pereira", "email": "carlos@example.com", "age": 40}
        create_response = client.post("/users/", json=payload)
        assert create_response.status_code == 201
        user_id = create_response.json()["id"]

        get_response = client.get(f"/users/{user_id}")
        assert get_response.status_code == 200
        assert get_response.json()["name"] == "Carlos Pereira"

        update_response = client.put(
            f"/users/{user_id}", json={"name": "Carlos A. Pereira", "age": 41}
        )
        assert update_response.status_code == 200
        assert update_response.json()["name"] == "Carlos A. Pereira"
        assert update_response.json()["age"] == 41

        get_response = client.get(f"/users/{user_id}")
        assert get_response.json()["name"] == "Carlos A. Pereira"

        delete_response = client.delete(f"/users/{user_id}")
        assert delete_response.status_code == 204

        get_response = client.get(f"/users/{user_id}")
        assert get_response.status_code == 404

    def test_multiple_users_isolation(self, client, sample_user, another_user):
        r1 = client.post("/users/", json=sample_user)
        r2 = client.post("/users/", json=another_user)
        id1 = r1.json()["id"]
        id2 = r2.json()["id"]

        client.delete(f"/users/{id1}")

        response = client.get(f"/users/{id2}")
        assert response.status_code == 200
        assert response.json()["name"] == another_user["name"]

        list_response = client.get("/users/")
        assert len(list_response.json()) == 1

    def test_database_persistence_across_requests(self, client, db_session):
        from database import User

        users_data = [
            {"name": f"Usuario {i}", "email": f"user{i}@example.com", "age": 20 + i}
            for i in range(5)
        ]

        for user_data in users_data:
            response = client.post("/users/", json=user_data)
            assert response.status_code == 201

        list_response = client.get("/users/")
        assert len(list_response.json()) == 5

        db_session.expire_all()
        count = db_session.query(User).count()
        assert count == 5
