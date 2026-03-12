"""
Dependency Service — handles calls to external APIs (credit score, fraud check, etc.).

Uses the retry handler to tolerate transient failures in external services.
"""

from typing import Dict, Any

from app.services.retry_handler import retry_call
from external_services.credit_service_mock import get_credit_score


def fetch_external_data(
    data: Dict[str, Any],
    max_retries: int = 3,
) -> Dict[str, Any]:
    """
    Enrich the request data by fetching from external services.

    Currently fetches:
        - credit_score (if a user_id is present in data)

    Args:
        data: The request data payload.
        max_retries: How many times to retry on failure.

    Returns:
        Dict of additional data to merge into the request.

    Raises:
        Exception: If all retries are exhausted.
    """
    enrichment: Dict[str, Any] = {}

    user_id = data.get("user_id")
    if user_id:
        result = retry_call(
            get_credit_score,
            user_id,
            max_retries=max_retries,
        )
        enrichment.update(result)

    return enrichment


def fetch_credit_score(user_id: str, max_retries: int = 3) -> Dict[str, Any]:
    """
    Fetch credit score for a specific user via the external credit service.

    Args:
        user_id: The user identifier.
        max_retries: How many times to retry on failure.

    Returns:
        Dict with credit score data.
    """
    return retry_call(
        get_credit_score,
        user_id,
        max_retries=max_retries,
    )
