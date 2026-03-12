"""
Credit Service Mock — simulated external dependency for testing.

Provides a mock credit score API that can be configured to fail,
enabling tests for retry logic and dependency failure scenarios.
"""

# Module-level flag to simulate failure
_should_fail = False
_fail_count = 0
_fail_max = 0


def configure_failure(should_fail: bool = False, max_failures: int = 0):
    """
    Configure the mock to simulate failures.

    Args:
        should_fail: If True, the service will raise an exception.
        max_failures: Number of times to fail before succeeding.
                      0 means always fail (if should_fail is True).
    """
    global _should_fail, _fail_count, _fail_max
    _should_fail = should_fail
    _fail_count = 0
    _fail_max = max_failures


def reset():
    """Reset the mock to default (no failure) state."""
    configure_failure(False, 0)


def get_credit_score(user_id: str) -> dict:
    """
    Simulated credit score lookup.

    Args:
        user_id: The user identifier.

    Returns:
        Dict with credit_score key.

    Raises:
        ConnectionError: If configured to simulate failure.

    Example:
        >>> get_credit_score("user_001")
        {"credit_score": 720}
    """
    global _fail_count

    if _should_fail:
        if _fail_max == 0:
            # Always fail
            raise ConnectionError("Credit service is unavailable")
        elif _fail_count < _fail_max:
            _fail_count += 1
            raise ConnectionError(
                f"Credit service unavailable (failure {_fail_count}/{_fail_max})"
            )

    # Default mock response
    return {"credit_score": 720}
