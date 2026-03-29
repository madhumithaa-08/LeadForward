import { z } from "zod";

export const INDIA_STATES = [
  "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
  "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka",
  "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram",
  "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu",
  "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal",
  "Andaman and Nicobar Islands", "Chandigarh",
  "Dadra and Nagar Haveli and Daman and Diu",
  "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry",
] as const;

// --- Speaker Intake Schema ---

export const speakerIntakeSchema = z.object({
  event_name: z.string().min(1, "Event name is required"),
  topic_or_domain: z.string().min(1, "Topic or domain is required"),
  audience_size: z.coerce
    .number({ invalid_type_error: "Audience size must be a number" })
    .positive("Audience size must be a positive number"),
  community_name: z.string().min(1, "Community name is required"),
  india_state: z.string().optional(),
});

export type SpeakerIntakeForm = z.infer<typeof speakerIntakeSchema>;

// --- Mentor Intake Schema ---

export const mentorIntakeSchema = z.object({
  student_name: z.string().min(1, "Student name is required"),
  what_to_learn: z.string().min(1, "What you want to learn is required"),
  current_level: z.enum(["beginner", "intermediate", "advanced"], {
    required_error: "Current level is required",
    invalid_type_error: "Current level must be beginner, intermediate, or advanced",
  }),
  type_of_help: z.enum(
    ["career-guidance", "technical-deep-dive", "project-review", "general-advice"],
    {
      required_error: "Type of help is required",
      invalid_type_error:
        "Type of help must be career-guidance, technical-deep-dive, project-review, or general-advice",
    },
  ),
  india_state: z.string().optional(),
});

export type MentorIntakeForm = z.infer<typeof mentorIntakeSchema>;

// --- TypeScript interfaces for API data types ---

export type Track = "speaker" | "mentor";

export type LinkType = "linkedin" | "website" | "github" | "publication" | "other";

export interface ProfileLink {
  type: LinkType;
  url: string;
  label?: string | null;
}

export interface Profile {
  name: string;
  title: string;
  organization: string;
  domain_expertise: string[];
  links: ProfileLink[];
}

export interface ScoredSpeakerProfile extends Profile {
  match_score: number;
  why_great_speaker: string;
  suggested_topics: string[];
}

export interface ScoredMentorProfile extends Profile {
  match_score: number;
  why_great_mentor: string;
  discussion_topics: string[];
  approachability_rating: "High" | "Medium" | "Low";
}

export type ScoredProfile = ScoredSpeakerProfile | ScoredMentorProfile;

export type Intake = SpeakerIntakeForm | MentorIntakeForm;

// --- API Response types ---

export interface ScoutResponse {
  profiles: Profile[];
}

export interface ContextResponse {
  results: ScoredSpeakerProfile[] | ScoredMentorProfile[];
}

export interface OutreachResponse {
  message: string;
}

export interface ErrorResponse {
  error: string;
}
