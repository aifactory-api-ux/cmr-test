# CMR test - Mini CRM with AI Assistant

A mini CRM for APIUX LABS commercial team with AI-powered assistant for managing and prioritizing business opportunities.

## Quick Start

```bash
./run.sh
```

The application will:
1. Check Docker is installed
2. Create `.env` from `.env.example` if missing
3. Build and start all services
4. Display access URLs

 Once running:
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Frontend**: http://localhost:3000

## Default Credentials

| Email | Password |
|-------|----------|
| juan.perez@apiux.cl | password123 |
| maria.gonzalez@apiux.cl | password123 |
| carlos.rodriguez@apiux.cl | password123 |

## Architecture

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

## Environment Variables

Copy `.env.example` to `.env` and configure:

| Variable | Description | Required |
|----------|-------------|----------|
| DATABASE_URL | SQLite connection string | Yes |
| SECRET_KEY | JWT signing secret | Yes |
| AI_API_URL | External AI API endpoint | Yes |
| AI_API_KEY | External AI API key | Yes |
| AI_MODEL | AI model name (default: gpt-4o-mini) | No |
| ALLOWED_ORIGINS | CORS allowed origins | No |

## Development

### Backend (local)

```bash
cd backend
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

### Backend Tests

```bash
pytest backend/tests/ -v
```

## Docker Commands

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## API Endpoints

### Authentication
- `POST /api/auth/login` - Login and get JWT token

### Opportunities
- `GET /api/opportunities` - List opportunities (with filters)
- `POST /api/opportunities` - Create opportunity
- `GET /api/opportunities/{id}` - Get opportunity details
- `PUT /api/opportunities/{id}` - Update opportunity
- `DELETE /api/opportunities/{id}` - Soft delete opportunity

### AI Assistant
- `POST /api/ai/query` - Query CRM data with AI
- `POST /api/ai/summarize/{opportunity_id}` - Get AI summary

### Health & Metrics
- `GET /api/health` - Health check
- `GET /metrics` - Prometheus metrics

### Export
- `GET /api/opportunities/export/pdf` - Export to PDF
- `GET /api/opportunities/export/html` - Export to HTML

## Technology Stack

- **Backend**: Python 3.11, FastAPI, SQLAlchemy, Pydantic
- **Frontend**: React 18, TypeScript, Vite
- **Database**: SQLite
- **Containerization**: Docker, Docker Compose

## Project Structure

```
├── backend/
│   ├── main.py           # FastAPI application
│   ├── routers/          # API route handlers
│   ├── models.py         # SQLAlchemy models
│   ├── schemas.py        # Pydantic schemas
│   ├── crud.py           # Database operations
│   ├── auth.py           # JWT authentication
│   ├── ai_assistant.py   # AI integration
│   └── tests/            # Unit tests
├── frontend/             # React application
├── docker-compose.yml    # Service orchestration
├── Dockerfile           # Backend container
└── run.sh               # Startup script
```
