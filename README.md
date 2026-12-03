# Travel Assistant

An AI-assisted trip-planning application. A Next.js interface communicates with a FastAPI backend that coordinates travel-planning agents with LangGraph. The project demonstrates multi-agent orchestration, server-sent-event (SSE) responses, and human approval flows.

> **Status:** Portfolio / development project. No public hosted demo is currently configured. The `/demo` route is available when running the frontend locally.

## What it does

- Collects trip preferences through chat or a progressive form.
- Coordinates destination, activity, and budget-planning steps.
- Streams responses and exposes agent execution/approval state in a technical demo view.
- Uses location and weather context where browser permissions and external services allow.

## Architecture

```text
Browser
  └── Next.js 14 + TypeScript frontend
        ├── User planner: /
        └── Technical dashboard: /demo
              │ HTTP / SSE
              ▼
        FastAPI backend
          ├── REST routes and Pydantic schemas
          ├── LangGraph agent orchestration
          ├── LLM provider integration (OpenAI or Grok)
          └── Environment / travel services
```

The backend and frontend are separate applications in `backend/` and `frontend/`. Some frontend integrations have mock fallbacks; check the relevant API/client code before treating a displayed value as a live external result.

## Tech stack

| Area | Technologies |
|---|---|
| Frontend | Next.js 14, React 18, TypeScript, Tailwind CSS, Zustand |
| Backend | Python, FastAPI, Pydantic |
| AI orchestration | LangGraph, LangChain, OpenAI or Grok |
| Streaming | Server-Sent Events (SSE) |
| Optional observability | LangSmith |

## Requirements

- Node.js 18+ and npm
- Python 3.10+
- An API key for the configured LLM provider to use AI-backed flows

## Run locally

### 1. Start the backend

```bash
cd backend
python -m venv .venv
```

Activate the environment:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

Install dependencies and configure the provider:

```bash
python -m pip install -r requirements.txt
```

Copy `backend/.env.example` to `backend/.env`, then set `OPENAI_API_KEY`; alternatively set `LLM_PROVIDER=grok` and `GROK_API_KEY`. Never commit `.env` or paste real keys into source control.

Run the API:

```bash
python run.py
```

The API is expected at `http://localhost:8000`; interactive API documentation is at `http://localhost:8000/docs`.

### 2. Start the frontend

In a second terminal:

```bash
cd frontend
npm ci
```

Copy `frontend/.env.example` to `frontend/.env.local`. Set `NEXT_PUBLIC_API_URL=http://localhost:8000` for local development, then run:

```bash
npm run dev
```

Open `http://localhost:3000` for the planner and `http://localhost:3000/demo` for the technical dashboard.

## Verification

Frontend checks:

```bash
cd frontend
npx tsc --noEmit
npm run build
```

Backend API smoke check (with the backend running):

```bash
curl http://localhost:8000/health
```

There is no dedicated automated test suite in the current repository snapshot. The build, type-check, and health check above are setup/smoke checks, not a substitute for unit and integration tests.

## Repository layout

```text
backend/   FastAPI application, agents, routes, schemas, services
frontend/  Next.js app, planner, technical demo, API client and state
```

More detail: [backend README](backend/README.md) · [frontend README](frontend/README.md)

## Demo and screenshots

There is no hosted demo URL at this time. Run the app locally using the steps above. The frontend's `/demo` route shows the agent graph, execution monitor, status, and approval UI.

## Security

Keep provider keys in local environment files or a deployment secret manager. The `.env.example` files contain placeholders only.

## Contributors

Personal portfolio contribution: **Andrés Lázaro**. This repository includes collaborative work; see the Git history and project attribution for the contributions of other team members.
