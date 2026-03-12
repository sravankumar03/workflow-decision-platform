"""
Test: Retry Logic — external service recovers after transient failures.
"""

import pytest
from app.services.retry_handler import retry_call
from external_services import credit_service_mock


@pytest.fixture(autouse=True)
def reset_mock():
    credit_service_mock.reset()
    yield
    credit_service_mock.reset()


def test_retry_succeeds_after_failures():
    """
    Configure the mock to fail twice then succeed.
    retry_call with max_retries=3 should succeed on the third attempt.
    """
    credit_service_mock.configure_failure(should_fail=True, max_failures=2)

    result = retry_call(
        credit_service_mock.get_credit_score,
        "USER-001",
        max_retries=3,
        delay=0.01,  # fast for testing
    )

    assert "credit_score" in result
    assert result["credit_score"] == 720


def test_retry_exhausted():
    """
    When the service always fails and retries are exhausted,
    the exception should propagate.
    """
    credit_service_mock.configure_failure(should_fail=True, max_failures=0)

    with pytest.raises(ConnectionError):
        retry_call(
            credit_service_mock.get_credit_score,
            "USER-001",
            max_retries=3,
            delay=0.01,
        )


def test_retry_not_needed():
    """When the service works fine, no retries are used."""
    credit_service_mock.reset()  # no failures

    result = retry_call(
        credit_service_mock.get_credit_score,
        "USER-001",
        max_retries=3,
        delay=0.01,
    )

    assert result["credit_score"] == 720


def test_retry_succeeds_on_last_attempt():
    """
    Configure to fail exactly (max_retries - 1) times.
    Should succeed on the very last attempt.
    """
    credit_service_mock.configure_failure(should_fail=True, max_failures=2)

    result = retry_call(
        credit_service_mock.get_credit_score,
        "USER-001",
        max_retries=3,
        delay=0.01,
    )

    assert result["credit_score"] == 720
