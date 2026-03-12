"""
Seed Script — populates the database with sample workflow requests.
"""

import sys
import os

# Ensure the project root is on sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.database.db import engine, SessionLocal
from app.database.models import Base, RequestRecord


def seed():
    """Create tables and insert sample data."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    samples = [
        RequestRecord(
            request_id="SEED-001",
            workflow_type="loan_approval",
            status="APPROVED",
            result_data='{"status": "APPROVED"}',
        ),
        RequestRecord(
            request_id="SEED-002",
            workflow_type="loan_approval",
            status="REJECTED",
            result_data='{"status": "REJECTED"}',
        ),
    ]

    for sample in samples:
        existing = db.query(RequestRecord).filter(
            RequestRecord.request_id == sample.request_id
        ).first()
        if not existing:
            db.add(sample)

    db.commit()
    db.close()
    print("Database seeded successfully.")


if __name__ == "__main__":
    seed()
