from sqlalchemy.orm import Session

from app.models.audit import AuditLog


def record(
    db: Session,
    *,
    action: str,
    outcome: str,
    actor_id: int | None = None,
    actor_email: str | None = None,
    resource_type: str | None = None,
    resource_id: str | int | None = None,
    ip_address: str | None = None,
    details: dict | None = None,
) -> AuditLog:
    """Add an audit row to the session. The caller commits (so it shares the transaction)."""
    entry = AuditLog(
        action=action,
        outcome=outcome,
        actor_id=actor_id,
        actor_email=actor_email,
        resource_type=resource_type,
        resource_id=None if resource_id is None else str(resource_id),
        ip_address=ip_address,
        details=details or {},
    )
    db.add(entry)
    return entry
