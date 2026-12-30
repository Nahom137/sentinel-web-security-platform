from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.exc import IntegrityError

from app.api.deps import DbDep, client_ip, require_roles
from app.models.enums import Role
from app.models.user import User
from app.schemas.user import UserCreate, UserOut
from app.services import audit
from app.services.security import WeakPasswordError, hash_password, validate_password_strength

router = APIRouter(prefix="/users", tags=["users"])
AdminUser = Annotated[User, Depends(require_roles(Role.ADMIN))]


@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(body: UserCreate, request: Request, db: DbDep, admin: AdminUser) -> User:
    try:
        validate_password_strength(body.password)
    except WeakPasswordError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(exc)) from exc
    user = User(
        email=body.email.lower(),
        password_hash=hash_password(body.password),
        role=body.role,
    )
    db.add(user)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered") from None
    audit.record(db, action="user.create", outcome="success", actor_id=admin.id,
                 actor_email=admin.email, resource_type="user", resource_id=user.id,
                 ip_address=client_ip(request), details={"role": user.role.value})
    db.commit()
    return user


@router.get("", response_model=list[UserOut])
def list_users(db: DbDep, _admin: AdminUser) -> list[User]:
    return db.query(User).order_by(User.id).all()


@router.post("/{user_id}/deactivate", response_model=UserOut)
def deactivate_user(user_id: int, request: Request, db: DbDep, admin: AdminUser) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    if user.id == admin.id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "You cannot deactivate yourself")
    user.is_active = False
    audit.record(db, action="user.deactivate", outcome="success", actor_id=admin.id,
                 actor_email=admin.email, resource_type="user", resource_id=user.id,
                 ip_address=client_ip(request))
    db.commit()
    return user
