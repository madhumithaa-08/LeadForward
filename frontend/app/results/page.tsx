"use client";

import { useEffect, useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { contextAnalyze, generateOutreach, type Track, type Intake, type Profile, type ScoredProfile } from "@/lib/api";
import ProfileCard from "@/components/ProfileCard";
import OutreachPanel from "@/components/OutreachPanel";
import LoadingState from "@/components/LoadingState";
import ErrorBanner from "@/components/ErrorBanner";

interface StoredData {
  track: Track;
  intake: Intake;
  profiles: Profile[];
}

export default function ResultsPage() {
  const router = useRouter();
  const [loading, setLoading] = useState(true);
  const [stage, setStage] = useState("Analyzing profiles…");
  const [error, setError] = useState<string | null>(null);
  const [track, setTrack] = useState<Track>("speaker");
  const [intake, setIntake] = useState<Intake | null>(null);
  const [scoredProfiles, setScoredProfiles] = useState<ScoredProfile[]>([]);
  const [outreachMessages, setOutreachMessages] = useState<Record<string, string>>({});
  const [outreachErrors, setOutreachErrors] = useState<Record<string, string>>({});
  const [generatingFor, setGeneratingFor] = useState<string | null>(null);

  const runPipeline = useCallback(async (data: StoredData) => {
    setTrack(data.track);
    setIntake(data.intake);
    setLoading(true);
    setError(null);
    try {
      if (data.profiles.length === 0) { setScoredProfiles([]); setLoading(false); return; }
      setStage("Analyzing profiles…");
      const contextResult = await contextAnalyze(data.track, data.intake, data.profiles);
      setScoredProfiles(contextResult.results);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const raw = sessionStorage.getItem("leadforward_results");
    if (!raw) { router.push("/"); return; }
    try { runPipeline(JSON.parse(raw)); } catch { router.push("/"); }
  }, [router, runPipeline]);

  async function handleGenerateMessage(profile: ScoredProfile) {
    if (!intake) return;
    const key = profile.name;
    setGeneratingFor(key);
    setOutreachErrors((prev) => ({ ...prev, [key]: "" }));
    try {
      const result = await generateOutreach(track, intake, profile);
      setOutreachMessages((prev) => ({ ...prev, [key]: result.message }));
    } catch (err) {
      setOutreachErrors((prev) => ({ ...prev, [key]: err instanceof Error ? err.message : "Failed to generate message" }));
    } finally {
      setGeneratingFor(null);
    }
  }

  if (loading) {
    return (
      <main className="flex min-h-[60vh] flex-col items-center justify-center p-8">
        <LoadingState stage={stage} />
      </main>
    );
  }

  if (error) {
    return (
      <main className="flex min-h-[60vh] flex-col items-center justify-center p-8 max-w-lg mx-auto">
        <ErrorBanner message={error} onRetry={() => { const raw = sessionStorage.getItem("leadforward_results"); if (raw) runPipeline(JSON.parse(raw)); }} />
      </main>
    );
  }

  return (
    <main>
      <div className="bg-gradient-to-r from-violet-600 to-fuchsia-500 py-12 px-6 text-center text-white">
        <h1 className="text-3xl font-extrabold mb-2">
          {track === "speaker" ? "🎤 Speaker Recommendations" : "🧭 Mentor Recommendations"}
        </h1>
        <p className="text-violet-100">
          {scoredProfiles.length > 0
            ? `Found ${scoredProfiles.length} match${scoredProfiles.length !== 1 ? "es" : ""} — sorted by relevance`
            : "No matches found"}
        </p>
      </div>

      <div className="max-w-2xl mx-auto px-6 py-12">
        {scoredProfiles.length === 0 ? (
          <div className="text-center py-16 bg-white rounded-2xl border border-violet-100">
            <span className="text-5xl mb-4 block">🔍</span>
            <p className="text-gray-700 font-semibold mb-2">No profiles found</p>
            <p className="text-gray-400 text-sm mb-6">Try broadening your search criteria or selecting a different state.</p>
            <button
              onClick={() => router.push(track === "speaker" ? "/speaker" : "/mentor")}
              className="rounded-xl bg-violet-600 hover:bg-violet-700 px-6 py-2.5 text-white font-semibold transition-colors"
            >
              Modify Search
            </button>
          </div>
        ) : (
          <div className="space-y-6">
            {scoredProfiles.map((profile) => {
              const key = profile.name;
              return (
                <div key={key} className="space-y-3">
                  <ProfileCard profile={profile} track={track} onGenerateMessage={() => handleGenerateMessage(profile)} />
                  {generatingFor === key && <LoadingState stage="Drafting your message…" />}
                  {outreachMessages[key] && (
                    <OutreachPanel
                      message={outreachMessages[key]}
                      onCopy={() => {}}
                      onRegenerate={() => handleGenerateMessage(profile)}
                      onEdit={(msg) => setOutreachMessages((prev) => ({ ...prev, [key]: msg }))}
                      error={outreachErrors[key] || null}
                    />
                  )}
                  {outreachErrors[key] && !outreachMessages[key] && (
                    <ErrorBanner message={outreachErrors[key]} onRetry={() => handleGenerateMessage(profile)} />
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>
    </main>
  );
}
