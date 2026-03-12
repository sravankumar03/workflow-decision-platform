"""
API Routes — REST endpoints for the Workflow Decision Platform.

Endpoints:
    POST /workflow/start           — Start a new workflow
    GET  /workflow/status/{id}     — Check request status
    GET  /workflow/audit/{id}      — Get audit trail for a request
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.models.request_model import WorkflowRequest, WorkflowResponse
from app.engine.workflow_engine import run_workflow
from app.services.state_manager import get_state
from app.audit.audit_logger import get_audit_trail

router = APIRouter(prefix="/workflow", tags=["workflow"])


@router.post("/start", response_model=WorkflowResponse)
def start_workflow(
    request: WorkflowRequest,
    db: Session = Depends(get_db),
):
    """
    Start a new workflow.

    Accepts a workflow request with a unique request_id, workflow_type,
    and business data. Processes the request through validation, rule
    evaluation, and decision stages.

    Returns the decision result along with individual rule outcomes.
    Duplicate request_ids return the cached result (idempotency).
    """
    result = run_workflow(
        request_id=request.request_id,
        workflow_type=request.workflow_type,
        data=request.data,
        db=db,
    )
    return WorkflowResponse(**result)


@router.get("/status/{request_id}")
def get_workflow_status(
    request_id: str,
    db: Session = Depends(get_db),
):
    """
    Check the current status of a workflow request.

    Returns 404 if the request_id is not found.
    """
    status = get_state(request_id, db)
    if status is None:
        raise HTTPException(status_code=404, detail="Request not found")
    return {"request_id": request_id, "status": status}


@router.get("/audit/{request_id}")
def get_audit(
    request_id: str,
    db: Session = Depends(get_db),
):
    """
    Retrieve the full audit trail for a request.

    Returns a chronological list of rule evaluations and decisions.
    """
    trail = get_audit_trail(request_id, db)
    if not trail:
        raise HTTPException(status_code=404, detail="No audit records found")
    return {"request_id": request_id, "audit_trail": trail}
