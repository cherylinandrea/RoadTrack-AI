"use client";
/**
 * Dashboard Overview Page — /dashboard
 * Shows KPI cards + defect trend + class breakdown + top roads table
 */
import { useEffect, useState, useCallback } from "react";
import {
  AlertTriangle, CheckCircle, Activity, Shield,
  TrendingUp, Clock, Map,
} from "lucide-react";
import dynamic from "next/dynamic";

import TopBar      from "@/components/layout/TopBar";
import StatCard    from "@/components/ui/StatCard";
import SeverityBadge from "@/components/ui/SeverityBadge";
import LoadingSpinner from "@/components/ui/LoadingSpinner";
import TrendLine   from "@/components/charts/TrendLine";
import DefectDonut from "@/components/charts/DefectDonut";
import {
  getDashboardOverview, getByClass, getTrend, getTopRoads,
  type DashboardOverview,
} from "@/lib/api";

export default function DashboardPage() {
  const [overview,  setOverview]  = useState<DashboardOverview | null>(null);
  const [byClass,   setByClass]   = useState<any[]>([]);
  const [trend,     setTrend]     = useState<any[]>([]);
  const [topRoads,  setTopRoads]  = useState<any[]>([]);
  const [loading,   setLoading]   = useState(true);
  const [lastUpdate, setLastUpdate] = useState("");

  const load = useCallback(async () => {
    try {
      const [ov, cl, tr, roads] = await Promise.all([
        getDashboardOverview(),
        getByClass(),
        getTrend(30),
        getTopRoads(8),
      ]);
      setOverview(ov);
      setByClass(cl.data);
      setTrend(tr.trend);
      setTopRoads(roads.roads);
      setLastUpdate(new Date().toLocaleTimeString("en-IN"));
    } catch (e) {
      console.error("Dashboard load failed:", e);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  if (loading) return (
    <div className="flex flex-col min-h-screen">
      <TopBar title="Overview" subtitle="City Road Health Dashboard" />
      <LoadingSpinner text="Loading dashboard data..." />
    </div>
  );

  const healthColor =
    (overview?.city_health_score ?? 100) >= 70 ? "green" :
    (overview?.city_health_score ?? 100) >= 50 ? "yellow" : "red";

  return (
    <div className="flex flex-col min-h-screen">
      <TopBar
        title="Overview"
        subtitle="City Road Health Dashboard"
        onRefresh={load}
        lastUpdated={lastUpdate}
      />

      <div className="p-6 space-y-6">

        {/* ── KPI Cards ─────────────────────────────────────────────── */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard
            title="City Health Score"
            value={`${overview?.city_health_score ?? 0}/100`}
            subtitle="Higher is better"
            icon={Shield}
            color={healthColor}
          />
          <StatCard
            title="Total Defects"
            value={overview?.total_defects ?? 0}
            subtitle="All time"
            icon={AlertTriangle}
            color="blue"
          />
          <StatCard
            title="Critical Defects"
            value={overview?.critical_defects ?? 0}
            subtitle="Score ≥ 76 — needs urgent action"
            icon={TrendingUp}
            color="red"
            trend="up"
            trendLabel={`${overview?.critical_defects ?? 0} roads need immediate repair`}
          />
          <StatCard
            title="Detected Today"
            value={overview?.detected_today ?? 0}
            subtitle="Last 24 hours"
            icon={Clock}
            color="orange"
          />
        </div>

        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard
            title="Open Defects"
            value={overview?.open_defects ?? 0}
            subtitle="Awaiting maintenance"
            icon={Activity}
            color="yellow"
          />
          <StatCard
            title="Resolved"
            value={overview?.resolved_defects ?? 0}
            subtitle="Successfully repaired"
            icon={CheckCircle}
            color="green"
          />
          <StatCard
            title="Avg Severity"
            value={`${(overview?.avg_severity ?? 0).toFixed(1)}`}
            subtitle="Across all open defects"
            icon={AlertTriangle}
            color="orange"
          />
          <StatCard
            title="Resolution Rate"
            value={
              overview && overview.total_defects > 0
                ? `${Math.round((overview.resolved_defects / overview.total_defects) * 100)}%`
                : "—"
            }
            subtitle="Defects resolved"
            icon={CheckCircle}
            color="green"
          />
        </div>

        {/* ── Charts Row ────────────────────────────────────────────── */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {/* Trend */}
          <div className="bg-slate-900 border border-slate-700 rounded-xl p-5">
            <h3 className="text-white font-semibold text-sm mb-4">
              Defect Detection Trend — Last 30 Days
            </h3>
            <TrendLine data={trend} />
          </div>

          {/* Donut */}
          <div className="bg-slate-900 border border-slate-700 rounded-xl p-5">
            <h3 className="text-white font-semibold text-sm mb-4">
              Defects by Type
            </h3>
            <DefectDonut data={byClass} />
          </div>
        </div>

        {/* ── Top Damaged Roads Table ───────────────────────────────── */}
        <div className="bg-slate-900 border border-slate-700 rounded-xl">
          <div className="px-5 py-4 border-b border-slate-700 flex items-center justify-between">
            <h3 className="text-white font-semibold text-sm">Top Damaged Road Segments</h3>
            <a href="/dashboard/maintenance" className="text-blue-400 text-xs hover:underline">
              View All →
            </a>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-800">
                  {["Rank", "Road Name", "Type", "Health", "Defects", "Max Severity", "Action"].map((h) => (
                    <th key={h} className="px-4 py-3 text-left text-xs text-slate-400 font-medium">
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {topRoads.length === 0 ? (
                  <tr>
                    <td colSpan={7} className="px-4 py-8 text-center text-slate-500 text-sm">
                      No road data yet. Upload images to detect defects.
                    </td>
                  </tr>
                ) : (
                  topRoads.map((road, i) => (
                    <tr key={road.id} className="border-b border-slate-800/50 hover:bg-slate-800/30">
                      <td className="px-4 py-3 text-slate-400 font-mono">#{i + 1}</td>
                      <td className="px-4 py-3 text-white font-medium">
                        {road.name ?? "Unnamed Segment"}
                      </td>
                      <td className="px-4 py-3 text-slate-400 capitalize">
                        {road.road_class?.replace(/_/g, " ") ?? "—"}
                      </td>
                      <td className="px-4 py-3">
                        <div className="flex items-center gap-2">
                          <div className="w-16 h-1.5 bg-slate-700 rounded-full">
                            <div
                              className="h-full rounded-full bg-blue-500"
                              style={{ width: `${road.health_score}%` }}
                            />
                          </div>
                          <span className="text-xs text-slate-400">{road.health_score?.toFixed(0)}</span>
                        </div>
                      </td>
                      <td className="px-4 py-3 text-white">{road.defect_count}</td>
                      <td className="px-4 py-3">
                        {road.max_severity != null ? (
                          <SeverityBadge
                            label={
                              road.max_severity >= 76 ? "Critical" :
                              road.max_severity >= 61 ? "High" :
                              road.max_severity >= 41 ? "Moderate" : "Low"
                            }
                          />
                        ) : "—"}
                      </td>
                      <td className="px-4 py-3">
                        <button className="text-xs text-blue-400 hover:text-blue-300 border border-blue-800 hover:border-blue-600 px-2 py-1 rounded transition-colors">
                          Assign
                        </button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>

        {/* ── Quick note if no data ─────────────────────────────────── */}
        {overview?.total_defects === 0 && (
          <div className="bg-blue-950/40 border border-blue-800 rounded-xl p-6 text-center">
            <Map size={32} className="text-blue-400 mx-auto mb-3" />
            <p className="text-white font-semibold mb-1">No defects in database yet</p>
            <p className="text-slate-400 text-sm mb-4">
              Upload a road image using the API at{" "}
              <a href="http://localhost:8000/docs" target="_blank" className="text-blue-400 underline">
                localhost:8000/docs
              </a>{" "}
              → POST /api/v1/detect to see live data here.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
