# AI Innovation Mentor - Backend & Full-Stack Guide

Scalable, modular **FastAPI backend** for the **AI Innovation Mentor** platform, paired with a **Vite + React + TypeScript** frontend.

## Architecture

```text
          React + TypeScript Frontend (Vite, port 3000)
                              │
                              ▼
             FastAPI Backend (Uvicorn, port 8000)
          (Auth + REST APIs + PDF/DOCX/PPTX Reports)
                              │
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
     MongoDB             Gemini API              ChromaDB
 (Users & Projects)   (LLM + Embeddings)    (Local Vector Store)
```

## Directory Structure

```text
AI INNOVATION MENTOR/
├── backend_project/
│   ├── app/
│   │   ├── main.py          # FastAPI entrypoint & router registration
│   │   ├── config.py        # Environment settings (Pydantic Settings)
│   │   ├── database.py      # Motor async MongoDB manager
│   │   ├── auth/            # JWT security, bcrypt hashing, auth dependencies
│   │   ├── vector_db/       # Persistent ChromaDB client
│   │   ├── routers/         # REST API routes
│   │   ├── services/        # RAG, Gemini LLM, embeddings, complexity, roadmap, reports
│   │   ├── integrations/    # Papers, datasets, and compatibility wrappers
│   │   ├── middleware/      # Request logging & global JSON exception handlers
│   │   └── tests/           # Pytest suite (107 tests)
│   ├── scripts/             # Manual data import, indexing, and verification scripts
│   ├── .env.example         # Backend environment template
│   ├── pytest.ini           # Pytest config (targets app/tests)
│   └── requirements.txt     # Python dependencies
├── frontend/
│   ├── src/                 # React + TypeScript app
│   ├── .env.example         # Frontend environment template
│   └── package.json         # Vite scripts & dependencies
└── .gitignore               # Ignores secrets, venvs, node_modules, local DBs
```

## Setup & Run (PowerShell)

### 1. Backend (`backend_project/`)

```powershell
cd backend_project
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env and add your real GEMINI_API_KEY, MONGODB_URL, and a strong JWT_SECRET_KEY
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- ReDoc: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)
- Health check: [http://127.0.0.1:8000/api/v1/health](http://127.0.0.1:8000/api/v1/health)

### 2. Frontend (`frontend/`)

Open a second PowerShell terminal:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

- Dev server: [http://127.0.0.1:3000](http://127.0.0.1:3000) (defaults to calling `http://127.0.0.1:8000`)
- Production build: `npm run build`

## Testing

### Backend
```powershell
cd backend_project
python -m pytest
```
*(Configured via `pytest.ini` to run `app/tests` only, skipping manual scripts in `scripts/`.)*

### Frontend
```powershell
cd frontend
npm test
```

## API Summary

- **Health**: `GET /`, `GET /health`, `GET /api/v1/health`
- **Authentication**: `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `POST /api/v1/auth/token`, `GET /api/v1/auth/profile`
- **Project Analysis**: `POST /api/v1/project/analyze`, `GET /api/v1/project/history`
- **Report Downloads**: `POST /api/v1/project/report/pdf`, `POST /api/v1/project/report/docx`, `POST /api/v1/project/report/pptx`
- **Papers & Datasets**: `GET/POST /api/v1/papers`, `GET/POST /api/v1/datasets`
- **AI Helpers**: `POST /api/v1/rag/analyze` (also `/rag/analyze`), `POST /api/v1/roadmap`, `POST /api/v1/architecture`, `POST /api/v1/implementation`
- **Diagnostics**: `GET /api/v1/llm/test`, `POST /api/v1/embedding/test`
