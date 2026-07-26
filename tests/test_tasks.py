import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

# Create in-memory SQLite engine for tests
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_and_teardown_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def test_create_task():
    payload = {
        "title": "Write Unit Tests",
        "description": "Ensure 100% endpoint coverage",
        "category": "Testing",
        "priority": "high",
        "status": "pending",
        "due_date": "2026-08-01"
    }
    response = client.post("/api/tasks/", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Write Unit Tests"
    assert data["category"] == "Testing"
    assert data["priority"] == "high"
    assert "id" in data


def test_read_tasks_empty():
    response = client.get("/api/tasks/")
    assert response.status_code == 200
    assert response.json() == []


def test_read_single_task():
    create_res = client.post("/api/tasks/", json={"title": "Test Task Single"})
    task_id = create_res.json()["id"]

    response = client.get(f"/api/tasks/{task_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Test Task Single"


def test_read_nonexistent_task():
    response = client.get("/api/tasks/99999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Task with ID 99999 not found"


def test_update_task():
    create_res = client.post("/api/tasks/", json={"title": "Original Title"})
    task_id = create_res.json()["id"]

    update_payload = {
        "title": "Updated Title",
        "priority": "critical",
        "status": "in_progress"
    }
    response = client.put(f"/api/tasks/{task_id}", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Title"
    assert data["priority"] == "critical"
    assert data["status"] == "in_progress"


def test_patch_task_status():
    create_res = client.post("/api/tasks/", json={"title": "Task Patch Test"})
    task_id = create_res.json()["id"]

    response = client.patch(f"/api/tasks/{task_id}", json={"status": "completed"})
    assert response.status_code == 200
    assert response.json()["status"] == "completed"


def test_delete_task():
    create_res = client.post("/api/tasks/", json={"title": "To Be Deleted"})
    task_id = create_res.json()["id"]

    del_res = client.delete(f"/api/tasks/{task_id}")
    assert del_res.status_code == 204

    get_res = client.get(f"/api/tasks/{task_id}")
    assert get_res.status_code == 404


def test_task_stats():
    client.post("/api/tasks/", json={"title": "T1", "status": "completed", "priority": "high"})
    client.post("/api/tasks/", json={"title": "T2", "status": "in_progress", "priority": "critical"})
    client.post("/api/tasks/", json={"title": "T3", "status": "pending", "priority": "low"})

    response = client.get("/api/tasks/stats")
    assert response.status_code == 200
    stats = response.json()
    assert stats["total"] == 3
    assert stats["completed"] == 1
    assert stats["in_progress"] == 1
    assert stats["pending"] == 1
    assert stats["high_priority"] == 2


def test_search_and_filtering():
    client.post("/api/tasks/", json={"title": "Alpha Feature", "category": "Backend", "status": "pending"})
    client.post("/api/tasks/", json={"title": "Beta Fix", "category": "Frontend", "status": "completed"})

    # Search
    search_res = client.get("/api/tasks/?search=Alpha")
    assert len(search_res.json()) == 1
    assert search_res.json()[0]["title"] == "Alpha Feature"

    # Category Filter
    cat_res = client.get("/api/tasks/?category=Frontend")
    assert len(cat_res.json()) == 1
    assert cat_res.json()[0]["title"] == "Beta Fix"
