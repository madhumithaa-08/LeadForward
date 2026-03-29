import type {
  Track,
  Intake,
  Profile,
  ScoredProfile,
  ScoutResponse,
  ContextResponse,
  OutreachResponse,
  ErrorResponse,
} from "./validation";

export type {
  Track,
  Intake,
  Profile,
  ProfileLink,
  ScoredSpeakerProfile,
  ScoredMentorProfile,
  ScoredProfile,
  ScoutResponse,
  ContextResponse,
  OutreachResponse,
  ErrorResponse,
  SpeakerIntakeForm,
  MentorIntakeForm,
} from "./validation";

const BASE_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

export { ApiError };

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let errorMessage = `Request failed with status ${response.status}`;
    try {
      const body: ErrorResponse = await response.json();
      if (body.error) {
        errorMessage = body.error;
      }
    } catch {
      // Use default error message if body parsing fails
    }
    throw new ApiError(errorMessage, response.status);
  }
  return response.json() as Promise<T>;
}

export async function scoutSearch(
  track: Track,
  intake: Intake,
): Promise<ScoutResponse> {
  const response = await fetch(`${BASE_URL}/api/scout`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ track, intake }),
  });
  return handleResponse<ScoutResponse>(response);
}

export async function contextAnalyze(
  track: Track,
  intake: Intake,
  profiles: Profile[],
): Promise<ContextResponse> {
  const response = await fetch(`${BASE_URL}/api/context`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ track, intake, profiles }),
  });
  return handleResponse<ContextResponse>(response);
}

export async function generateOutreach(
  track: Track,
  intake: Intake,
  profile: ScoredProfile,
): Promise<OutreachResponse> {
  const response = await fetch(`${BASE_URL}/api/outreach`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ track, intake, profile }),
  });
  return handleResponse<OutreachResponse>(response);
}
