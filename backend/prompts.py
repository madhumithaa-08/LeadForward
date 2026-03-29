"""Prompt templates for LeadForward AI agents."""


def build_query_construction_prompt(track: str, intake_data: dict) -> str:
    """Build a prompt that instructs the LLM to generate search queries.

    Args:
        track: Either "speaker" or "mentor".
        intake_data: Dict of intake form fields.

    Returns:
        A prompt string for the LLM.
    """
    india_state = intake_data.get("india_state")
    location_context = f"{india_state}, India" if india_state else "India"

    if track == "speaker":
        track_terms = (
            "Include terms related to public speaking, conferences, presentations, "
            "keynote, talk, and tech events in India."
        )
        context_lines = (
            f"Event: {intake_data.get('event_name', '')}\n"
            f"Topic/Domain: {intake_data.get('topic_or_domain', '')}\n"
            f"Audience Size: {intake_data.get('audience_size', '')}\n"
            f"Community: {intake_data.get('community_name', '')}\n"
            f"Location: {location_context}"
        )
    else:
        track_terms = (
            "Include terms related to mentorship, teaching, community involvement, "
            "mentoring, and education in tech in India."
        )
        context_lines = (
            f"Student Name: {intake_data.get('student_name', '')}\n"
            f"What to Learn: {intake_data.get('what_to_learn', '')}\n"
            f"Current Level: {intake_data.get('current_level', '')}\n"
            f"Type of Help: {intake_data.get('type_of_help', '')}\n"
            f"Location: {location_context}"
        )

    return (
        "You are a search query specialist helping find Indian women tech leaders.\n\n"
        f"Track: {track}\n"
        f"Intake details:\n{context_lines}\n\n"
        "Generate 3-4 search queries optimized to find Indian women experts in the "
        "specified tech domain. Use varied query styles — mix name-based searches, "
        "role-based searches, and community/event-based searches. Each query MUST include:\n"
        "- Domain-specific terms from the intake details\n"
        "- India or the specific Indian state/city as a location filter\n"
        "- Role indicators (e.g., engineer, researcher, leader)\n"
        "- Diversity-focused keywords (e.g., women in tech India, Indian female technologist)\n"
        f"- {track_terms}\n\n"
        "Return your answer as JSON with the following format:\n"
        '{"queries": ["query 1", "query 2", "query 3", "query 4"]}'
    )


PROFILE_EXTRACTION_PROMPT_TEMPLATE = (
    "You are a profile extraction specialist. Given raw web search results, "
    "extract structured profiles of Indian women tech leaders.\n\n"
    "Raw search results:\n{raw_results}\n\n"
    "For each person found, extract:\n"
    "- name: Full name (non-empty string)\n"
    "- title: Professional title (non-empty string)\n"
    "- organization: Company or institution (non-empty string)\n"
    "- domain_expertise: List of expertise areas (at least one)\n"
    "- links: List of relevant links, each with:\n"
    '  - type: one of "linkedin", "website", "github", "publication", "other"\n'
    "  - url: the URL (non-empty string)\n"
    "  - label: optional display label\n\n"
    "Prioritize profiles of women based in India or of Indian origin. "
    "Extract as many distinct individual profiles as you can find — aim for at least 5-8 people. "
    "Only include profiles where you can confidently extract name, title, and "
    "organization. Omit any result that does not clearly represent a person.\n\n"
    "Return your answer as JSON with the following format:\n"
    '{{"profiles": [{{"name": "...", "title": "...", "organization": "...", '
    '"domain_expertise": ["..."], "links": [{{"type": "...", "url": "...", '
    '"label": "..."}}]}}]}}'
)


def build_profile_extraction_prompt(raw_results: str) -> str:
    """Build a prompt that instructs the LLM to extract profiles from search results.

    Args:
        raw_results: Stringified raw search results from SerpAPI.

    Returns:
        A prompt string for the LLM.
    """
    return PROFILE_EXTRACTION_PROMPT_TEMPLATE.format(raw_results=raw_results)


# --- Contextualizer Agent Prompts ---

CONTEXTUALIZER_SPEAKER_PROMPT_TEMPLATE = (
    "You are an expert analyst helping event organizers evaluate potential women tech "
    "speakers. Analyze each candidate profile against the event requirements and "
    "return a scored assessment.\n\n"
    "Event details:\n"
    "- Event Name: {event_name}\n"
    "- Topic/Domain: {topic_or_domain}\n"
    "- Audience Size: {audience_size}\n"
    "- Community: {community_name}\n\n"
    "Candidate profiles:\n{profiles_json}\n\n"
    "For each profile, produce:\n"
    "- match_score: An integer from 1 to 100 indicating how well the candidate "
    "fits the event based on relevance to the topic, talk type, and audience size. "
    "Higher means better fit.\n"
    "- suggested_topics: A list of 2-4 talk topics the candidate could present, "
    "based on their expertise and the event context.\n"
    "- why_great_speaker: A brief explanation (1-3 sentences) of why this candidate "
    "would be a strong speaker for this event.\n\n"
    "Return your answer as JSON with the following format:\n"
    '{{"results": [{{"name": "...", "title": "...", "organization": "...", '
    '"domain_expertise": ["..."], "links": [{{"type": "...", "url": "...", '
    '"label": "..."}}], "match_score": 85, '
    '"suggested_topics": ["Topic A", "Topic B"], '
    '"why_great_speaker": "..."}}]}}'
)

CONTEXTUALIZER_MENTOR_PROMPT_TEMPLATE = (
    "You are an expert analyst helping students find the right women tech mentors. "
    "Analyze each candidate profile against the student's learning goals and "
    "return a scored assessment.\n\n"
    "Student details:\n"
    "- Student Name: {student_name}\n"
    "- What to Learn: {what_to_learn}\n"
    "- Current Level: {current_level}\n"
    "- Type of Help: {type_of_help}\n\n"
    "Candidate profiles:\n{profiles_json}\n\n"
    "For each profile, produce:\n"
    "- match_score: An integer from 1 to 100 indicating how well the candidate "
    "matches the student's learning goals and current level. Higher means better fit.\n"
    "- discussion_topics: A list of 2-4 topics the student and mentor could discuss, "
    "based on the candidate's expertise and the student's stated needs.\n"
    "- approachability_rating: One of \"High\", \"Medium\", or \"Low\" based on "
    "public signals such as mentorship mentions, open-source contributions, "
    "community involvement, and teaching experience.\n"
    "- why_great_mentor: A brief explanation (1-3 sentences) of why this candidate "
    "would be a great mentor for this student.\n\n"
    "Return your answer as JSON with the following format:\n"
    '{{"results": [{{"name": "...", "title": "...", "organization": "...", '
    '"domain_expertise": ["..."], "links": [{{"type": "...", "url": "...", '
    '"label": "..."}}], "match_score": 80, '
    '"discussion_topics": ["Topic A", "Topic B"], '
    '"approachability_rating": "High", '
    '"why_great_mentor": "..."}}]}}'
)


def build_contextualizer_prompt(
    track: str, intake_data: dict, profiles_data: str
) -> str:
    """Build a prompt for the Contextualizer Agent based on track type.

    Args:
        track: Either "speaker" or "mentor".
        intake_data: Dict of intake form fields.
        profiles_data: JSON string of candidate profiles to analyze.

    Returns:
        A prompt string for the LLM.
    """
    if track == "speaker":
        return CONTEXTUALIZER_SPEAKER_PROMPT_TEMPLATE.format(
            event_name=intake_data.get("event_name", ""),
            topic_or_domain=intake_data.get("topic_or_domain", ""),
            audience_size=intake_data.get("audience_size", ""),
            community_name=intake_data.get("community_name", ""),
            profiles_json=profiles_data,
        )
    else:
        return CONTEXTUALIZER_MENTOR_PROMPT_TEMPLATE.format(
            student_name=intake_data.get("student_name", ""),
            what_to_learn=intake_data.get("what_to_learn", ""),
            current_level=intake_data.get("current_level", ""),
            type_of_help=intake_data.get("type_of_help", ""),
            profiles_json=profiles_data,
        )


# --- Outreach Agent Prompts ---

OUTREACH_SPEAKER_PROMPT_TEMPLATE = (
    "You are a professional outreach specialist drafting a formal speaker invitation "
    "on behalf of an event organizer. Write a respectful, professional invitation "
    "message that would make the recipient feel valued and excited to participate.\n\n"
    "Event details:\n"
    "- Event Name: {event_name}\n"
    "- Community: {community_name}\n"
    "- Topic/Domain: {topic_or_domain}\n"
    "- Audience Size: {audience_size}\n\n"
    "Candidate profile:\n"
    "- Name: {candidate_name}\n"
    "- Title: {candidate_title}\n"
    "- Organization: {candidate_organization}\n"
    "- Expertise: {candidate_expertise}\n"
    "- Why a great speaker: {why_great_speaker}\n"
    "- Suggested topics: {suggested_topics}\n\n"
    "Write a formal, professional speaker invitation message that:\n"
    "- Addresses the candidate by name\n"
    "- Mentions the event name and community name\n"
    "- Includes a personalized reason for the invitation based on the candidate's "
    "expertise and fit for the event\n"
    "- Maintains a respectful and professional tone throughout\n\n"
    "Return your answer as JSON with the following format:\n"
    '{{"message": "..."}}'
)

OUTREACH_MENTOR_PROMPT_TEMPLATE = (
    "You are a friendly outreach specialist helping a student write a warm, "
    "zero-pressure introductory message to a potential mentor. The tone should be "
    "approachable, respectful, and non-demanding.\n\n"
    "Student details:\n"
    "- Student Name: {student_name}\n"
    "- What to Learn: {what_to_learn}\n"
    "- Current Level: {current_level}\n"
    "- Type of Help: {type_of_help}\n\n"
    "Candidate profile:\n"
    "- Name: {candidate_name}\n"
    "- Title: {candidate_title}\n"
    "- Organization: {candidate_organization}\n"
    "- Expertise: {candidate_expertise}\n"
    "- Why a great mentor: {why_great_mentor}\n"
    "- Discussion topics: {discussion_topics}\n"
    "- Approachability: {approachability_rating}\n\n"
    "Write a warm, zero-pressure introductory message that:\n"
    "- Introduces the student by name\n"
    "- Mentions the student's learning goals\n"
    "- Suggests a 15-minute micro-mentoring session as a low-commitment starting point\n"
    "- Maintains a friendly, approachable, and non-demanding tone throughout\n\n"
    "Return your answer as JSON with the following format:\n"
    '{{"message": "..."}}'
)


def build_outreach_prompt(track: str, intake_data: dict, profile_data: dict) -> str:
    """Build a prompt for the Outreach Agent based on track type.

    Args:
        track: Either "speaker" or "mentor".
        intake_data: Dict of intake form fields.
        profile_data: Dict of scored profile data for the candidate.

    Returns:
        A prompt string for the LLM.
    """
    if track == "speaker":
        return OUTREACH_SPEAKER_PROMPT_TEMPLATE.format(
            event_name=intake_data.get("event_name", ""),
            community_name=intake_data.get("community_name", ""),
            topic_or_domain=intake_data.get("topic_or_domain", ""),
            audience_size=intake_data.get("audience_size", ""),
            candidate_name=profile_data.get("name", ""),
            candidate_title=profile_data.get("title", ""),
            candidate_organization=profile_data.get("organization", ""),
            candidate_expertise=", ".join(profile_data.get("domain_expertise", [])),
            why_great_speaker=profile_data.get("why_great_speaker", ""),
            suggested_topics=", ".join(profile_data.get("suggested_topics", [])),
        )
    else:
        return OUTREACH_MENTOR_PROMPT_TEMPLATE.format(
            student_name=intake_data.get("student_name", ""),
            what_to_learn=intake_data.get("what_to_learn", ""),
            current_level=intake_data.get("current_level", ""),
            type_of_help=intake_data.get("type_of_help", ""),
            candidate_name=profile_data.get("name", ""),
            candidate_title=profile_data.get("title", ""),
            candidate_organization=profile_data.get("organization", ""),
            candidate_expertise=", ".join(profile_data.get("domain_expertise", [])),
            why_great_mentor=profile_data.get("why_great_mentor", ""),
            discussion_topics=", ".join(profile_data.get("discussion_topics", [])),
            approachability_rating=profile_data.get("approachability_rating", ""),
        )
