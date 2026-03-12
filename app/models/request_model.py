"""
Pydantic models for workflow requests and responses.
"""

from pydantic import BaseModel, Field
from typing import Dict, Optional, Any


class WorkflowRequest(BaseModel):
    """
    Incoming workflow request schema.

    Attributes:
        request_id: Unique identifier for the request (used for idempotency).
        workflow_type: Which workflow to execute (e.g. 'loan_approval').
        data: Arbitrary payload — the business data to evaluate.
    """
    request_id: str = Field(..., description="Unique request identifier")
    workflow_type: str = Field(..., description="Type of workflow to execute")
    data: Dict[str, Any] = Field(..., description="Business data payload")


class WorkflowResponse(BaseModel):
    """
    Response returned after processing a workflow request.
    """
    request_id: str
    status: str
    rules_triggered: Optional[Dict[str, str]] = None
    message: Optional[str] = None
