"""Contextualizer Agent — scores and analyzes profiles against intake criteria."""

import json
import logging

from pydantic import ValidationError

from clients.llm import call_llm
from models import Profile, ScoredSpeakerProfile, ScoredMentorProfile
from prompts import build_contextualizer_prompt

logger = logging.getLogger(__name__)


async def run_contextualizer(
    track: str, intake: dict, profiles: list[Profile]
) -> list[ScoredSpeakerProfile] | list[ScoredMentorProfile]:
    """Run the Contextualizer Agent pipeline.

    1. Serialize profiles to a JSON string.
    2. Build a contextualizer prompt from the track, intake data, and profiles.
    3. Call the LLM to score and analyze each profile.
    4. Parse the "results" array from the LLM response.
    5. Validate each result against the appropriate Pydantic model.
    6. Omit invalid results.

    Args:
        track: Either "speaker" or "mentor".
        intake: Dict of intake form fields.
        profiles: List of Profile objects to analyze.

    Returns:
        A list of validated ScoredSpeakerProfile or ScoredMentorProfile objects.

    Raises:
        LLMError: If the LLM call fails.
    """
    # Step 1: Serialize profiles to JSON
    profiles_json = json.dumps(
        [p.model_dump() for p in profiles], default=str
    )

    # Step 2: Build the contextualizer prompt
    prompt = build_contextualizer_prompt(track, intake, profiles_json)

    # Step 3: Call the LLM (errors re-raised to caller)
    response = await call_llm(prompt)

    # Step 4: Parse the results array
    raw_results = response.get("results", [])

    # Step 5-6: Validate each result against the track-appropriate model
    model_cls = ScoredSpeakerProfile if track == "speaker" else ScoredMentorProfile
    valid_results = []
    for raw in raw_results:
        try:
            scored = model_cls.model_validate(raw)
            valid_results.append(scored)
        except ValidationError as exc:
            logger.warning("Omitting invalid scored profile: %s", exc)

    return valid_results
