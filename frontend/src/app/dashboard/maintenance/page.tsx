"use client";
/**
 * Maintenance Prioritization — /dashboard/maintenance
 * Ranked list of all defects ordered by priority score.
 */
import { useEffect, useState, useCallback } from "react";
import { Wrench, ArrowUpDown, CheckCircle } from "lucide-react";
import TopBar from "@/components/layout/TopBar";
import SeverityBadge from "@/components/ui/SeverityBadge";
import LoadingSpinner from "@/components/ui/LoadingSpinner";
import { getDefects, type Defect, IMAGE_URL } from "@/lib/api";

const STATUS_TABS = ["open", "assigned", "resolved"] as const;

export default function MaintenancePage() {
  const [defects,   setDefects]   = useState<Defect[]>([]);
  const [loading,   setLoading]   = useState(true);
  const [tab,       setTab]       = useState<typeof STATUS_TABS[number]>("open");
  const [minSev,    setMinSev]    = useState(0);
  const [lastUpdate, setLastUpdate] = useState("");

  const load = useCallback(async () => {
    try {
      const res = await getDefects({ status: tab, min_severity: minSev || undefined, limit: 100 });
      setDefects(res.defects);
      setLastUpdate(new Date().toLocaleTimeString("en-IN"));
    } catch (e) { console.error(e); }
    finally { setLoading(false); }
  }, [tab, minSev]);

  useEffect(() => { setLoading(true); load(); }, [load]);

  return (
    <div className="flex flex-col min-h-screen">
      <TopBar title="Maintenance Prioritization" subtitle="AI-ranked repair queue" onRefresh={load} lastUpdated={lastUpdate} />

      <div className="p-6 space-y-4">
        {/* Tabs + Filters */}
        <div className="flex items-center gap-4 flex-wrap">
          <div className="flex bg-slate-900 border border-slate-700 rounded-lg p-1 gap-1">
            {STATUS_TABS.map((s) => (
              <button
                key={s}
                onClick={() => setTab(s)}
                className={`px-4 py-1.5 rounded text-sm font-medium capitalize transition-colors ${
                  tab === s ? "bg-blue-600 text-white" : "text-slate-400 hover:text-white"
                }`}
              >
                {s}
              </button>
            ))}
          </div>
          <select
            value={minSev}
            onChange={(e) => setMinSev(Number(e.target.value))}
            className="bg-slate-900 border border-slate-700 text-slate-300 text-sm rounded-lg px-3 py-2"
          >
            {[[0,"All Severities"],[40,"Moderate+"],[60,"High+"],[76,"Critical+"]].map(([v,l]) => (
              <option key={v} value={v}>{l}</option>
            ))}
          </select>
          <span className="text-slate-400 text-sm ml-auto">{defects.length} defects</span>
        </div>

        {/* Table */}
        <div className="bg-slate-900 border border-slate-700 rounded-xl overflow-hidden">
          {loading ? (
            <LoadingSpinner text="Loading defects..." />
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400 text-xs">
                    {["Priority","Type","Severity","Score","Confidence","Reported By","Detected","Status","Actions"].map(h => (
                      <th key={h} className="px-4 py-3 text-left font-medium whitespace-nowrap">{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {defects.length === 0 ? (
                    <tr><td colSpan={9} className="px-4 py-12 text-center text-slate-500">
                      No {tab} defects found.
                    </td></tr>
                  ) : (
                    defects.map((d, i) => (
                      <tr key={d.id} className="border-b border-slate-800/50 hover:bg-slate-800/30">
                        <td className="px-4 py-3 text-slate-500 font-mono text-xs">#{i + 1}</td>
                        <td className="px-4 py-3">
                          <div className="flex items-center gap-2">
                            {d.image_url && (
                              <img
                                src={IMAGE_URL(d.image_url) ?? ""}
                                alt=""
                                className="w-8 h-8 rounded object-cover border border-slate-700"
                                onError={(e) => { (e.target as HTMLImageElement).style.display="none"; }}
                              />
                            )}
                            <div>
                              <p className="text-white font-medium capitalize text-xs">
                                {d.class?.replace(/_/g," ")}
                              </p>
                              <p className="text-slate-500 text-xs">ID #{d.id}</p>
                            </div>
                          </div>
                        </td>
                        <td className="px-4 py-3"><SeverityBadge label={d.severity_label ?? "Monitor"} /></td>
                        <td className="px-4 py-3">
                          <div className="flex items-center gap-2">
                            <div className="w-14 h-1.5 bg-slate-800 rounded-full">
                              <div className="h-full rounded-full bg-blue-500" style={{ width:`${d.severity}%` }} />
                            </div>
                            <span className="text-white text-xs">{d.severity?.toFixed(1)}</span>
                          </div>
                        </td>
                        <td className="px-4 py-3 text-slate-300 text-xs">{((d.confidence ?? 0)*100).toFixed(0)}%</td>
                        <td className="px-4 py-3 text-slate-400 text-xs capitalize">{d.reported_by}</td>
                        <td className="px-4 py-3 text-slate-400 text-xs whitespace-nowrap">
                          {d.detected_at ? new Date(d.detected_at).toLocaleDateString("en-IN") : "—"}
                        </td>
                        <td className="px-4 py-3">
                          <span className={`text-xs px-2 py-0.5 rounded capitalize ${
                            d.status === "resolved" ? "bg-green-900/40 text-green-300" :
                            d.status === "assigned" ? "bg-blue-900/40 text-blue-300" :
                            "bg-orange-900/40 text-orange-300"
                          }`}>{d.status}</span>
                        </td>
                        <td className="px-4 py-3">
                          <div className="flex gap-1.5">
                            <button className="text-xs text-blue-400 hover:text-blue-300 border border-blue-900 hover:border-blue-700 px-2 py-1 rounded transition-colors">
                              Assign
                            </button>
                            {d.status !== "resolved" && (
                              <button className="text-xs text-green-400 hover:text-green-300 border border-green-900 hover:border-green-700 px-2 py-1 rounded transition-colors">
                                <CheckCircle size={10} className="inline mr-0.5" />
                                Fix
                              </button>
                            )}
                          </div>
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
