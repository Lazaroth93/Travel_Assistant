# Travel Assistant

> Full-stack AI-powered travel planning assistant with multi-agent orchestration, real-time streaming and human-in-the-loop approval workflows.

[![Next.js](https://img.shields.io/badge/Next.js-14-black)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-009688)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.0.34-blue)](https://langchain-ai.github.io/langgraph/)

---

## What is it?

An application that lets users plan trips through a conversational assistant. A LangGraph-powered backend orchestrates multiple agents (destination finder, activity planner, budget optimizer, approval manager, etc.) to build and refine travel recommendations. A Next.js frontend exposes an interactive chat, real-time execution monitoring and an approval UI for recommendations.

## Features

- **Multi-agent planning** — several specialized agents cooperate to produce travel plans
- **Conversational chat** — streamed (SSE) responses from the assistant
- **Human-in-the-loop approvals** — expensive or risky recommendations pause and wait for user confirmation
- **Live observability** — execution logs, agent graph visualization and backend health dashboard
- **Geolocation & weather** — GPS with reverse geocoding (OpenStreetMap), IP fallback and real-time weather
- **Progressive form wizard** — structured step-by-step trip configuration

## Technology Stack

| Layer          | Technologies                                       |
|----------------|----------------------------------------------------|
| Frontend       | Next.js 14, TypeScript, TailwindCSS, Zustand, Axios |
| Backend        | FastAPI, LangGraph, LangChain, OpenAI GPT-4 / Grok  |
| Observability  | LangSmith                                          |

## Project Structure

```
Travel_Assistant/
├── backend/     # FastAPI + LangGraph multi-agent API
└── frontend/    # Next.js 14 web application
```

Detailed documentation:
- [Backend Documentation](./backend/README.md)
- [Frontend Documentation](./frontend/README.md)

## Repository Workflow

The repository follows a simple two-branch workflow:

```
main      -> stable, release-ready code (production)
develop   -> integration branch; all feature work lands here first
feature/* -> short-lived branches created from develop, merged via PRs
```

- **`develop`** is the default working branch where backend and frontend changes are integrated.
- New work always branches off `develop` (e.g. `feature/chat-streaming`).
- `main` only receives merges from `develop` when a release is ready.

## Quick Start

### Prerequisites

- Node.js 18+ and npm
- Python 3.10+
- An OpenAI API key (or a Grok key as an alternative LLM provider)

### 1. Start the backend

```bash
cd backend
python -m venv .venv            # create virtual environment
.venv\Scripts\activate          # Windows       (macOS/Linux: source .venv/bin/activate)
cp .env.example .env            # then add your OPENAI_API_KEY
pip install -r requirements.txt # install dependencies
bash restart_backend.sh         # or: .venv\Scripts\python.exe run.py
```

The API is now available at `http://localhost:8000` with interactive docs at `http://localhost:8000/docs`.

### 2. Start the frontend

```bash
cd frontend
npm install                     # install dependencies
cp .env.example .env.local      # configure NEXT_PUBLIC_API_URL
npm run dev                     # start the dev server
```

Open `http://localhost:3000` in your browser.

---

**Built by [Lazaroth93](https://github.com/Lazaroth93)**