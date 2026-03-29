import type { ScoredSpeakerProfile, ScoredMentorProfile, Track } from "@/lib/api";

interface ProfileCardProps {
  profile: ScoredSpeakerProfile | ScoredMentorProfile;
  track: Track;
  onGenerateMessage: () => void;
}

function isSpeaker(p: ScoredSpeakerProfile | ScoredMentorProfile, t: Track): p is ScoredSpeakerProfile {
  return t === "speaker";
}

const approachabilityColor: Record<string, string> = {
  High: "bg-green-100 text-green-700",
  Medium: "bg-amber-100 text-amber-700",
  Low: "bg-red-100 text-red-700",
};

function scoreColor(score: number) {
  if (score >= 80) return "bg-green-100 text-green-700";
  if (score >= 60) return "bg-amber-100 text-amber-700";
  return "bg-red-100 text-red-700";
}

export default function ProfileCard({ profile, track, onGenerateMessage }: ProfileCardProps) {
  const speaker = isSpeaker(profile, track);

  return (
    <div className="bg-white rounded-2xl border border-violet-100 shadow-sm p-6 space-y-4 hover:shadow-md transition-shadow">
      {/* Header */}
      <div className="flex items-start justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="w-12 h-12 rounded-full bg-gradient-to-br from-violet-400 to-fuchsia-400 flex items-center justify-center text-white font-bold text-lg flex-shrink-0">
            {profile.name.charAt(0)}
          </div>
          <div>
            <h3 className="font-bold text-gray-900">{profile.name}</h3>
            <p className="text-sm text-gray-500">{profile.title} · {profile.organization}</p>
          </div>
        </div>
        <span className={`flex-shrink-0 inline-flex items-center rounded-full px-3 py-1 text-sm font-semibold ${scoreColor(profile.match_score)}`}>
          {profile.match_score}% match
        </span>
      </div>

      {/* Expertise tags */}
      <div className="flex flex-wrap gap-2">
        {profile.domain_expertise.map((tag) => (
          <span key={tag} className="bg-violet-50 text-violet-700 text-xs font-medium px-2.5 py-1 rounded-full border border-violet-100">
            {tag}
          </span>
        ))}
      </div>

      {/* Track-specific info */}
      {speaker ? (
        <>
          <p className="text-sm text-gray-600 leading-relaxed">{profile.why_great_speaker}</p>
          <div>
            <p className="text-xs font-semibold text-gray-400 uppercase tracking-wide mb-2">Suggested Topics</p>
            <ul className="space-y-1">
              {profile.suggested_topics.map((t) => (
                <li key={t} className="flex items-center gap-2 text-sm text-gray-700">
                  <span className="w-1.5 h-1.5 rounded-full bg-violet-400 flex-shrink-0" />
                  {t}
                </li>
              ))}
            </ul>
          </div>
        </>
      ) : (
        <>
          <p className="text-sm text-gray-600 leading-relaxed">{(profile as ScoredMentorProfile).why_great_mentor}</p>
          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold text-gray-400 uppercase tracking-wide">Approachability</span>
            <span className={`text-xs font-semibold px-2.5 py-1 rounded-full ${approachabilityColor[(profile as ScoredMentorProfile).approachability_rating] ?? "bg-gray-100 text-gray-600"}`}>
              {(profile as ScoredMentorProfile).approachability_rating}
            </span>
          </div>
          <div>
            <p className="text-xs font-semibold text-gray-400 uppercase tracking-wide mb-2">Discussion Topics</p>
            <ul className="space-y-1">
              {(profile as ScoredMentorProfile).discussion_topics.map((t) => (
                <li key={t} className="flex items-center gap-2 text-sm text-gray-700">
                  <span className="w-1.5 h-1.5 rounded-full bg-fuchsia-400 flex-shrink-0" />
                  {t}
                </li>
              ))}
            </ul>
          </div>
        </>
      )}

      {/* Links */}
      {profile.links.length > 0 && (
        <div className="flex flex-wrap gap-2 pt-1">
          {profile.links.map((link) => (
            <a
              key={link.url}
              href={link.url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1 rounded-lg bg-gray-50 border border-gray-200 px-3 py-1 text-xs text-violet-600 hover:bg-violet-50 hover:border-violet-200 transition-colors"
            >
              🔗 {link.label ?? link.type}
            </a>
          ))}
        </div>
      )}

      <button
        onClick={onGenerateMessage}
        className="w-full rounded-xl bg-violet-600 hover:bg-violet-700 px-4 py-2.5 text-white text-sm font-semibold transition-colors"
      >
        ✉️ Generate Outreach Message
      </button>
    </div>
  );
}
