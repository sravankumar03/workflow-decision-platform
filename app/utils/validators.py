"""
Validators — input validation utilities for workflow requests.
"""

from typing import Dict, Any, List, Tuple


def validate_request_data(
    data: Dict[str, Any],
    required_fields: List[str],
) -> Tuple[bool, str]:
    """
    Validate that the request data contains all required fields.

    Args:
        data: The business data payload from the request.
        required_fields: List of field names that must be present.

    Returns:
        Tuple of (is_valid, message).
        - (True, "Valid") if all fields are present.
        - (False, "Missing fields: ...") if any are missing.

    Example:
        >>> validate_request_data({"salary": 50000}, ["salary", "credit_score"])
        (False, "Missing required fields: credit_score")
    """
    missing = [f for f in required_fields if f not in data]
    if missing:
        return False, f"Missing required fields: {', '.join(missing)}"
    return True, "Valid"
