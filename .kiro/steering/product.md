# LeadForward

LeadForward is a web application that helps connect talent with women tech leaders. It supports two tracks:

- **Speaker Track**: Event organizers fill out an intake form (event name, topic, talk type, audience size, community) to find women tech speakers.
- **Mentor Track**: Students fill out an intake form (name, learning goals, current level, type of help) to find women tech mentors.

The app runs a three-stage AI pipeline for each track:
1. **Scout Agent** — generates search queries via LLM, calls SerpAPI for web results, then extracts structured profiles via LLM.
2. **Contextualizer Agent** — scores and analyzes discovered profiles against the intake criteria using LLM, producing match scores and track-specific insights.
3. **Outreach Agent** — drafts a personalized outreach message (formal invitation for speakers, warm intro for mentors) using LLM.

Users flow through: Landing → Intake Form → Results (scored profiles) → Generate Outreach Message.
