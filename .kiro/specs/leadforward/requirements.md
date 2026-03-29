# Requirements Document

## Introduction

LeadForward is a web application that helps connect talent with women tech leaders through two tracks: finding speakers for tech events (Speaker Track) and finding mentors for students (Mentor Track). The application uses three AI agents — a Scout that performs live web searches, a Contextualizer that analyzes and scores results, and an Outreach Architect that drafts personalized messages. The system runs entirely on-demand with no database, no authentication, and no background processing.

## Glossary

- **LeadForward_App**: The Next.js web application serving as the frontend and API backend for both tracks
- **Speaker_Track**: The user flow for event organizers searching for women speakers for tech events
- **Mentor_Track**: The user flow for students searching for women mentors in tech
- **Scout_Agent**: Agent A — the AI agent responsible for constructing search queries, calling SerpAPI, and extracting structured profiles from search results using an LLM
- **Contextualizer_Agent**: Agent B — the AI agent that analyzes profiles to generate match scores, suggested topics, and approachability signals tailored to the active track
- **Outreach_Agent**: Agent C — the AI agent that drafts personalized outreach messages adapted to the active track
- **Intake_Form**: A form collecting user input to drive the search — different fields for each track
- **Profile**: A structured representation of a woman tech leader extracted from search results, including name, title, organization, domain expertise, and relevant links
- **Match_Score**: A numeric score (1–100) indicating how well a Profile fits the user's search criteria
- **Approachability_Rating**: A qualitative signal (High, Medium, Low) indicating how approachable a leader appears for mentorship based on public signals
- **Micro_Mentoring**: A suggested 15-minute introductory mentoring session format used in Mentor_Track outreach
- **SerpAPI**: The third-party live web search API used by the Scout_Agent
- **LLM**: The large language model (OpenAI API or Amazon Bedrock) used by all three agents for extraction, analysis, and generation

## Requirements

### Requirement 1: Landing Page Track Selection

**User Story:** As a user, I want to choose between the Speaker Track and the Mentor Track on the landing page, so that I can access the flow relevant to my needs.

#### Acceptance Criteria

1. THE LeadForward_App SHALL display a landing page with two distinct track options: Speaker_Track and Mentor_Track
2. WHEN a user selects the Speaker_Track option, THE LeadForward_App SHALL navigate the user to the Speaker_Track Intake_Form page
3. WHEN a user selects the Mentor_Track option, THE LeadForward_App SHALL navigate the user to the Mentor_Track Intake_Form page

### Requirement 2: Speaker Track Intake Form

**User Story:** As an event organizer, I want to provide details about my event and the type of speaker I need, so that the system can find relevant women tech leaders.

#### Acceptance Criteria

1. THE LeadForward_App SHALL display a Speaker_Track Intake_Form with the following fields: event name (text), topic or domain (text), type of talk (selection: keynote, workshop, lightning talk), audience size (number), and community name (text)
2. WHEN the user submits the Speaker_Track Intake_Form with all required fields populated, THE LeadForward_App SHALL initiate the search pipeline using the provided inputs
3. IF the user submits the Speaker_Track Intake_Form with one or more required fields empty, THEN THE LeadForward_App SHALL display a validation error indicating which fields are missing

### Requirement 3: Mentor Track Intake Form

**User Story:** As a student, I want to describe what I want to learn and my current level, so that the system can find mentors who match my needs.

#### Acceptance Criteria

1. THE LeadForward_App SHALL display a Mentor_Track Intake_Form with the following fields: student name (text), what they want to learn (text), current level (selection: beginner, intermediate, advanced), and type of help (selection: career guidance, technical deep-dive, project review, general advice)
2. WHEN the user submits the Mentor_Track Intake_Form with all required fields populated, THE LeadForward_App SHALL initiate the search pipeline using the provided inputs
3. IF the user submits the Mentor_Track Intake_Form with one or more required fields empty, THEN THE LeadForward_App SHALL display a validation error indicating which fields are missing

### Requirement 4: Scout Agent — Search Query Construction

**User Story:** As a user, I want the system to intelligently search the web for women tech leaders, so that I get relevant results without manual searching.

#### Acceptance Criteria

1. WHEN the search pipeline is initiated, THE Scout_Agent SHALL construct one or more search queries optimized to find women experts in the specified tech domain
2. THE Scout_Agent SHALL include domain-specific terms, role indicators, and diversity-focused keywords in the constructed queries
3. WHEN the Scout_Agent constructs queries for the Speaker_Track, THE Scout_Agent SHALL include terms related to public speaking, conferences, and presentations
4. WHEN the Scout_Agent constructs queries for the Mentor_Track, THE Scout_Agent SHALL include terms related to mentorship, teaching, and community involvement

### Requirement 5: Scout Agent — SerpAPI Search Execution

**User Story:** As a user, I want the system to perform live web searches, so that results reflect current and up-to-date information.

#### Acceptance Criteria

1. WHEN search queries are constructed, THE Scout_Agent SHALL send each query to SerpAPI and retrieve the search results
2. IF SerpAPI returns an error or is unreachable, THEN THE Scout_Agent SHALL return a descriptive error message to the user
3. IF SerpAPI returns zero results for all queries, THEN THE Scout_Agent SHALL inform the user that no results were found and suggest broadening the search criteria

### Requirement 6: Scout Agent — Profile Extraction

**User Story:** As a user, I want structured profiles extracted from raw search results, so that I can review candidates in a consistent format.

#### Acceptance Criteria

1. WHEN SerpAPI results are received, THE Scout_Agent SHALL send the raw results to the LLM for structured Profile extraction
2. THE Scout_Agent SHALL extract the following fields for each Profile: name, title, organization, domain expertise, and relevant links (LinkedIn, personal site, GitHub, or publications)
3. IF the LLM fails to extract a valid Profile from a search result, THEN THE Scout_Agent SHALL omit that result from the output rather than returning incomplete data

### Requirement 7: Contextualizer Agent — Speaker Track Analysis

**User Story:** As an event organizer, I want to understand why each candidate is a great speaker for my event, so that I can make informed decisions.

#### Acceptance Criteria

1. WHEN Profiles are available and the active track is Speaker_Track, THE Contextualizer_Agent SHALL generate a Match_Score (1–100) for each Profile based on relevance to the event topic, talk type, and audience size
2. WHEN the active track is Speaker_Track, THE Contextualizer_Agent SHALL generate a list of suggested talk topics for each Profile based on the candidate's expertise and the event context
3. WHEN the active track is Speaker_Track, THE Contextualizer_Agent SHALL generate a brief explanation of why each candidate is a strong fit as a speaker

### Requirement 8: Contextualizer Agent — Mentor Track Analysis

**User Story:** As a student, I want to understand why each candidate would be a great mentor for me, so that I feel confident reaching out.

#### Acceptance Criteria

1. WHEN Profiles are available and the active track is Mentor_Track, THE Contextualizer_Agent SHALL generate a Match_Score (1–100) for each Profile based on relevance to the student's learning goals and current level
2. WHEN the active track is Mentor_Track, THE Contextualizer_Agent SHALL generate a list of potential discussion topics for each Profile based on the candidate's expertise and the student's stated needs
3. WHEN the active track is Mentor_Track, THE Contextualizer_Agent SHALL generate an Approachability_Rating (High, Medium, Low) for each Profile based on public signals such as mentorship mentions, open-source contributions, and community involvement
4. WHEN the active track is Mentor_Track, THE Contextualizer_Agent SHALL generate a brief explanation of why each candidate would be a great mentor

### Requirement 9: Outreach Agent — Speaker Invitation Drafting

**User Story:** As an event organizer, I want a professionally drafted speaker invitation, so that I can reach out to candidates without spending time writing from scratch.

#### Acceptance Criteria

1. WHEN the user requests an outreach message for a Profile on the Speaker_Track, THE Outreach_Agent SHALL generate a formal, professional speaker invitation message
2. THE Outreach_Agent SHALL include the event name, community name, talk type, and a personalized reason for the invitation in the generated speaker message
3. THE Outreach_Agent SHALL maintain a respectful and professional tone in all speaker invitation messages

### Requirement 10: Outreach Agent — Mentor Intro Message Drafting

**User Story:** As a student, I want a warm, low-pressure introductory message, so that I can approach a potential mentor without feeling intimidated.

#### Acceptance Criteria

1. WHEN the user requests an outreach message for a Profile on the Mentor_Track, THE Outreach_Agent SHALL generate a warm, respectful, zero-pressure introductory message
2. THE Outreach_Agent SHALL include the student's name, learning goals, and a suggestion for a 15-minute Micro_Mentoring session in the generated mentor message
3. THE Outreach_Agent SHALL maintain a friendly, approachable, and non-demanding tone in all mentor intro messages

### Requirement 11: Results Display

**User Story:** As a user, I want to see search results in a clear, organized layout, so that I can quickly evaluate candidates.

#### Acceptance Criteria

1. THE LeadForward_App SHALL display search results on a dedicated results page showing all extracted Profiles with their contextual analysis
2. WHEN the active track is Speaker_Track, THE LeadForward_App SHALL display for each Profile: name, title, organization, Match_Score, why the candidate is a great speaker, suggested talk topics, and relevant links
3. WHEN the active track is Mentor_Track, THE LeadForward_App SHALL display for each Profile: name, title, organization, Match_Score, why the candidate is a great mentor, potential discussion topics, Approachability_Rating, and relevant links
4. THE LeadForward_App SHALL display a loading state while the search pipeline is processing

### Requirement 12: Outreach Message Interaction

**User Story:** As a user, I want to copy, edit, and regenerate outreach messages, so that I can customize them before sending.

#### Acceptance Criteria

1. WHEN an outreach message is displayed, THE LeadForward_App SHALL provide a Copy button that copies the message text to the user's clipboard
2. WHEN an outreach message is displayed, THE LeadForward_App SHALL provide an editable text area allowing the user to modify the message content
3. WHEN the user clicks a Regenerate button on an outreach message, THE LeadForward_App SHALL request a new message from the Outreach_Agent for the same Profile and replace the current message with the new one

### Requirement 13: Search Pipeline Orchestration

**User Story:** As a user, I want the search, analysis, and outreach steps to run seamlessly, so that I get complete results without manual intervention.

#### Acceptance Criteria

1. WHEN the search pipeline is initiated, THE LeadForward_App SHALL execute the Scout_Agent first, then pass the resulting Profiles to the Contextualizer_Agent, and present the combined results to the user
2. THE LeadForward_App SHALL invoke the Outreach_Agent on-demand only when the user requests an outreach message for a specific Profile
3. THE LeadForward_App SHALL complete the full search pipeline (Scout_Agent and Contextualizer_Agent) within approximately 6–8 API calls total

### Requirement 14: Error Handling

**User Story:** As a user, I want clear error messages when something goes wrong, so that I understand what happened and what to do next.

#### Acceptance Criteria

1. IF the LLM API returns an error or is unreachable, THEN THE LeadForward_App SHALL display a user-friendly error message indicating the service is temporarily unavailable
2. IF the search pipeline produces no usable Profiles, THEN THE LeadForward_App SHALL inform the user and suggest modifying the search criteria
3. IF an error occurs during outreach message generation, THEN THE LeadForward_App SHALL display an error message and allow the user to retry
