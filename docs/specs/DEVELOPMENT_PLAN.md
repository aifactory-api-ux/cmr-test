# DEVELOPMENT PLAN: CMR test

## 1. ARCHITECTURE OVERVIEW

**Components:**
- **Backend (FastAPI, Python 3.11):**
  - REST API for authentication, users, opportunities, AI assistant, health, and export.
  - SQLite 3.x as persistent DB (file-based).
  - SQLAlchemy ORM for DB models.
  - Pydantic for request/response validation.
  - JWT-based authentication.
  - AI integration via external API (httpx).
  - Dockerized for local execution.
- **Infrastructure:**
  - Docker Compose for orchestration.
  - .env for configuration.
  - Healthchecks and auto-seeding on startup.
  - README and run.sh for developer onboarding.

**Models:**
- User, Opportunity, AISummary (SQLAlchemy + Pydantic).
- Enums for status, priority, currency.
- AuthRequest/Response, OpportunityFilter, AIQueryRequest/Response, HealthCheckResponse.

**APIs (from SPEC.md):**
- `/api/auth/login` (POST)
- `/api/users` (GET, POST)
- `/api/users/{user_id}` (GET, PUT, DELETE)
- `/api/opportunities` (GET, POST)
- `/api/opportunities/{opportunity_id}` (GET, PUT, DELETE)
- `/api/opportunities/{opportunity_id}/ai-summary` (GET, POST)
- `/api/ai/query` (POST)
- `/api/health` (GET)
- `/metrics` (GET)
- `/api/opportunities/export/pdf` (GET)
- `/api/opportunities/export/html` (GET)

**Folder Structure:**
```
project-root/
├── backend/
│   ├── Dockerfile
│   ├── main.py
│   ├── db.py
│   ├── models.py
│   ├── schemas.py
│   ├── crud.py
│   ├── ai_assistant.py
│   ├── auth.py
│   ├── dependencies.py
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── users.py
│   │   ├── opportunities.py
│   │   ├── ai.py
│   │   ├── health.py
│   │   └── export.py
│   ├── shared/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   └── utils.py
│   ├── tests/
│   │   ├── test_main.py
│   │   ├── test_db.py
│   │   ├── test_models.py
│   │   ├── test_schemas.py
│   │   ├── test_crud.py
│   │   ├── test_ai_assistant.py
│   │   ├── test_auth.py
│   │   ├── test_users.py
│   │   ├── test_opportunities.py
├── shared/
│   ├── models.py
│   └── utils.py
├── docker-compose.yml
├── .env.example
├── .gitignore
├── .dockerignore
├── run.sh
├── README.md
├── docs/
│   └── architecture.md
```

## 2. ACCEPTANCE CRITERIA

1. The backend exposes all endpoints as specified in SPEC.md, with correct request/response models and validation.
2. The SQLite database is auto-initialized and seeded with at least 5 realistic opportunities and users on first run.
3. The AI assistant endpoints (`/api/ai/query`, `/api/opportunities/{id}/ai-summary`) interact with a real or mock external AI API and return responses based on actual DB data.
4. Authentication is enforced on protected endpoints, with JWT tokens and role checks as per requirements.
5. All configuration and secrets are loaded from environment variables, with `.env.example` provided and no secrets in code.
6. The system is fully containerized; `./run.sh` brings up all services, waits for health, and prints the access URL.
7. Health and metrics endpoints are available and return correct status.
8. All endpoints have at least one happy-path and one error-case test, passing under pytest.
9. No manual steps are required after `./run.sh` to have a working, testable backend.

## TEAM SCOPE (MANDATORY — PARSED BY THE PIPELINE)
**Role IDs:**
- role-tl (technical_lead)
- role-be (backend_developer)
- role-devops (devops_support)

## 3. EXECUTABLE ITEMS

### ITEM 1: Foundation — shared models, DB schemas, config, utilities
**Goal:** Define all shared Pydantic and SQLAlchemy models, enums, DB schema, environment config, and utility functions required by all backend modules. This includes: User, Opportunity, AISummary models; enums for status/priority/currency; shared config for env validation; and DB schema creation and seeding logic.
**Files to create:**
- backend/shared/models.py (create) — All Pydantic models and enums as per SPEC.md §2.1.
- backend/models.py (create) — All SQLAlchemy ORM models for User, Opportunity, AISummary, with relationships and indexes.
- backend/shared/utils.py (create) — Shared utility functions (e.g., password hashing, ID generation, date helpers).
- backend/db.py (create) — DB connection/session management, auto-init, and seed logic for SQLite.
- backend/shared/__init__.py (create)
- backend/shared/config.py (create) — Environment variable validation and loading (python-dotenv, pydantic-settings).
- backend/schemas.py (create) — Pydantic schemas for API endpoints (importing from shared/models.py).
- requirements.txt (create) — All backend dependencies: fastapi, sqlalchemy, pydantic, python-dotenv, httpx, pytest, coverage, alembic, passlib, jose, etc.
**Tests required:**
- backend/tests/test_models.py — Test model creation, relationships, and constraints.
- backend/tests/test_db.py — Test DB connection, schema creation, and seeding.
**Dependencies:** None
**Validation:** Run `pytest backend/tests/` and verify all model and DB tests pass; run `python backend/db.py` to ensure DB and seed logic work.
**Role:** role-tl (technical_lead)

### ITEM 2: Authentication — login endpoint, JWT logic, user CRUD
**Goal:** Implement authentication endpoints (`/api/auth/login`), JWT token issuance/validation, and user CRUD endpoints (`/api/users`, `/api/users/{user_id}`) as per SPEC.md. Enforce password hashing, email uniqueness, and role checks (admin/editor/visor). All endpoints use Pydantic schemas from Item 1.
**Files to create:**
- backend/auth.py (create) — Auth endpoints, JWT logic, password hashing/verification.
- backend/routers/users.py (create) — User CRUD endpoints.
- backend/dependencies.py (create) — FastAPI dependencies for auth, role checks, and DB session.
- backend/tests/test_auth.py (create) — Tests for login, JWT, and error cases.
- backend/tests/test_users.py (create) — Tests for user CRUD, role enforcement, and validation.
**Dependencies:** Item 1
**Validation:** Run `pytest backend/tests/test_auth.py backend/tests/test_users.py` and verify all tests pass; POST to `/api/auth/login` returns a valid JWT and user info.
**Role:** role-be (backend_developer)

### ITEM 3: Opportunities — CRUD, filtering, detail, logical delete
**Goal:** Implement all opportunity endpoints: list with pagination/filtering (`/api/opportunities`), create, update, delete (logical and physical), and detail view (`/api/opportunities/{id}`). Filtering supports status, responsible, priority, and search. Enforce field validation and business rules as per SPEC.md and requirements.
**Files to create:**
- backend/crud.py (create) — CRUD logic for opportunities (and users if needed).
- backend/routers/opportunities.py (create) — Opportunity endpoints (GET/POST/PUT/DELETE, filtering).
- backend/tests/test_opportunities.py (create) — Tests for all opportunity endpoints, including filtering, pagination, and logical delete.
**Dependencies:** Item 1
**Validation:** Run `pytest backend/tests/test_opportunities.py` and verify all CRUD and filter tests pass; GET `/api/opportunities` returns paginated, filtered results.
**Role:** role-be (backend_developer)

### ITEM 4: AI Assistant — AI endpoints, integration, summaries, recommendations
**Goal:** Implement AI assistant endpoints: `/api/ai/query`, `/api/opportunities/{id}/ai-summary` (GET/POST). Integrate with external AI API (httpx), generate summaries, recommendations, and controlled responses as per requirements. Ensure all AI responses are based on real DB data, with traceability and error handling.
**Files to create:**
- backend/ai_assistant.py (create) — AI integration logic, prompt construction, response parsing, summary generation.
- backend/routers/ai.py (create) — AI assistant endpoints.
- backend/tests/test_ai_assistant.py (create) — Tests for AI endpoints, including mock AI API, happy/error paths, and data-based responses.
**Dependencies:** Item 1
**Validation:** Run `pytest backend/tests/test_ai_assistant.py` and verify all AI endpoints return correct, data-driven responses; POST `/api/ai/query` returns answer and opportunities.
**Role:** role-be (backend_developer)

### ITEM 5: Health, Metrics, and Export — healthcheck, Prometheus, export endpoints
**Goal:** Implement healthcheck (`/api/health`), Prometheus metrics (`/metrics`), and export endpoints (`/api/opportunities/export/pdf`, `/api/opportunities/export/html`). Healthcheck returns status and timestamp. Metrics expose Prometheus-compatible stats. Export endpoints return filtered opportunities as PDF/HTML (basic formatting, no advanced styling).
**Files to create:**
- backend/routers/health.py (create) — Healthcheck endpoint.
- backend/routers/export.py (create) — Export endpoints for PDF/HTML.
- backend/tests/test_main.py (create) — Tests for healthcheck and metrics.
- backend/tests/test_crud.py (create) — Tests for export endpoints (PDF/HTML content, filtering).
**Dependencies:** Item 1
**Validation:** Run `pytest backend/tests/test_main.py backend/tests/test_crud.py`; GET `/api/health` returns status; GET `/metrics` returns Prometheus format; export endpoints return files.
**Role:** role-be (backend_developer)

### ITEM 6: Backend API Entrypoint & Routing — FastAPI app, router registration, startup
**Goal:** Assemble the FastAPI app, register all routers, configure startup events for DB init/seed, structured logging, error handling, and CORS. Ensure all endpoints are available and protected as required. Entrypoint for Docker.
**Files to create:**
- backend/main.py (create) — FastAPI app factory, router registration, startup events, error handlers, CORS.
- backend/routers/__init__.py (create)
- backend/Dockerfile (create) — Multi-stage build, non-root user, CMD: `uvicorn main:app` (context: backend).
**Dependencies:** Items 1–5
**Validation:** Build and run backend container; all endpoints are available and pass tests; logs are structured; DB is seeded on first run.
**Role:** role-be (backend_developer)

### ITEM 7: Infrastructure & Deployment — Docker Compose, env, run.sh, docs
**Goal:** Provide complete local orchestration: Docker Compose for backend (and Redis if used), .env.example for all variables, .gitignore/.dockerignore, run.sh for startup/healthcheck, README for setup, and architecture docs. No manual steps required after `./run.sh`.
**Files to create:**
- docker-compose.yml (create) — Backend service, Redis (if used), healthchecks, depends_on.
- .env.example (create) — All required env vars, with descriptions and example values.
- .gitignore (create) — Exclude .env, __pycache__, *.pyc, node_modules, dist, .DS_Store, logs.
- .dockerignore (create) — Exclude .git, __pycache__, *.pyc, node_modules, dist, .DS_Store, logs.
- run.sh (create) — Validates Docker, builds, starts, waits for health, prints access URL.
- README.md (create) — Prerequisites, setup, run, test, endpoints, env vars, troubleshooting.
- docs/architecture.md (create) — System/component diagrams and descriptions.
**Dependencies:** Items 1–6
**Validation:** Run `./run.sh` from project root; all containers start, healthchecks pass, backend API is accessible, and README instructions are accurate.
**Role:** role-devops (devops_support)
