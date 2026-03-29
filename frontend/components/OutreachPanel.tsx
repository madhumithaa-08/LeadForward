"use client";

import { useState } from "react";

interface OutreachPanelProps {
  message: string;
  onCopy: () => void;
  onRegenerate: () => void;
  onEdit: (newMessage: string) => void;
  error?: string | null;
}

export default function OutreachPanel({ message, onCopy, onRegenerate, onEdit, error }: OutreachPanelProps) {
  const [copied, setCopied] = useState(false);

  function handleCopy() {
    navigator.clipboard.writeText(message);
    setCopied(true);
    onCopy();
    setTimeout(() => setCopied(false), 2000);
  }

  return (
    <div className="rounded-2xl border border-violet-200 bg-violet-50 p-6 space-y-4">
      <div className="flex items-center gap-2">
        <span className="text-lg">✉️</span>
        <h4 className="font-semibold text-violet-800">Outreach Message</h4>
      </div>

      <textarea
        className="w-full rounded-xl border border-violet-200 bg-white px-4 py-3 min-h-[180px] text-gray-800 text-sm focus:outline-none focus:ring-2 focus:ring-violet-400 transition"
        value={message}
        onChange={(e) => onEdit(e.target.value)}
        aria-label="Outreach message"
      />

      {error && <p className="text-sm text-red-600">{error}</p>}

      <div className="flex gap-3">
        <button
          onClick={handleCopy}
          className="rounded-xl border border-violet-200 bg-white hover:bg-violet-100 px-4 py-2 text-sm font-medium text-violet-700 transition-colors"
        >
          {copied ? "✓ Copied!" : "Copy"}
        </button>
        <button
          onClick={onRegenerate}
          className="rounded-xl bg-violet-600 hover:bg-violet-700 px-4 py-2 text-sm font-medium text-white transition-colors"
        >
          ↺ Regenerate
        </button>
      </div>
    </div>
  );
}
