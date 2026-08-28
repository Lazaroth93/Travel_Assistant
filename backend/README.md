# Backend - Travel Assistant API

> FastAPI + LangGraph multi-agent system for intelligent travel planning.

---

## Overview

The backend exposes a REST API that coordinates a set of specialized agents. Each agent handles a stage of the travel planning process (destination search, activities, budget, approval, final recommendation) and they communicate through a LangGraph workflow with conditional routing and human-in-the-loop pauses.

## Quick Start

### Installation

```bash
# Create and activate a virtual environment
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration

```bash
# Copy the environment template
cp .env.example .env

# Edit .env and set at least:
# OPENAI_API_KEY=sk-...
```

Supported variables (see `.env.example` for the full list):

| Variable             | Required | Description                                  |
|----------------------|----------|----------------------------------------------|
| `OPENAI_API_KEY`     | Yes*     | OpenAI key (`*` unless using Grok)           |
| `LLM_PROVIDER`       | No       | `openai` (default) or `grok`                 |
| `GROK_API_KEY`       | No       | xAI key if `LLM_PROVIDER=grok`               |
| `LANGSMITH_API_KEY`  | No       | LangSmith tracing                            |
| `SERVER_HOST/PORT`   | No       | Bind address (defaults `0.0.0.0:8000`)       |
| `DEBUG`              | No       | Debug mode (default `true`)                  |

### Running

```bash
# Option 1 - convenience script
bash restart_backend.sh          # Unix/macOS
restart_backend.bat              # Windows

# Option 2 - direct
python run.py

# Option 3 - dev server with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- API: `http://localhost:8000`
- Docs (Swagger UI): `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Project Structure

```
backend/
├── app/
│   ├── agents/
│   │   ├── conversational_agent.py   # Chat / simple queries
│   │   ├── travel_agent.py           # End-to-end travel planning
│   │   ├── fallback_agent.py         # Error handling & recovery
│   │   ├── multi_agent_system.py     # LangGraph orchestration (5 agents + 11 tools)
│   │   └── models.py                 # Pydantic models & state
│   ├── api/
│   │   └── routes/
│   │       ├── health.py             # Health check & root
│   │       ├── system.py             # LLM config & available tools
│   │       ├── travel.py             # Destinations, activities, info & recommendations
│   │       ├── multi_agent.py        # Multi-agent execution, streaming & approvals
│   │       └── chat.py               # Conversational chat & feedback
│   ├── core/
│   │   ├── config.py                 # Settings via pydantic-settings
│   │   └── state.py                  # In-memory agent state (approvals, logs)
│   ├── schemas/
│   │   ├── common.py                 # Shared request schemas
│   │   └── travel.py                 # Travel request schemas
│   ├── services/
│   │   ├── llm_service.py            # OpenAI / Grok integration
│   │   └── environment.py            # Weather, season & geolocation context
│   ├── tools/
│   │   ├── travel_tools.py           # Basic travel tools
│   │   └── advanced_travel_tools.py  # Specialized tool suite (6 LangChain tools)
│   └── main.py                       # FastAPI bootstrap (routers + CORS)
├── .env.example                      # Environment template
├── requirements.txt                  # Python dependencies
├── langgraph.json                    # LangGraph configuration
├── restart_backend.sh                # Startup script (Unix/macOS)
├── restart_backend.bat               # Startup script (Windows)
└── run.py                            # Entry point
```

## Multi-Agent System

The LangGraph workflow in `multi_agent_system.py` routes requests between agents and decides whether human approval is required.

### Agents

| Agent                      | Responsibility                                        |
|----------------------------|-------------------------------------------------------|
| ConversationalAgent        | Chitchat and simple queries                           |
| TravelAgent                | Complex, end-to-end travel planning                   |
| FallbackAgent              | Error handling and recovery                           |
| DestinationFinderAgent     | Searches and recommends destinations                 |
| ActivityPlannerAgent       | Plans activities and itineraries                      |
| BudgetOptimizerAgent       | Estimates costs and finds deals                       |
| ApprovalManagerAgent       | Human-in-the-loop approval workflow                   |
| TravelOptimizerAgent       | Generates the final recommendation                    |

### Tools

LangGraph tools (in `multi_agent_system.py`):

- `search_destinations_tool` — destination search by query, budget and climate
- `analyze_climate_tool` — weather/climate analysis for a destination
- `calculate_distance_tool` — distance from user origin to destination
- `get_activities_tool` — activities by type and group size
- `optimize_schedule_tool` — builds an optimized day-by-day schedule
- `calculate_budget_tool` — budget estimate by travel style
- `find_deals_tool` — deals/fares for given dates
- `validate_recommendation_tool` — sanity check on generated data
- `request_human_approval_tool` — pauses execution asking the user for approval
- `combine_data_tool` — merges destination/activity/budget data
- `generate_final_recommendation_tool` — produces the final plan

Specialized LangChain tools (in `advanced_travel_tools.py`):

- `search_real_destinations`
- `get_destination_weather_forecast`
- `find_activities_by_interests`
- `create_day_by_day_itinerary`
- `calculate_comprehensive_budget`
- `find_best_travel_deals`

## API Endpoints

### Core

| Method | Endpoint                          | Description                          |
|--------|-----------------------------------|--------------------------------------|
| GET    | `/health`                         | Health check                         |
| POST   | `/api/chat`                       | Main chat interface                  |
| POST   | `/api/feedback`                   | Submit feedback                      |
| POST   | `/api/confirm-destination`        | Confirm a chosen destination         |
| GET    | `/`                               | Root service info                    |

### Multi-Agent

| Method | Endpoint                          | Description                          |
|--------|-----------------------------------|--------------------------------------|
| POST   | `/api/multi-agent/execute`        | Run the multi-agent workflow         |
| POST   | `/api/multi-agent/execute-stream` | Streamed execution (SSE)             |
| POST   | `/api/multi-agent/approve`        | Submit human approval decision       |
| GET    | `/api/multi-agent/status`         | System status                        |
| POST   | `/api/request-approval`           | Trigger an approval request          |
| GET    | `/api/execution-log`              | Execution history                    |
| GET    | `/api/pending-approvals`          | Pending approval requests            |
| GET    | `/api/graph/visualization`        | Agent graph data for visualization   |

### Travel

| Method | Endpoint                          | Description                          |
|--------|-----------------------------------|--------------------------------------|
| POST   | `/api/search-destinations`        | Search destinations                  |
| POST   | `/api/get-activities`             | Activities for a destination         |
| POST   | `/api/get-destination-info`       | Destination details                  |
| POST   | `/api/get-recommendation`         | Travel recommendation                |
| POST   | `/api/get-personalized-recommendation` | Personalized recommendation     |
| POST   | `/api/get-user-context`           | Geolocation / user context           |

### System

| Method | Endpoint                          | Description                          |
|--------|-----------------------------------|--------------------------------------|
| GET    | `/api/available-tools`            | List available tools                 |
| GET    | `/api/llm/config`                 | LLM configuration                    |
| POST   | `/api/llm/test`                   | Test the LLM connection              |

Full interactive documentation is available at `/docs` (Swagger UI) and `/redoc`.

## Testing the API

```bash
# Health check
curl http://localhost:8000/health

# Chat
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Find beach destinations under $2000"}'

# Multi-agent execution
curl -X POST http://localhost:8000/api/multi-agent/execute \
  -H "Content-Type: application/json" \
  -d '{"query": "beach trip for 2 people, 7 days, $2000 budget"}'
```

## Dependencies

Key dependencies (full list in `requirements.txt`):

| Package              | Version   | Purpose                     |
|----------------------|-----------|-----------------------------|
| FastAPI              | 0.104.1   | Web framework               |
| Uvicorn              | 0.24.0    | ASGI server                 |
| LangChain            | 0.1.14    | LLM application framework   |
| LangGraph            | 0.0.34    | Agent orchestration         |
| LangChain-OpenAI     | 0.1.0     | OpenAI integration          |
| LangSmith            | >= 0.1.17 | Observability / tracing     |
| Tavily               | 0.1.2     | Web search tool             |
| Pydantic             | 2.5.0     | Data validation             |

## Troubleshooting

**ModuleNotFoundError / ImportError**
```bash
pip install -r requirements.txt
```

**OpenAI API errors**
Verify `OPENAI_API_KEY` is set in `.env` (or switch `LLM_PROVIDER` and provide a Grok key).

**Port 8000 already in use**
```bash
# Find and kill the process
lsof -ti:8000        # macOS / Linux
netstat -ano | findstr :8000   # Windows
```

## Notes

- Agents use OpenAI GPT-4 (or Grok) for reasoning.
- LangGraph handles conditional routing between agents.
- Human-in-the-loop workflows pause execution until the user approves.
- CORS is configured for the frontend application.
- Some endpoints return simulated data for development until real data providers are wired in.

---

**Part of Travel Assistant System - see the [main README](../README.md)**