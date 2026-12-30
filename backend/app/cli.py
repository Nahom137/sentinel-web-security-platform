"""Management commands:  python -m app.cli create-admin --email you@example.com"""
import argparse
import getpass
import os
import sys

from app.db.session import get_sessionmaker
from app.models.enums import Role
from app.models.user import User
from app.services import audit
from app.services.security import WeakPasswordError, hash_password, validate_password_strength


def create_admin(email: str, password: str, session_factory=None) -> User:
    validate_password_strength(password)
    factory = session_factory or get_sessionmaker()
    with factory() as db:
        email = email.lower()
        if db.query(User).filter(User.email == email).one_or_none():
            raise ValueError("a user with this email already exists")
        user = User(email=email, password_hash=hash_password(password), role=Role.ADMIN)
        db.add(user)
        db.flush()
        audit.record(db, action="user.create", outcome="success", actor_email="cli",
                     resource_type="user", resource_id=user.id, details={"role": "admin"})
        db.commit()
        db.refresh(user)
        return user


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="sentinel")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("create-admin", help="create an administrator account")
    p.add_argument("--email", required=True)
    args = parser.parse_args(argv)

    if args.cmd == "create-admin":
        password = os.environ.get("SENTINEL_ADMIN_PASSWORD") or getpass.getpass("Password: ")
        try:
            user = create_admin(args.email, password)
        except (WeakPasswordError, ValueError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        print(f"created admin {user.email} (id={user.id})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
