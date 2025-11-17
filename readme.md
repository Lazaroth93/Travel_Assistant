┌─────────────────────────────────────────────────────────────┐
│                    TRAVEL ASSISTANT SYSTEM                  │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Frontend (Next.js 14 + TypeScript)                        │
│  ├── StreamingChatInterface (deep-agents-ui inspired)       │
│  ├── SystemStatusDashboard (Live metrics)                   │
│  ├── LangGraphFlow (Visual pipeline)                        │
│  ├── Location Detection (Browser + Reverse Geocoding)       │
│  └── Error Boundaries                                       │
│                                                              │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Backend (FastAPI + LangGraph)                              │
│  ├── Multi-Agent System (5 specialized agents)              │
│  │   ├── Destination Finder (3 tools)                       │
│  │   ├── Activity Planner (2 tools)                         │
│  │   ├── Budget Optimizer (2 tools)                         │
│  │   ├── Approval Manager (2 tools) [HITL]                  │
│  │   └── Travel Optimizer (2 tools)                         │
│  ├── Advanced Tools (6 sophisticated tools)                 │
│  ├── Streaming API (SSE)                                    │
│  └── LangSmith Integration (@traceable everywhere)          │
│                                                              │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  LangGraph StateGraph                                       │
│  ├── Conditional routing                                    │
│  ├── State management                                       │
│  ├── Human-in-the-loop pause/resume                        │
│  └── Tool orchestration                                     │
│                                                              │
└─────────────────────────────────────────────────────────────┘