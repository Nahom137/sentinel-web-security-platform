import os

os.environ.setdefault("SENTINEL_ENVIRONMENT", "test")
os.environ.setdefault("SENTINEL_SECRET_KEY", "test-secret-key-that-is-at-least-32-chars")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401
from app.db.session import Base, get_db
from app.main import create_app
from app.models.enums import Role
from app.models.user import User
from app.services.security import hash_password

PASSWORD = "Correct-Horse-9battery"


@pytest.fixture
def session_factory():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)


@pytest.fixture
def db(session_factory):
    with session_factory() as s:
        yield s


@pytest.fixture
def client(session_factory):
    def override():
        with session_factory() as s:
            yield s

    app = create_app()
    app.dependency_overrides[get_db] = override
    return TestClient(app)


@pytest.fixture
def make_user(db):
    def _make(email="user@example.com", role=Role.VIEWER, password=PASSWORD, active=True):
        u = User(email=email.lower(), password_hash=hash_password(password), role=role, is_active=active)
        db.add(u)
        db.commit()
        db.refresh(u)
        return u

    return _make


@pytest.fixture
def login(client):
    def _login(email, password=PASSWORD):
        r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
        return r

    return _login


@pytest.fixture
def auth_header(login):
    def _h(email, password=PASSWORD):
        r = login(email, password)
        assert r.status_code == 200, r.text
        return {"Authorization": f"Bearer {r.json()['access_token']}"}

    return _h
