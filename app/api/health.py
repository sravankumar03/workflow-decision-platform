"""
Health Check endpoint.
"""

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check():
    """
    Simple health check — returns 200 if the service is running.
    """
    return {"status": "healthy"}
