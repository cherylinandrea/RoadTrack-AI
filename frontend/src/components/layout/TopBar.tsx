"use client";
import { RefreshCw } from "lucide-react";

interface Props {
  title: string;
  subtitle?: string;
  onRefresh?: () => void;
  lastUpdated?: string;
}

export default function TopBar({ title, subtitle, onRefresh, lastUpdated }: Props) {
  return (
    <header className="h-14 bg-slate-900 border-b border-slate-700 flex items-center justify-between px-6 sticky top-0 z-40">
      <div>
        <h1 className="text-white font-semibold text-base">{title}</h1>
        {subtitle && <p className="text-slate-400 text-xs">{subtitle}</p>}
      </div>
      <div className="flex items-center gap-3">
        {lastUpdated && (
          <span className="text-slate-500 text-xs">Updated {lastUpdated}</span>
        )}
        {onRefresh && (
          <button
            onClick={onRefresh}
            className="text-slate-400 hover:text-white p-1.5 rounded hover:bg-slate-700 transition-colors"
            title="Refresh data"
          >
            <RefreshCw size={15} />
          </button>
        )}
        {/* Live status dot */}
        <div className="flex items-center gap-2 text-xs text-green-400">
          <span className="w-2 h-2 bg-green-400 rounded-full animate-pulse" />
          Live
        </div>
      </div>
    </header>
  );
}
