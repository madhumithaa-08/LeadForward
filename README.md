# 🌸 LeadForward

> Connecting talent with India's women tech leaders — AI-powered speaker and mentor discovery.

LeadForward is a full-stack web application that helps event organizers find Indian women tech speakers and helps students find Indian women tech mentors, powered by a three-stage AI pipeline.

---

## Features

- **Speaker Track** — Find Indian women tech leaders to speak at your event
- **Mentor Track** — Find Indian women tech mentors to guide your learning
- **State-level filtering** — Filter by any of India's 28 states + 8 UTs
- **AI-powered matching** — 3-stage pipeline: Scout → Contextualizer → Outreach
- **Personalized outreach** — Auto-generated messages ready to send

## Tech Stack

| Layer | Tech |
|---|---|
| Backend | Python, FastAPI, uvicorn |
| LLM | OpenAI-compatible SDK (Groq / Gemini) |
| Search | SerpAPI |
| Frontend | Next.js 15, React 19, Tailwind CSS v4 |
| Validation | Pydantic v2 (backend), Zod (frontend) |

## Getting Started

### Prerequisites
- Python 3.11+
- Node.js 18+
- [SerpAPI key](https://serpapi.com) (free tier: 100 searches/month)
- [Groq key](https://console.groq.com) (free) or any OpenAI-compatible provider

### Backend

```bash
pip install -r backend/requirements.txt
```

Create `backend/.env`:
```env
SERPAPI_API_KEY=your_serpapi_key
OPENAI_API_KEY=your_groq_or_gemini_key
LLM_BASE_URL=https://api.groq.com/openai/v1
LLM_MODEL=llama-3.3-70b-versatile
```

```bash
uvicorn main:app --reload  # run from backend/
```

### Frontend

```bash
npm install --prefix frontend
npm run dev --prefix frontend
```

Open [http://localhost:3000](http://localhost:3000)

## How It Works

1. **Scout Agent** — Generates India-focused search queries via LLM, fetches results from SerpAPI, extracts structured profiles
2. **Contextualizer Agent** — Scores each profile against your intake criteria (match score, suggested topics, why they're a great fit)
3. **Outreach Agent** — Drafts a personalized message (formal speaker invite or warm mentor intro)

## Project Structure

```
├── backend/
│   ├── main.py              # FastAPI app
│   ├── models.py            # Pydantic models
│   ├── prompts.py           # LLM prompt templates
│   ├── agents/              # Scout, Contextualizer, Outreach
│   └── clients/             # LLM + SerpAPI clients
└── frontend/
    ├── app/                 # Next.js pages
    ├── components/          # UI components
    └── lib/                 # API client + Zod schemas
```

---

Built with ❤️ for India's women in tech community
