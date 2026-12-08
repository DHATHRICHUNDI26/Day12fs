
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db


# Separate in-memory test database
TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


@pytest.fixture
def client():
    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


# Helper to create a user
def create_test_user(client):
    response = client.post(
        "/users",
        json={
            "name": "Rahul",
            "email": "rahul@example.com"
        }
    )
    return response.json()["id"]


# Test user creation
def test_create_user(client):
    response = client.post(
        "/users",
        json={
            "name": "Rahul",
            "email": "rahul@example.com"
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Rahul"


# Test ticket creation
def test_create_ticket(client):
    user_id = create_test_user(client)

    response = client.post(
        "/tickets",
        json={
            "title": "Login problem",
            "description": "Unable to login",
            "status": "open",
            "priority": "high",
            "user_id": user_id
        }
    )

    assert response.status_code == 201
    assert response.json()["priority"] == "high"


# Test pagination
def test_ticket_pagination(client):
    user_id = create_test_user(client)

    for i in range(3):
        client.post(
            "/tickets",
            json={
                "title": f"Ticket {i}",
                "description": "Test description",
                "user_id": user_id
            }
        )

    response = client.get("/tickets?skip=0&limit=2")

    assert response.status_code == 200
    assert len(response.json()) == 2


# Test status and priority filtering
def test_ticket_filtering(client):
    user_id = create_test_user(client)

    client.post(
        "/tickets",
        json={
            "title": "High priority ticket",
            "description": "Urgent issue",
            "status": "open",
            "priority": "high",
            "user_id": user_id
        }
    )

    client.post(
        "/tickets",
        json={
            "title": "Low priority ticket",
            "description": "Minor issue",
            "status": "closed",
            "priority": "low",
            "user_id": user_id
        }
    )

    response = client.get(
        "/tickets?status=open&priority=high"
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "High priority ticket"


# Test adding comments
def test_create_comment(client):
    user_id = create_test_user(client)

    ticket = client.post(
        "/tickets",
        json={
            "title": "Network issue",
            "description": "Internet disconnected",
            "user_id": user_id
        }
    ).json()

    response = client.post(
        f"/tickets/{ticket['id']}/comments",
        json={
            "content": "Issue is being investigated",
            "user_id": user_id
        }
    )

    assert response.status_code == 201
    assert response.json()["content"] == "Issue is being investigated"


# Test ticket not found
def test_ticket_not_found(client):
    response = client.get("/tickets/9999")

    assert response.status_code == 404


# Test invalid ticket data
def test_invalid_ticket(client):
    response = client.post(
        "/tickets",
        json={
            "title": "",
            "description": "Invalid ticket",
            "status": "unknown",
            "priority": "urgent",
            "user_id": 1
        }
    )

    assert response.status_code == 422


# Test updating ticket
def test_update_ticket(client):
    user_id = create_test_user(client)

    ticket = client.post(
        "/tickets",
        json={
            "title": "Old title",
            "description": "Test",
            "user_id": user_id
        }
    ).json()

    response = client.put(
        f"/tickets/{ticket['id']}",
        json={"title": "Updated title"}
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated title"


# Test deleting ticket
def test_delete_ticket(client):
    user_id = create_test_user(client)

    ticket = client.post(
        "/tickets",
        json={
            "title": "Delete me",
            "description": "Test",
            "user_id": user_id
        }
    ).json()

    response = client.delete(f"/tickets/{ticket['id']}")

    assert response.status_code == 204
    assert client.get(f"/tickets/{ticket['id']}").status_code == 404
