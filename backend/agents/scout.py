"""Scout Agent — constructs search queries, calls SerpAPI, and extracts profiles."""

import json
import logging

from pydantic import ValidationError

from clients.llm import call_llm, LLMError
from clients.serpapi_client import search, SerpAPIError
from models import Profile
from prompts import build_query_construction_prompt, build_profile_extraction_prompt

logger = logging.getLogger(__name__)


async def run_scout(track: str, intake: dict) -> list[Profile]:
    """Run the Scout Agent pipeline.

    1. Build a query-construction prompt from the track and intake data.
    2. Call the LLM to generate search queries.
    3. Call SerpAPI for each query and combine raw results.
    4. Build a profile-extraction prompt from the combined results.
    5. Call the LLM to extract structured profiles.
    6. Validate each profile against the Pydantic Profile model.
    7. Deduplicate profiles by name (case-insensitive).

    Args:
        track: Either "speaker" or "mentor".
        intake: Dict of intake form fields.

    Returns:
        A deduplicated list of valid Profile objects.

    Raises:
        LLMError: If the LLM call fails during query construction or extraction.
        SerpAPIError: If all SerpAPI calls fail.
    """
    # Step 1-2: Construct search queries via LLM
    query_prompt = build_query_construction_prompt(track, intake)
    query_response = await call_llm(query_prompt)
    queries = query_response.get("queries", [])

    if not queries:
        logger.warning("LLM returned no search queries.")
        return []

    # Step 3: Call SerpAPI for each query, collect results
    all_results: list[dict] = []
    errors: list[Exception] = []

    for query in queries:
        try:
            results = await search(query)
            all_results.extend(results)
        except SerpAPIError as exc:
            logger.warning("SerpAPI error for query '%s': %s", query, exc)
            errors.append(exc)

    # If every query failed, re-raise the last error
    if errors and not all_results:
        raise errors[-1]

    # If all queries returned empty results, return empty list
    if not all_results:
        return []

    # Step 4-5: Extract profiles from combined results via LLM
    # Limit results to avoid exceeding LLM token limits
    trimmed_results = []
    for r in all_results[:20]:
        trimmed_results.append({
            "title": r.get("title", "")[:150],
            "link": r.get("link", ""),
            "snippet": r.get("snippet", "")[:250],
        })
    raw_results_str = json.dumps(trimmed_results, default=str)
    extraction_prompt = build_profile_extraction_prompt(raw_results_str)
    extraction_response = await call_llm(extraction_prompt)
    raw_profiles = extraction_response.get("profiles", [])

    # Step 6: Validate each profile against the Pydantic model
    valid_profiles: list[Profile] = []
    for raw_profile in raw_profiles:
        try:
            profile = Profile.model_validate(raw_profile)
            valid_profiles.append(profile)
        except ValidationError as exc:
            logger.warning("Omitting invalid profile: %s", exc)

    # Step 7: Deduplicate by name (case-insensitive, keep first occurrence)
    seen_names: set[str] = set()
    deduplicated: list[Profile] = []
    for profile in valid_profiles:
        name_key = profile.name.strip().lower()
        if name_key not in seen_names:
            seen_names.add(name_key)
            deduplicated.append(profile)

    return deduplicated
