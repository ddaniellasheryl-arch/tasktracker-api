"""Shared pytest fixtures for the TaskTracker test suite."""

import pytest

from app import create_app
from app.tasks import reset_store


@pytest.fixture()
def app():
    """A fresh application whose store is emptied before each test."""
    app = create_app({"TESTING": True, "DATABASE_URL": None})
    with app.app_context():
        reset_store()
    return app


@pytest.fixture()
def client(app):
    """An HTTP client bound to the test application."""
    return app.test_client()
