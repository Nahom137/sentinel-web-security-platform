from app.models.audit import AuditLog
from app.models.enums import Role
from app.models.user import User
from tests.conftest import PASSWORD


def audits(db, action):
    db.expire_all()
    return db.query(AuditLog).filter(AuditLog.action == action).order_by(AuditLog.id).all()


def test_login_success_and_me(client, make_user, login, auth_header):
    make_user("Alice@Example.com", Role.ANALYST)
    r = login("alice@example.com")
    assert r.status_code == 200 and r.json()["token_type"] == "bearer"
    me = client.get("/api/v1/auth/me", headers=auth_header("ALICE@example.com"))
    assert me.json()["email"] == "alice@example.com" and me.json()["role"] == "analyst"
    assert "password" not in me.text


def test_login_failure_is_generic(login, make_user):
    make_user("a@example.com")
    bad_pw = login("a@example.com", "Wrong-password-1")
    unknown = login("nobody@example.com")
    assert bad_pw.status_code == unknown.status_code == 401
    assert bad_pw.json() == unknown.json()


def test_lockout_after_repeated_failures(client, make_user, login):
    make_user("a@example.com")
    for _ in range(5):
        assert login("a@example.com", "Wrong-password-1").status_code == 401
    # Even the correct password is refused while locked.
    assert login("a@example.com").status_code == 429


def test_success_resets_failure_counter(make_user, login, db):
    make_user("a@example.com")
    for _ in range(3):
        login("a@example.com", "Wrong-password-1")
    assert login("a@example.com").status_code == 200
    assert db.query(User).one().failed_login_count == 0


def test_inactive_user_cannot_login(make_user, login):
    make_user("a@example.com", active=False)
    assert login("a@example.com").status_code == 401


def test_missing_or_garbage_token(client):
    assert client.get("/api/v1/auth/me").status_code == 401
    r = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer garbage"})
    assert r.status_code == 401


def test_deactivated_user_token_stops_working(client, make_user, auth_header, db):
    u = make_user("a@example.com")
    headers = auth_header("a@example.com")
    u.is_active = False
    db.commit()
    assert client.get("/api/v1/auth/me", headers=headers).status_code == 401


def test_role_comes_from_db_not_token(client, make_user, auth_header, db):
    u = make_user("a@example.com", Role.ADMIN)
    headers = auth_header("a@example.com")  # token claims admin
    u.role = Role.VIEWER
    db.commit()
    assert client.get("/api/v1/users", headers=headers).status_code == 403


def test_login_events_are_audited(login, make_user, db):
    make_user("a@example.com")
    login("a@example.com", "Wrong-password-1")
    login("a@example.com")
    outcomes = [a.outcome for a in audits(db, "auth.login")]
    assert outcomes == ["failure", "success"]
    assert PASSWORD not in str([a.details for a in audits(db, "auth.login")])
