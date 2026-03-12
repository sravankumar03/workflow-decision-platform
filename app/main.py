"""
FastAPI Entry Point — Configurable Workflow Decision Platform.

Starts the FastAPI application, includes all routers, and creates
database tables on startup.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.database.db import engine
from app.database.models import Base
from app.api.routes import router as workflow_router
from app.api.health import router as health_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create all database tables on application startup."""
    Base.metadata.create_all(bind=engine)
    yield


# Create the FastAPI application
app = FastAPI(
    title="Workflow Decision Platform",
    description=(
        "A configurable workflow decision engine that processes requests "
        "through validation, rule evaluation, and decision stages. "
        "Supports idempotency, retry logic, and full audit trails."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# Include routers
app.include_router(workflow_router)
app.include_router(health_router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
