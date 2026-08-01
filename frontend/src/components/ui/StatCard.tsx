"use client";
import { LucideIcon } from "lucide-react";
import { clsx } from "clsx";

interface Props {
  title: string;
  value: string | number;
  subtitle?: string;
  icon: LucideIcon;
  trend?: "up" | "down" | "neutral";
  trendLabel?: string;
  color?: "blue" | "red" | "orange" | "green" | "yellow" | "gray";
}

const COLOR_MAP = {
  blue:   "bg-blue-900/40 text-blue-400   border-blue-800",
  red:    "bg-red-900/40   text-red-400   border-red-800",
  orange: "bg-orange-900/40 text-orange-400 border-orange-800",
  green:  "bg-green-900/40 text-green-400 border-green-800",
  yellow: "bg-yellow-900/40 text-yellow-400 border-yellow-800",
  gray:   "bg-slate-800    text-slate-400 border-slate-700",
};

export default function StatCard({
  title, value, subtitle, icon: Icon,
  trend, trendLabel, color = "blue",
}: Props) {
  return (
    <div className={clsx(
      "rounded-xl border p-5 flex flex-col gap-3",
      COLOR_MAP[color]
    )}>
      <div className="flex items-center justify-between">
        <p className="text-slate-400 text-sm font-medium">{title}</p>
        <Icon size={18} className="opacity-70" />
      </div>
      <div>
        <p className="text-2xl font-bold text-white">{value}</p>
        {subtitle && <p className="text-xs text-slate-500 mt-0.5">{subtitle}</p>}
      </div>
      {trendLabel && (
        <p className={clsx("text-xs font-medium", {
          "text-red-400":   trend === "up",
          "text-green-400": trend === "down",
          "text-slate-400": trend === "neutral",
        })}>
          {trendLabel}
        </p>
      )}
    </div>
  );
}
