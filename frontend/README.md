# Frontend - Travel Assistant UI

> Next.js 14 + TypeScript interface for AI-powered travel planning.

---

## Overview

The frontend is a single-page application built with the Next.js App Router and TailwindCSS. It provides a conversational chat with the backend planner, real-time execution monitoring, an approval UI and a progressive trip-configuration wizard, all backed by a Zustand store persisted to `localStorage`.

## Quick Start

### Installation

```bash
# Install dependencies
npm install

# Create the environment file
cp .env.example .env.local
# Set NEXT_PUBLIC_API_URL to your backend URL (defaults to http://localhost:8000)
```

### Running

```bash
npm run dev       # development server -> http://localhost:3000
npm run build     # production build
npm start         # production server
npm run lint      # lint the code
```

## Project Structure

```
frontend/
├── src/
│   ├── app/
│   │   ├── layout.tsx               # Root layout & metadata
│   │   ├── page.tsx                 # Main application page (tabs: user / developer)
│   │   └── globals.css              # Tailwind global styles
│   ├── components/
│   │   ├── StreamingChatInterface.tsx       # Real-time AI chat
│   │   ├── ProgressiveFormPanel.tsx         # Multi-step travel wizard
│   │   ├── SystemStatusDashboard.tsx        # Backend health monitor
│   │   ├── InteractiveGraphVisualization.tsx# Agent graph visualization
│   │   ├── LangGraphFlow.tsx                # Visual workflow flow
│   │   ├── HumanApprovalPanel.tsx           # Approval interface
│   │   ├── ExecutionMonitor.tsx             # Execution logs
│   │   ├── SearchDestinations.tsx           # Destination search
│   │   ├── ActivitiesPanel.tsx              # Activities browser
│   │   └── ErrorBoundary.tsx                # Error handling wrapper
│   └── lib/
│       ├── api.ts                   # Centralized API client
│       └── store.ts                 # Zustand state management (persisted)
├── package.json                     # Dependencies & scripts
├── next.config.js                   # Next.js configuration
├── tailwind.config.ts               # Tailwind configuration
├── postcss.config.js                # PostCSS configuration
├── tsconfig.json                    # TypeScript configuration
└── .env.example                     # Environment template
```

## Technology Stack

| Technology     | Purpose                                   |
|----------------|-------------------------------------------|
| Next.js 14     | React framework (App Router)               |
| React 18       | UI library                                 |
| TypeScript     | Type safety                                |
| TailwindCSS    | Utility-first styling                      |
| Zustand        | State management with `localStorage` persistence |
| Axios          | HTTP client (declared; API client uses fetch) |
| Lucide React   | Icon library                               |

## API Client (`src/lib/api.ts`)

All backend communication is centralized here. Organized into three namespaces:

### chatAPI
- `sendMessage(request)` — POST `/api/chat`
- `streamMessage(request, onChunk, onComplete, onError)` — SSE streaming chat
- `submitApproval(request)` — POST `/approval`
- `checkHealth()` — GET `/health`

### locationApi
- `searchLocations(query)` — GET `/locations/search`
- `getLocationDetails(name)` — GET `/locations/:name`
- `getFullLocation()` — browser geolocation + OpenStreetMap (Nominatim) reverse geocoding
- `getUserContext(lat?, lon?)` — POST `/api/get-user-context`

### travelApi
- `getItinerary(sessionId?)` / `updateItinerary(itinerary)` — itinerary retrieval/update
- `sendChatMessage(message, location, history)` — chat with context
- `getGraphVisualization()` — GET `/graph` (agent graph, with mock fallback)
- `searchDestinations(query, budget?)` — destination search
- `healthCheck()` — GET `/health`

> **Note:** some of the above endpoints are stubs on the frontend side. They gracefully fall back to mock data when the backend endpoint is not yet available, which lets the UI run during development.

## State Management (`src/lib/store.ts`)

Zustand store with `persist` middleware (storage key `travel-assistant-storage`).

| Slice            | Description                                        |
|------------------|----------------------------------------------------|
| `messages`       | Chat history (user/assistant/system), persisted    |
| `preferences`    | Travel preferences, persisted                      |
| `agentExecutions`| Agent execution tracking                           |
| `systemStatus`   | Backend health state                               |
| `isStreaming`    | Whether a chat stream is in progress               |
| `pendingApproval`| Active human-approval request                      |
| `executionLog`   | Action log entries                                 |
| `pendingApprovals`| All outstanding approvals                         |
| `isLoading` / `currentDestination` | UI helpers                 |

`useStore` is exported; `useAppStore` is provided as a backward-compatible alias.

## Environment Variables

Create `.env.local`:

```bash
# Backend API URL (development -> http://localhost:8000)
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Development Commands

```bash
npm run dev       # hot reload dev server
npx tsc --noEmit  # type checking
npm run lint      # lint
npm run build     # production build
```

## Troubleshooting

**"API not connected" dashboard**
1. Verify the backend is up: `curl http://localhost:8000/health`
2. Check `NEXT_PUBLIC_API_URL` in `.env.local`
3. Check the browser console for CORS errors

**Geolocation not working**
1. Grant location permission in the browser
2. Use HTTPS in production (geolocation requires a secure context)
3. The IP fallback activates automatically if GPS is denied

**Build / dependency errors**
```bash
rm -rf .next node_modules
npm install
npm run build
```

---

**Part of Travel Assistant System - see the [main README](../README.md)**