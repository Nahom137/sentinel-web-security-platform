import pytest
from sqlalchemy.exc import IntegrityError

from app.models import (
    Asset,
    AuditLog,
    Evidence,
    Finding,
    FindingStatusHistory,
    Scan,
    Target,
    TargetAuthorization,
)
from app.models.audit import AuditLogImmutableError
from app.models.enums import AuthMethod, AuthStatus, FindingStatus, ScanStatus, Severity
from app.models.user import User
from app.services import audit


def test_audit_rows_cannot_be_updated_or_deleted(db):
    audit.record(db, action="x", outcome="success")
    db.commit()
    row = db.query(AuditLog).one()
    row.outcome = "tampered"
    with pytest.raises(AuditLogImmutableError):
        db.commit()
    db.rollback()
    db.delete(db.query(AuditLog).one())
    with pytest.raises(AuditLogImmutableError):
        db.commit()


def test_user_email_unique(db):
    db.add(User(email="a@example.com", password_hash="h"))
    db.commit()
    db.add(User(email="a@example.com", password_hash="h"))
    with pytest.raises(IntegrityError):
        db.commit()


def test_scan_pipeline_relationships_and_cascade(db):
    owner = User(email="o@example.com", password_hash="h")
    db.add(owner)
    db.flush()
    target = Target(name="Juice Shop", base_url="http://localhost:3000", owner_id=owner.id, is_lab=True)
    target.authorizations.append(
        TargetAuthorization(method=AuthMethod.FILE_TOKEN, token="t", created_by=owner.id)
    )
    db.add(target)
    db.flush()
    scan = Scan(target_id=target.id, requested_by=owner.id, scope_snapshot={"allow": ["localhost"]})
    db.add(scan)
    db.flush()
    db.add(Asset(scan_id=scan.id, target_id=target.id, kind="host", value="localhost"))
    finding = Finding(
        scan_id=scan.id, target_id=target.id, type="missing_header", title="No CSP",
        severity=Severity.MEDIUM, fingerprint="abc",
    )
    finding.evidence.append(Evidence(kind="response", content="HTTP/1.1 200"))
    finding.history.append(FindingStatusHistory(
        old_status=FindingStatus.OPEN, new_status=FindingStatus.FALSE_POSITIVE, changed_by=owner.id))
    db.add(finding)
    db.commit()

    assert target.authorizations[0].status == AuthStatus.PENDING
    assert scan.status == ScanStatus.QUEUED and finding.status == FindingStatus.OPEN
    db.delete(finding)
    db.commit()
    assert db.query(Evidence).count() == 0 and db.query(FindingStatusHistory).count() == 0
