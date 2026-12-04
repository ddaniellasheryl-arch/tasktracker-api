"""Integration tests of the HTTP API through the Flask test client."""

import pytest

INVALID_PAYLOADS = [{}, {"title": ""}, {"title": "   "}, {"title": 7}]


def test_health_returns_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_create_task_returns_201_and_the_task(client):
    response = client.post("/tasks", json={"title": "write tests"})
    assert response.status_code == 201
    assert response.get_json() == {
        "id": 1,
        "title": "write tests",
        "done": False,
    }


@pytest.mark.parametrize("payload", INVALID_PAYLOADS)
def test_create_task_rejects_invalid_payload(client, payload):
    response = client.post("/tasks", json=payload)
    assert response.status_code == 400


def test_create_task_stores_stripped_title(client):
    response = client.post("/tasks", json={"title": "  a  "})
    assert response.status_code == 201
    assert response.get_json()["title"] == "a"


def test_create_task_rejects_non_json_body(client):
    response = client.post("/tasks", data="hello")
    assert response.status_code == 400


def test_list_tasks_returns_tasks_in_creation_order(client):
    client.post("/tasks", json={"title": "first"})
    client.post("/tasks", json={"title": "second"})
    response = client.get("/tasks")
    assert response.status_code == 200
    titles = [task["title"] for task in response.get_json()]
    assert titles == ["first", "second"]


def test_complete_task_marks_it_done(client):
    created = client.post("/tasks", json={"title": "a"}).get_json()
    response = client.patch(f"/tasks/{created['id']}/complete")
    assert response.status_code == 200
    assert response.get_json()["done"] is True


def test_complete_unknown_task_returns_404(client):
    assert client.patch("/tasks/999/complete").status_code == 404


def test_get_task_returns_the_task(client):
    created = client.post("/tasks", json={"title": "read"}).get_json()
    response = client.get(f"/tasks/{created['id']}")
    assert response.status_code == 200
    assert response.get_json() == created


def test_get_unknown_task_returns_404(client):
    assert client.get("/tasks/999").status_code == 404
