# SPEC.md

## 1. TECHNOLOGY STACK

- **Backend**
  - Python 3.11
  - FastAPI 0.110+
  - Pydantic 2.x
  - SQLAlchemy 2.x
  - SQLite 3.x (persistent file-based DB)
  - Redis 7.x (for cache layer, optional/bonus)
  - Uvicorn 0.29+ (ASGI server)
  - httpx (for async HTTP requests to AI API)
  - python-dotenv (for .env loading)
  - pytest 7.x (for backend tests)
  - coverage.py (test coverage)
- **Frontend**
  - React 18.x
  - TypeScript 5.x
  - Vite 5.x (build tool)
  - React Router 6.x
  - Axios 1.x (HTTP client)
  - React Query 5.x (data fetching/caching)
  - Zod 3.x (frontend validation)
  - Jest 29.x (unit tests)
  - React Testing Library 14.x
- **Infrastructure**
  - Docker 24.x
  - Docker Compose 2.x
- **AI Integration**
  - External AI API (OpenAI, Azure OpenAI, or open source LLM endpoint; URL and key via env)
- **Observability/Monitoring (Bonus)**
  - Prometheus (metrics endpoint `/metrics`)
  - Grafana (dashboard, optional/bonus)

---

## 2. DATA CONTRACTS

### 2.1 Python Pydantic Models

```python
# backend/shared/models.py

from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List, Literal

class UserBase(BaseModel):
    id: str
    name: str
    email: EmailStr
    created_at: datetime

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

class User(UserBase):
    password_hash: str

class OpportunityBase(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    status: Literal['nuevo', 'en_proceso', 'negociacion', 'ganado', 'perdido', 'desactivado']
    priority: Literal['alta', 'media', 'baja']
    estimated_value: float
    currency: Literal['CLP', 'USD', 'EUR', 'MXN']
    responsible_id: str
    next_followup: Optional[datetime] = None
    observations: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    active: bool = True

class OpportunityCreate(BaseModel):
    title: str
    description: Optional[str] = None
    status: Literal['nuevo', 'en_proceso', 'negociacion', 'ganado', 'perdido']
    priority: Literal['alta', 'media', 'baja']
    estimated_value: float
    currency: Literal['CLP', 'USD', 'EUR', 'MXN']
    responsible_id: str
    next_followup: Optional[datetime] = None
    observations: Optional[str] = None

class OpportunityUpdate(BaseModel):
    title: Optional[str]
    description: Optional[str]
    status: Optional[Literal['nuevo', 'en_proceso', 'negociacion', 'ganado', 'perdido']]
    priority: Optional[Literal['alta', 'media', 'baja']]
    estimated_value: Optional[float]
    currency: Optional[Literal['CLP', 'USD', 'EUR', 'MXN']]
    responsible_id: Optional[str]
    next_followup: Optional[datetime]
    observations: Optional[str]
    active: Optional[bool]

class OpportunityFilter(BaseModel):
    status: Optional[Literal['nuevo', 'en_proceso', 'negociacion', 'ganado', 'perdido', 'desactivado']]
    responsible_id: Optional[str]
    priority: Optional[Literal['alta', 'media', 'baja']]
    search: Optional[str]
    page: int = 1
    page_size: int = 10

class OpportunityListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    opportunities: List[OpportunityBase]

class AISummaryBase(BaseModel):
    id: str
    opportunity_id: str
    summary: str
    priority_recommendation: str
    created_at: datetime

class AISummaryCreate(BaseModel):
    opportunity_id: str
    summary: str
    priority_recommendation: str

class AISummary(AISummaryBase):
    pass

class AIQueryRequest(BaseModel):
    question: str
    filters: Optional[OpportunityFilter] = None

class AIQueryResponse(BaseModel):
    answer: str
    opportunities: Optional[List[OpportunityBase]] = None
    trace_id: Optional[str] = None

class AuthRequest(BaseModel):
    email: EmailStr
    password: str

class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserBase

class HealthCheckResponse(BaseModel):
    status: Literal['ok']
    timestamp: datetime
```

### 2.2 TypeScript Interfaces

```typescript
// frontend/src/types/models.ts

export type Status = 'nuevo' | 'en_proceso' | 'negociacion' | 'ganado' | 'perdido' | 'desactivado';
export type Priority = 'alta' | 'media' | 'baja';
export type Currency = 'CLP' | 'USD' | 'EUR' | 'MXN';

export interface UserBase {
  id: string;
  name: string;
  email: string;
  created_at: string;
}

export interface User extends UserBase {
  password_hash: string;
}

export interface OpportunityBase {
  id: string;
  title: string;
  description?: string;
  status: Status;
  priority: Priority;
  estimated_value: number;
  currency: Currency;
  responsible_id: string;
  next_followup?: string;
  observations?: string;
  created_at: string;
  updated_at: string;
  active: boolean;
}

export interface OpportunityCreate {
  title: string;
  description?: string;
  status: Status;
  priority: Priority;
  estimated_value: number;
  currency: Currency;
  responsible_id: string;
  next_followup?: string;
  observations?: string;
}

export interface OpportunityUpdate {
  title?: string;
  description?: string;
  status?: Status;
  priority?: Priority;
  estimated_value?: number;
  currency?: Currency;
  responsible_id?: string;
  next_followup?: string;
  observations?: string;
  active?: boolean;
}

export interface OpportunityFilter {
  status?: Status;
  responsible_id?: string;
  priority?: Priority;
  search?: string;
  page?: number;
  page_size?: number;
}

export interface OpportunityListResponse {
  total: number;
  page: number;
  page_size: number;
  opportunities: OpportunityBase[];
}

export interface AISummaryBase {
  id: string;
  opportunity_id: string;
  summary: string;
  priority_recommendation: string;
  created_at: string;
}

export interface AISummaryCreate {
  opportunity_id: string;
  summary: string;
  priority_recommendation: string;
}

export interface AISummary extends AISummaryBase {}

export interface AIQueryRequest {
  question: string;
  filters?: OpportunityFilter;
}

export interface AIQueryResponse {
  answer: string;
  opportunities?: OpportunityBase[];
  trace_id?: string;
}

export interface AuthRequest {
  email: string;
  password: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: UserBase;
}

export interface HealthCheckResponse {
  status: 'ok';
  timestamp: string;
}
```

---

## 3. API ENDPOINTS

### 3.1 Auth

- **POST /api/auth/login**
  - Request: `AuthRequest`
  - Response: `AuthResponse`

### 3.2 Users

- **GET /api/users**
  - Response: `List[UserBase]`
- **POST /api/users**
  - Request: `UserCreate`
  - Response: `UserBase`
- **GET /api/users/{user_id}**
  - Response: `UserBase`
- **PUT /api/users/{user_id}**
  - Request: Partial fields of `UserCreate` (except password)
  - Response: `UserBase`
- **DELETE /api/users/{user_id}**
  - Response: `{ "deleted": true }`

### 3.3 Opportunities

- **GET /api/opportunities**
  - Query params: `OpportunityFilter` (status, responsible_id, priority, search, page, page_size)
  - Response: `OpportunityListResponse`
- **POST /api/opportunities**
  - Request: `OpportunityCreate`
  - Response: `OpportunityBase`
- **GET /api/opportunities/{opportunity_id}**
  - Response: `OpportunityBase`
- **PUT /api/opportunities/{opportunity_id}**
  - Request: `OpportunityUpdate`
  - Response: `OpportunityBase`
- **DELETE /api/opportunities/{opportunity_id}**
  - Response: `{ "deleted": true }`

### 3.4 AI Assistant

- **POST /api/ai/query**
  - Request: `AIQueryRequest`
  - Response: `AIQueryResponse`
- **GET /api/opportunities/{opportunity_id}/ai-summary**
  - Response: `AISummary`
- **POST /api/opportunities/{opportunity_id}/ai-summary**
  - Request: `{}` (triggers AI summary generation)
  - Response: `AISummary`

### 3.5 Health & Observability

- **GET /api/health**
  - Response: `HealthCheckResponse`
- **GET /metrics**
  - Response: Prometheus metrics text format

### 3.6 (Bonus) Export

- **GET /api/opportunities/export/pdf**
  - Query params: `OpportunityFilter`
  - Response: PDF file (Content-Type: application/pdf)
- **GET /api/opportunities/export/html**
  - Query params: `OpportunityFilter`
  - Response: HTML file (Content-Type: text/html)

---

## 4. FILE STRUCTURE

### 4.1 File Tree

```
.
├── README.md                        # Project documentation and setup instructions
├── .gitignore                       # Git ignore rules
├── .env.example                     # Template for environment variables
├── docker-compose.yml               # Multi-service orchestration
├── run.sh                           # Startup script for local dev
├── backend/
│   ├── Dockerfile                   # Backend service Docker image
│   ├── main.py                      # FastAPI app entrypoint
│   ├── db.py                        # DB connection/session management
│   ├── models.py                    # SQLAlchemy ORM models
│   ├── schemas.py                   # Pydantic models (API contracts)
│   ├── crud.py                      # CRUD logic for all entities
│   ├── ai_assistant.py              # AI integration logic
│   ├── auth.py                      # Auth endpoints and JWT logic
│   ├── dependencies.py              # FastAPI dependencies (auth, db, etc.)
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── users.py                 # User endpoints
│   │   ├── opportunities.py         # Opportunity endpoints
│   │   ├── ai.py                    # AI endpoints
│   │   ├── health.py                # Health check endpoint
│   │   └── export.py                # Export endpoints (PDF/HTML)
│   ├── shared/
│   │   ├── __init__.py
│   │   ├── models.py                # Shared Pydantic models
│   │   └── utils.py                 # Shared utility functions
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
│   │   ├── test_export.py
│   │   └── test_health.py
│   └── requirements.txt             # Backend Python dependencies
├── frontend/
│   ├── Dockerfile                   # Frontend service Docker image
│   ├── vite.config.ts               # Vite config
│   ├── tsconfig.json                # TypeScript config
│   ├── package.json                 # NPM dependencies
│   ├── public/
│   │   └── index.html               # HTML entrypoint
│   ├── src/
│   │   ├── main.tsx                 # React app entrypoint
│   │   ├── App.tsx                  # App root
│   │   ├── api/
│   │   │   ├── client.ts            # Axios instance
│   │   │   ├── auth.ts              # Auth API functions
│   │   │   ├── users.ts             # User API functions
│   │   │   ├── opportunities.ts     # Opportunity API functions
│   │   │   ├── ai.ts                # AI API functions
│   │   │   └── export.ts            # Export API functions
│   │   ├── hooks/
│   │   │   ├── useAuth.ts           # Auth state hook
│   │   │   ├── useOpportunities.ts  # Opportunities state hook
│   │   │   ├── useAI.ts             # AI assistant state hook
│   │   │   └── useUsers.ts          # Users state hook
│   │   ├── types/
│   │   │   └── models.ts            # TypeScript interfaces (see above)
│   │   ├── components/
│   │   │   ├── OpportunityList.tsx  # List view
│   │   │   ├── OpportunityForm.tsx  # Create/edit form
│   │   │   ├── OpportunityDetail.tsx# Detail view
│   │   │   ├── OpportunityFilters.tsx # Filter UI
│   │   │   ├── AISummaryPanel.tsx   # AI summary/assistant panel
│   │   │   ├── UserMenu.tsx         # User/account menu
│   │   │   ├── LoginForm.tsx        # Login form
│   │   │   └── Layout.tsx           # App layout
│   │   ├── pages/
│   │   │   ├── OpportunitiesPage.tsx
│   │   │   ├── OpportunityDetailPage.tsx
│   │   │   ├── LoginPage.tsx
│   │   │   └── NotFoundPage.tsx
│   │   ├── styles/
│   │   │   ├── tokens.ts            # Design tokens (if provided)
│   │   │   └── global.css
│   │   └── tests/
│   │       ├── OpportunityList.test.tsx
│   │       ├── OpportunityForm.test.tsx
│   │       ├── OpportunityDetail.test.tsx
│   │       ├── OpportunityFilters.test.tsx
│   │       ├── AISummaryPanel.test.tsx
│   │       ├── LoginForm.test.tsx
│   │       └── useOpportunities.test.ts
├── infrastructure/
│   ├── monitoring/
│   │   ├── prometheus.yml           # Prometheus config (bonus)
│   │   └── grafana-dashboard.json   # Grafana dashboard (bonus)
│   └── aws/
│       └── lambda-ai-summary/
│           ├── handler.py           # Lambda handler for AI summary (bonus)
│           └── requirements.txt
```

### 4.2 PORT TABLE

| Service     | Listening Port | Path                  |
|-------------|---------------|-----------------------|
| backend     | 23001         | backend/              |
| frontend    | 23002         | frontend/             |
| redis       | 26379         | (container only, opt) |

- **docker-compose.yml** must map:
  - backend: `23001:23001`
  - frontend: `23002:23002`
  - redis: `26379:6379` (if used)

### 4.3 SHARED MODULES

| Shared path         | Imported by services      |
|---------------------|--------------------------|
| backend/shared/     | backend                  |

---

## 5. ENVIRONMENT VARIABLES

| Name                       | Type    | Description                                           | Example Value                |
|----------------------------|---------|-------------------------------------------------------|------------------------------|
| BACKEND_PORT               | int     | Port for FastAPI backend                              | 23001                        |
| FRONTEND_PORT              | int     | Port for React frontend                               | 23002                        |
| DATABASE_URL               | str     | SQLAlchemy DB URL                                     | sqlite:///./cmr.db           |
| REDIS_URL                  | str     | Redis connection string (optional/bonus)              | redis://redis:6379/0         |
| SECRET_KEY                 | str     | JWT signing secret                                    | supersecretkey               |
| ACCESS_TOKEN_EXPIRE_MINUTES| int     | JWT expiration (minutes)                              | 60                           |
| AI_API_URL                 | str     | External AI API endpoint                              | https://api.openai.com/v1/...|
| AI_API_KEY                 | str     | External AI API key                                   | sk-...                       |
| AI_MODEL                   | str     | AI model name                                         | gpt-3.5-turbo                |
| PROMETHEUS_MULTIPROC_DIR   | str     | Prometheus metrics dir (if using multiproc)            | /tmp/prometheus              |
| LOG_LEVEL                  | str     | Logging level                                         | info                         |
| ALLOWED_ORIGINS            | str     | CORS allowed origins (comma-separated)                | http://localhost:23002       |
| ADMIN_EMAIL                | str     | Default admin user email                              | admin@apiuxlabs.com          |
| ADMIN_PASSWORD             | str     | Default admin user password                           | admin123                     |

---

## 6. IMPORT CONTRACTS

### Backend

- `from backend.shared.models import UserBase, OpportunityBase, AISummaryBase, OpportunityFilter, AIQueryRequest, AIQueryResponse`
- `from backend.db import get_db, SessionLocal`
- `from backend.auth import get_current_user, create_access_token, verify_password`
- `from backend.ai_assistant import query_ai_summary, generate_opportunity_summary`
- `from backend.crud import (create_user, get_user_by_email, create_opportunity, get_opportunity, update_opportunity, delete_opportunity, filter_opportunities, create_ai_summary, get_ai_summary)`
- `from backend.routers.users import router as users_router`
- `from backend.routers.opportunities import router as opportunities_router`
- `from backend.routers.ai import router as ai_router`
- `from backend.routers.health import router as health_router`
- `from backend.routers.export import router as export_router`

### Frontend

- `import { UserBase, OpportunityBase, OpportunityCreate, OpportunityUpdate, OpportunityFilter, OpportunityListResponse, AISummary, AIQueryRequest, AIQueryResponse, AuthRequest, AuthResponse } from './types/models'`
- `import { useAuth } from './hooks/useAuth'`
- `import { useOpportunities } from './hooks/useOpportunities'`
- `import { useAI } from './hooks/useAI'`
- `import { useUsers } from './hooks/useUsers'`
- `import { tokens } from './styles/tokens'` (if design tokens provided)

---

## 7. FRONTEND STATE & COMPONENT CONTRACTS

### Shared State Primitives

```
React hook:      useAuth() → { user, accessToken, login, logout, loading, error }
React hook:      useOpportunities() → { opportunities, total, page, pageSize, filters, loading, error, fetchOpportunities, createOpportunity, updateOpportunity, deleteOpportunity, setFilters }
React hook:      useAI() → { aiAnswer, aiLoading, aiError, askAI, aiOpportunities }
React hook:      useUsers() → { users, loading, error, fetchUsers }
```

### Reusable Components

```
OpportunityList props: { opportunities: OpportunityBase[], onSelect: (id: string) => void, onEdit: (id: string) => void, onDelete: (id: string) => void, loading: boolean }
OpportunityForm props: { initialValues?: OpportunityCreate | OpportunityBase, onSubmit: (data: OpportunityCreate | OpportunityUpdate) => void, loading: boolean, isEdit?: boolean }
OpportunityDetail props: { opportunity: OpportunityBase, onEdit: () => void, onDelete: () => void }
OpportunityFilters props: { filters: OpportunityFilter, onChange: (filters: OpportunityFilter) => void, onClear: () => void }
AISummaryPanel props: { opportunityId?: string, aiSummary?: AISummary, onAsk: (question: string) => void, loading: boolean, error?: string }
LoginForm props: { onSubmit: (data: AuthRequest) => void, loading: boolean, error?: string }
UserMenu props: { user: UserBase, onLogout: () => void }
Layout props: { children: React.ReactNode }
```

---

## 8. FILE EXTENSION CONVENTION

- **Frontend files:** `.tsx` (TypeScript React)
- **Project language:** TypeScript (frontend), Python (backend)
- **Entry point:** `/src/main.tsx` (referenced in `public/index.html` as `<script type="module" src="/src/main.tsx"></script>`)

---

## 9. DESIGN TOKENS

*No UI/UX Design Implementation Contract provided. This section intentionally left blank.*

---

## 10. FUNCTIONAL REQUIREMENTS COVERAGE

| Requirement                                                                 | Implementation                                                                                      | Files                                                                                   |
|------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------|
| CRUD completo para oportunidades comerciales (visualizar, crear, editar, eliminar/desactivar) | REST endpoints + SQLAlchemy models + React forms and lists                                           | backend/routers/opportunities.py, backend/models.py, backend/crud.py, frontend/src/components/OpportunityList.tsx, OpportunityForm.tsx, OpportunityDetail.tsx, hooks/useOpportunities.ts, tests/test_opportunities.py, OpportunityList.test.tsx, OpportunityForm.test.tsx |
| Visualización paginada y filtrable de oportunidades                          | GET /api/opportunities con filtros y paginación, React paginador y filtros                          | backend/routers/opportunities.py, frontend/src/components/OpportunityList.tsx, OpportunityFilters.tsx, hooks/useOpportunities.ts, OpportunityList.test.tsx, OpportunityFilters.test.tsx |
| Filtros combinables (estado, responsable, prioridad)                         | Query params en endpoint + React filter UI                                                          | backend/routers/opportunities.py, frontend/src/components/OpportunityFilters.tsx, hooks/useOpportunities.ts, OpportunityFilters.test.tsx |
| Formulario de creación/edición con validación                                | Pydantic/Zod validation, React form with error display                                              | backend/schemas.py, frontend/src/components/OpportunityForm.tsx, hooks/useOpportunities.ts, OpportunityForm.test.tsx |
| Eliminación lógica (desactivar) o física                                     | `active` boolean field, DELETE endpoint, confirm dialog                                             | backend/models.py, backend/crud.py, frontend/src/components/OpportunityList.tsx, OpportunityDetail.tsx, hooks/useOpportunities.ts |
| Vista detallada de oportunidad                                               | GET /api/opportunities/{id}, React detail page                                                      | backend/routers/opportunities.py, frontend/src/components/OpportunityDetail.tsx, OpportunityDetailPage.tsx, OpportunityDetail.test.tsx |
| Integración de asistente de IA para consulta/resumen/priorización            | POST /api/ai/query, AI summary endpoints, React AI panel                                            | backend/ai_assistant.py, backend/routers/ai.py, frontend/src/components/AISummaryPanel.tsx, hooks/useAI.ts, AISummaryPanel.test.tsx |
| AI responde basado en datos reales del CRM                                   | AI API receives filtered data, returns summary/prioritization                                       | backend/ai_assistant.py, backend/routers/ai.py, tests/test_ai_assistant.py, hooks/useAI.ts |
| AI muestra oportunidades ordenadas por probabilidad                          | AIQueryResponse includes sorted opportunities                                                       | backend/ai_assistant.py, frontend/src/components/AISummaryPanel.tsx, hooks/useAI.ts      |
| AI indica que la respuesta proviene de datos del CRM                         | AIQueryResponse.answer includes provenance note                                                     | backend/ai_assistant.py, frontend/src/components/AISummaryPanel.tsx                      |
| Persistencia de datos                                                        | SQLite DB, SQLAlchemy ORM, Alembic migrations (if used)                                             | backend/models.py, backend/db.py, backend/crud.py, tests/test_db.py                      |
| Seguridad: manejo de variables sensibles vía .env                            | python-dotenv, .env.example, config loader                                                          | backend/main.py, .env.example, README.md                                                 |
| Autenticación básica (login, JWT)                                            | POST /api/auth/login, JWT tokens, React login form, protected routes                                | backend/auth.py, backend/routers/auth.py, frontend/src/components/LoginForm.tsx, hooks/useAuth.ts, LoginForm.test.tsx |
| Observabilidad: health check endpoint                                        | GET /api/health                                                                                     | backend/routers/health.py, frontend/src/api/health.ts                                    |
| Observabilidad: Prometheus metrics endpoint (bonus)                          | GET /metrics, prometheus_client                                                                    | backend/main.py, infrastructure/monitoring/prometheus.yml                                |
| Exportar oportunidades a PDF/HTML (bonus)                                    | GET /api/opportunities/export/pdf, /export/html, WeasyPrint/Jinja2                                 | backend/routers/export.py, backend/export.py, frontend/src/api/export.ts                 |
| Documentación técnica mínima (README, API docs)                              | README.md, FastAPI OpenAPI docs                                                                    | README.md, backend/main.py                                                               |
| Ejecución local vía Docker Compose                                           | docker-compose.yml, Dockerfile, run.sh                                                             | docker-compose.yml, backend/Dockerfile, frontend/Dockerfile, run.sh                      |
| Test unitarios para backend y frontend                                       | pytest, Jest, React Testing Library                                                                | backend/tests/, frontend/src/tests/                                                      |
| Manejo de errores y validación de datos                                      | Pydantic validation, error handlers, React error display                                            | backend/schemas.py, backend/main.py, frontend/src/hooks/useOpportunities.ts, useAI.ts    |
| No subir secretos al repo                                                    | .gitignore, .env.example, README.md                                                                | .gitignore, .env.example, README.md                                                      |
| CORS configurado para frontend-backend                                       | FastAPI CORS middleware, ALLOWED_ORIGINS env var                                                   | backend/main.py                                                                          |
| (Bonus) Redis cache layer                                                    | Redis integration for caching AI responses                                                         | backend/ai_assistant.py, backend/main.py, docker-compose.yml                             |
| (Bonus) Lambda handler for AI summary                                        | AWS Lambda Python handler                                                                          | infrastructure/aws/lambda-ai-summary/handler.py, requirements.txt                        |
| (Bonus) Grafana dashboard                                                    | Grafana JSON dashboard                                                                             | infrastructure/monitoring/grafana-dashboard.json                                         |

---

**This specification covers all functional, data, API, infrastructure, and non-functional requirements as described in the project context and requirements documents.**