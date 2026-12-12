import os

# Test values, set before main is imported: a SQLite file, no Supabase, no real AI
os.environ["DATABASE_URL"] = "sqlite:///./test.db"
os.environ["SECRET_KEY"] = "test-secret-at-least-32-bytes-long"
os.environ["GROQ_API_KEY"] = "test-key"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from database import Base, engine  # noqa: E402
from main import app  # noqa: E402


@pytest.fixture
def client():
    # fresh, empty tables for every test
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    return TestClient(app)


def login(client, email="alice@mail.com"):
    """Register and log in a user; return the headers with their token."""
    user = {"email": email, "name": "Test", "password": "secret123"}
    client.post("/auth/register", json=user)
    form = {"username": email, "password": "secret123"}
    token = client.post("/auth/login", data=form).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
