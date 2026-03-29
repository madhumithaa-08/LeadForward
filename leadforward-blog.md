# LeadForward: How I Built an AI-Powered Platform to Discover India's Women Tech Leaders

**Tags:** `generative-ai` `community` `open-source` `python` `nextjs` `india`

---

## The Problem I Wanted to Solve

India has an incredible pool of women in tech — engineers, researchers, founders, and educators doing groundbreaking work. Yet when event organizers look for speakers or students look for mentors, they often end up reaching out to the same handful of well-known names.

The discovery problem is real. There's no single place to find Indian women tech leaders filtered by domain, location, or relevance to your specific need.

That's what LeadForward is built to fix.

---

## What is LeadForward?

**LeadForward** is a web application that connects talent with India's women tech leaders through two tracks:

- **Speaker Track** — Event organizers fill out a form (event name, topic, audience size, community) and get AI-matched speaker recommendations with suggested talk topics and a ready-to-send outreach message.
- **Mentor Track** — Students fill out a form (learning goals, current level, type of help needed) and get matched with mentors, complete with discussion topics and a warm intro message.

The app is fully India-focused, with an optional state-level filter covering all 28 states and 8 Union Territories — so you can find a speaker in Karnataka or a mentor in Delhi with the same ease.

---

## The Three-Stage AI Pipeline

The core of LeadForward is a three-stage agentic pipeline that runs on every search:

### Stage 1 — Scout Agent
The Scout Agent takes your intake form data and:
1. Calls an LLM to generate 3–4 targeted search queries (e.g. *"Indian women AI researchers Bangalore tech conference speaker"*)
2. Runs those queries through SerpAPI to fetch real web results
3. Calls the LLM again to extract structured profiles (name, title, organization, expertise, links) from the raw search results

### Stage 2 — Contextualizer Agent
The Contextualizer Agent takes the discovered profiles and scores each one against your specific intake criteria:
- Produces a **match score** (1–100)
- Generates **suggested talk topics** (for speakers) or **discussion topics** (for mentors)
- Writes a brief explanation of why each person is a strong match

### Stage 3 — Outreach Agent
Once you pick a profile, the Outreach Agent drafts a personalized message:
- A **formal speaker invitation** for the Speaker track
- A **warm, zero-pressure intro message** for the Mentor track

All three stages are async, chained, and isolated — each agent only knows what it needs to know.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI, uvicorn |
| LLM Client | OpenAI-compatible SDK (Groq / Gemini) |
| Search | SerpAPI |
| Validation | Pydantic v2, pydantic-settings |
| Frontend | Next.js 15 (App Router), React 19 |
| Styling | Tailwind CSS v4 |
| Form Validation | Zod |
| Testing | pytest, pytest-asyncio, Vitest, React Testing Library |

The LLM layer is provider-agnostic — it uses the OpenAI SDK with a configurable `base_url`, so you can swap between OpenAI, Groq, or Google Gemini just by changing two environment variables.

---

## Architecture Highlights

### Backend Structure
```
backend/
├── main.py              # FastAPI app, CORS, exception handlers
├── config.py            # pydantic-settings for env vars
├── models.py            # All Pydantic models centralized
├── prompts.py           # All LLM prompt templates centralized
├── agents/
│   ├── scout.py         # Stage 1: search + extract
│   ├── contextualizer.py # Stage 2: score + analyze
│   └── outreach.py      # Stage 3: draft message
└── clients/
    ├── llm.py           # Async LLM wrapper
    └── serpapi_client.py # Async SerpAPI wrapper
```

### Frontend Structure
```
frontend/
├── app/
│   ├── page.tsx         # Landing page
│   ├── speaker/page.tsx # Speaker intake form
│   ├── mentor/page.tsx  # Mentor intake form
│   └── results/page.tsx # Scored profiles + outreach
├── components/          # ProfileCard, OutreachPanel, etc.
└── lib/
    ├── api.ts           # API client functions
    └── validation.ts    # Zod schemas + TypeScript interfaces
```

Data flows between pages via `sessionStorage` — no database, no auth, no complexity. Just a clean pipeline from form → results → outreach.

---

## India-First Design Decisions

A few intentional choices that make LeadForward India-specific:

1. **State-level filtering** — All 28 states + 8 UTs as an optional dropdown on both forms. Useful for local events or students wanting a mentor in their city.

2. **India-biased prompts** — The LLM prompts explicitly instruct the model to generate India-focused search queries and prioritize profiles of women based in India or of Indian origin.

3. **India-relevant communities** — The search queries reference communities like GDG India, WTM India, SheThePeople, and Indian tech conferences.

4. **Branding** — The landing page copy, color palette, and messaging are all built around the India context.

---

## Challenges and Learnings

**Token limits on free LLM tiers** — The biggest technical challenge was fitting the SerpAPI results into the LLM's context window. The fix was trimming each result to only `title`, `link`, and a truncated `snippet` before sending to the extraction prompt.

**Provider-agnostic LLM setup** — I wanted the app to work without requiring a paid OpenAI account. By using the OpenAI SDK's `base_url` parameter, I made it trivial to switch to Groq (free tier, fast) or Google Gemini.

**Form submission in Next.js App Router** — Native HTML form submission bypasses React's event handlers if the component hasn't hydrated yet. Switching to fully controlled state with an `onClick` handler on the button solved this cleanly.

**Prompt engineering for India focus** — Generic "women in tech" queries return mostly US/UK results. Adding explicit India location context and referencing Indian tech communities dramatically improved result relevance.

---

## What's Next

- **LinkedIn integration** — Auto-populate profile data from LinkedIn URLs
- **Saved searches** — Let users bookmark profiles across sessions
- **Community submissions** — Allow women in tech to self-submit their profiles
- **Expanded regions** — While India-first, the architecture supports adding other regions easily

---

## Try It Yourself

The full source code is open and the setup is straightforward:

```bash
# Backend
pip install -r backend/requirements.txt
# Add SERPAPI_API_KEY and OPENAI_API_KEY (or Groq key) to backend/.env
uvicorn main:app --reload  # run from backend/

# Frontend
npm install --prefix frontend
npm run dev --prefix frontend
```

You'll need:
- A free [SerpAPI](https://serpapi.com) key (100 searches/month free)
- A free [Groq](https://console.groq.com) key (or any OpenAI-compatible provider)

---

## Final Thoughts

LeadForward started as a simple idea — what if finding an Indian woman tech speaker was as easy as filling out a form? The three-stage AI pipeline turned out to be a natural fit for this problem: search broadly, score precisely, communicate personally.

The India focus isn't a limitation — it's a feature. There are thousands of incredible women in tech across this country who deserve more visibility. LeadForward is one small step toward making that happen.

If you build something with it or have ideas to improve it, I'd love to hear from you.

---

*Built with FastAPI, Next.js, Groq, and SerpAPI · India-focused · Open source*
