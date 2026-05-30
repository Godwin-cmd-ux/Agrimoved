"""Pytest fixtures for AgriMove AI."""

import os

import pytest

from app import create_app
from config.settings import TestingConfig


@pytest.fixture()
def app(tmp_path):
    """Create a test app with an isolated SQLite database."""
    class TestConfig(TestingConfig):
        DATABASE = os.path.join(tmp_path, "test.db")

    test_app = create_app(TestConfig)
    yield test_app


@pytest.fixture()
def client(app):
    """Return a Flask test client."""
    return app.test_client()


def login(client, phone="+255700000000", password="Admin@123"):
    """Login helper for tests."""
    return client.post(
        "/auth/login",
        json={"phone": phone, "password": password},
    )
