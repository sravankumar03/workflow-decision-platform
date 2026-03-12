"""
Retry Handler — wraps external service calls with configurable retry logic.

Provides exponential backoff and a maximum retry count so that transient
failures in external dependencies don't immediately fail the workflow.
"""

import time
from typing import Callable, Any


def retry_call(
    func: Callable[..., Any],
    *args,
    max_retries: int = 3,
    delay: float = 0.5,
    backoff_factor: float = 2.0,
    **kwargs,
) -> Any:
    """
    Call `func` with retry logic.

    Args:
        func: The callable to invoke.
        *args: Positional arguments for the callable.
        max_retries: Maximum number of attempts (default 3).
        delay: Initial delay between retries in seconds.
        backoff_factor: Multiplier applied to delay after each retry.
        **kwargs: Keyword arguments for the callable.

    Returns:
        The return value of `func` on success.

    Raises:
        The last exception encountered after all retries are exhausted.

    Example:
        >>> result = retry_call(credit_service.get_score, user_id="U1")
    """
    last_exception = None
    current_delay = delay

    for attempt in range(1, max_retries + 1):
        try:
            return func(*args, **kwargs)
        except Exception as exc:
            last_exception = exc
            if attempt < max_retries:
                time.sleep(current_delay)
                current_delay *= backoff_factor

    raise last_exception  # type: ignore[misc]
