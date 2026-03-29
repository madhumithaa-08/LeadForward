# Design Document — LeadForward

## Overview

LeadForward is a web application that connects talent with women tech leaders through two tracks: Speaker (for event organizers) and Mentor (for students). The system uses a three-stage AI pipeline — Scout, Contextualizer, and Outreach — to search the web, analyze results, and draft personalized messages. There is no database, no authentication, and no background processing; everything runs on-demand via API endpoints.

The frontend is a Next.js (App Router) application built with React Server Components and Client Components using Tailwind CSS. The backend is a separate Python FastAPI service exposing three endpoints (`/api/scout`, `/api/context`, `/api/outreach`) that orchestrate calls to SerpAPI (for live web search) and an LLM (OpenAI API or Amazon Bedrock) for extraction, analysis, and generation. The frontend communicates with the FastAPI backend over HTTP.

## Architecture

```mermaid
graph TD
    subgraph "Frontend (Next.js App Router)"
        LP[Landing Page<br/>/]
        SF[Speaker Intake Form<br/>/speaker]
        MF[Mentor Intake Form<br/>/mentor]
        RP[Results Page<br/>/results]
    end

    subgraph "Backend (Python FastAPI)"
        A1["POST /api/scout"]
        A2["POST /api/context"]
        A3["POST /api/outreach"]
    end

    subgraph "External Services"
        SERP[SerpAPI]
        LLM[LLM — OpenAI / Bedrock]
    end

    LP -->|Speaker| SF
    LP -->|Mentor| MF
    SF -->|Submit| A1
    MF -->|Submit| A1
    A1 -->|Search queries| SERP
    SERP -->|Raw results| A1
    A1 -->|Raw results| LLM
    LLM -->|Profiles| A1
    A1 -->|Profiles| RP
    RP -->|Profiles| A2
    A2 -->|Profiles + intake| LLM
    LLM -->|Scored profiles| A2
    A2 -->|Scored profiles| RP
    RP -->|Profile + track| A3
    A3 -->|Profile + context| LLM
    LLM -->|Outreach message| A3
    A3 -->|Message| RP
```

### Pipeline Flow

1. User selects a track on the landing page and fills out the intake form.
2. On submit, the frontend calls the FastAPI backend's `/api/scout` endpoint with the intake data and track type.
3. `/api/scout` uses the LLM to construct search queries, calls SerpAPI, then uses the LLM again to extract structured Profiles from raw results (~3-4 API calls: 1 LLM for query construction, 1-2 SerpAPI calls, 1 LLM for profile extraction).
4. The frontend receives Profiles and immediately calls `/api/context` with the Profiles and intake data.
5. `/api/context` uses the LLM to score and analyze each Profile (~1-2 API calls).
6. The results page displays scored Profiles with contextual analysis.
7. When the user clicks "Generate Message" on a Profile, the frontend calls `/api/outreach` (~1 API call).

Total: ~6-8 API calls per search, as specified.

### Key Design Decisions

- **Separate frontend and backend**: The Next.js frontend handles routing and UI. The Python FastAPI backend handles all AI pipeline logic, external service calls, and data validation. This decouples the UI from the AI/search logic and allows each to use the best-fit language and ecosystem.
- **No streaming**: API endpoints return complete JSON responses. The pipeline is short enough (~6-8 calls) that streaming adds complexity without meaningful UX benefit. A loading state is shown instead.
- **Client-side orchestration**: The frontend orchestrates the Scout → Contextualizer sequence. This keeps API endpoints stateless and simple.
- **On-demand outreach**: Outreach messages are generated only when requested, keeping the initial pipeline fast.
- **No database**: All state lives in React client state during the session. Refreshing the page resets everything.
- **Single LLM provider**: All agents use the same LLM endpoint. The provider (OpenAI or Bedrock) is configured via environment variables.

### Project Structure

```
leadforward/
├── backend/                     # Python FastAPI backend
│   ├── main.py                  # FastAPI app, endpoint definitions
│   ├── agents/
│   │   ├── scout.py             # Scout agent module
│   │   ├── contextualizer.py    # Contextualizer agent module
│   │   └── outreach.py          # Outreach agent module
│   ├── clients/
│   │   ├── llm.py               # LLM client (OpenAI Python SDK / Bedrock)
│   │   └── serpapi_client.py    # SerpAPI client wrapper
│   ├── models.py                # Pydantic models for all data types
│   ├── prompts.py               # Prompt templates for all three agents
│   ├── config.py                # Environment variable validation (pydantic-settings)
│   ├── requirements.txt         # Python dependencies
│   └── tests/
│       ├── unit/
│       │   ├── test_models.py
│       │   ├── test_scout.py
│       │   ├── test_contextualizer.py
│       │   └── test_outreach.py
│       └── properties/
│           ├── test_validation_props.py
│           ├── test_scout_props.py
│           ├── test_contextualizer_props.py
│           └── test_outreach_props.py
├── frontend/                    # Next.js frontend
│   ├── app/
│   │   ├── page.tsx             # Landing page
│   │   ├── speaker/page.tsx     # Speaker intake form
│   │   ├── mentor/page.tsx      # Mentor intake form
│   │   └── results/page.tsx     # Results page
│   ├── components/
│   │   ├── TrackCard.tsx
│   │   ├── ProfileCard.tsx
│   │   ├── OutreachPanel.tsx
│   │   ├── LoadingState.tsx
│   │   └── ErrorBanner.tsx
│   ├── lib/
│   │   ├── api.ts               # HTTP client for calling FastAPI backend
│   │   └── validation.ts        # Zod schemas for client-side form validation
│   ├── __tests__/
│   │   ├── unit/
│   │   │   ├── validation.test.ts
│   │   │   └── components/
│   │   │       ├── ProfileCard.test.tsx
│   │   │       ├── OutreachPanel.test.tsx
│   │   │       └── IntakeForm.test.tsx
│   │   └── properties/
│   │       └── components.property.test.ts
│   └── package.json
└── README.md
```

## Components and Interfaces

### Pages (App Router — Next.js Frontend)

| Route | Component | Description |
|-------|-----------|-------------|
| `/` | `LandingPage` | Track selection — two cards for Speaker and Mentor |
| `/speaker` | `SpeakerIntakePage` | Speaker track intake form |
| `/mentor` | `MentorIntakePage` | Mentor track intake form |
| `/results` | `ResultsPage` | Displays scored profiles and outreach messages |

### Shared UI Components (Frontend)

| Component | Props | Description |
|-----------|-------|-------------|
| `TrackCard` | `title, description, href, icon` | Clickable card on landing page |
| `ProfileCard` | `profile, track, onGenerateMessage` | Displays a single scored profile |
| `OutreachPanel` | `message, onCopy, onRegenerate, onEdit` | Editable outreach message with copy/regenerate |
| `LoadingState` | `stage` | Pipeline progress indicator |
| `ErrorBanner` | `message, onRetry?` | User-friendly error display |

### Frontend API Client

The frontend uses a thin HTTP client module (`frontend/lib/api.ts`) to call the FastAPI backend. This replaces the previous Next.js API route calls with `fetch` calls to the Python backend's base URL (configured via `NEXT_PUBLIC_API_URL` environment variable).

### API Endpoints (FastAPI Backend)

#### `POST /api/scout`

**Request:**
```json
{
  "track": "speaker" | "mentor",
  "intake": { ... }
}
```

**Response:**
```json
{
  "profiles": [ ... ]
}
```

**Errors:** `{ "error": "..." }` with appropriate HTTP status codes.

**Internal flow:**
1. Validate request body with Pydantic models.
2. Call LLM to generate 1-2 search queries from intake data (track-aware prompt).
3. Call SerpAPI for each query.
4. Call LLM to extract structured Profiles from combined raw results.
5. Return deduplicated Profiles.

#### `POST /api/context`

**Request:**
```json
{
  "track": "speaker" | "mentor",
  "intake": { ... },
  "profiles": [ ... ]
}
```

**Response (Speaker Track):**
```json
{
  "results": [ ... ]
}
```

**Response (Mentor Track):**
```json
{
  "results": [ ... ]
}
```

#### `POST /api/outreach`

**Request:**
```json
{
  "track": "speaker" | "mentor",
  "intake": { ... },
  "profile": { ... }
}
```

**Response:**
```json
{
  "message": "..."
}
```

### Agent Modules (Python Backend)

Each agent is a Python module exporting a single async function. They are not classes — just prompt chains.

| Module | Function | Description |
|--------|----------|-------------|
| `backend/agents/scout.py` | `async run_scout(track, intake)` | Constructs queries, calls SerpAPI, extracts Profiles |
| `backend/agents/contextualizer.py` | `async run_contextualizer(track, intake, profiles)` | Scores and analyzes Profiles |
| `backend/agents/outreach.py` | `async run_outreach(track, intake, profile)` | Drafts personalized outreach message |

### Utility Modules (Python Backend)

| Module | Description |
|--------|-------------|
| `backend/clients/serpapi_client.py` | SerpAPI client wrapper — sends queries, returns raw results (uses `httpx`) |
| `backend/clients/llm.py` | LLM client wrapper — sends prompts, parses structured responses (uses `openai` Python SDK) |
| `backend/prompts.py` | Prompt templates for all three agents, parameterized by track |
| `backend/models.py` | Pydantic models for all data types (intake, profile, request/response) |
| `backend/config.py` | Environment variable validation using `pydantic-settings` |

### Frontend Utility Modules

| Module | Description |
|--------|-------------|
| `frontend/lib/api.ts` | HTTP client for calling FastAPI backend endpoints |
| `frontend/lib/validation.ts` | Zod schemas for client-side intake form validation |


## Data Models

Data models are defined in two places:
- **Backend (Python):** Pydantic models in `backend/models.py` — used for API request/response validation, LLM response parsing, and all server-side data handling.
- **Frontend (TypeScript):** Zod schemas in `frontend/lib/validation.ts` — used for client-side form validation only. TypeScript types are inferred from Zod schemas.

The Pydantic models and Zod schemas define the same shapes to ensure consistency across the boundary.

### Pydantic Models (Backend)

```python
from enum import Enum
from pydantic import BaseModel, Field

class Track(str, Enum):
    speaker = "speaker"
    mentor = "mentor"

class TalkType(str, Enum):
    keynote = "keynote"
    workshop = "workshop"
    lightning_talk = "lightning-talk"

class CurrentLevel(str, Enum):
    beginner = "beginner"
    intermediate = "intermediate"
    advanced = "advanced"

class TypeOfHelp(str, Enum):
    career_guidance = "career-guidance"
    technical_deep_dive = "technical-deep-dive"
    project_review = "project-review"
    general_advice = "general-advice"

class SpeakerIntake(BaseModel):
    event_name: str = Field(..., min_length=1)
    topic_or_domain: str = Field(..., min_length=1)
    talk_type: TalkType
    audience_size: int = Field(..., gt=0)
    community_name: str = Field(..., min_length=1)

class MentorIntake(BaseModel):
    student_name: str = Field(..., min_length=1)
    what_to_learn: str = Field(..., min_length=1)
    current_level: CurrentLevel
    type_of_help: TypeOfHelp

class LinkType(str, Enum):
    linkedin = "linkedin"
    website = "website"
    github = "github"
    publication = "publication"
    other = "other"

class ProfileLink(BaseModel):
    type: LinkType
    url: str = Field(..., min_length=1)
    label: str | None = None

class Profile(BaseModel):
    name: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1)
    organization: str = Field(..., min_length=1)
    domain_expertise: list[str] = Field(..., min_length=1)
    links: list[ProfileLink]

class ApproachabilityRating(str, Enum):
    high = "High"
    medium = "Medium"
    low = "Low"

class ScoredSpeakerProfile(Profile):
    match_score: int = Field(..., ge=1, le=100)
    why_great_speaker: str = Field(..., min_length=1)
    suggested_topics: list[str] = Field(..., min_length=1)

class ScoredMentorProfile(Profile):
    match_score: int = Field(..., ge=1, le=100)
    why_great_mentor: str = Field(..., min_length=1)
    discussion_topics: list[str] = Field(..., min_length=1)
    approachability_rating: ApproachabilityRating

# --- Request / Response models ---

class ScoutRequest(BaseModel):
    track: Track
    intake: SpeakerIntake | MentorIntake

class ScoutResponse(BaseModel):
    profiles: list[Profile]

class ContextRequest(BaseModel):
    track: Track
    intake: SpeakerIntake | MentorIntake
    profiles: list[Profile]

class ContextResponse(BaseModel):
    results: list[ScoredSpeakerProfile] | list[ScoredMentorProfile]

class OutreachRequest(BaseModel):
    track: Track
    intake: SpeakerIntake | MentorIntake
    profile: ScoredSpeakerProfile | ScoredMentorProfile

class OutreachResponse(BaseModel):
    message: str

class ErrorResponse(BaseModel):
    error: str
```

### Zod Schemas (Frontend — Client-Side Validation Only)

Zod schemas in `frontend/lib/validation.ts` mirror the intake types above and are used exclusively for client-side form validation. TypeScript types for API responses (Profile, ScoredSpeakerProfile, etc.) are defined as plain TypeScript interfaces in the frontend, matching the Pydantic model shapes.


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Intake validation rejects incomplete submissions and identifies missing fields

*For any* intake form (Speaker or Mentor) and *for any* subset of required fields left empty, the Pydantic validation model (backend) and Zod schema (frontend) should reject the submission and the resulting error should identify exactly the fields that are missing.

**Validates: Requirements 2.3, 3.3**

### Property 2: Scout query construction includes domain and track-specific terms

*For any* valid intake (Speaker or Mentor), the Scout Agent's query construction should produce at least one query string that contains the user-specified domain/topic, and when the track is Speaker the queries should contain at least one speaking-related term (e.g., "speaker", "conference", "keynote", "talk"), and when the track is Mentor the queries should contain at least one mentorship-related term (e.g., "mentor", "teaching", "community").

**Validates: Requirements 4.1, 4.2, 4.3, 4.4**

### Property 3: Extracted profiles conform to the Profile schema

*For any* output returned by the Scout Agent's profile extraction step, every Profile in the array should have a non-empty `name`, non-empty `title`, non-empty `organization`, a non-empty `domain_expertise` list, and a `links` list where each link has a valid `type` and non-empty `url`.

**Validates: Requirements 6.2**

### Property 4: Contextualizer output contains all required fields per track

*For any* Profile processed by the Contextualizer Agent, when the track is Speaker the output should include a `match_score` between 1 and 100, a non-empty `suggested_topics` list, and a non-empty `why_great_speaker` string; when the track is Mentor the output should include a `match_score` between 1 and 100, a non-empty `discussion_topics` list, an `approachability_rating` that is one of "High", "Medium", or "Low", and a non-empty `why_great_mentor` string.

**Validates: Requirements 7.1, 7.2, 7.3, 8.1, 8.2, 8.3, 8.4**

### Property 5: Speaker outreach message contains required event details

*For any* Speaker Track intake and *for any* scored speaker profile, the outreach message generated by the Outreach Agent should contain the `event_name` and `community_name` from the intake data.

**Validates: Requirements 9.2**

### Property 6: Mentor outreach message contains required student details

*For any* Mentor Track intake and *for any* scored mentor profile, the outreach message generated by the Outreach Agent should contain the `student_name` from the intake data and a reference to a 15-minute or micro-mentoring session.

**Validates: Requirements 10.2**

### Property 7: Speaker profile card renders all required information

*For any* scored speaker profile, the rendered ProfileCard component should display the profile's name, title, organization, match score, why-great-speaker explanation, at least one suggested topic, and at least one link.

**Validates: Requirements 11.2**

### Property 8: Mentor profile card renders all required information

*For any* scored mentor profile, the rendered ProfileCard component should display the profile's name, title, organization, match score, why-great-mentor explanation, at least one discussion topic, the approachability rating, and at least one link.

**Validates: Requirements 11.3**

## Error Handling

### Backend Error Handling (FastAPI)

All three endpoints (`/api/scout`, `/api/context`, `/api/outreach`) follow the same error handling pattern using FastAPI exception handlers:

1. **Request validation**: Pydantic model validation runs automatically on request bodies. Invalid requests return `422` with Pydantic's detailed validation errors. A custom exception handler reformats these into `{ "error": "..." }` for consistency.
2. **External service errors (SerpAPI)**: Catch `httpx` network/API errors from SerpAPI. Return `502` with `{ "error": "Search service is temporarily unavailable. Please try again." }`.
3. **External service errors (LLM)**: Catch errors from the OpenAI Python SDK (or Bedrock client). Return `502` with `{ "error": "AI service is temporarily unavailable. Please try again." }`.
4. **Empty results**: If the Scout Agent produces zero valid Profiles, return `200` with `{ "profiles": [] }`. The frontend handles the empty state with a suggestion to broaden search criteria.
5. **Partial extraction failures**: If the LLM fails to extract some profiles, those are silently omitted. Only valid profiles are returned.
6. **Unexpected errors**: Catch-all exception handler returns `500` with `{ "error": "Something went wrong. Please try again." }`. Errors are logged server-side using Python's `logging` module.

### Frontend Error Handling

| Scenario | Behavior |
|----------|----------|
| API returns error response | Display `ErrorBanner` with the error message and a Retry button |
| API returns empty profiles | Display a message suggesting the user broaden their search criteria |
| Outreach generation fails | Display error inline on the `OutreachPanel` with a Retry button |
| Network failure / backend unreachable | Display `ErrorBanner` indicating connectivity issues |

### CORS Configuration

The FastAPI backend configures CORS middleware to allow requests from the Next.js frontend origin (configured via `ALLOWED_ORIGINS` environment variable).

### Environment Variable Validation

On startup, the FastAPI backend validates required environment variables using `pydantic-settings`:

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    serpapi_api_key: str
    openai_api_key: str | None = None
    aws_region: str | None = None
    allowed_origins: list[str] = ["http://localhost:3000"]

    class Config:
        env_file = ".env"
```

Missing required variables cause the application to fail fast at startup with a clear error message.

The Next.js frontend uses a single environment variable:
- `NEXT_PUBLIC_API_URL`: Base URL of the FastAPI backend (e.g., `http://localhost:8000`)

## Testing Strategy

### Unit Tests

#### Backend (Python — pytest)

Unit tests cover specific examples, edge cases, and error conditions. Use **pytest** with **pytest-asyncio** for async test support.

Focus areas:
- **Pydantic model validation**: Test that valid intakes pass and invalid intakes fail with correct error details (specific examples for each field type)
- **Profile extraction parsing**: Test that well-formed and malformed LLM responses are handled correctly
- **Error handling**: Test each error scenario (SerpAPI down, LLM down, empty results, partial failures) using mocked HTTP clients
- **Edge cases**: Empty arrays, missing optional fields, boundary values for match scores (1, 100), extremely long text inputs

#### Frontend (TypeScript — Vitest + React Testing Library)

Focus areas:
- **Zod validation schemas**: Test that valid intakes pass and invalid intakes fail with correct error messages
- **Component rendering**: Test that `ProfileCard`, `OutreachPanel`, and form components render correctly with specific data
- **API client**: Test that the HTTP client correctly calls the FastAPI backend and handles error responses

### Property-Based Tests

#### Backend (Python — Hypothesis)

Property-based tests verify universal properties across randomized inputs. Use **Hypothesis** as the property-based testing library with pytest.

Each property test:
- Runs a minimum of 100 iterations (Hypothesis default `max_examples=100`)
- References its design document property with a tag comment
- Generates random valid inputs using Hypothesis strategies

Backend property test plan:

| Property | Test Description | Generator Strategy |
|----------|-----------------|-------------------|
| Property 1 | Validate Pydantic intake models reject incomplete data | Generate random subsets of required fields to omit from otherwise-valid intakes using `st.fixed_dictionaries` with optional keys |
| Property 2 | Scout query construction includes required terms | Generate random valid intakes for both tracks using `st.builds`, verify query strings |
| Property 3 | Profile schema validation | Generate random Profile-like dicts, verify Pydantic validation catches invalid ones |
| Property 4 | Contextualizer output schema completeness | Generate random profiles and track types, verify output schema via Pydantic |
| Property 5 | Speaker outreach contains event details | Generate random speaker intakes and profiles, verify message content |
| Property 6 | Mentor outreach contains student details | Generate random mentor intakes and profiles, verify message content |

#### Frontend (TypeScript — fast-check + Vitest)

Frontend property tests focus on component rendering properties:

| Property | Test Description | Generator Strategy |
|----------|-----------------|-------------------|
| Property 7 | Speaker ProfileCard renders all fields | Generate random scored speaker profiles with fast-check, render and check for required content |
| Property 8 | Mentor ProfileCard renders all fields | Generate random scored mentor profiles with fast-check, render and check for required content |

### Test Tag Format

Backend property tests (Python):

```python
# Feature: leadforward, Property 1: Intake validation rejects incomplete submissions
# Feature: leadforward, Property 2: Scout query construction includes domain and track-specific terms
# etc.
```

Frontend property tests (TypeScript):

```typescript
// Feature: leadforward, Property 7: Speaker profile card renders all required information
// Feature: leadforward, Property 8: Mentor profile card renders all required information
```

### Test Organization

```
backend/tests/
  unit/
    test_models.py
    test_scout.py
    test_contextualizer.py
    test_outreach.py
  properties/
    test_validation_props.py
    test_scout_props.py
    test_contextualizer_props.py
    test_outreach_props.py

frontend/__tests__/
  unit/
    validation.test.ts
    components/
      ProfileCard.test.tsx
      OutreachPanel.test.tsx
      IntakeForm.test.tsx
  properties/
    components.property.test.ts
```
