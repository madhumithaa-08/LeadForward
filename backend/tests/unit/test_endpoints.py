"""Unit tests for FastAPI endpoints in main.py (Tasks 7.1–7.4)."""

from unittest.mock import AsyncMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

from main import app
from clients.llm import LLMError
from clients.serpapi_client import SerpAPIError
from models import Profile, ProfileLink, LinkType


SPEAKER_INTAKE = {
    "event_name": "PyCon",
    "topic_or_domain": "AI",
    "talk_type": "keynote",
    "audience_size": 500,
    "community_name": "Python Community",
}

MENTOR_INTAKE = {
    "student_name": "Jane",
    "what_to_learn": "Machine Learning",
    "current_level": "beginner",
    "type_of_help": "career-guidance",
}

VALID_PROFILE_DICT = {
    "name": "Alice Johnson",
    "title": "Senior Engineer",
    "organization": "TechCorp",
    "domain_expertise": ["AI", "ML"],
    "links": [{"type": "linkedin", "url": "https://linkedin.com/in/alice"}],
}

SCORED_SPEAKER_PROFILE_DICT = {
    **VALID_PROFILE_DICT,
    "match_score": 85,
    "why_great_speaker": "Expert in AI with keynote experience",
    "suggested_topics": ["AI Ethics", "ML in Production"],
}

SCORED_MENTOR_PROFILE_DICT = {
    **VALID_PROFILE_DICT,
    "match_score": 90,
    "why_great_mentor": "Active mentor in the community",
    "discussion_topics": ["Career paths", "ML basics"],
    "approachability_rating": "High",
}


@pytest.fixture
def profile_obj():
    return Profile(
        name="Alice Johnson",
        title="Senior Engineer",
        organization="TechCorp",
        domain_expertise=["AI", "ML"],
        links=[ProfileLink(type=LinkType.linkedin, url="https://linkedin.com/in/alice")],
    )


# --- POST /api/scout (Task 7.1) ---


@pytest.mark.asyncio
async def test_scout_endpoint_speaker_happy_path(profile_obj):
    """Scout endpoint returns profiles for a valid speaker request."""
    with patch("main.run_scout", new_callable=AsyncMock) as mock_scout:
        mock_scout.return_value = [profile_obj]
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.post(
                "/api/scout",
                json={"track": "speaker", "intake": SPEAKER_INTAKE},
            )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["profiles"]) == 1
    assert data["profiles"][0]["name"] == "Alice Johnson"


@pytest.mark.asyncio
async def test_scout_endpoint_mentor_happy_path(profile_obj):
    """Scout endpoint returns profiles for a valid mentor request."""
    with patch("main.run_scout", new_callable=AsyncMock) as mock_scout:
        mock_scout.return_value = [profile_obj]
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.post(
                "/api/scout",
                json={"track": "mentor", "intake": MENTOR_INTAKE},
            )
    assert resp.status_code == 200
    assert len(resp.json()["profiles"]) == 1


@pytest.mark.asyncio
async def test_scout_endpoint_serpapi_error_returns_502():
    """Scout endpoint returns 502 when SerpAPI fails."""
    with patch("main.run_scout", new_callable=AsyncMock) as mock_scout:
        mock_scout.side_effect = SerpAPIError("Search service down")
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.post(
                "/api/scout",
                json={"track": "speaker", "intake": SPEAKER_INTAKE},
            )
    assert resp.status_code == 502
    assert "Search service" in resp.json()["error"]


@pytest.mark.asyncio
async def test_scout_endpoint_llm_error_returns_502():
    """Scout endpoint returns 502 when LLM fails."""
    with patch("main.run_scout", new_callable=AsyncMock) as mock_scout:
        mock_scout.side_effect = LLMError("LLM down")
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.post(
                "/api/scout",
                json={"track": "speaker", "intake": SPEAKER_INTAKE},
            )
    assert resp.status_code == 502
    assert "AI service" in resp.json()["error"]


@pytest.mark.asyncio
async def test_scout_endpoint_validation_error_returns_422():
    """Scout endpoint returns 422 for invalid request body."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        resp = await client.post(
            "/api/scout",
            json={"track": "speaker", "intake": {}},
        )
    assert resp.status_code == 422
    assert "error" in resp.json()


@pytest.mark.asyncio
async def test_scout_endpoint_missing_body_returns_422():
    """Scout endpoint returns 422 when body is missing fields."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        resp = await client.post("/api/scout", json={})
    assert resp.status_code == 422
    assert "error" in resp.json()


# --- POST /api/context (Task 7.2) ---


@pytest.mark.asyncio
async def test_context_endpoint_speaker_happy_path():
    """Context endpoint returns scored speaker profiles."""
    from models import ScoredSpeakerProfile, ProfileLink, LinkType

    scored = ScoredSpeakerProfile(
        name="Alice Johnson",
        title="Senior Engineer",
        organization="TechCorp",
        domain_expertise=["AI"],
        links=[ProfileLink(type=LinkType.linkedin, url="https://linkedin.com/in/alice")],
        match_score=85,
        why_great_speaker="Expert in AI",
        suggested_topics=["AI Ethics"],
    )
    with patch("main.run_contextualizer", new_callable=AsyncMock) as mock_ctx:
        mock_ctx.return_value = [scored]
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.post(
                "/api/context",
                json={
                    "track": "speaker",
                    "intake": SPEAKER_INTAKE,
                    "profiles": [VALID_PROFILE_DICT],
                },
            )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["results"]) == 1
    assert data["results"][0]["match_score"] == 85


@pytest.mark.asyncio
async def test_context_endpoint_mentor_happy_path():
    """Context endpoint returns scored mentor profiles."""
    from models import ScoredMentorProfile, ProfileLink, LinkType, ApproachabilityRating

    scored = ScoredMentorProfile(
        name="Alice Johnson",
        title="Senior Engineer",
        organization="TechCorp",
        domain_expertise=["AI"],
        links=[ProfileLink(type=LinkType.linkedin, url="https://linkedin.com/in/alice")],
        match_score=90,
        why_great_mentor="Active mentor",
        discussion_topics=["Career paths"],
        approachability_rating=ApproachabilityRating.high,
    )
    with patch("main.run_contextualizer", new_callable=AsyncMock) as mock_ctx:
        mock_ctx.return_value = [scored]
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.post(
                "/api/context",
                json={
                    "track": "mentor",
                    "intake": MENTOR_INTAKE,
                    "profiles": [VALID_PROFILE_DICT],
                },
            )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["results"]) == 1
    assert data["results"][0]["approachability_rating"] == "High"


@pytest.mark.asyncio
async def test_context_endpoint_llm_error_returns_502():
    """Context endpoint returns 502 when LLM fails."""
    with patch("main.run_contextualizer", new_callable=AsyncMock) as mock_ctx:
        mock_ctx.side_effect = LLMError("LLM down")
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.post(
                "/api/context",
                json={
                    "track": "speaker",
                    "intake": SPEAKER_INTAKE,
                    "profiles": [VALID_PROFILE_DICT],
                },
            )
    assert resp.status_code == 502
    assert "AI service" in resp.json()["error"]


@pytest.mark.asyncio
async def test_context_endpoint_validation_error_returns_422():
    """Context endpoint returns 422 for invalid request."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        resp = await client.post("/api/context", json={"track": "speaker"})
    assert resp.status_code == 422
    assert "error" in resp.json()


# --- POST /api/outreach (Task 7.3) ---


@pytest.mark.asyncio
async def test_outreach_endpoint_speaker_happy_path():
    """Outreach endpoint returns a message for speaker track."""
    with patch("main.run_outreach", new_callable=AsyncMock) as mock_out:
        mock_out.return_value = "Dear Alice, we'd love to invite you..."
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.post(
                "/api/outreach",
                json={
                    "track": "speaker",
                    "intake": SPEAKER_INTAKE,
                    "profile": SCORED_SPEAKER_PROFILE_DICT,
                },
            )
    assert resp.status_code == 200
    assert "Dear Alice" in resp.json()["message"]


@pytest.mark.asyncio
async def test_outreach_endpoint_mentor_happy_path():
    """Outreach endpoint returns a message for mentor track."""
    with patch("main.run_outreach", new_callable=AsyncMock) as mock_out:
        mock_out.return_value = "Hi Alice, I'm Jane and I'd love to learn..."
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.post(
                "/api/outreach",
                json={
                    "track": "mentor",
                    "intake": MENTOR_INTAKE,
                    "profile": SCORED_MENTOR_PROFILE_DICT,
                },
            )
    assert resp.status_code == 200
    assert "Jane" in resp.json()["message"]


@pytest.mark.asyncio
async def test_outreach_endpoint_llm_error_returns_502():
    """Outreach endpoint returns 502 when LLM fails."""
    with patch("main.run_outreach", new_callable=AsyncMock) as mock_out:
        mock_out.side_effect = LLMError("LLM down")
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.post(
                "/api/outreach",
                json={
                    "track": "speaker",
                    "intake": SPEAKER_INTAKE,
                    "profile": SCORED_SPEAKER_PROFILE_DICT,
                },
            )
    assert resp.status_code == 502
    assert "AI service" in resp.json()["error"]


@pytest.mark.asyncio
async def test_outreach_endpoint_validation_error_returns_422():
    """Outreach endpoint returns 422 for invalid request."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        resp = await client.post("/api/outreach", json={})
    assert resp.status_code == 422
    assert "error" in resp.json()


# --- Global exception handlers (Task 7.4) ---


@pytest.mark.asyncio
async def test_unexpected_error_returns_500():
    """Unexpected errors are caught by the global handler and return 500."""
    with patch("main.run_scout", new_callable=AsyncMock) as mock_scout:
        mock_scout.side_effect = RuntimeError("Something unexpected")
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            resp = await client.post(
                "/api/scout",
                json={"track": "speaker", "intake": SPEAKER_INTAKE},
            )
    assert resp.status_code == 500
    assert resp.json()["error"] == "Something went wrong. Please try again."


@pytest.mark.asyncio
async def test_validation_error_format():
    """Validation errors are formatted as {error: '...'} not Pydantic's default."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        resp = await client.post(
            "/api/scout",
            json={"track": "speaker", "intake": {"event_name": "PyCon"}},
        )
    assert resp.status_code == 422
    body = resp.json()
    # Should be our custom format, not FastAPI's default "detail" array
    assert "error" in body
    assert "detail" not in body
