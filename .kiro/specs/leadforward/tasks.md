# Implementation Plan: LeadForward

## Overview

Build the LeadForward application with a Python FastAPI backend (three AI agent endpoints) and a Next.js frontend (intake forms, results display, outreach interaction). Implementation proceeds bottom-up: backend data models and config first, then agent modules with clients, then frontend validation and pages, then wiring and integration.

## Tasks

- [x] 1. Set up backend project structure and data models
  - [x] 1.1 Create backend project skeleton with `requirements.txt`, `config.py`, and `main.py`
    - Initialize `backend/requirements.txt` with fastapi, uvicorn, pydantic, pydantic-settings, httpx, openai
    - Create `backend/config.py` with `Settings` class using pydantic-settings for `serpapi_api_key`, `openai_api_key`, `aws_region`, `allowed_origins`
    - Create `backend/main.py` with FastAPI app, CORS middleware, and placeholder endpoint routes
    - _Requirements: 14.1, 14.2_

  - [x] 1.2 Implement all Pydantic data models in `backend/models.py`
    - Define enums: `Track`, `TalkType`, `CurrentLevel`, `TypeOfHelp`, `LinkType`, `ApproachabilityRating`
    - Define models: `SpeakerIntake`, `MentorIntake`, `ProfileLink`, `Profile`, `ScoredSpeakerProfile`, `ScoredMentorProfile`
    - Define request/response models: `ScoutRequest`, `ScoutResponse`, `ContextRequest`, `ContextResponse`, `OutreachRequest`, `OutreachResponse`, `ErrorResponse`
    - _Requirements: 2.1, 3.1, 6.2, 7.1, 7.2, 7.3, 8.1, 8.2, 8.3, 8.4_

  - [ ]* 1.3 Write property test for intake validation (Property 1)
    - **Property 1: Intake validation rejects incomplete submissions and identifies missing fields**
    - Generate random subsets of required fields to omit from otherwise-valid intakes using Hypothesis `st.fixed_dictionaries`
    - Verify Pydantic rejects incomplete data and error identifies exactly the missing fields
    - **Validates: Requirements 2.3, 3.3**

  - [ ]* 1.4 Write property test for Profile schema validation (Property 3)
    - **Property 3: Extracted profiles conform to the Profile schema**
    - Generate random Profile-like dicts with Hypothesis, verify Pydantic validation catches invalid ones (empty name, empty title, empty organization, empty domain_expertise, invalid link types)
    - **Validates: Requirements 6.2**

  - [ ]* 1.5 Write unit tests for Pydantic models
    - Test valid and invalid intakes for both tracks with specific examples
    - Test boundary values for `match_score` (1, 100, 0, 101)
    - Test enum validation for `TalkType`, `CurrentLevel`, `TypeOfHelp`, `ApproachabilityRating`
    - _Requirements: 2.1, 2.3, 3.1, 3.3_

- [x] 2. Implement backend clients (LLM and SerpAPI)
  - [x] 2.1 Implement LLM client in `backend/clients/llm.py`
    - Create async function that sends prompts to OpenAI API using the `openai` Python SDK
    - Accept a prompt string and return parsed JSON response
    - Handle API errors and raise descriptive exceptions
    - _Requirements: 6.1, 14.1_

  - [x] 2.2 Implement SerpAPI client in `backend/clients/serpapi_client.py`
    - Create async function that sends search queries to SerpAPI using `httpx`
    - Return raw search results as a list of dicts
    - Handle network errors and API errors, raise descriptive exceptions
    - _Requirements: 5.1, 5.2_

- [x] 3. Implement Scout Agent
  - [x] 3.1 Create prompt templates for Scout Agent in `backend/prompts.py`
    - Define query construction prompt template parameterized by track and intake data
    - Define profile extraction prompt template
    - Speaker track prompts include speaking/conference terms; Mentor track prompts include mentorship/teaching terms
    - _Requirements: 4.1, 4.2, 4.3, 4.4_

  - [x] 3.2 Implement `run_scout` async function in `backend/agents/scout.py`
    - Construct search queries via LLM using the query construction prompt
    - Call SerpAPI for each query
    - Extract structured Profiles from raw results via LLM using the extraction prompt
    - Deduplicate profiles by name
    - Handle SerpAPI errors (return descriptive error), empty results (return empty list), and partial LLM extraction failures (omit invalid profiles)
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 5.1, 5.2, 5.3, 6.1, 6.2, 6.3_

  - [ ]* 3.3 Write property test for Scout query construction (Property 2)
    - **Property 2: Scout query construction includes domain and track-specific terms**
    - Generate random valid intakes for both tracks using Hypothesis `st.builds`
    - Mock the LLM to return queries that include the domain, then verify queries contain track-specific terms
    - **Validates: Requirements 4.1, 4.2, 4.3, 4.4**

  - [ ]* 3.4 Write unit tests for Scout Agent
    - Test query construction with mocked LLM for both tracks
    - Test profile extraction with mocked LLM (valid, malformed, empty responses)
    - Test SerpAPI error handling with mocked httpx client
    - Test empty results scenario
    - _Requirements: 4.1, 5.2, 5.3, 6.2, 6.3_

- [x] 4. Checkpoint — Verify backend models and Scout Agent
  - Ensure all tests pass, ask the user if questions arise.

- [x] 5. Implement Contextualizer Agent
  - [x] 5.1 Add Contextualizer prompt templates to `backend/prompts.py`
    - Define Speaker track analysis prompt (match score, suggested topics, why-great-speaker)
    - Define Mentor track analysis prompt (match score, discussion topics, approachability rating, why-great-mentor)
    - _Requirements: 7.1, 7.2, 7.3, 8.1, 8.2, 8.3, 8.4_

  - [x] 5.2 Implement `run_contextualizer` async function in `backend/agents/contextualizer.py`
    - Accept track, intake, and profiles
    - Call LLM with track-appropriate prompt to score and analyze each profile
    - Return list of `ScoredSpeakerProfile` or `ScoredMentorProfile` depending on track
    - Handle LLM errors
    - _Requirements: 7.1, 7.2, 7.3, 8.1, 8.2, 8.3, 8.4, 14.1_

  - [ ]* 5.3 Write property test for Contextualizer output schema (Property 4)
    - **Property 4: Contextualizer output contains all required fields per track**
    - Generate random profiles and track types with Hypothesis
    - Verify output conforms to `ScoredSpeakerProfile` or `ScoredMentorProfile` schema via Pydantic
    - **Validates: Requirements 7.1, 7.2, 7.3, 8.1, 8.2, 8.3, 8.4**

  - [ ]* 5.4 Write unit tests for Contextualizer Agent
    - Test Speaker track analysis with mocked LLM
    - Test Mentor track analysis with mocked LLM
    - Test LLM error handling
    - _Requirements: 7.1, 8.1_

- [x] 6. Implement Outreach Agent
  - [x] 6.1 Add Outreach prompt templates to `backend/prompts.py`
    - Define Speaker invitation prompt (formal, professional, includes event_name, community_name, talk_type, personalized reason)
    - Define Mentor intro message prompt (warm, zero-pressure, includes student_name, learning goals, micro-mentoring suggestion)
    - _Requirements: 9.1, 9.2, 9.3, 10.1, 10.2, 10.3_

  - [x] 6.2 Implement `run_outreach` async function in `backend/agents/outreach.py`
    - Accept track, intake, and scored profile
    - Call LLM with track-appropriate prompt
    - Return generated message string
    - Handle LLM errors
    - _Requirements: 9.1, 9.2, 9.3, 10.1, 10.2, 10.3, 14.3_

  - [ ]* 6.3 Write property test for Speaker outreach content (Property 5)
    - **Property 5: Speaker outreach message contains required event details**
    - Generate random speaker intakes and scored profiles with Hypothesis
    - Mock LLM to return a message containing intake fields, verify `event_name` and `community_name` appear in message
    - **Validates: Requirements 9.2**

  - [ ]* 6.4 Write property test for Mentor outreach content (Property 6)
    - **Property 6: Mentor outreach message contains required student details**
    - Generate random mentor intakes and scored profiles with Hypothesis
    - Mock LLM to return a message containing intake fields, verify `student_name` and micro-mentoring reference appear in message
    - **Validates: Requirements 10.2**

  - [ ]* 6.5 Write unit tests for Outreach Agent
    - Test Speaker invitation generation with mocked LLM
    - Test Mentor intro message generation with mocked LLM
    - Test error handling during message generation
    - _Requirements: 9.1, 10.1, 14.3_

- [x] 7. Wire up FastAPI endpoints and error handling
  - [x] 7.1 Implement `POST /api/scout` endpoint in `backend/main.py`
    - Parse `ScoutRequest`, call `run_scout`, return `ScoutResponse`
    - Handle validation errors (422), SerpAPI errors (502), LLM errors (502), unexpected errors (500)
    - _Requirements: 2.2, 3.2, 5.2, 13.1, 14.1, 14.2_

  - [x] 7.2 Implement `POST /api/context` endpoint in `backend/main.py`
    - Parse `ContextRequest`, call `run_contextualizer`, return `ContextResponse`
    - Handle validation errors, LLM errors, unexpected errors
    - _Requirements: 13.1, 14.1_

  - [x] 7.3 Implement `POST /api/outreach` endpoint in `backend/main.py`
    - Parse `OutreachRequest`, call `run_outreach`, return `OutreachResponse`
    - Handle validation errors, LLM errors, unexpected errors
    - _Requirements: 13.2, 14.1, 14.3_

  - [x] 7.4 Add global exception handlers and custom 422 error formatter
    - Reformat Pydantic validation errors into `{ "error": "..." }` format
    - Add catch-all handler returning 500 with generic error message
    - Configure logging for server-side error tracking
    - _Requirements: 14.1, 14.2_

- [x] 8. Checkpoint — Verify complete backend
  - Ensure all tests pass, ask the user if questions arise.

- [x] 9. Set up frontend project and validation
  - [x] 9.1 Initialize Next.js frontend with Tailwind CSS and create project skeleton
    - Set up `frontend/` with Next.js App Router, Tailwind CSS, and required dependencies
    - Create `frontend/lib/api.ts` HTTP client module for calling FastAPI backend (uses `NEXT_PUBLIC_API_URL`)
    - _Requirements: 13.1_

  - [x] 9.2 Implement Zod validation schemas in `frontend/lib/validation.ts`
    - Define `speakerIntakeSchema` and `mentorIntakeSchema` mirroring Pydantic models
    - Define TypeScript interfaces for `Profile`, `ScoredSpeakerProfile`, `ScoredMentorProfile`, and API responses
    - _Requirements: 2.1, 2.3, 3.1, 3.3_

  - [ ]* 9.3 Write unit tests for Zod validation schemas
    - Test valid and invalid intakes for both tracks
    - Test that error messages identify missing fields
    - _Requirements: 2.3, 3.3_

- [x] 10. Implement frontend pages and components
  - [x] 10.1 Implement Landing Page (`frontend/app/page.tsx`) with `TrackCard` component
    - Display two track cards: Speaker Track and Mentor Track
    - Each card navigates to the respective intake form page
    - _Requirements: 1.1, 1.2, 1.3_

  - [x] 10.2 Implement Speaker Intake Form page (`frontend/app/speaker/page.tsx`)
    - Render form with fields: event name, topic/domain, talk type (select), audience size, community name
    - Validate with Zod schema on submit; display validation errors for missing fields
    - On valid submit, call `/api/scout` via API client and navigate to results page
    - _Requirements: 2.1, 2.2, 2.3_

  - [x] 10.3 Implement Mentor Intake Form page (`frontend/app/mentor/page.tsx`)
    - Render form with fields: student name, what to learn, current level (select), type of help (select)
    - Validate with Zod schema on submit; display validation errors for missing fields
    - On valid submit, call `/api/scout` via API client and navigate to results page
    - _Requirements: 3.1, 3.2, 3.3_

  - [x] 10.4 Implement `ProfileCard` component (`frontend/components/ProfileCard.tsx`)
    - Accept a scored profile and track type
    - Speaker track: display name, title, organization, match score, why-great-speaker, suggested topics, links
    - Mentor track: display name, title, organization, match score, why-great-mentor, discussion topics, approachability rating, links
    - Include "Generate Message" button that triggers `onGenerateMessage` callback
    - _Requirements: 11.2, 11.3_

  - [x] 10.5 Implement `OutreachPanel` component (`frontend/components/OutreachPanel.tsx`)
    - Display generated outreach message in an editable text area
    - Provide Copy button (copies to clipboard), Regenerate button, and inline error display
    - _Requirements: 12.1, 12.2, 12.3_

  - [x] 10.6 Implement `LoadingState` and `ErrorBanner` components
    - `LoadingState`: display pipeline progress indicator with stage label
    - `ErrorBanner`: display error message with optional Retry button
    - _Requirements: 11.4, 14.1, 14.2, 14.3_

  - [x] 10.7 Implement Results Page (`frontend/app/results/page.tsx`)
    - Orchestrate Scout → Contextualizer pipeline: call `/api/scout`, then `/api/context`
    - Display loading state during pipeline execution
    - Render list of `ProfileCard` components with scored profiles
    - Handle empty results (suggest broadening search), API errors (show `ErrorBanner`)
    - On "Generate Message" click, call `/api/outreach` and display `OutreachPanel` for that profile
    - _Requirements: 11.1, 11.2, 11.3, 11.4, 12.1, 12.2, 12.3, 13.1, 13.2, 14.1, 14.2, 14.3_

  - [ ]* 10.8 Write property test for Speaker ProfileCard rendering (Property 7)
    - **Property 7: Speaker profile card renders all required information**
    - Generate random scored speaker profiles with fast-check
    - Render `ProfileCard` with React Testing Library and verify name, title, organization, match score, why-great-speaker, at least one suggested topic, and at least one link are present
    - **Validates: Requirements 11.2**

  - [ ]* 10.9 Write property test for Mentor ProfileCard rendering (Property 8)
    - **Property 8: Mentor profile card renders all required information**
    - Generate random scored mentor profiles with fast-check
    - Render `ProfileCard` with React Testing Library and verify name, title, organization, match score, why-great-mentor, at least one discussion topic, approachability rating, and at least one link are present
    - **Validates: Requirements 11.3**

  - [ ]* 10.10 Write unit tests for frontend components
    - Test `OutreachPanel` copy, edit, and regenerate interactions
    - Test intake form validation error display for both tracks
    - _Requirements: 12.1, 12.2, 12.3, 2.3, 3.3_

- [x] 11. Final checkpoint — Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- Property tests validate universal correctness properties from the design document
- Unit tests validate specific examples and edge cases
- Backend uses Python (FastAPI, pytest, Hypothesis); frontend uses TypeScript (Next.js, Vitest, fast-check, React Testing Library)
