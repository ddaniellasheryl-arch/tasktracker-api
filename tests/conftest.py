"""Shared pytest fixtures for the TaskTracker test suite."""

import pytest

from app import create_app
from app.tasks import reset_store


@pytest.fixture()
def app():
    """A fresh application in TESTING mode with an empty store."""
    application = create_app({"TESTING": True})
    reset_store()
    yield application
    reset_store()


@pytest.fixture()
def client(app):
    """An HTTP client bound to the test application."""
    return app.test_client()
