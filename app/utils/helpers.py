"""
Helper utilities — timestamp generation, ID formatting, etc.
"""

import uuid
from datetime import datetime, timezone


def generate_id() -> str:
    """Generate a unique identifier string."""
    return str(uuid.uuid4())


def utc_now() -> datetime:
    """Return the current UTC timestamp."""
    return datetime.now(timezone.utc)


def format_timestamp(dt: datetime) -> str:
    """Format a datetime as an ISO 8601 string."""
    return dt.isoformat()
