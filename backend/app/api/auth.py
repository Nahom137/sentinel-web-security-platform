from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, HTTPException, Request, status

from app.api.deps import CurrentUser, DbDep, client_ip
from app.core.config import get_settings
from app.models.user import User
from app.schemas.auth import LoginRequest, TokenResponse
from app.schemas.user import UserOut
from app.services import audit
from app.services.security import (
    DUMMY_HASH,
    create_access_token,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])

INVALID = HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")


def _aware(dt: datetime) -> datetime:
    return dt if dt.tzinfo else dt.replace(tzinfo=UTC)


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, request: Request, db: DbDep) -> TokenResponse:
    s = get_settings()
    email = body.email.lower()
    ip = client_ip(request)
    user = db.query(User).filter(User.email == email).one_or_none()
    now = datetime.now(UTC)

    if user is None:
        verify_password(body.password, DUMMY_HASH)  # equalize timing
        audit.record(db, action="auth.login", outcome="failure", actor_email=email,
                     ip_address=ip, details={"reason": "unknown_user"})
        db.commit()
        raise INVALID

    if user.locked_until and _aware(user.locked_until) > now:
        audit.record(db, action="auth.login", outcome="denied", actor_id=user.id,
                     actor_email=email, ip_address=ip, details={"reason": "locked"})
        db.commit()
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "Account temporarily locked")

    if not verify_password(body.password, user.password_hash) or not user.is_active:
        user.failed_login_count += 1
        reason = "bad_password" if user.is_active else "inactive"
        if user.failed_login_count >= s.max_failed_logins:
            user.locked_until = now + timedelta(minutes=s.lockout_minutes)
            user.failed_login_count = 0
            reason += "_locked"
        audit.record(db, action="auth.login", outcome="failure", actor_id=user.id,
                     actor_email=email, ip_address=ip, details={"reason": reason})
        db.commit()
        raise INVALID

    user.failed_login_count = 0
    user.locked_until = None
    audit.record(db, action="auth.login", outcome="success", actor_id=user.id,
                 actor_email=email, ip_address=ip)
    db.commit()
    return TokenResponse(
        access_token=create_access_token(user.id, user.role.value),
        expires_in=s.access_token_minutes * 60,
    )


@router.get("/me", response_model=UserOut)
def me(user: CurrentUser) -> User:
    return user
