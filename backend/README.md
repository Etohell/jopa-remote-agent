# Backend

## Stack

- Python 3.12+
- FastAPI
- SQLAlchemy 2.0
- Alembic
- PostgreSQL

## Main Responsibilities

- invite creation and validation
- agent registration
- heartbeat and polling
- task creation and task result ingestion
- quick command management
- audit logging

## Environment

Use `backend/.env.example` as the template.
For local runs the app loads `backend/.env1` first, then falls back to `backend/.env`.

Required values:

- `DATABASE_URL`
- `HOST_API_TOKEN`
- `ADMIN_PASSWORD_HASH`
- `SCRIPT_ENCRYPTION_KEY`

## Local Run

```bash
cd backend
pip install -r requirements.txt
copy .env.example .env1
alembic upgrade head
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

## Main URLs

- API docs: `http://127.0.0.1:8000/docs`
- health: `http://127.0.0.1:8000/health`

## Host Authentication

Host requests use:

```text
Authorization: Bearer <HOST_API_TOKEN>
```

## Important Endpoints

- `POST /api/invites`
- `GET /api/invites`
- `GET /api/agents`
- `POST /api/tasks`
- `GET /api/tasks`
- `GET /api/tasks/{id}`
- `GET /api/tasks/{id}/result`
- `GET /api/quick-commands`
- `POST /api/quick-commands`
- `PATCH /api/quick-commands/{id}`
- `DELETE /api/quick-commands/{id}`
- `GET /api/audit`

## Agent Endpoints

- `POST /api/agent/register`
- `POST /api/agent/heartbeat`
- `GET /api/agent/tasks/next`
- `POST /api/agent/tasks/{id}/result`
