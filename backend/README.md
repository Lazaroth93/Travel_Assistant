# Backend - Travel Assistant API

> FastAPI + LangGraph multi-agent system for intelligent travel planning

## ��� Quick Start

### Installation

```bash
# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Activate (Mac/Linux)
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your keys:
# OPENAI_API_KEY=sk-...
# LANGSMITH_API_KEY=lsv2_pt_...  (optional)
```

### Running

```bash
# Option 1: Use convenience script
bash restart_backend.sh

# Option 2: Direct command
python run.py

# Option 3: Uvicorn with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API available at: http://localhost:8000  
Documentation: http://localhost:8000/docs

---

## ��� Structure

```
backend/
├── app/
│   ├── agents/
│   │   ├── conversational_agent.py    # Simple conversational queries
│   │   ├── travel_agent.py            # Complex travel planning
│   │   ├── fallback_agent.py          # Error handling agent
│   │   ├── multi_agent_system.py      # 5-agent orchestration system
│   │   └── models.py                  # Pydantic models
│   ├── services/
│   │   └── llm_service.py             # OpenAI GPT-4 integration
│   ├── tools/
│   │   ├── travel_tools.py            # Basic travel tools
│   │   └── advanced_travel_tools.py   # Advanced specialized tools
│   ├── config.py                      # Configuration management
│   └── main.py                        # FastAPI application (22+ endpoints)
├── .env.example                       # Environment variables template
├── requirements.txt                   # Python dependencies
├── restart_backend.sh                 # Startup script (Unix/Mac)
├── restart_backend.bat                # Startup script (Windows)
├── run.py                             # Entry point
└── README.md                          # This file
```

---

## ��� Multi-Agent System

### Agents

1. **ConversationalAgent**: Handles simple queries and chitchat
2. **TravelAgent**: Manages complex travel planning workflows  
3. **FallbackAgent**: Error handling and recovery
4. **DestinationFinderAgent**: Searches and recommends destinations
5. **ActivityPlannerAgent**: Plans activities and itineraries
6. **BudgetOptimizerAgent**: Optimizes costs and finds deals
7. **ApprovalManagerAgent**: Human-in-the-loop approval workflows
8. **TravelOptimizerAgent**: Final recommendation generation

### Specialized Tools (12 total)

- `search_destinations_tool(query, budget, climate_preference)`
- `analyze_climate_tool(destination, season)`
- `calculate_distance_tool(origin_lat, origin_lon, destination_name)`
- `get_activities_tool(destination, activity_type, num_travelers)`
- `optimize_schedule_tool(activities, duration_days)`
- `calculate_budget_tool(destination, duration_days, num_travelers, travel_style)`
- `find_deals_tool(destination, travel_dates)`
- `validate_recommendation_tool(recommendation_data)`
- `request_human_approval_tool(recommendation_summary, risk_level)`
- `combine_data_tool(destination_data, activity_data, budget_data)`
- `generate_final_recommendation_tool(combined_data, user_preferences)`
- Plus conversational and fallback capabilities

---

## ��� API Endpoints

### Core Endpoints

- `GET /health` - Health check
- `POST /api/chat` - Main chat interface
- `POST /api/multi-agent/execute` - Multi-agent system execution
- `POST /api/multi-agent/execute-stream` - Streaming execution (SSE)
- `POST /api/multi-agent/approve` - Human approval workflow
- `GET /api/multi-agent/status` - System status
- `POST /api/get-user-context` - Geolocation context
- `GET /api/graph/visualization` - Agent graph visualization

### Travel Tools

- `POST /api/search-destinations` - Search travel destinations
- `POST /api/get-activities` - Get destination activities
- `POST /api/get-destination-info` - Destination information
- `POST /api/get-recommendation` - Travel recommendations
- `POST /api/get-personalized-recommendation` - Personalized recommendations

### System Management

- `GET /api/execution-log` - Execution history
- `GET /api/pending-approvals` - Pending approval requests
- `GET /api/available-tools` - Available tools list
- `GET /api/llm/config` - LLM configuration
- `POST /api/llm/test` - LLM test endpoint

Full API documentation available at `/docs` (Swagger UI) and `/redoc` (ReDoc)

---

## ��� Environment Variables

```bash
# Required
OPENAI_API_KEY=sk-...

# Optional - LangSmith Observability
LANGSMITH_API_KEY=lsv2_pt_...
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=travel-assistant
LANGSMITH_ENDPOINT=https://api.smith.langchain.com

# Optional - Tavily Search API
TAVILY_API_KEY=tvly-...
```

---

## ���️ Dependencies

- **FastAPI 0.104.1** - Modern web framework
- **Uvicorn 0.24.0** - ASGI server
- **LangChain 0.1.14** - LLM application framework
- **LangGraph 0.0.34** - Agent orchestration
- **LangChain-OpenAI 0.1.0** - OpenAI integration
- **LangSmith 0.1.17+** - Observability platform
- **Pydantic 2.5.0** - Data validation
- **Python-dotenv 1.0.0** - Environment management

See `requirements.txt` for complete list.

---

## ��� Development

### Running in Development Mode

```bash
# With auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Testing the API

```bash
# Health check
curl http://localhost:8000/health

# Chat endpoint
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Find beach destinations under $2000"}'
```

### Observability with LangSmith

1. Sign up at https://smith.langchain.com/
2. Get your API key
3. Add to `.env`:
   ```
   LANGSMITH_API_KEY=lsv2_pt_...
   LANGSMITH_TRACING=true
   ```
4. View traces at https://smith.langchain.com/

---

## ��� Notes

- All agents use OpenAI GPT-4 for intelligence
- LangGraph manages conditional routing between agents
- Human-in-the-loop workflows pause for approval
- CORS configured for frontend communication
- Full tracing available with LangSmith integration
- Simulated data used for rapid development (ready for real API integration)

---

## ��� Troubleshooting

### ImportError or ModuleNotFoundError
```bash
pip install -r requirements.txt
```

### OpenAI API Error
Check `.env` has valid `OPENAI_API_KEY`

### Port 8000 already in use
```bash
# Find process
lsof -ti:8000  # Mac/Linux
netstat -ano | findstr :8000  # Windows

# Kill process and restart
```

---

**Part of Travel Assistant System**  
**Built with ❤️ by Lazaroth93**
