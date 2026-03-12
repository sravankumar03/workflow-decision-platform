"""
Test: Happy Path — Valid loan approval request → APPROVED.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.database.db import engine
from app.database.models import Base


@pytest.fixture(autouse=True)
def setup_db():
    """Create fresh tables for each test."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


client = TestClient(app)


def test_happy_path_approved():
    """
    A valid request with salary > 30000 and credit_score > 650
    should return status APPROVED with both rules passing.
    """
    payload = {
        "request_id": "REQ-HAPPY-001",
        "workflow_type": "loan_approval",
        "data": {
            "salary": 50000,
            "credit_score": 720,
        },
    }

    response = client.post("/workflow/start", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "APPROVED"
    assert body["request_id"] == "REQ-HAPPY-001"
    assert body["rules_triggered"]["salary_check"] == "PASS"
    assert body["rules_triggered"]["credit_check"] == "PASS"


def test_happy_path_rejected():
    """
    A valid request where credit_score < 650 should be REJECTED.
    """
    payload = {
        "request_id": "REQ-HAPPY-002",
        "workflow_type": "loan_approval",
        "data": {
            "salary": 50000,
            "credit_score": 400,
        },
    }

    response = client.post("/workflow/start", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "REJECTED"
    assert body["rules_triggered"]["salary_check"] == "PASS"
    assert body["rules_triggered"]["credit_check"] == "FAIL"


def test_workflow_status_endpoint():
    """After processing, the status endpoint should return the final state."""
    payload = {
        "request_id": "REQ-HAPPY-003",
        "workflow_type": "loan_approval",
        "data": {"salary": 60000, "credit_score": 700},
    }
    client.post("/workflow/start", json=payload)

    response = client.get("/workflow/status/REQ-HAPPY-003")
    assert response.status_code == 200
    assert response.json()["status"] == "APPROVED"


def test_audit_trail_endpoint():
    """After processing, the audit endpoint should return rule evaluations."""
    payload = {
        "request_id": "REQ-HAPPY-004",
        "workflow_type": "loan_approval",
        "data": {"salary": 60000, "credit_score": 700},
    }
    client.post("/workflow/start", json=payload)

    response = client.get("/workflow/audit/REQ-HAPPY-004")
    assert response.status_code == 200
    trail = response.json()["audit_trail"]
    # Should have at least: salary_check, credit_check, final decision
    assert len(trail) >= 3
