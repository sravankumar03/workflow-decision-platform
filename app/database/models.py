"""
SQLAlchemy ORM models for persisting requests and audit logs.
"""

from sqlalchemy import Column, String, DateTime, Text
from datetime import datetime, timezone

from app.database.db import Base


class RequestRecord(Base):
    """
    Stores every workflow request and its current processing status.
    """
    __tablename__ = "requests"

    request_id = Column(String, primary_key=True, index=True)
    workflow_type = Column(String, nullable=False)
    status = Column(String, nullable=False, default="RECEIVED")
    result_data = Column(Text, nullable=True)  # JSON string of full response
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )


class AuditLogRecord(Base):
    """
    Append-only audit trail — one row per rule evaluation or decision event.
    """
    __tablename__ = "audit_logs"

    id = Column(String, primary_key=True)
    request_id = Column(String, index=True, nullable=False)
    rule_name = Column(String, nullable=True)
    result = Column(String, nullable=True)  # PASS / FAIL / APPROVED / REJECTED …
    detail = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))
