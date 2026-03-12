"""
Audit Logger — records an explainable decision trail in the database.

Every rule evaluation and final decision is stored as an append-only
audit record, providing full traceability for compliance and debugging.

Example audit trail for request A123:
    Rule salary_check  → PASS
    Rule credit_check  → FAIL
    Decision           → REJECTED
"""

import uuid
from sqlalchemy.orm import Session

from app.database.models import AuditLogRecord


def log_rule_result(
    request_id: str,
    rule_name: str,
    result: str,
    db: Session,
) -> AuditLogRecord:
    """
    Log the result of a single rule evaluation.

    Args:
        request_id: The request being evaluated.
        rule_name: Name of the rule (e.g. 'salary_check').
        result: "PASS" or "FAIL".
        db: Database session.

    Returns:
        The created AuditLogRecord.
    """
    record = AuditLogRecord(
        id=str(uuid.uuid4()),
        request_id=request_id,
        rule_name=rule_name,
        result=result,
        detail=f"Rule '{rule_name}' evaluated to {result}",
    )
    db.add(record)
    db.commit()
    return record


def log_decision(
    request_id: str,
    decision: str,
    db: Session,
) -> AuditLogRecord:
    """
    Log the final workflow decision.

    Args:
        request_id: The request identifier.
        decision: "APPROVED", "REJECTED", or "MANUAL_REVIEW".
        db: Database session.

    Returns:
        The created AuditLogRecord.
    """
    record = AuditLogRecord(
        id=str(uuid.uuid4()),
        request_id=request_id,
        rule_name=None,
        result=decision,
        detail=f"Final decision: {decision}",
    )
    db.add(record)
    db.commit()
    return record


def get_audit_trail(request_id: str, db: Session) -> list[dict]:
    """
    Retrieve the full audit trail for a given request.

    Returns:
        List of dicts with keys: rule_name, result, detail, timestamp.
    """
    records = (
        db.query(AuditLogRecord)
        .filter(AuditLogRecord.request_id == request_id)
        .order_by(AuditLogRecord.timestamp)
        .all()
    )
    return [
        {
            "rule_name": r.rule_name,
            "result": r.result,
            "detail": r.detail,
            "timestamp": r.timestamp.isoformat() if r.timestamp else None,
        }
        for r in records
    ]
