import pytest

from app import app as app_module


@pytest.fixture
def client():
    app_module.reset()
    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as c:
        yield c


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json() == {"status": "ok"}


def test_create_and_list(client):
    r = client.post("/tasks", json={"title": "Write Jenkinsfile"})
    assert r.status_code == 201
    assert r.get_json()["id"] == 1
    assert len(client.get("/tasks").get_json()) == 1


def test_title_required(client):
    assert client.post("/tasks", json={"title": "  "}).status_code == 400
    assert client.post("/tasks").status_code == 400


def test_complete_task(client):
    client.post("/tasks", json={"title": "Push image"})
    r = client.patch("/tasks/1")
    assert r.get_json()["done"] is True


def test_missing_task_returns_404(client):
    assert client.patch("/tasks/99").status_code == 404
    assert client.delete("/tasks/99").status_code == 404


def test_delete_task(client):
    client.post("/tasks", json={"title": "Clean up"})
    assert client.delete("/tasks/1").status_code == 204
    assert client.get("/tasks").get_json() == []
