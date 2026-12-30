import pytest

from app.cli import create_admin
from app.models.audit import AuditLog
from app.models.enums import Role
from app.models.user import User
from app.services.security import WeakPasswordError, verify_password
from tests.conftest import PASSWORD


def test_create_admin(session_factory):
    user = create_admin("Boss@Example.com", PASSWORD, session_factory)
    with session_factory() as db:
        u = db.query(User).one()
        assert u.email == "boss@example.com" and u.role == Role.ADMIN
        assert verify_password(PASSWORD, u.password_hash)
        assert db.query(AuditLog).filter(AuditLog.action == "user.create").count() == 1
    assert user.id == 1


def test_create_admin_rejects_weak_and_duplicate(session_factory):
    with pytest.raises(WeakPasswordError):
        create_admin("a@example.com", "weak", session_factory)
    create_admin("a@example.com", PASSWORD, session_factory)
    with pytest.raises(ValueError):
        create_admin("A@example.com", PASSWORD, session_factory)
