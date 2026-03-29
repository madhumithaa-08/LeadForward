# Project Structure

```
├── backend/                    # Python FastAPI backend
│   ├── main.py                 # FastAPI app, endpoints, exception handlers, CORS
│   ├── config.py               # Settings via pydantic-settings (env vars)
│   ├── models.py               # All Pydantic models: enums, intake forms, profiles, request/response types
│   ├── prompts.py              # LLM prompt templates and builder functions
│   ├── requirements.txt
│   ├── agents/                 # AI agent pipeline modules (one per stage)
│   │   ├── scout.py            # Scout Agent: query construction → SerpAPI search → profile extraction
│   │   ├── contextualizer.py   # Contextualizer Agent: profile scoring and analysis
│   │   └── outreach.py         # Outreach Agent: personalized message drafting
│   ├── clients/                # External service clients
│   │   ├── llm.py              # OpenAI async client wrapper, LLMError
│   │   └── serpapi_client.py   # SerpAPI async client wrapper, SerpAPIError
│   └── tests/
│       ├── conftest.py         # Root conftest — sets env vars before imports
│       └── unit/               # Unit tests (one file per module)
│           ├── test_scout.py
│           ├── test_contextualizer.py
│           ├── test_endpoints.py
│           ├── test_llm_client.py
│           └── test_serpapi_client.py
├── frontend/                   # Next.js 15 App Router frontend
│   ├── app/                    # Route pages
│   │   ├── page.tsx            # Landing page — track selection
│   │   ├── layout.tsx          # Root layout
│   │   ├── globals.css         # Global styles (Tailwind)
│   │   ├── speaker/page.tsx    # Speaker intake form
│   │   ├── mentor/page.tsx     # Mentor intake form
│   │   └── results/page.tsx    # Results page — scored profiles + outreach
│   ├── components/             # Reusable UI components
│   │   ├── TrackCard.tsx       # Landing page track selection card
│   │   ├── ProfileCard.tsx     # Scored profile display card
│   │   ├── OutreachPanel.tsx   # Outreach message editor with copy/regenerate
│   │   ├── LoadingState.tsx    # Spinner with stage label
│   │   └── ErrorBanner.tsx     # Error display with optional retry
│   └── lib/                    # Shared utilities
│       ├── api.ts              # API client functions (scoutSearch, contextAnalyze, generateOutreach)
│       └── validation.ts       # Zod schemas and TypeScript interfaces for all data types
```

## Key Conventions
- Backend agents are async functions in `backend/agents/`, each following a pipeline pattern: build prompt → call LLM → validate response with Pydantic.
- External service clients live in `backend/clients/` and raise domain-specific errors (`LLMError`, `SerpAPIError`).
- All data models (enums, request/response types, domain objects) are centralized in `backend/models.py`.
- All LLM prompt templates and builders are centralized in `backend/prompts.py`.
- Frontend pages are `"use client"` components that manage form state, call the API client in `lib/api.ts`, and pass data between pages via `sessionStorage`.
- Frontend validation schemas (Zod) and TypeScript interfaces are co-located in `lib/validation.ts`.
- Backend tests use `AsyncMock` + `patch` to isolate agents from external services. Test files mirror the module they test.
