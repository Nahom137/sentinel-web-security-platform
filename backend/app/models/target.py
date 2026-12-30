from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.base import created_col, enum_col
from app.models.enums import AuthMethod, AuthStatus


class Target(Base):
    __tablename__ = "targets"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    base_url: Mapped[str] = mapped_column(String(2048))
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    # Lab targets (e.g. Juice Shop) may later permit more intrusive checks; default is conservative.
    is_lab: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = created_col()

    authorizations: Mapped[list["TargetAuthorization"]] = relationship(
        back_populates="target", cascade="all, delete-orphan"
    )


class TargetAuthorization(Base):
    """Proof that a user controls a target. Enforced by the scope gate in Milestone 3."""

    __tablename__ = "target_authorizations"

    id: Mapped[int] = mapped_column(primary_key=True)
    target_id: Mapped[int] = mapped_column(ForeignKey("targets.id", ondelete="CASCADE"), index=True)
    method: Mapped[AuthMethod] = mapped_column(enum_col(AuthMethod))
    token: Mapped[str] = mapped_column(String(128))
    status: Mapped[AuthStatus] = mapped_column(
        enum_col(AuthStatus), default=AuthStatus.PENDING
    )
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = created_col()

    target: Mapped[Target] = relationship(back_populates="authorizations")
