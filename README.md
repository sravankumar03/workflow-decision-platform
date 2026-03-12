# Configurable Workflow Decision Platform

A production-ready, configurable workflow decision engine built with **FastAPI**, **SQLAlchemy**, and **Pydantic**. It processes business requests (e.g., loan approvals) through configurable rules, tracks state transitions, provides full audit trails, and handles idempotency and retries.

---

## Architecture

```
Client
   │
   ▼
FastAPI API
   │
   ▼
Workflow Engine
   │
   ▼
Rule Engine
   │
   ▼
Decision Engine
   │
   ▼
Services Layer
   │
   ▼
Database + Audit Logs
```

| Layer | Responsibility |
|-------|---------------|
| **API** (`app/api/`) | REST endpoints — receive requests, return responses |
| **Engine** (`app/engine/`) | Core logic — orchestration, rule evaluation, decisions |
| **Services** (`app/services/`) | Cross-cutting — state management, retries, idempotency |
| **Audit** (`app/audit/`) | Append-only decision trail |
| **Config** (`app/config/`) | JSON-driven workflow steps and business rules |
| **Database** (`app/database/`) | SQLAlchemy ORM with SQLite |

For full architecture details, see [docs/architecture.md](docs/architecture.md).

---

## Setup Instructions

```bash
# 1. Clone the repository
git clone <repo-url>
cd workflow-decision-platform

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the server
uvicorn app.main:app --reload

# 5. (Optional) Seed the database
python scripts/seed_db.py
```

Open **http://localhost:8000/docs** — the FastAPI Swagger UI appears with interactive API documentation.

---

## API Documentation

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/workflow/start` | Start a new workflow |
| `GET` | `/workflow/status/{request_id}` | Check request status |
| `GET` | `/workflow/audit/{request_id}` | Get full audit trail |
| `GET` | `/health` | Health check |

### `POST /workflow/start`

**Request:**
```json
{
  "request_id": "REQ123",
  "workflow_type": "loan_approval",
  "data": {
    "salary": 50000,
    "credit_score": 720
  }
}
```

**Response:**
```json
{
  "request_id": "REQ123",
  "status": "APPROVED",
  "rules_triggered": {
    "salary_check": "PASS",
    "credit_check": "PASS"
  },
  "message": "Workflow 'loan_approval' completed with decision: APPROVED"
}
```

### `GET /workflow/status/{request_id}`

**Response:**
```json
{
  "request_id": "REQ123",
  "status": "APPROVED"
}
```

### `GET /workflow/audit/{request_id}`

**Response:**
```json
{
  "request_id": "REQ123",
  "audit_trail": [
    {"rule_name": "salary_check", "result": "PASS", "detail": "Rule 'salary_check' evaluated to PASS"},
    {"rule_name": "credit_check", "result": "PASS", "detail": "Rule 'credit_check' evaluated to PASS"},
    {"rule_name": null, "result": "APPROVED", "detail": "Final decision: APPROVED"}
  ]
}
```

### `GET /health`

**Response:**
```json
{
  "status": "healthy"
}
```

---

## Configuration

### Workflow Steps (`app/config/workflow_config.json`)

```json
{
  "loan_approval": {
    "steps": ["validate", "rule_evaluation", "decision"],
    "required_fields": ["salary", "credit_score"]
  }
}
```

### Business Rules (`app/config/rules_config.json`)

```json
{
  "rules": [
    {"name": "salary_check", "condition": "salary > 30000"},
    {"name": "credit_check", "condition": "credit_score > 650"}
  ]
}
```

Rules are evaluated dynamically — **no code changes needed** to modify business logic. Change the JSON, and the system behavior changes automatically.

---

## Testing

```bash
pytest
```

| Test File | Scenario |
|-----------|----------|
| `test_happy_path.py` | Valid request → Approved/Rejected |
| `test_invalid_input.py` | Missing fields → Validation error |
| `test_duplicate_request.py` | Same request_id twice → Cached result (idempotency) |
| `test_dependency_failure.py` | Credit service down → Graceful handling |
| `test_retry_logic.py` | Service recovers after retry |
| `test_rule_change.py` | Modified rule config → Changed behavior automatically |

---

## Failure Handling

| Failure | Handling Strategy |
|---------|------------------|
| Missing input fields | Validation fails early, returns `FAILED` with descriptive message |
| Unknown workflow type | Returns `FAILED` with "Unknown workflow type" error |
| External service down | Retry with exponential backoff (3 attempts) |
| Duplicate request | Idempotency — returns cached result |
| Rule evaluation error | Safe evaluation returns `FAIL` for malformed conditions |

---

## Scaling Considerations

Future scaling can be achieved by:

- **Message Queues** — Using Kafka/RabbitMQ for async workflow processing
- **Horizontal Scaling** — Multiple stateless API servers behind a load balancer
- **Distributed Rule Engine** — Moving rule evaluation to distributed execution
- **State Caching** — Using Redis for fast state lookups and session storage
- **Production Database** — Using PostgreSQL instead of SQLite for concurrent access
- **Monitoring** — Adding Prometheus metrics and structured logging
- **Containerization** — Dockerized deployment with Kubernetes orchestration
