"""
State Manager — persists and tracks workflow state transitions in the database.
"""

from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.database.models import RequestRecord
from app.models.workflow_state import WorkflowState


def update_state(
    request_id: str,
    workflow_type: str,
    new_state: WorkflowState,
    db: Session,
) -> RequestRecord:
    """
    Create or update the request record with a new state.

    Args:
        request_id: Unique request identifier.
        workflow_type: Workflow being executed.
        new_state: The state to transition to.
        db: Database session.

    Returns:
        The updated (or newly created) RequestRecord.
    """
    record = db.query(RequestRecord).filter(
        RequestRecord.request_id == request_id
    ).first()

    if record is None:
        record = RequestRecord(
            request_id=request_id,
            workflow_type=workflow_type,
            status=new_state.value,
        )
        db.add(record)
    else:
        record.status = new_state.value
        record.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(record)
    return record


def get_state(request_id: str, db: Session) -> str | None:
    """
    Retrieve the current state of a request.

    Returns:
        The status string, or None if not found.
    """
    record = db.query(RequestRecord).filter(
        RequestRecord.request_id == request_id
    ).first()
    return record.status if record else None
