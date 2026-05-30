# CMR test - Architecture Documentation

## Overview

CMR test is a mini CRM for APIUX LABS commercial team with an AI-powered assistant for managing and prioritizing business opportunities.

## System Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Frontend  │────▶│   Backend   │────▶│   SQLite    │
│   React 18  │     │   FastAPI   │     │   Database  │
└─────────────┘     └──────┬──────┘     └─────────────┘
                          │
                          ▼
                   ┌─────────────┐
                   │  AI Assistant│
                   │  (External)  │
                   └─────────────┘
```

## Technology Stack

### Backend
- **Language**: Python 3.11
- **Framework**: FastAPI 0.110+
- **ORM**: SQLAlchemy 2.x
- **Validation**: Pydantic 2.x
- **Database**: SQLite 3.x
- **Server**: Uvicorn 0.29+
- **Authentication**: JWT (python-jose)

### Frontend
- **Framework**: React 18.x
- **Language**: TypeScript 5.x
- **Build Tool**: Vite 5.x
- **HTTP Client**: Axios 1.x

### Infrastructure
- **Containerization**: Docker 24.x
- **Orchestration**: Docker Compose 2.x

## Project Structure

```
├── backend/
│   ├── main.py              # FastAPI application entry
│   ├── models.py             # SQLAlchemy ORM models
│   ├── schemas.py            # Pydantic schemas
│   ├── crud.py               # Database operations
│   ├── auth.py               # JWT authentication
│   ├── db.py                 # Database connection & init
│   ├── dependencies.py       # FastAPI dependencies
│   ├── routers/              # API route handlers
│   │   ├── __init__.py
│   │   ├── auth.py          # /api/auth endpoints
│   │   ├── opportunities.py # /api/opportunities endpoints
│   │   ├── users.py         # /api/users endpoints
│   │   ├── ai.py            # /api/ai endpoints
│   │   ├── ai_assistant.py   # /api/ai_assistant endpoints
│   │   ├── health.py        # /api/health endpoints
│   │   └── export.py        # /api/export endpoints
│   ├── services/            # Business logic
│   │   ├── ai_service.py
│   │   └── ai_assistant.py
│   ├── shared/              # Shared utilities
│   │   ├── config.py       # Environment config
│   │   ├── models.py       # Shared Pydantic models
│   │   └── utils.py        # Utility functions
│   └── tests/              # Unit tests
│       ├── test_auth.py
│       ├── test_opportunities.py
│       ├── test_users.py
│       ├── test_crud.py
│       ├── test_ai_assistant.py
│       └── test_main.py
├── frontend/
│   ├── src/
│   │   ├── App.tsx          # Main React component
│   │   └── main.tsx         # React entry point
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   ├── Dockerfile
│   └── nginx.conf           # Nginx configuration
├── docs/                     # Documentation
│   └── architecture.md
├── docker-compose.yml
├── Dockerfile
├── run.sh                    # Startup script
├── requirements.txt
└── README.md
```

## Data Models

### User
| Field | Type | Description |
|-------|------|-------------|
| id | string (UUID) | Primary key |
| name | string | User's full name |
| email | string | Unique email address |
| password_hash | string | Hashed password |
| role | string | User role (default: visor) |
| created_at | datetime | Creation timestamp |

### Opportunity
| Field | Type | Description |
|-------|------|-------------|
| id | string (UUID) | Primary key |
| title | string | Opportunity title |
| description | string | Detailed description |
| status | enum | nuevo, en_proceso, negociacion, ganado, perdido, desactivado |
| priority | enum | alta, media, baja |
| estimated_value | float | Estimated value |
| currency | enum | CLP, USD, EUR, MXN |
| responsible_id | string | Foreign key to User |
| next_followup | datetime | Next follow-up date |
| observations | string | Additional notes |
| created_at | datetime | Creation timestamp |
| updated_at | datetime | Last update timestamp |
| active | boolean | Soft delete flag |

### AISummary
| Field | Type | Description |
|-------|------|-------------|
| id | string (UUID) | Primary key |
| opportunity_id | string | Foreign key to Opportunity |
| summary | string | AI-generated summary |
| priority_recommendation | string | AI priority recommendation |
| created_at | datetime | Creation timestamp |

## API Endpoints

### Authentication
- `POST /api/auth/login` - Login with email/password, returns JWT token

### Users
- `GET /api/users` - List all users
- `GET /api/users/{id}` - Get user by ID

### Opportunities
- `GET /api/opportunities` - List opportunities (with filtering, pagination)
- `POST /api/opportunities` - Create new opportunity
- `GET /api/opportunities/{id}` - Get opportunity by ID
- `PUT /api/opportunities/{id}` - Update opportunity
- `DELETE /api/opportunities/{id}` - Soft delete opportunity

### AI Assistant
- `POST /api/ai/query` - Query CRM data with AI
- `POST /api/ai/summarize/{opportunity_id}` - Generate AI summary

### Health & Metrics
- `GET /api/health` - Health check endpoint
- `GET /metrics` - Prometheus metrics

### Export
- `GET /api/opportunities/export/pdf` - Export to PDF
- `GET /api/opportunities/export/html` - Export to HTML

## Configuration

Configuration is managed via environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| DATABASE_URL | SQLite connection string | sqlite:///./cmr_test.db |
| SECRET_KEY | JWT signing secret | (required) |
| ALGORITHM | JWT algorithm | HS256 |
| ACCESS_TOKEN_EXPIRE_MINUTES | Token expiration | 30 |
| ALLOWED_ORIGINS | CORS allowed origins | localhost:5173,localhost:3000 |
| AI_API_URL | External AI API endpoint | (required) |
| AI_API_KEY | External AI API key | (required) |
| AI_MODEL | AI model name | gpt-4o-mini |
| AI_TIMEOUT | AI API timeout (seconds) | 30 |

## Docker Deployment

### Services

1. **backend** - FastAPI application on port 8000
2. **frontend** - React application served via Nginx on port 3000

### Startup Sequence

1. PostgreSQL healthcheck (if using external DB)
2. Backend starts after database is healthy
3. Frontend starts after backend is healthy

### Health Checks

- Backend: `GET /api/health`
- Frontend: `GET /` via wget

## Security

- JWT-based authentication
- Password hashing with PBKDF2
- CORS configuration for allowed origins
- Environment variables for sensitive data
- No secrets in git repository (.gitignore)

## Default Test Users

| Email | Password |
|-------|----------|
| juan.perez@apiux.cl | password123 |
| maria.gonzalez@apiux.cl | password123 |
| carlos.rodriguez@apiux.cl | password123 |

## Development

### Local Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

### Running Tests
```bash
pytest backend/tests/ -v
```

### Docker Build
```bash
docker-compose build
docker-compose up -d
```