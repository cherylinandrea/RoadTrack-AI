"use client";
import { clsx } from "clsx";

const BADGE_MAP: Record<string, string> = {
  Emergency: "bg-red-950  text-red-300  border border-red-800",
  Critical:  "bg-red-900  text-red-200  border border-red-700",
  High:      "bg-orange-900 text-orange-300 border border-orange-700",
  Moderate:  "bg-yellow-900 text-yellow-300 border border-yellow-700",
  Low:       "bg-green-900 text-green-300 border border-green-700",
  Monitor:   "bg-slate-800 text-slate-400 border border-slate-600",
};

export default function SeverityBadge({ label }: { label: string }) {
  return (
    <span className={clsx("px-2 py-0.5 rounded text-xs font-semibold", BADGE_MAP[label] ?? BADGE_MAP.Monitor)}>
      {label}
    </span>
  );
}
