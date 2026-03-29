"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { mentorIntakeSchema, type MentorIntakeForm, INDIA_STATES } from "@/lib/validation";
import { scoutSearch } from "@/lib/api";

const inputClass = "w-full rounded-xl border border-gray-200 bg-white px-4 py-3 text-gray-800 focus:outline-none focus:ring-2 focus:ring-violet-400 transition";
const labelClass = "block text-sm font-semibold text-gray-700 mb-1.5";

export default function MentorIntakePage() {
  const router = useRouter();
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [submitting, setSubmitting] = useState(false);
  const [apiError, setApiError] = useState<string | null>(null);
  const [fields, setFields] = useState({
    student_name: "",
    what_to_learn: "",
    current_level: "",
    type_of_help: "",
    india_state: "",
  });

  function set(key: keyof typeof fields) {
    return (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) =>
      setFields((prev) => ({ ...prev, [key]: e.target.value }));
  }

  async function handleSubmit(e: React.MouseEvent<HTMLButtonElement>) {
    e.preventDefault();
    setErrors({});
    setApiError(null);

    const raw = {
      student_name: fields.student_name,
      what_to_learn: fields.what_to_learn,
      current_level: fields.current_level,
      type_of_help: fields.type_of_help,
      india_state: fields.india_state || undefined,
    };

    const result = mentorIntakeSchema.safeParse(raw);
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
      const intake: MentorIntakeForm = result.data;
      const response = await scoutSearch("mentor", intake);
      sessionStorage.setItem("leadforward_results", JSON.stringify({ track: "mentor", intake, profiles: response.profiles }));
      router.push("/results");
    } catch (err) {
      setApiError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main>
      <div className="bg-gradient-to-r from-fuchsia-600 to-violet-500 py-14 px-6 text-center text-white">
        <span className="text-4xl mb-3 block">🧭</span>
        <h1 className="text-3xl font-extrabold mb-2">Find a Mentor</h1>
        <p className="text-fuchsia-100">Connect with Indian women tech mentors who can guide your path</p>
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
              <label htmlFor="student_name" className={labelClass}>Your Name</label>
              <input id="student_name" type="text" placeholder="e.g. Priya Sharma" className={inputClass} value={fields.student_name} onChange={set("student_name")} />
              {errors.student_name && <p className="mt-1 text-xs text-red-500">{errors.student_name}</p>}
            </div>

            <div>
              <label htmlFor="what_to_learn" className={labelClass}>What do you want to learn?</label>
              <textarea id="what_to_learn" rows={3} placeholder="e.g. I want to learn machine learning and transition into a data science role" className={inputClass} value={fields.what_to_learn} onChange={set("what_to_learn")} />
              {errors.what_to_learn && <p className="mt-1 text-xs text-red-500">{errors.what_to_learn}</p>}
            </div>

            <div>
              <label htmlFor="current_level" className={labelClass}>Current Level</label>
              <select id="current_level" className={inputClass} value={fields.current_level} onChange={set("current_level")}>
                <option value="" disabled>Select your level</option>
                <option value="beginner">Beginner</option>
                <option value="intermediate">Intermediate</option>
                <option value="advanced">Advanced</option>
              </select>
              {errors.current_level && <p className="mt-1 text-xs text-red-500">{errors.current_level}</p>}
            </div>

            <div>
              <label htmlFor="type_of_help" className={labelClass}>Type of Help</label>
              <select id="type_of_help" className={inputClass} value={fields.type_of_help} onChange={set("type_of_help")}>
                <option value="" disabled>Select type of help</option>
                <option value="career-guidance">Career Guidance</option>
                <option value="technical-deep-dive">Technical Deep-Dive</option>
                <option value="project-review">Project Review</option>
                <option value="general-advice">General Advice</option>
              </select>
              {errors.type_of_help && <p className="mt-1 text-xs text-red-500">{errors.type_of_help}</p>}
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
              className="w-full rounded-xl bg-fuchsia-600 hover:bg-fuchsia-700 disabled:opacity-50 px-6 py-3 text-white font-semibold transition-colors mt-2"
            >
              {submitting ? "Searching…" : "Find Mentors →"}
            </button>
          </div>
        </div>
      </div>
    </main>
  );
}
