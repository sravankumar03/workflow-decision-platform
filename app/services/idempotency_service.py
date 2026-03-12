"""
Idempotency Service — prevents duplicate processing of the same request.

If a request_id has already been processed, the cached result is returned
immediately instead of re-running the entire workflow.
"""

import json
from typing import Dict, Any, Optional

from sqlalchemy.orm import Session

from app.database.models import RequestRecord


def check_idempotency(request_id: str, db: Session) -> Optional[Dict[str, Any]]:
    """
    Check whether this request has already been processed.

    Args:
        request_id: The unique request identifier.
        db: Database session.

    Returns:
        The cached result dict if already processed, otherwise None.
    """
    record = db.query(RequestRecord).filter(
        RequestRecord.request_id == request_id
    ).first()

    if record and record.result_data:
        return json.loads(record.result_data)

    return None


def store_result(request_id: str, result: Dict[str, Any], db: Session) -> None:
    """
    Store the workflow result for future idempotency checks.

    Args:
        request_id: The unique request identifier.
        result: The full response dict to cache.
        db: Database session.
    """
    record = db.query(RequestRecord).filter(
        RequestRecord.request_id == request_id
    ).first()

    if record:
        record.result_data = json.dumps(result)
        db.commit()
