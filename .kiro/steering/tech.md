# Tech Stack

## Backend (Python)
- **Framework**: FastAPI with async endpoints
- **Validation**: Pydantic v2 models (`BaseModel`, `model_validate`, `model_dump`) and pydantic-settings for config
- **HTTP Client**: httpx (async) for external API calls (SerpAPI)
- **LLM Client**: OpenAI Python SDK (`AsyncOpenAI`) — default model `gpt-4o-mini` with JSON response format
- **Server**: uvicorn

## Frontend (TypeScript)
- **Framework**: Next.js 15 (App Router)
- **UI**: React 19, Tailwind CSS v4
- **Validation**: Zod schemas for form input validation
- **Language**: TypeScript with strict mode enabled
- **Path aliases**: `@/*` maps to project root

## Testing
- **Backend**: pytest + pytest-asyncio for async tests, hypothesis for property-based testing
- **Frontend**: Vitest + React Testing Library + jsdom, fast-check for property-based testing
- **Mocking**: `unittest.mock.AsyncMock` with `patch` for backend; standard vitest mocks for frontend

## Common Commands

### Backend
```bash
# Install dependencies
pip install -r backend/requirements.txt

# Run tests
pytest backend/tests/ -v

# Run dev server
uvicorn backend.main:app --reload
```

### Frontend
```bash
# Install dependencies
npm install --prefix frontend

# Run tests (single run, no watch)
npm test --prefix frontend

# Run dev server
npm run dev --prefix frontend

# Lint
npm run lint --prefix frontend

# Build
npm run build --prefix frontend
```

## Configuration
- Backend reads env vars from `.env` file: `SERPAPI_API_KEY` (required), `OPENAI_API_KEY`, `AWS_REGION`, `ALLOWED_ORIGINS`
- Frontend uses `NEXT_PUBLIC_API_URL` (defaults to `http://localhost:8000`)
- Backend CORS allows `http://localhost:3000` by default
