"""Integration tests against a real PostgreSQL (skipped without one)."""

import os

import psycopg
import pytest

from app import create_app

URL = os.environ.get("TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(not URL, reason="TEST_DATABASE_URL unset")


@pytest.fixture()
def pg_client():
    client = create_app({"TESTING": True, "DATABASE_URL": URL}).test_client()
    with psycopg.connect(URL) as conn:
        conn.execute("TRUNCATE tasks RESTART IDENTITY")
    return client


def test_task_survives_a_new_app_instance(pg_client):
    created = pg_client.post("/tasks", json={"title": "persist me"}).get_json()
    second = create_app({"TESTING": True, "DATABASE_URL": URL}).test_client()
    titles = [t["title"] for t in second.get("/tasks").get_json()]
    assert created["title"] in titles


def test_postgres_store_lifecycle(pg_client):
    task = pg_client.post("/tasks", json={"title": "lifecycle"}).get_json()
    assert pg_client.get(f"/tasks/{task['id']}").get_json() == task
    assert pg_client.get("/tasks?done=true").get_json() == []
    done = pg_client.patch(f"/tasks/{task['id']}/complete").get_json()
    assert done["done"] is True
    assert pg_client.get("/tasks?done=true").get_json() == [done]
    assert pg_client.delete(f"/tasks/{task['id']}").status_code == 204
    assert pg_client.get(f"/tasks/{task['id']}").status_code == 404
    assert pg_client.patch("/tasks/999999/complete").status_code == 404
    assert pg_client.delete("/tasks/999999").status_code == 404
