"""Outreach Agent — drafts personalized outreach messages for candidates."""

import logging

from clients.llm import call_llm, LLMError
from models import ScoredSpeakerProfile, ScoredMentorProfile
from prompts import build_outreach_prompt

logger = logging.getLogger(__name__)


async def run_outreach(
    track: str,
    intake: dict,
    profile: ScoredSpeakerProfile | ScoredMentorProfile,
) -> str:
    """Run the Outreach Agent pipeline.

    1. Convert the scored profile to a dict.
    2. Build an outreach prompt from the track, intake data, and profile dict.
    3. Call the LLM.
    4. Extract the "message" key from the response.
    5. Return the message string.

    Args:
        track: Either "speaker" or "mentor".
        intake: Dict of intake form fields.
        profile: A scored profile (ScoredSpeakerProfile or ScoredMentorProfile).

    Returns:
        The generated outreach message string.

    Raises:
        LLMError: If the LLM call fails or the response is missing the "message" key.
    """
    # Step 1: Convert scored profile to dict
    profile_data = profile.model_dump()

    # Step 2: Build the outreach prompt
    prompt = build_outreach_prompt(track, intake, profile_data)

    # Step 3: Call the LLM (errors re-raised to caller)
    response = await call_llm(prompt)

    # Step 4: Extract the "message" key
    message = response.get("message")
    if message is None:
        raise LLMError("LLM response missing 'message' key.")

    # Step 5: Return the message string
    return message
