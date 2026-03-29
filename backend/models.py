from enum import Enum

from pydantic import BaseModel, Field


class Track(str, Enum):
    speaker = "speaker"
    mentor = "mentor"


class TalkType(str, Enum):
    keynote = "keynote"
    workshop = "workshop"
    lightning_talk = "lightning-talk"


class CurrentLevel(str, Enum):
    beginner = "beginner"
    intermediate = "intermediate"
    advanced = "advanced"


class TypeOfHelp(str, Enum):
    career_guidance = "career-guidance"
    technical_deep_dive = "technical-deep-dive"
    project_review = "project-review"
    general_advice = "general-advice"


class LinkType(str, Enum):
    linkedin = "linkedin"
    website = "website"
    github = "github"
    publication = "publication"
    other = "other"


class ApproachabilityRating(str, Enum):
    high = "High"
    medium = "Medium"
    low = "Low"


INDIA_STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
    "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka",
    "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram",
    "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu",
    "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal",
    "Andaman and Nicobar Islands", "Chandigarh", "Dadra and Nagar Haveli and Daman and Diu",
    "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry",
]


class SpeakerIntake(BaseModel):
    event_name: str = Field(..., min_length=1)
    topic_or_domain: str = Field(..., min_length=1)
    audience_size: int = Field(..., gt=0)
    community_name: str = Field(..., min_length=1)
    india_state: str | None = None


class MentorIntake(BaseModel):
    student_name: str = Field(..., min_length=1)
    what_to_learn: str = Field(..., min_length=1)
    current_level: CurrentLevel
    type_of_help: TypeOfHelp
    india_state: str | None = None


class ProfileLink(BaseModel):
    type: LinkType
    url: str = Field(..., min_length=1)
    label: str | None = None


class Profile(BaseModel):
    name: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1)
    organization: str = Field(..., min_length=1)
    domain_expertise: list[str] = Field(..., min_length=1)
    links: list[ProfileLink]


class ScoredSpeakerProfile(Profile):
    match_score: int = Field(..., ge=1, le=100)
    why_great_speaker: str = Field(..., min_length=1)
    suggested_topics: list[str] = Field(..., min_length=1)


class ScoredMentorProfile(Profile):
    match_score: int = Field(..., ge=1, le=100)
    why_great_mentor: str = Field(..., min_length=1)
    discussion_topics: list[str] = Field(..., min_length=1)
    approachability_rating: ApproachabilityRating


# --- Request / Response models ---


class ScoutRequest(BaseModel):
    track: Track
    intake: SpeakerIntake | MentorIntake


class ScoutResponse(BaseModel):
    profiles: list[Profile]


class ContextRequest(BaseModel):
    track: Track
    intake: SpeakerIntake | MentorIntake
    profiles: list[Profile]


class ContextResponse(BaseModel):
    results: list[ScoredSpeakerProfile] | list[ScoredMentorProfile]


class OutreachRequest(BaseModel):
    track: Track
    intake: SpeakerIntake | MentorIntake
    profile: ScoredSpeakerProfile | ScoredMentorProfile


class OutreachResponse(BaseModel):
    message: str


class ErrorResponse(BaseModel):
    error: str
