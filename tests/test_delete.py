"""Acceptance tests for story #1 - delete a task."""

import pytest

from app import create_app


@pytest.fixture
def client():
    return create_app({"TESTING": True}).test_client()


def test_delete_existing_task_returns_204(client):
    task = client.post("/tasks", json={"title": "temporary"}).get_json()
    response = client.delete(f"/tasks/{task['id']}")
    assert response.status_code == 204
    ids = [t["id"] for t in client.get("/tasks").get_json()]
    assert task["id"] not in ids


def test_delete_unknown_task_returns_404(client):
    assert client.delete("/tasks/999999").status_code == 404


def test_delete_twice_returns_404(client):
    task = client.post("/tasks", json={"title": "once"}).get_json()
    client.delete(f"/tasks/{task['id']}")
    assert client.delete(f"/tasks/{task['id']}").status_code == 404
