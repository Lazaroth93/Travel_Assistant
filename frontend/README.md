# Frontend - Travel Assistant UI

> Next.js 14 + TypeScript modern interface for AI-powered travel planning

## ��� Quick Start

### Installation

```bash
# Install dependencies
npm install

# Create environment file
# .env.local with:
# NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Running

```bash
# Development server (http://localhost:3000)
npm run dev

# Production build
npm run build

# Start production server
npm start

# Lint code
npm run lint
```

---

## ��� Structure

```
frontend/
├── src/
│   ├── app/
│   │   ├── page.tsx                   # Main application page
│   │   ├── layout.tsx                 # Root layout with metadata
│   │   └── globals.css                # TailwindCSS global styles
│   ├── components/
│   │   ├── StreamingChatInterface.tsx # Real-time AI chat
│   │   ├── ProgressiveFormPanel.tsx   # Multi-step travel wizard
│   │   ├── SystemStatusDashboard.tsx  # Backend health monitor
│   │   ├── InteractiveGraphVisualization.tsx # Agent graph
│   │   ├── HumanApprovalPanel.tsx     # Approval interface
│   │   ├── ExecutionMonitor.tsx       # Action logs
│   │   ├── ActivitiesPanel.tsx        # Activity browser
│   │   ├── SearchDestinations.tsx     # Destination search
│   │   ├── LangGraphFlow.tsx          # Visual workflow
│   │   └── ErrorBoundary.tsx          # Error handling
│   └── lib/
│       ├── api.ts                     # Centralized API client
│       └── store.ts                   # Zustand state management
├── package.json                       # Dependencies
├── next.config.js                     # Next.js configuration
├── tailwind.config.ts                 # Tailwind configuration
├── tsconfig.json                      # TypeScript configuration
└── README.md                          # This file
```

---

## ��� Components

### StreamingChatInterface
Real-time conversational AI interface with:
- Message history with user/agent roles
- Streaming responses from backend
- Location-aware context
- Auto-scroll to latest messages
- Error handling and retry logic

### ProgressiveFormPanel  
Multi-step travel planning wizard with:
- **Step 1**: Geolocation (GPS with 20m precision)
- **Step 2**: Real-time weather from Open-Meteo API
- **Step 3**: OpenStreetMap reverse geocoding
- **Step 4**: IP-based fallback (ipapi.co)
- Auto-request location on mount
- Season calculation by hemisphere

### SystemStatusDashboard
Live backend monitoring:
- Health check with 3-second timeout
- API status indicator (Active/Disconnected)
- Execution logs display
- Real-time status updates

### InteractiveGraphVisualization
Visual representation of:
- Multi-agent workflow
- Agent state transitions
- Tool executions
- Conditional routing paths

### HumanApprovalPanel
Human-in-the-loop interface:
- Review AI recommendations
- Approve/reject decisions
- Provide feedback
- Resume paused workflows

### ExecutionMonitor
Real-time action logging:
- All system operations
- Timestamp tracking
- Agent/tool executions
- Persisted in Zustand store

### ActivitiesPanel
Browse destination activities:
- Filter by activity type
- Destination-specific results
- Number of travelers consideration

### SearchDestinations  
Destination search with:
- Keyword search
- Budget filtering
- Climate preferences

---

## ���️ Technology Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| Next.js | 14.0.0 | React framework (App Router) |
| React | 18.2.0 | UI library |
| TypeScript | 5.3.0 | Type safety |
| TailwindCSS | 3.3.5 | Utility-first CSS framework |
| Zustand | 4.4.0 | State management with persistence |
| Axios | 1.6.0 | HTTP client |
| Lucide React | 0.263.1 | Icon library (1000+ icons) |

---

## ��� API Integration

All API calls centralized in `src/lib/api.ts`:

### chatAPI
- `sendMessage(request)` - POST /api/chat
- `streamMessage(request, callbacks)` - Streaming endpoint
- `submitApproval(data)` - Human approval
- `checkHealth()` - Backend health check

### locationApi
- `searchLocations(query)` - Search locations
- `getLocationDetails(id)` - Location details
- `getFullLocation(lat, lon)` - Reverse geocoding
- `getUserContext(lat?, lon?)` - User context

### travelApi
- `getItinerary(request)` - Get travel itinerary
- `updateItinerary(id, updates)` - Update itinerary
- `sendChatMessage(message, location, history)` - Chat
- `getGraphVisualization()` - Agent graph data
- `searchDestinations()` - Search destinations
- `healthCheck()` - API health

---

## ��� State Management

**Zustand store** (`src/lib/store.ts`):

```typescript
interface AppState {
  // Execution logs
  executionLog: ExecutionLog[];
  addExecutionLog: (log) => void;
  
  // Pending approvals
  pendingApprovals: any[];
  addPendingApproval: (approval) => void;
  removePendingApproval: (id) => void;
  
  // User location
  userLocation: LocationData | null;
  setUserLocation: (location) => void;
}
```

Features:
- Persistent storage (localStorage)
- TypeScript type safety
- Centralized state
- Easy debugging

---

## ��� Geolocation Features

### High-Precision GPS
```typescript
navigator.geolocation.getCurrentPosition(
  success,
  error,
  { 
    enableHighAccuracy: true,
    timeout: 60000,  // 60 seconds for GPS fix
    maximumAge: 0    // No cached positions
  }
)
```

Achieves ~20 meter accuracy

### Reverse Geocoding
OpenStreetMap Nominatim API:
- `zoom=18` for maximum precision
- `addressdetails=1` for full address
- City, country, and coordinates

### IP Fallback
ipapi.co for automatic location when GPS denied:
```typescript
fetch('https://ipapi.co/json/')
```

### Weather Integration
Open-Meteo API (no auth required):
- Real-time temperature
- Weather conditions
- Humidity & wind speed
- 7-day forecast

---

## ��� Environment Variables

Create `.env.local`:

```bash
# Backend API URL
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## ��� Styling

**TailwindCSS** utility classes:
- Responsive design (mobile-first)
- Custom color palette
- Dark mode ready
- Lucide icons integration

**Custom utilities** in `globals.css`:
- Animations
- Gradients
- Custom components

---

## ��� Development

### Hot Reload
```bash
npm run dev
```
Changes auto-refresh at http://localhost:3000

### Type Checking
```bash
npx tsc --noEmit
```

### Linting
```bash
npm run lint
```

---

## ��� Responsive Design

- ✅ **Mobile** (320px+): Single column, touch-optimized
- ✅ **Tablet** (768px+): Two-column layout
- ✅ **Desktop** (1024px+): Full multi-panel interface

---

## ��� Troubleshooting

### "API not connected" in dashboard
1. Verify backend running: `curl http://localhost:8000/health`
2. Check `.env.local` has correct API URL
3. Check browser console for CORS errors

### Geolocation not working
1. Grant browser location permissions
2. Use HTTPS in production (required for geolocation)
3. Check browser console for errors
4. IP fallback activates automatically

### Build errors
```bash
rm -rf .next node_modules
npm install
npm run build
```

### TypeScript errors
Check `tsconfig.json` and run:
```bash
npx tsc --noEmit
```

---

## ��� Production Build

```bash
# Build optimized production bundle
npm run build

# Start production server
npm start
```

Production optimizations:
- Minified JavaScript/CSS
- Image optimization
- Code splitting
- Tree shaking

---

## ��� Related Documentation

- [Backend Documentation](../backend/README.md)
- [Main Project README](../README.md)

---

**Part of Travel Assistant System**  
**Built with ❤️ by Lazaroth93**
