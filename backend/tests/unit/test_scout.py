"""Unit tests for the Scout Agent."""

import json
from unittest.mock import AsyncMock, patch

import pytest

from agents.scout import run_scout
from clients.llm import LLMError
from clients.serpapi_client import SerpAPIError


VALID_PROFILE = {
    "name": "Alice Johnson",
    "title": "Senior Engineer",
    "organization": "TechCorp",
    "domain_expertise": ["AI", "ML"],
    "links": [{"type": "linkedin", "url": "https://linkedin.com/in/alice"}],
}

VALID_PROFILE_2 = {
    "name": "Bob Smith",
    "title": "CTO",
    "organization": "StartupInc",
    "domain_expertise": ["Cloud"],
    "links": [{"type": "website", "url": "https://bob.dev"}],
}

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


@pytest.mark.asyncio
async def test_run_scout_speaker_track_happy_path():
    """Full pipeline returns valid deduplicated profiles for speaker track."""
    with (
        patch("agents.scout.call_llm", new_callable=AsyncMock) as mock_llm,
        patch("agents.scout.search", new_callable=AsyncMock) as mock_search,
    ):
        mock_llm.side_effect = [
            {"queries": ["women AI speakers conferences"]},
            {"profiles": [VALID_PROFILE, VALID_PROFILE_2]},
        ]
        mock_search.return_value = [{"title": "result", "link": "https://example.com"}]

        result = await run_scout("speaker", SPEAKER_INTAKE)

    assert len(result) == 2
    assert result[0].name == "Alice Johnson"
    assert result[1].name == "Bob Smith"
    assert mock_llm.call_count == 2
    assert mock_search.call_count == 1


@pytest.mark.asyncio
async def test_run_scout_mentor_track_happy_path():
    """Full pipeline works for mentor track."""
    with (
        patch("agents.scout.call_llm", new_callable=AsyncMock) as mock_llm,
        patch("agents.scout.search", new_callable=AsyncMock) as mock_search,
    ):
        mock_llm.side_effect = [
            {"queries": ["women ML mentors"]},
            {"profiles": [VALID_PROFILE]},
        ]
        mock_search.return_value = [{"title": "result"}]

        result = await run_scout("mentor", MENTOR_INTAKE)

    assert len(result) == 1
    assert result[0].name == "Alice Johnson"


@pytest.mark.asyncio
async def test_run_scout_deduplicates_by_name_case_insensitive():
    """Profiles with the same name (case-insensitive) are deduplicated."""
    duplicate = {**VALID_PROFILE, "name": "alice johnson"}
    with (
        patch("agents.scout.call_llm", new_callable=AsyncMock) as mock_llm,
        patch("agents.scout.search", new_callable=AsyncMock) as mock_search,
    ):
        mock_llm.side_effect = [
            {"queries": ["query1"]},
            {"profiles": [VALID_PROFILE, duplicate, VALID_PROFILE_2]},
        ]
        mock_search.return_value = [{"title": "result"}]

        result = await run_scout("speaker", SPEAKER_INTAKE)

    assert len(result) == 2
    assert result[0].name == "Alice Johnson"
    assert result[1].name == "Bob Smith"


@pytest.mark.asyncio
async def test_run_scout_omits_invalid_profiles():
    """Invalid profiles (missing required fields) are silently omitted."""
    invalid_profile = {"name": "", "title": "Eng", "organization": "X", "domain_expertise": ["AI"], "links": []}
    with (
        patch("agents.scout.call_llm", new_callable=AsyncMock) as mock_llm,
        patch("agents.scout.search", new_callable=AsyncMock) as mock_search,
    ):
        mock_llm.side_effect = [
            {"queries": ["query1"]},
            {"profiles": [invalid_profile, VALID_PROFILE]},
        ]
        mock_search.return_value = [{"title": "result"}]

        result = await run_scout("speaker", SPEAKER_INTAKE)

    assert len(result) == 1
    assert result[0].name == "Alice Johnson"


@pytest.mark.asyncio
async def test_run_scout_empty_serp_results_returns_empty():
    """When SerpAPI returns empty results for all queries, return empty list."""
    with (
        patch("agents.scout.call_llm", new_callable=AsyncMock) as mock_llm,
        patch("agents.scout.search", new_callable=AsyncMock) as mock_search,
    ):
        mock_llm.return_value = {"queries": ["query1", "query2"]}
        mock_search.return_value = []

        result = await run_scout("speaker", SPEAKER_INTAKE)

    assert result == []


@pytest.mark.asyncio
async def test_run_scout_llm_returns_no_queries():
    """When LLM returns no queries, return empty list."""
    with patch("agents.scout.call_llm", new_callable=AsyncMock) as mock_llm:
        mock_llm.return_value = {"queries": []}

        result = await run_scout("speaker", SPEAKER_INTAKE)

    assert result == []


@pytest.mark.asyncio
async def test_run_scout_serpapi_error_all_queries_raises():
    """When all SerpAPI calls fail, re-raise the error."""
    with (
        patch("agents.scout.call_llm", new_callable=AsyncMock) as mock_llm,
        patch("agents.scout.search", new_callable=AsyncMock) as mock_search,
    ):
        mock_llm.return_value = {"queries": ["q1", "q2"]}
        mock_search.side_effect = SerpAPIError("Search service is temporarily unavailable.")

        with pytest.raises(SerpAPIError):
            await run_scout("speaker", SPEAKER_INTAKE)


@pytest.mark.asyncio
async def test_run_scout_partial_serpapi_failure_continues():
    """When some SerpAPI calls fail but others succeed, continue with results."""
    with (
        patch("agents.scout.call_llm", new_callable=AsyncMock) as mock_llm,
        patch("agents.scout.search", new_callable=AsyncMock) as mock_search,
    ):
        mock_llm.side_effect = [
            {"queries": ["q1", "q2"]},
            {"profiles": [VALID_PROFILE]},
        ]
        mock_search.side_effect = [
            SerpAPIError("fail"),
            [{"title": "result"}],
        ]

        result = await run_scout("speaker", SPEAKER_INTAKE)

    assert len(result) == 1


@pytest.mark.asyncio
async def test_run_scout_llm_query_construction_error_raises():
    """When LLM fails during query construction, re-raise the error."""
    with patch("agents.scout.call_llm", new_callable=AsyncMock) as mock_llm:
        mock_llm.side_effect = LLMError("AI service is temporarily unavailable.")

        with pytest.raises(LLMError):
            await run_scout("speaker", SPEAKER_INTAKE)


@pytest.mark.asyncio
async def test_run_scout_llm_extraction_error_raises():
    """When LLM fails during profile extraction, re-raise the error."""
    with (
        patch("agents.scout.call_llm", new_callable=AsyncMock) as mock_llm,
        patch("agents.scout.search", new_callable=AsyncMock) as mock_search,
    ):
        mock_llm.side_effect = [
            {"queries": ["q1"]},
            LLMError("AI service is temporarily unavailable."),
        ]
        mock_search.return_value = [{"title": "result"}]

        with pytest.raises(LLMError):
            await run_scout("speaker", SPEAKER_INTAKE)


@pytest.mark.asyncio
async def test_run_scout_multiple_queries_combines_results():
    """Multiple queries combine their SerpAPI results before extraction."""
    with (
        patch("agents.scout.call_llm", new_callable=AsyncMock) as mock_llm,
        patch("agents.scout.search", new_callable=AsyncMock) as mock_search,
    ):
        mock_llm.side_effect = [
            {"queries": ["q1", "q2"]},
            {"profiles": [VALID_PROFILE]},
        ]
        mock_search.side_effect = [
            [{"title": "r1"}],
            [{"title": "r2"}],
        ]

        result = await run_scout("speaker", SPEAKER_INTAKE)

    assert len(result) == 1
    assert mock_search.call_count == 2
