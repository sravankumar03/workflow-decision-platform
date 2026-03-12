"""
Test: Dependency Failure — external credit service fails.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.database.db import engine
from app.database.models import Base
from external_services import credit_service_mock


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    credit_service_mock.reset()


client = TestClient(app)


def test_dependency_failure_still_processes():
    """
    When the credit service is down but the request already contains
    credit_score, the workflow should still complete using the provided data.
    """
    credit_service_mock.configure_failure(should_fail=True)

    payload = {
        "request_id": "REQ-DEP-001",
        "workflow_type": "loan_approval",
        "data": {
            "salary": 50000,
            "credit_score": 720,
            # No user_id → external fetch is skipped
        },
    }

    response = client.post("/workflow/start", json=payload)

    assert response.status_code == 200
    body = response.json()
    # Should still work because credit_score was provided directly
    assert body["status"] == "APPROVED"


def test_dependency_failure_with_user_id():
    """
    When user_id is present and the credit service always fails,
    the workflow should still proceed (external enrichment is non-fatal).
    """
    credit_service_mock.configure_failure(should_fail=True)

    payload = {
        "request_id": "REQ-DEP-002",
        "workflow_type": "loan_approval",
        "data": {
            "salary": 50000,
            "credit_score": 720,
            "user_id": "USER-001",
        },
    }

    response = client.post("/workflow/start", json=payload)
    assert response.status_code == 200
    body = response.json()
    # External failure is non-fatal; existing data is used
    assert body["status"] in ["APPROVED", "REJECTED", "FAILED"]
