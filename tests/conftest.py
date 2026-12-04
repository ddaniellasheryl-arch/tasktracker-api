"""Shared pytest fixtures for the TaskTracker test suite."""

import pytest

from app import create_app


@pytest.fixture()
def app():
    """A fresh application with its own empty in-memory store."""
    return create_app({"TESTING": True, "DATABASE_URL": None})


@pytest.fixture()
def client(app):
    """An HTTP client bound to the test application."""
    return app.test_client()
