"use client";

import { FormattedText } from "@/components/chat/ChatMessage";

interface SummaryPanelProps {
  texts: { text: string }[];
}

export function SummaryPanel({ texts }: SummaryPanelProps) {
  const combined = texts.map((t) => t.text).join("\n");
  if (!combined.trim()) return null;

  // Extract title from first # heading if present
  const firstLine = combined.split("\n").find((l) => l.trim());
  const title = firstLine?.startsWith("# ")
    ? firstLine.slice(2).trim()
    : "Summary";
  const body = firstLine?.startsWith("# ")
    ? combined.replace(firstLine, "").trimStart()
    : combined;

  return (
    <div className="neo-border neo-shadow rounded-sm overflow-hidden mt-3">
      <div className="px-4 py-2.5 bg-black text-white flex items-center gap-2">
        <span className="text-xs font-mono opacity-50">✦</span>
        <span className="font-semibold text-sm">{title}</span>
      </div>
      <div className="p-5 bg-white text-sm space-y-1">
        <FormattedText text={body} />
      </div>
    </div>
  );
}
