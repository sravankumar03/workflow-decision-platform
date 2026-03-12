"""
Workflow state definitions.
"""

from enum import Enum


class WorkflowState(str, Enum):
    """
    Represents the possible states of a workflow request.

    State diagram:
        RECEIVED → VALIDATING → RULE_EVALUATION → APPROVED
                                                 → REJECTED
                                                 → MANUAL_REVIEW
                 → FAILED  (at any stage on unrecoverable error)
    """
    RECEIVED = "RECEIVED"
    VALIDATING = "VALIDATING"
    RULE_EVALUATION = "RULE_EVALUATION"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    MANUAL_REVIEW = "MANUAL_REVIEW"
    FAILED = "FAILED"
