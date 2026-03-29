"""Unit tests for the Contextualizer Agent."""

from unittest.mock import AsyncMock, patch

import pytest

from agents.contextualizer import run_contextualizer
from clients.llm import LLMError
from models import Profile, ProfileLink, LinkType


PROFILE_1 = Profile(
    name="Alice Johnson",
    title="Senior Engineer",
    organization="TechCorp",
    domain_expertise=["AI", "ML"],
    links=[ProfileLink(type=LinkType.linkedin, url="https://linkedin.com/in/alice")],
)

PROFILE_2 = Profile(
    name="Bob Smith",
    title="CTO",
    organization="StartupInc",
    domain_expertise=["Cloud"],
    links=[ProfileLink(type=LinkType.website, url="https://bob.dev")],
)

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

VALID_SCORED_SPEAKER = {
    "name": "Alice Johnson",
    "title": "Senior Engineer",
    "organization": "TechCorp",
    "domain_expertise": ["AI", "ML"],
    "links": [{"type": "linkedin", "url": "https://linkedin.com/in/alice"}],
    "match_score": 85,
    "suggested_topics": ["AI Ethics", "ML in Production"],
    "why_great_speaker": "Deep expertise in AI with conference experience.",
}

VALID_SCORED_MENTOR = {
    "name": "Alice Johnson",
    "title": "Senior Engineer",
    "organization": "TechCorp",
    "domain_expertise": ["AI", "ML"],
    "links": [{"type": "linkedin", "url": "https://linkedin.com/in/alice"}],
    "match_score": 80,
    "discussion_topics": ["ML Basics", "Career Paths"],
    "approachability_rating": "High",
    "why_great_mentor": "Active mentor with community involvement.",
}


@pytest.mark.asyncio
async def test_run_contextualizer_speaker_track_happy_path():
    """Returns validated ScoredSpeakerProfile objects for speaker track."""
    with patch("agents.contextualizer.call_llm", new_callable=AsyncMock) as mock_llm:
        mock_llm.return_value = {"results": [VALID_SCORED_SPEAKER]}

        result = await run_contextualizer("speaker", SPEAKER_INTAKE, [PROFILE_1])

    assert len(result) == 1
    assert result[0].name == "Alice Johnson"
    assert result[0].match_score == 85
    assert result[0].suggested_topics == ["AI Ethics", "ML in Production"]
    assert result[0].why_great_speaker == "Deep expertise in AI with conference experience."


@pytest.mark.asyncio
async def test_run_contextualizer_mentor_track_happy_path():
    """Returns validated ScoredMentorProfile objects for mentor track."""
    with patch("agents.contextualizer.call_llm", new_callable=AsyncMock) as mock_llm:
        mock_llm.return_value = {"results": [VALID_SCORED_MENTOR]}

        result = await run_contextualizer("mentor", MENTOR_INTAKE, [PROFILE_1])

    assert len(result) == 1
    assert result[0].name == "Alice Johnson"
    assert result[0].match_score == 80
    assert result[0].discussion_topics == ["ML Basics", "Career Paths"]
    assert result[0].approachability_rating.value == "High"
    assert result[0].why_great_mentor == "Active mentor with community involvement."


@pytest.mark.asyncio
async def test_run_contextualizer_omits_invalid_results():
    """Invalid scored profiles are silently omitted."""
    invalid_result = {
        "name": "Alice Johnson",
        "title": "Senior Engineer",
        "organization": "TechCorp",
        "domain_expertise": ["AI"],
        "links": [],
        "match_score": 150,  # out of range
        "suggested_topics": ["AI"],
        "why_great_speaker": "Great.",
    }
    with patch("agents.contextualizer.call_llm", new_callable=AsyncMock) as mock_llm:
        mock_llm.return_value = {"results": [invalid_result, VALID_SCORED_SPEAKER]}

        result = await run_contextualizer("speaker", SPEAKER_INTAKE, [PROFILE_1])

    assert len(result) == 1
    assert result[0].name == "Alice Johnson"
    assert result[0].match_score == 85


@pytest.mark.asyncio
async def test_run_contextualizer_llm_error_raises():
    """LLM errors are re-raised to the caller."""
    with patch("agents.contextualizer.call_llm", new_callable=AsyncMock) as mock_llm:
        mock_llm.side_effect = LLMError("AI service is temporarily unavailable.")

        with pytest.raises(LLMError):
            await run_contextualizer("speaker", SPEAKER_INTAKE, [PROFILE_1])


@pytest.mark.asyncio
async def test_run_contextualizer_empty_results():
    """Returns empty list when LLM returns no results."""
    with patch("agents.contextualizer.call_llm", new_callable=AsyncMock) as mock_llm:
        mock_llm.return_value = {"results": []}

        result = await run_contextualizer("speaker", SPEAKER_INTAKE, [PROFILE_1])

    assert result == []


@pytest.mark.asyncio
async def test_run_contextualizer_missing_results_key():
    """Returns empty list when LLM response has no 'results' key."""
    with patch("agents.contextualizer.call_llm", new_callable=AsyncMock) as mock_llm:
        mock_llm.return_value = {"data": []}

        result = await run_contextualizer("speaker", SPEAKER_INTAKE, [PROFILE_1])

    assert result == []


@pytest.mark.asyncio
async def test_run_contextualizer_multiple_profiles():
    """Handles multiple profiles in a single call."""
    scored_2 = {
        "name": "Bob Smith",
        "title": "CTO",
        "organization": "StartupInc",
        "domain_expertise": ["Cloud"],
        "links": [{"type": "website", "url": "https://bob.dev"}],
        "match_score": 70,
        "suggested_topics": ["Cloud Architecture"],
        "why_great_speaker": "Cloud expert with speaking experience.",
    }
    with patch("agents.contextualizer.call_llm", new_callable=AsyncMock) as mock_llm:
        mock_llm.return_value = {"results": [VALID_SCORED_SPEAKER, scored_2]}

        result = await run_contextualizer("speaker", SPEAKER_INTAKE, [PROFILE_1, PROFILE_2])

    assert len(result) == 2
    assert result[0].match_score == 85
    assert result[1].match_score == 70
