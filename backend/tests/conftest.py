"""Shared fixtures: a fresh file-backed SQLite DB per test (not in-memory)."""
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app import config
from app.database import Base, get_db, make_engine, utcnow
from app.main import app


@pytest.fixture()
def session_factory(tmp_path):
    engine = make_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(engine)
    yield sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    engine.dispose()


@pytest.fixture()
def client(session_factory):
    def _get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


def _auth_headers(client, name, email, password="secret123"):
    client.post("/api/auth/register", json={"name": name, "email": email, "password": password})
    token = client.post("/api/auth/login", json={"email": email, "password": password}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def admin(client):
    return _auth_headers(client, "Admin", config.ADMIN_EMAILS.copy().pop())


@pytest.fixture()
def user(client):
    return _auth_headers(client, "Asha", "asha@example.com")


@pytest.fixture()
def other_user(client):
    return _auth_headers(client, "Ravi", "ravi@example.com")


def event_payload(**overrides):
    payload = {
        "code": "CON-001",
        "name": "Indie Night",
        "venue": "Hall A",
        "category": "concert",
        "starts_at": (utcnow() + timedelta(days=7)).isoformat(),
        "ticket_price": 500,
        "seats_available": 10,
    }
    payload.update(overrides)
    return payload


@pytest.fixture()
def make_event(client, admin):
    def _make(**overrides):
        res = client.post("/api/events", json=event_payload(**overrides), headers=admin)
        assert res.status_code == 201, res.text
        return res.json()

    return _make
