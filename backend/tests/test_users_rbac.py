import pytest

from app.models.audit import AuditLog
from app.models.enums import Role
from app.models.user import User
from tests.conftest import PASSWORD

NEW = {"email": "New@Example.com", "password": PASSWORD, "role": "analyst"}


def test_admin_creates_user(client, make_user, auth_header, db):
    make_user("admin@example.com", Role.ADMIN)
    r = client.post("/api/v1/users", json=NEW, headers=auth_header("admin@example.com"))
    assert r.status_code == 201
    assert r.json()["email"] == "new@example.com" and r.json()["role"] == "analyst"
    assert "password" not in r.text
    stored = db.query(User).filter(User.email == "new@example.com").one()
    assert stored.password_hash.startswith("$argon2")
    assert db.query(AuditLog).filter(AuditLog.action == "user.create").count() == 1


@pytest.mark.parametrize("role", [Role.ANALYST, Role.VIEWER])
def test_non_admins_are_forbidden_and_audited(client, make_user, auth_header, db, role):
    make_user("u@example.com", role)
    h = auth_header("u@example.com")
    assert client.post("/api/v1/users", json=NEW, headers=h).status_code == 403
    assert client.get("/api/v1/users", headers=h).status_code == 403
    assert db.query(AuditLog).filter(AuditLog.action == "access.denied").count() == 2
    assert db.query(User).count() == 1


def test_unauthenticated_cannot_create(client):
    assert client.post("/api/v1/users", json=NEW).status_code == 401


def test_duplicate_email_case_insensitive(client, make_user, auth_header):
    make_user("admin@example.com", Role.ADMIN)
    h = auth_header("admin@example.com")
    assert client.post("/api/v1/users", json=NEW, headers=h).status_code == 201
    dup = {**NEW, "email": "new@EXAMPLE.com"}
    assert client.post("/api/v1/users", json=dup, headers=h).status_code == 409


def test_weak_password_rejected(client, make_user, auth_header):
    make_user("admin@example.com", Role.ADMIN)
    r = client.post("/api/v1/users", json={**NEW, "password": "short"},
                    headers=auth_header("admin@example.com"))
    assert r.status_code == 422


def test_invalid_role_and_email_rejected(client, make_user, auth_header):
    make_user("admin@example.com", Role.ADMIN)
    h = auth_header("admin@example.com")
    assert client.post("/api/v1/users", json={**NEW, "role": "root"}, headers=h).status_code == 422
    assert client.post("/api/v1/users", json={**NEW, "email": "nope"}, headers=h).status_code == 422


def test_admin_lists_and_deactivates(client, make_user, auth_header, login):
    make_user("admin@example.com", Role.ADMIN)
    victim = make_user("v@example.com")
    h = auth_header("admin@example.com")
    assert len(client.get("/api/v1/users", headers=h).json()) == 2
    r = client.post(f"/api/v1/users/{victim.id}/deactivate", headers=h)
    assert r.status_code == 200 and r.json()["is_active"] is False
    assert login("v@example.com").status_code == 401


def test_admin_cannot_deactivate_self_or_missing(client, make_user, auth_header):
    admin = make_user("admin@example.com", Role.ADMIN)
    h = auth_header("admin@example.com")
    assert client.post(f"/api/v1/users/{admin.id}/deactivate", headers=h).status_code == 400
    assert client.post("/api/v1/users/9999/deactivate", headers=h).status_code == 404
