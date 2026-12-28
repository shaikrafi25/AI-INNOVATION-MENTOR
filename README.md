# AI Innovation Mentor

An AI-assisted research planning, architecture analysis, and project mentoring platform built for university engineering teams and builders. Enter a project title and problem statement to receive grounded research papers, benchmark datasets, recommended algorithms and technologies, a deterministic 6-factor complexity assessment, a dynamic multi-phase development roadmap, risk and validation plans, an approval-gated resource requirement analyzer, and downloadable **PDF**, **DOCX**, and **PPTX** reports.

---

## Features

- **Canonical Domain Detection** — Automatically classifies project proposals into supported AI/ML domains (Computer Vision, Healthcare AI, NLP, Generative AI / LLM / RAG, Cybersecurity, Education, Agriculture, and more) with manual override support.
- **Grounded Knowledge-Base Retrieval (616 Curated Records)** — Searches deduplicated records across **303 research papers**, **145 datasets**, **128 algorithms**, and **40 reference projects**, with automatic demotion of misclassified survey entries inside datasets and core unlabeled algorithm ranking.
- **Optional Gemini Synthesis + Transparent Knowledge-Base Mode** — When `GEMINI_API_KEY` is configured on the server, generates grounded narrative analysis constrained strictly to retrieved records. When unset, runs cleanly in **Knowledge-Base Mode** with a visible notice and zero fabricated AI claims.
- **Deterministic 6-Factor Complexity Engine** — Scores Algorithm, Data, Technology & Integration, Scope & Architecture, Research & Experimentation, and Deployment dimensions with estimated engineering hours and weeks.
- **Dynamic Multi-Phase Roadmap & Risk Register** — Produces phased milestones, deliverables, validation strategies, and risk mitigations tailored to project domain and complexity.
- **Knowledge-Base Provenance & Traceability** — Displays exact retrieved paper, dataset, and algorithm IDs with a one-click **Copy IDs** control and strict anti-fabrication labeling.
- **Approval-Gated Resource Requirement Analyzer** — Recommends complexity-scaled resource counts, inspects optional uploaded file metadata (`.pdf`, `.csv`, `.json`, `.xlsx`, `.xls` up to 5 MB), validates URLs/DOIs/duplicates, and only indexes new items after explicit user approval.
- **Exportable Documentation & Slide Decks** — Deterministically generates downloadable **PDF** (`pdfkit`), **Word DOCX** (`docx`), and **16-slide PowerPoint PPTX** (`pptxgenjs`) artifacts from the active analysis.
- **Responsive Interactive UI** — Features smooth hover elevation, gentle pointer-reactive spotlight/tilt (desktop only, disabled on touch devices), staggered reveals, indeterminate loading feedback, scroll-spy navigation, and full `prefers-reduced-motion` support.
- **Preserved Python FastAPI Backend** — Includes the full modular FastAPI + MongoDB + ChromaDB backend in `backend_project/` for standalone Python deployments.

---

## Architecture

### Primary Web Application (Single-Process Node.js + Vite)

```text
React 19 + TypeScript Frontend (Vite)
                  │
                  ▼  (/api/v1/*)
Express 5 Server (server.ts, port 3000)
  ├── server/domainTaxonomy.ts          # Canonical domain classification
  ├── server/knowledgeStore.ts          # TF-IDF retrieval & deduplication (616 records)
  ├── server/geminiService.ts           # Optional server-side Gemini integration
  ├── server/complexityService.ts       # Deterministic 6-factor scoring
  ├── server/roadmapService.ts          # Dynamic phased roadmap generator
  ├── server/resourceAnalyzerService.ts # Validation & approval-gated indexing
  └── server/reportService.ts           # PDF, DOCX, and PPTX exporters
```

### Preserved Python Backend (`backend_project/`)

FastAPI + Motor (MongoDB) + ChromaDB + JWT/bcrypt authentication + Pytest suite. See [`backend_project/README.md`](backend_project/README.md) for Python-specific setup and routes.

---

## Tech Stack

| Layer | Technologies |
| --- | --- |
| **Frontend** | React 19, TypeScript, Vite 8, Lucide Icons, Custom CSS Motion System |
| **Primary Server** | Node.js, Express 5, TypeScript (`tsx`), `dotenv` |
| **AI & Retrieval** | `@google/genai` (server-side only), local TF-IDF knowledge index (`data/organized_knowledge/`) |
| **Report Generation** | `pdfkit` (PDF), `docx` (Word), `pptxgenjs` (PowerPoint) |
| **Quality & Testing** | Vitest, React Testing Library, `jsdom`, Oxlint |
| **Optional Python Backend** | FastAPI, Uvicorn, Pydantic v2, MongoDB (`motor`), ChromaDB, PyJWT, `bcrypt`, `pytest` |

---

## Project Structure

```text
.
├── server.ts                          # Express + Vite single-process entry point
├── server/                            # Server-side domain, retrieval, AI, roadmap & report services
├── frontend/
│   ├── index.html                     # HTML entry point
│   ├── public/                        # Static frontend assets
│   ├── src/
│   │   ├── App.tsx                    # Root dashboard orchestration
│   │   ├── components/                # Modular analysis, traceability, analyzer & export UI
│   │   ├── hooks/                     # Pointer motion & scroll-reveal hook
│   │   ├── services/api.ts            # Typed REST API client & URL safety helpers
│   │   ├── styles/index.css           # Design tokens, layout & motion system
│   │   ├── types/                     # Shared TypeScript interfaces
│   │   └── test/                      # Unit & component regression tests
│   └── e2e/                           # End-to-end UI workflow tests
├── data/
│   └── organized_knowledge/           # Curated JSON knowledge base (616 records)
├── backend_project/                   # Preserved FastAPI + MongoDB + ChromaDB backend
│   ├── app/                           # Routers, services, auth, schemas, models & tests
│   ├── scripts/                       # Data import, indexing & verification utilities
│   ├── requirements.txt               # Python dependencies
│   └── pytest.ini                     # Pytest configuration
├── .env.example                       # Environment variable template (no secrets)
├── .gitignore                         # Ignores secrets, builds, caches, venvs & runtime state
├── metadata.json                      # Application metadata
├── package.json                       # Root scripts & Node dependencies
├── bun.lock                           # Lockfile
└── vite.config.ts                     # Root Vite configuration
```

---

## Environment Variables

Copy `.env.example` to `.env` (never commit `.env` to GitHub):

```bash
cp .env.example .env
```

Key variables:

| Variable | Required | Description |
| --- | --- | --- |
| `PORT` | No | Server port (defaults to `3000`). |
| `API_V1_STR` | No | API prefix (defaults to `/api/v1`). |
| `GEMINI_API_KEY` | No | Enables server-side Gemini synthesis. Leave blank to run in Knowledge-Base Mode. |
| `GEMINI_MODEL` | No | Gemini model override (defaults to `gemini-helium` in the Node server). |
| `VITE_API_BASE_URL` | No | Optional external API base URL; leave blank for same-origin single-process mode. |
| `MONGODB_URL` | Python only | MongoDB connection URI for `backend_project/`. |
| `DATABASE_NAME` | Python only | MongoDB database name for `backend_project/`. |
| `JWT_SECRET_KEY` | Python only | Strong random signing secret for FastAPI JWT auth (if omitted, a temporary in-memory key is generated at startup). |
| `IEEE_API_KEY` | Scripts only | Optional IEEE Xplore API key for standalone collection scripts. |
| `CORS_ORIGINS` | Python only | Allowed origins for FastAPI CORS middleware. |

---

## Installation & Execution

### Prerequisites

- **Node.js** 20+ (or **Bun** 1.2+)
- **Python** 3.11+ *(only required if running `backend_project/` separately)*

### 1. Install Dependencies

```bash
npm install
# or
bun install
```

### 2. Configure Environment (Optional)

```bash
cp .env.example .env
# Optionally set GEMINI_API_KEY inside .env to enable live Gemini synthesis
```

### 3. Run in Development

```bash
npm run dev
```

Open `http://localhost:3000`. The Express server mounts Vite middleware and serves both the frontend UI and `/api/v1/*` endpoints from a single port.

### 4. Build for Production

```bash
npm run build
```

Then start the server in production mode:

```bash
NODE_ENV=production npm start
```

### 5. Run Linting & Tests

```bash
npm run lint    # Runs oxlint on frontend/src, server, and server.ts
npm test        # Runs Vitest unit, regression, and e2e workflow suites (45 tests)
```

### 6. Optional: Run the Standalone Python FastAPI Backend

See [`backend_project/README.md`](backend_project/README.md) for full instructions. In brief:

```bash
cd backend_project
python -m venv .venv
source .venv/bin/activate      # On Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

---

## Primary API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/health`, `/api/v1/health` | Service status, Gemini config flag, and knowledge base record counts |
| `GET` | `/api/v1/knowledge/stats` | Deduplication & knowledge-base integrity report |
| `GET` | `/api/v1/papers/search` | Search indexed research papers (`?q=&domain=&limit=`) |
| `GET` | `/api/v1/datasets/search` | Search indexed benchmark datasets |
| `GET` | `/api/v1/algorithms/search` | Search indexed algorithms |
| `POST` | `/api/v1/project/analyze` | Run full grounded analysis (also aliased at `/api/v1/rag/analyze` and `/rag/analyze`) |
| `GET` | `/api/v1/project/history` | Retrieve recent in-memory analysis history (capped at 100 entries) |
| `POST` | `/api/v1/project/report/pdf` | Generate and download PDF report |
| `POST` | `/api/v1/project/report/docx` | Generate and download Word DOCX report |
| `POST` | `/api/v1/project/report/pptx` | Generate and download 16-slide PowerPoint deck (also `/ppt`) |
| `POST` | `/api/v1/resources/requirements` | Build complexity-scaled resource requirement report |
| `POST` | `/api/v1/resources/validate` | Validate candidate resource metadata, URL safety, and duplicates |
| `POST` | `/api/v1/resources/approve` | Explicitly approve and index a validated resource (`explicit_approval: true`) |
| `GET` | `/api/v1/resources/approved` | List user-approved indexed resources |

---

## Security & Privacy Practices

- No API keys, passwords, or private credentials are hardcoded in source control.
- All Gemini calls run strictly on the server via `process.env.GEMINI_API_KEY`; keys are never exposed to the browser or prefixed with `VITE_`.
- External resource links are restricted to `http://` and `https://` in both the UI and exported reports, and candidate URL validation blocks private/loopback addresses.
- Report download filenames are strictly sanitized before setting HTTP headers.
- The Python backend generates an ephemeral in-memory JWT signing key when `JWT_SECRET_KEY` is unset rather than falling back to a static string.
- Uploaded files in the Resource Requirement Analyzer are inspected locally for metadata/schema only (5 MB cap) and are never automatically executed or fetched.

---

## GitHub Maintenance Workflow

When uploading or syncing to your GitHub repository:

```bash
git init                              # Only if not already a git repo
git add .
git status                            # Verify .env and node_modules/ are NOT staged
git commit -m "Prepare AI Innovation Mentor for GitHub"
git remote add origin <your-repo-url> # Skip if remote 'origin' already exists
git branch -M main
# Pull/merge existing remote commits safely before pushing:
# git pull --rebase origin main
git push -u origin main
```

Before pushing future updates:
- Always confirm `.env`, `*.pem`, `*.key`, `data/approved_resources.json`, and `node_modules/` remain ignored.
- Run `npm run lint`, `npm test`, and `npm run build` before committing.
- Never force-push over existing repository history without confirming with your collaborators.
