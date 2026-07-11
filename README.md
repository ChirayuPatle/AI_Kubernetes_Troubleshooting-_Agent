# AI Kubernetes Agent

On-demand Kubernetes troubleshooting system powered by AI.

## Architecture

```text
Frontend (Next.js)
    ↓
FastAPI Backend (Orchestrator)
    ↓
Kubernetes Investigation Layer
    ↓
AI Kubernetes Agent
    ↓
LLM Reasoning (OpenRouter via InsForge)
    ↓
Root Cause + Suggested Fix
    ↓
Frontend Diagnosis
```

## Project Structure

```text
ai-kubernetes-agent/
├── backend/          # FastAPI orchestrator
├── frontend/         # Next.js UI
├── docs/             # Documentation
├── prompts/          # Build prompts
├── docker-compose.yml
└── README.md
```

## Quick Start

### Prerequisites

- Docker and Docker Compose

### Run with Docker

1. Copy environment files:

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local
```

2. Start the stack:

```bash
docker compose up --build
```

3. Open:

- Frontend: http://localhost:3000
- Backend health: http://localhost:8000/health

### Local Development (without Docker)

**Backend:**

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Run from the repository root so `backend` imports resolve (`PYTHONPATH=.`).

**Frontend:**

```bash
cd frontend
npm install
npm run dev
```

## API

| Endpoint       | Method | Description                          |
|---------------|--------|--------------------------------------|
| `/health`     | GET    | Service health                       |
| `/investigate`| POST   | Collect Kubernetes troubleshooting evidence |

### Investigate

```bash
curl -X POST http://localhost:8000/investigate \
  -H "Content-Type: application/json" \
  -d "{}"
```

Optional body to scope a namespace:

```json
{ "namespace": "default" }
```

## Environment Variables

**Backend** (`backend/.env`):

| Variable             | Description                    |
|---------------------|--------------------------------|
| `OPENROUTER_API_KEY`| OpenRouter API key (future)    |
| `OPENROUTER_MODEL`  | LLM model name (future)        |
| `KUBECONFIG_PATH`   | Path to kubeconfig (future)    |

**Frontend** (`frontend/.env.local`):

| Variable                    | Description          |
|----------------------------|----------------------|
| `NEXT_PUBLIC_API_BASE_URL` | Backend API base URL |

## Status

Foundation and Kubernetes investigation layer complete. AI reasoning is not yet implemented.
