"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { speakerIntakeSchema, type SpeakerIntakeForm, INDIA_STATES } from "@/lib/validation";
import { scoutSearch } from "@/lib/api";

const inputClass = "w-full rounded-xl border border-gray-200 bg-white px-4 py-3 text-gray-800 focus:outline-none focus:ring-2 focus:ring-violet-400 transition";
const labelClass = "block text-sm font-semibold text-gray-700 mb-1.5";

export default function SpeakerIntakePage() {
  const router = useRouter();
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [submitting, setSubmitting] = useState(false);
  const [apiError, setApiError] = useState<string | null>(null);
  const [fields, setFields] = useState({
    event_name: "",
    topic_or_domain: "",
    audience_size: "",
    community_name: "",
    india_state: "",
  });

  function set(key: keyof typeof fields) {
    return (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) =>
      setFields((prev) => ({ ...prev, [key]: e.target.value }));
  }

  async function handleSubmit(e: React.MouseEvent<HTMLButtonElement>) {
    e.preventDefault();
    setErrors({});
    setApiError(null);

    const raw = {
      event_name: fields.event_name,
      topic_or_domain: fields.topic_or_domain,
      audience_size: fields.audience_size,
      community_name: fields.community_name,
      india_state: fields.india_state || undefined,
    };

    const result = speakerIntakeSchema.safeParse(raw);
    if (!result.success) {
      const fieldErrors: Record<string, string> = {};
      for (const issue of result.error.issues) {
        const key = issue.path[0] as string;
        if (!fieldErrors[key]) fieldErrors[key] = issue.message;
      }
      setErrors(fieldErrors);
      return;
    }

    setSubmitting(true);
    try {
      const intake: SpeakerIntakeForm = result.data;
      const response = await scoutSearch("speaker", intake);
      sessionStorage.setItem("leadforward_results", JSON.stringify({ track: "speaker", intake, profiles: response.profiles }));
      router.push("/results");
    } catch (err) {
      setApiError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main>
      <div className="bg-gradient-to-r from-violet-600 to-fuchsia-500 py-14 px-6 text-center text-white">
        <span className="text-4xl mb-3 block">🎤</span>
        <h1 className="text-3xl font-extrabold mb-2">Find a Speaker</h1>
        <p className="text-violet-100">Discover Indian women tech leaders for your event</p>
      </div>

      <div className="max-w-xl mx-auto px-6 py-12">
        <div className="bg-white rounded-2xl shadow-sm border border-violet-100 p-8">
          {apiError && (
            <div className="mb-6 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-red-700 text-sm">
              {apiError}
            </div>
          )}

          <div className="space-y-5">
            <div>
              <label htmlFor="event_name" className={labelClass}>Event Name</label>
              <input id="event_name" type="text" placeholder="e.g. TechSpark Summit 2025" className={inputClass} value={fields.event_name} onChange={set("event_name")} />
              {errors.event_name && <p className="mt-1 text-xs text-red-500">{errors.event_name}</p>}
            </div>

            <div>
              <label htmlFor="topic_or_domain" className={labelClass}>Topic or Domain</label>
              <input id="topic_or_domain" type="text" placeholder="e.g. AI/ML, Cybersecurity, Cloud" className={inputClass} value={fields.topic_or_domain} onChange={set("topic_or_domain")} />
              {errors.topic_or_domain && <p className="mt-1 text-xs text-red-500">{errors.topic_or_domain}</p>}
            </div>

            <div>
              <label htmlFor="audience_size" className={labelClass}>Expected Audience Size</label>
              <input id="audience_size" type="number" min="1" placeholder="e.g. 200" className={inputClass} value={fields.audience_size} onChange={set("audience_size")} />
              {errors.audience_size && <p className="mt-1 text-xs text-red-500">{errors.audience_size}</p>}
            </div>

            <div>
              <label htmlFor="community_name" className={labelClass}>Community / Organisation</label>
              <input id="community_name" type="text" placeholder="e.g. GDG Chennai, WTM Bangalore" className={inputClass} value={fields.community_name} onChange={set("community_name")} />
              {errors.community_name && <p className="mt-1 text-xs text-red-500">{errors.community_name}</p>}
            </div>

            <div>
              <label htmlFor="india_state" className={labelClass}>
                State <span className="text-gray-400 font-normal">(optional)</span>
              </label>
              <select id="india_state" className={inputClass} value={fields.india_state} onChange={set("india_state")}>
                <option value="">All of India</option>
                {INDIA_STATES.map((state) => (
                  <option key={state} value={state}>{state}</option>
                ))}
              </select>
            </div>

            <button
              onClick={handleSubmit}
              disabled={submitting}
              className="w-full rounded-xl bg-violet-600 hover:bg-violet-700 disabled:opacity-50 px-6 py-3 text-white font-semibold transition-colors mt-2"
            >
              {submitting ? "Searching…" : "Find Speakers →"}
            </button>
          </div>
        </div>
      </div>
    </main>
  );
}
