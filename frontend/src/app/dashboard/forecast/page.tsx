"use client";
/**
 * Forecast Page — /dashboard/forecast
 * 30-day road deterioration prediction powered by XGBoost.
 *
 * Shows:
 *  - Risk summary KPI cards (Critical / High / Medium / Low counts)
 *  - Segment table ranked by predicted future score
 *  - Click any segment → side panel with forecast curve + AI explanation
 *  - "What-If" simulator at the bottom
 */
import { useEffect, useState, useCallback } from "react";
import { TrendingDown, AlertTriangle, Activity, CheckCircle, Brain, Cpu } from "lucide-react";
import dynamic from "next/dynamic";

import TopBar         from "@/components/layout/TopBar";
import StatCard       from "@/components/ui/StatCard";
import SeverityBadge  from "@/components/ui/SeverityBadge";
import LoadingSpinner from "@/components/ui/LoadingSpinner";

// Lazy-load heavy chart (it imports recharts)
const ForecastChart = dynamic(() => import("@/components/charts/ForecastChart"), { ssr: false });

// Import types + functions from the additions file
// (In your project: these are appended to api.ts)
type SegmentForecast = {
  segment_id: number; segment_name: string; road_class: string;
  current_score: number; predicted_score: number; score_change: number;
  risk_category: string; urgency: string; color: string;
  top_drivers: { factor: string; detail: string; impact: string }[];
  model_used: string;
};
type ForecastCurvePoint = { day: number; score: number };

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function apiFetch(path: string) {
  const r = await fetch(`${API}${path}`);
  if (!r.ok) throw new Error(`${path} failed`);
  return r.json();
}

const RISK_COLORS: Record<string, string> = {
  Critical: "#dc2626", High: "#ea580c", Medium: "#ca8a04", Low: "#16a34a",
};

// ── What-If Simulator defaults ────────────────────────────────────────────
const SIM_DEFAULTS = {
  current_score: 65, score_7d_ago: 67, score_30d_ago: 70,
  crack_density: 4.5, pothole_count: 2,
  rainfall_7d_mm: 45, rainfall_30d_mm: 120,
  road_age_years: 8, traffic_volume: 5000,
  days_since_maintenance: 90, road_type: "urban_arterial",
};

export default function ForecastPage() {
  const [segments,    setSegments]    = useState<SegmentForecast[]>([]);
  const [riskCounts,  setRiskCounts]  = useState<Record<string, number>>({});
  const [modelInfo,   setModelInfo]   = useState<any>(null);
  const [selected,    setSelected]    = useState<any>(null);  // detailed segment with curve
  const [loading,     setLoading]     = useState(true);
  const [lastUpdate,  setLastUpdate]  = useState("");

  // What-If simulator state
  const [simInputs,   setSimInputs]   = useState(SIM_DEFAULTS);
  const [simResult,   setSimResult]   = useState<any>(null);
  const [simLoading,  setSimLoading]  = useState(false);

  const load = useCallback(async () => {
    try {
      const [segs, risk, info] = await Promise.all([
        apiFetch("/api/v1/forecast/segments?limit=50"),
        apiFetch("/api/v1/forecast/risk-summary"),
        apiFetch("/api/v1/forecast/model-info"),
      ]);
      setSegments(segs.segments);
      setRiskCounts(risk.risk_counts);
      setModelInfo(info);
      setLastUpdate(new Date().toLocaleTimeString("en-IN"));
    } catch (e) { console.error(e); }
    finally { setLoading(false); }
  }, []);

  useEffect(() => { load(); }, [load]);

  async function loadSegmentDetail(id: number) {
    try {
      const detail = await apiFetch(`/api/v1/forecast/segment/${id}`);
      setSelected(detail);
    } catch (e) { console.error(e); }
  }

  async function runSimulator() {
    setSimLoading(true);
    try {
      const r = await fetch(`${API}/api/v1/forecast/predict`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(simInputs),
      });
      setSimResult(await r.json());
    } catch (e) { console.error(e); }
    finally { setSimLoading(false); }
  }

  const criticalCount = riskCounts["Critical"] ?? 0;
  const highCount     = riskCounts["High"]     ?? 0;
  const medCount      = riskCounts["Medium"]   ?? 0;
  const lowCount      = riskCounts["Low"]      ?? 0;
  const totalSegs     = criticalCount + highCount + medCount + lowCount || 1;

  return (
    <div className="flex flex-col min-h-screen">
      <TopBar
        title="Deterioration Forecast"
        subtitle="XGBoost AI predicts road health 30 days ahead"
        onRefresh={load}
        lastUpdated={lastUpdate}
      />

      <div className="p-6 space-y-6">

        {/* ── Model status banner ─────────────────────────────────── */}
        {modelInfo && (
          <div className={`flex items-center gap-3 px-4 py-3 rounded-xl border text-sm ${
            modelInfo.loaded
              ? "bg-green-900/20 border-green-800 text-green-300"
              : "bg-yellow-900/20 border-yellow-800 text-yellow-300"
          }`}>
            <Cpu size={16} />
            {modelInfo.loaded ? (
              <>
                <span className="font-medium">XGBoost Model Active</span>
                <span className="text-slate-400 ml-2">
                  Trained on {modelInfo.n_training?.toLocaleString()} samples ·
                  RMSE {modelInfo.metrics?.rmse?.toFixed(2)} ·
                  R² {modelInfo.metrics?.r2?.toFixed(3)}
                </span>
              </>
            ) : (
              <>
                <span className="font-medium">Physics Fallback Mode</span>
                <span className="text-slate-400 ml-2">{modelInfo.message}</span>
                <span className="ml-auto text-xs">Run scripts 6 & 7 to activate AI model</span>
              </>
            )}
          </div>
        )}

        {/* ── Risk KPI Cards ──────────────────────────────────────── */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            { label:"Critical", count:criticalCount, color:"red",    icon:AlertTriangle, sub:"Predicted to fail in <30 days" },
            { label:"High",     count:highCount,     color:"orange", icon:TrendingDown,  sub:"Significant deterioration ahead" },
            { label:"Medium",   count:medCount,      color:"yellow", icon:Activity,      sub:"Moderate risk, monitor closely" },
            { label:"Low",      count:lowCount,      color:"green",  icon:CheckCircle,   sub:"Stable condition predicted" },
          ].map(({ label, count, color, icon, sub }) => (
            <StatCard
              key={label}
              title={`${label} Risk (30d)`}
              value={count}
              subtitle={sub}
              icon={icon}
              color={color as any}
            />
          ))}
        </div>

        {/* ── Main content: Table + Detail panel ──────────────────── */}
        <div className="flex gap-4 flex-col xl:flex-row">

          {/* Segments Table */}
          <div className="flex-1 bg-slate-900 border border-slate-700 rounded-xl">
            <div className="px-5 py-4 border-b border-slate-700 flex items-center justify-between">
              <div>
                <h3 className="text-white font-semibold text-sm">Road Segment Risk Ranking</h3>
                <p className="text-slate-500 text-xs mt-0.5">Sorted by predicted future score (worst first)</p>
              </div>
              <span className="text-slate-500 text-xs">{segments.length} segments</span>
            </div>

            {loading ? (
              <LoadingSpinner text="Running predictions..." />
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-slate-800 text-slate-400 text-xs">
                      {["Road","Type","Now","→ 30d","Change","Risk","Urgency",""].map(h => (
                        <th key={h} className="px-4 py-3 text-left font-medium whitespace-nowrap">{h}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {segments.length === 0 ? (
                      <tr><td colSpan={8} className="px-4 py-12 text-center text-slate-500">
                        No road segments. Run the seed script or add roads to the database.
                      </td></tr>
                    ) : segments.map((seg, i) => (
                      <tr
                        key={seg.segment_id}
                        className={`border-b border-slate-800/50 cursor-pointer transition-colors ${
                          selected?.segment_id === seg.segment_id
                            ? "bg-blue-900/20"
                            : "hover:bg-slate-800/40"
                        }`}
                        onClick={() => loadSegmentDetail(seg.segment_id)}
                      >
                        <td className="px-4 py-3">
                          <div>
                            <p className="text-white font-medium text-xs">{seg.segment_name}</p>
                            <p className="text-slate-500 text-xs">#{seg.segment_id}</p>
                          </div>
                        </td>
                        <td className="px-4 py-3 text-slate-400 text-xs capitalize">
                          {seg.road_class?.replace(/_/g," ")}
                        </td>
                        <td className="px-4 py-3">
                          <span className="text-white font-mono text-xs">{seg.current_score.toFixed(0)}</span>
                        </td>
                        <td className="px-4 py-3">
                          <span className="font-bold font-mono text-xs" style={{ color: seg.color }}>
                            {seg.predicted_score.toFixed(0)}
                          </span>
                        </td>
                        <td className="px-4 py-3">
                          <span className={`text-xs font-bold ${
                            seg.score_change < -5 ? "text-red-400" :
                            seg.score_change < 0  ? "text-orange-400" : "text-green-400"
                          }`}>
                            {seg.score_change > 0 ? "+" : ""}{seg.score_change.toFixed(1)}
                          </span>
                        </td>
                        <td className="px-4 py-3">
                          <span
                            className="text-xs font-semibold px-2 py-0.5 rounded"
                            style={{
                              background: (RISK_COLORS[seg.risk_category] ?? "#6b7280") + "22",
                              color: RISK_COLORS[seg.risk_category] ?? "#6b7280",
                            }}
                          >
                            {seg.risk_category}
                          </span>
                        </td>
                        <td className="px-4 py-3 text-slate-400 text-xs">{seg.urgency}</td>
                        <td className="px-4 py-3">
                          <button className="text-blue-400 text-xs hover:text-blue-300">
                            Details →
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          {/* Detail panel */}
          <div className="w-full xl:w-96 bg-slate-900 border border-slate-700 rounded-xl flex flex-col">
            {selected ? (
              <div className="p-5 space-y-5 overflow-y-auto">
                {/* Header */}
                <div className="flex items-start justify-between">
                  <div>
                    <p className="text-white font-semibold">{selected.segment_name}</p>
                    <p className="text-slate-400 text-xs capitalize mt-0.5">
                      {selected.road_class?.replace(/_/g," ")}
                    </p>
                  </div>
                  <span
                    className="text-sm font-bold px-3 py-1 rounded-lg"
                    style={{
                      background: (RISK_COLORS[selected.risk_category] ?? "#6b7280") + "22",
                      color: RISK_COLORS[selected.risk_category] ?? "#6b7280",
                    }}
                  >
                    {selected.risk_category}
                  </span>
                </div>

                {/* Forecast curve */}
                {selected.forecast_curve && (
                  <div>
                    <p className="text-slate-400 text-xs font-medium mb-3">30-Day Forecast Curve</p>
                    <ForecastChart
                      data={selected.forecast_curve}
                      currentScore={selected.current_score}
                      predictedScore={selected.predicted_score}
                      color={selected.color}
                      segmentName={String(selected.segment_id)}
                    />
                  </div>
                )}

                {/* AI explanation */}
                <div>
                  <div className="flex items-center gap-2 mb-3">
                    <Brain size={14} className="text-purple-400" />
                    <p className="text-slate-400 text-xs font-medium">AI Explanation — Why this road will deteriorate</p>
                  </div>
                  <div className="space-y-2">
                    {selected.top_drivers?.map((d: any, i: number) => (
                      <div key={i} className="bg-slate-800 rounded-lg p-3">
                        <div className="flex items-center justify-between mb-1">
                          <p className="text-white text-xs font-semibold">{d.factor}</p>
                          <span className={`text-xs px-1.5 py-0.5 rounded ${
                            d.impact === "high"   ? "bg-red-900/40 text-red-300" :
                            d.impact === "medium" ? "bg-yellow-900/40 text-yellow-300" :
                            "bg-green-900/40 text-green-300"
                          }`}>
                            {d.impact}
                          </span>
                        </div>
                        <p className="text-slate-400 text-xs">{d.detail}</p>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Input features used */}
                {selected.input_features && (
                  <div>
                    <p className="text-slate-400 text-xs font-medium mb-2">Input Features Used</p>
                    <div className="space-y-1">
                      {Object.entries(selected.input_features).map(([k, v]) => (
                        <div key={k} className="flex justify-between text-xs">
                          <span className="text-slate-500 capitalize">{k.replace(/_/g," ")}</span>
                          <span className="text-white font-mono">{String(v)}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Action */}
                <div className="pt-2">
                  <p className="text-sm font-medium mb-2" style={{color: selected.color}}>
                    Recommended Action
                  </p>
                  <p className="text-slate-300 text-sm">{selected.urgency}</p>
                  <button className="mt-3 w-full bg-blue-600 hover:bg-blue-500 text-white text-sm py-2 rounded-lg transition-colors">
                    Create Maintenance Order
                  </button>
                </div>
              </div>
            ) : (
              <div className="flex-1 flex flex-col items-center justify-center p-6 text-center gap-3">
                <TrendingDown size={36} className="text-slate-600" />
                <p className="text-slate-400 text-sm font-medium">Select a road segment</p>
                <p className="text-slate-500 text-xs">
                  Click any row in the table to see its 30-day forecast curve and AI explanation.
                </p>
              </div>
            )}
          </div>
        </div>

        {/* ── What-If Simulator ────────────────────────────────────── */}
        <div className="bg-slate-900 border border-slate-700 rounded-xl p-5">
          <div className="flex items-center gap-2 mb-4">
            <Brain size={18} className="text-purple-400" />
            <h3 className="text-white font-semibold text-sm">What-If Simulator</h3>
            <span className="text-slate-500 text-xs ml-2">
              — Ask: "What happens if we delay maintenance by 90 days?"
            </span>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 mb-4">
            {[
              { key: "current_score",          label: "Current Score",    min: 0,    max: 100, step: 1   },
              { key: "crack_density",          label: "Crack Density",    min: 0,    max: 20,  step: 0.5 },
              { key: "pothole_count",          label: "Pothole Count",    min: 0,    max: 20,  step: 1   },
              { key: "rainfall_30d_mm",        label: "Rainfall 30d (mm)",min: 0,    max: 500, step: 10  },
              { key: "days_since_maintenance", label: "Days Since Maint.",min: 0,    max: 365, step: 10  },
              { key: "road_age_years",         label: "Road Age (yrs)",   min: 0,    max: 30,  step: 1   },
            ].map(({ key, label, min, max, step }) => (
              <div key={key}>
                <label className="text-xs text-slate-400 mb-1 block">{label}</label>
                <div className="flex items-center gap-2">
                  <input
                    type="range"
                    min={min} max={max} step={step}
                    value={(simInputs as any)[key]}
                    onChange={(e) => setSimInputs(prev => ({
                      ...prev, [key]: parseFloat(e.target.value)
                    }))}
                    className="flex-1 accent-blue-500"
                  />
                  <span className="text-white text-xs w-8 text-right font-mono">
                    {(simInputs as any)[key]}
                  </span>
                </div>
              </div>
            ))}
          </div>

          <div className="flex items-center gap-4 flex-wrap">
            <button
              onClick={runSimulator}
              disabled={simLoading}
              className="bg-purple-600 hover:bg-purple-500 disabled:opacity-50 text-white px-6 py-2 rounded-lg text-sm font-medium flex items-center gap-2 transition-colors"
            >
              <Brain size={15} />
              {simLoading ? "Predicting..." : "Run Prediction"}
            </button>

            {simResult && (
              <div className="flex items-center gap-6 bg-slate-800 px-5 py-3 rounded-lg flex-wrap">
                <div className="text-center">
                  <p className="text-xs text-slate-400">Predicted (30d)</p>
                  <p className="text-xl font-bold" style={{ color: simResult.color }}>
                    {simResult.predicted_score}
                  </p>
                </div>
                <div className="text-center">
                  <p className="text-xs text-slate-400">Score Change</p>
                  <p className={`text-lg font-bold ${simResult.score_change < 0 ? "text-red-400" : "text-green-400"}`}>
                    {simResult.score_change > 0 ? "+" : ""}{simResult.score_change}
                  </p>
                </div>
                <div className="text-center">
                  <p className="text-xs text-slate-400">Risk Category</p>
                  <p className="text-lg font-bold" style={{ color: simResult.color }}>
                    {simResult.risk_category}
                  </p>
                </div>
                <div>
                  <p className="text-xs text-slate-400">Action</p>
                  <p className="text-sm text-white font-medium">{simResult.urgency}</p>
                </div>
              </div>
            )}
          </div>

          {simResult?.top_drivers && (
            <div className="mt-4 flex gap-2 flex-wrap">
              {simResult.top_drivers.map((d: any, i: number) => (
                <div key={i} className="bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-xs">
                  <span className="text-white font-medium">{d.factor}</span>
                  <span className="text-slate-400 ml-2">{d.detail}</span>
                </div>
              ))}
            </div>
          )}
        </div>

      </div>
    </div>
  );
}
