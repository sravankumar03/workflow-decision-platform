# System Architecture

## Overview

The Configurable Workflow Decision Platform is a modular, rule-driven system that processes business requests through a multi-stage pipeline. The architecture emphasizes **configurability** (rules from JSON, not code), **traceability** (full audit trail), and **reliability** (retry logic, idempotency).

---

## Architecture Diagram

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

---

## Detailed Flow

```
Client Request
     │
     ▼
┌─────────────────┐
│   API Layer      │  POST /workflow/start
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│ Idempotency     │  Check if request_id already processed
│ Service         │  → YES: return cached result
└──────┬──────────┘  → NO: continue
       │
       ▼
┌─────────────────┐
│ Workflow Engine  │  Orchestrates the pipeline
└──────┬──────────┘
       │
       ├──→ STEP 1: Validate Input
       │     └─ Check required fields for workflow type
       │
       ├──→ STEP 2: External Data Enrichment
       │     └─ Fetch credit score (with retry)
       │
       ├──→ STEP 3: Rule Evaluation
       │     └─ Evaluate each rule from rules_config.json
       │     └─ Audit: log each rule result
       │
       └──→ STEP 4: Decision
             └─ All PASS → APPROVED
             └─ Any FAIL → REJECTED
             └─ Error    → MANUAL_REVIEW
             └─ Audit: log final decision
```

---

## State Machine

```
RECEIVED → VALIDATING → RULE_EVALUATION → APPROVED
                                        → REJECTED
                                        → MANUAL_REVIEW
         → FAILED  (at any stage on unrecoverable error)
```

Each state transition is persisted to the database, providing a full history.

---

## Component Diagram

```
┌──────────────────────────────────────────────────────┐
│                    FastAPI App                        │
│                                                      │
│  ┌──────────┐  ┌──────────────┐  ┌────────────────┐ │
│  │  routes   │  │    health     │  │  main.py       │ │
│  └────┬─────┘  └──────────────┘  └────────────────┘ │
│       │                                              │
│  ┌────▼─────────────────────────────────────────┐   │
│  │           Workflow Engine                     │   │
│  │  ┌─────────────┐  ┌──────────────────┐      │   │
│  │  │ Rule Engine  │  │ Decision Engine  │      │   │
│  │  └─────────────┘  └──────────────────┘      │   │
│  └──────────────────────────────────────────────┘   │
│       │                                              │
│  ┌────▼─────────────────────────────────────────┐   │
│  │              Services Layer                   │   │
│  │  ┌──────────┐ ┌───────────┐ ┌─────────────┐ │   │
│  │  │  State   │ │  Retry    │ │ Idempotency │ │   │
│  │  │  Manager │ │  Handler  │ │  Service    │ │   │
│  │  └──────────┘ └───────────┘ └─────────────┘ │   │
│  │  ┌──────────────────┐                        │   │
│  │  │ Dependency Svc   │→ External APIs         │   │
│  │  └──────────────────┘                        │   │
│  └──────────────────────────────────────────────┘   │
│       │                                              │
│  ┌────▼──────┐  ┌──────────┐  ┌───────────────┐    │
│  │ Database  │  │  Audit   │  │    Config     │    │
│  │ (SQLite)  │  │  Logger  │  │  (JSON files) │    │
│  └───────────┘  └──────────┘  └───────────────┘    │
└──────────────────────────────────────────────────────┘
```

---

## Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| Rules in JSON, not code | Business logic changes don't require deployment |
| Safe `eval()` with restricted builtins | Prevents code injection while allowing flexible conditions |
| Append-only audit logs | Compliance-ready, tamper-evident decision trail |
| Idempotency by request_id | Prevents duplicate processing in distributed systems |
| Retry with exponential backoff | Tolerates transient external service failures |
| SQLite default, PostgreSQL-ready | Easy local development, simple production migration |

---

## Scaling Strategy

Future scaling can be achieved by:

- **Message Queues** — Using Kafka/RabbitMQ for async workflow processing
- **Horizontal Scaling** — Multiple stateless API servers behind a load balancer
- **Distributed Rule Engine** — Moving rule evaluation to distributed execution
- **State Caching** — Using Redis for fast state lookups and session storage
- **Production Database** — Using PostgreSQL instead of SQLite for concurrent access
- **Monitoring** — Adding Prometheus metrics and structured logging
- **Containerization** — Dockerized deployment with Kubernetes orchestration
