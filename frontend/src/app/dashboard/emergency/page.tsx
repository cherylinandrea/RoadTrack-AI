"use client";
/**
 * Emergency Routing — /dashboard/emergency
 * Plan ambulance/fire truck routes that avoid damaged roads.
 */
import { useState } from "react";
import dynamic from "next/dynamic";
import { Ambulance, Navigation, Clock, AlertTriangle, Route } from "lucide-react";
import TopBar from "@/components/layout/TopBar";
import { computeRoute, type RouteResult, type RouteVariant } from "@/lib/api";

const DamageMap = dynamic(() => import("@/components/map/DamageMap"), { ssr: false });

const PRESETS = [
  { label: "GH → Apollo",  oLat: 9.9252,  oLng: 78.1198, dLat: 9.9312, dLng: 78.1135 },
  { label: "City Centre → MGMCH", oLat: 9.9195, oLng: 78.1250, dLat: 9.9045, dLng: 78.1180 },
];

const ROUTE_TYPE_COLORS = { fastest: "#3b82f6", safest: "#16a34a", balanced: "#ca8a04" };

export default function EmergencyPage() {
  const [oLat, setOLat] = useState("9.9252");
  const [oLng, setOLng] = useState("78.1198");
  const [dLat, setDLat] = useState("9.9312");
  const [dLng, setDLng] = useState("78.1135");
  const [result, setResult]   = useState<RouteResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [selected, setSelected] = useState<"fastest"|"safest"|"balanced">("balanced");
  const [error, setError]     = useState("");

  async function handleCompute() {
    setLoading(true); setError("");
    try {
      const r = await computeRoute({
        origin_lat:      parseFloat(oLat),
        origin_lng:      parseFloat(oLng),
        destination_lat: parseFloat(dLat),
        destination_lng: parseFloat(dLng),
        route_type:      selected,
      });
      setResult(r);
    } catch (e: any) {
      setError(e.message ?? "Route computation failed");
    } finally {
      setLoading(false);
    }
  }

  function applyPreset(p: typeof PRESETS[0]) {
    setOLat(String(p.oLat)); setOLng(String(p.oLng));
    setDLat(String(p.dLat)); setDLng(String(p.dLng));
  }

  const activeRoute = result?.routes[selected];

  return (
    <div className="flex flex-col min-h-screen">
      <TopBar title="Emergency Routing" subtitle="Damage-aware navigation for emergency services" />

      <div className="p-6 flex gap-4 flex-col lg:flex-row">

        {/* ── Left: Controls ─────────────────────────────────────── */}
        <div className="w-full lg:w-80 space-y-4">

          {/* Presets */}
          <div className="bg-slate-900 border border-slate-700 rounded-xl p-4">
            <p className="text-slate-400 text-xs font-medium mb-2">Quick Routes</p>
            <div className="flex flex-col gap-2">
              {PRESETS.map((p) => (
                <button
                  key={p.label}
                  onClick={() => applyPreset(p)}
                  className="text-left text-sm text-blue-400 hover:text-blue-300 bg-slate-800 hover:bg-slate-700 px-3 py-2 rounded-lg transition-colors"
                >
                  🏥 {p.label}
                </button>
              ))}
            </div>
          </div>

          {/* Coordinates */}
          <div className="bg-slate-900 border border-slate-700 rounded-xl p-4 space-y-3">
            <p className="text-white font-medium text-sm">Route Planner</p>
            {[
              { label:"Origin Lat",     val:oLat, set:setOLat },
              { label:"Origin Lng",     val:oLng, set:setOLng },
              { label:"Destination Lat",val:dLat, set:setDLat },
              { label:"Destination Lng",val:dLng, set:setDLng },
            ].map(({label,val,set}) => (
              <div key={label}>
                <label className="text-xs text-slate-400 mb-1 block">{label}</label>
                <input
                  value={val}
                  onChange={(e) => set(e.target.value)}
                  className="w-full bg-slate-800 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm focus:border-blue-500 outline-none"
                />
              </div>
            ))}

            {/* Route type */}
            <div>
              <label className="text-xs text-slate-400 mb-1 block">Priority</label>
              <div className="flex gap-2">
                {(["fastest","safest","balanced"] as const).map((t) => (
                  <button
                    key={t}
                    onClick={() => setSelected(t)}
                    className={`flex-1 text-xs py-1.5 rounded-lg capitalize font-medium transition-colors ${
                      selected === t
                        ? "text-white"
                        : "bg-slate-800 text-slate-400 hover:bg-slate-700"
                    }`}
                    style={selected === t ? { background: ROUTE_TYPE_COLORS[t] } : {}}
                  >
                    {t}
                  </button>
                ))}
              </div>
            </div>

            <button
              onClick={handleCompute}
              disabled={loading}
              className="w-full bg-red-600 hover:bg-red-500 disabled:opacity-50 text-white font-medium py-2.5 rounded-lg text-sm flex items-center justify-center gap-2 transition-colors"
            >
              <Navigation size={15} />
              {loading ? "Computing..." : "Compute Emergency Route"}
            </button>

            {error && <p className="text-red-400 text-xs">{error}</p>}
          </div>

          {/* Route results */}
          {result && (
            <div className="bg-slate-900 border border-slate-700 rounded-xl p-4 space-y-3">
              <p className="text-white font-medium text-sm">Route Comparison</p>
              {(["fastest","safest","balanced"] as const).map((t) => {
                const r = result.routes[t] as RouteVariant;
                return (
                  <div
                    key={t}
                    onClick={() => setSelected(t)}
                    className={`p-3 rounded-lg border cursor-pointer transition-colors ${
                      selected === t
                        ? "border-blue-500 bg-blue-900/20"
                        : "border-slate-700 bg-slate-800/50 hover:border-slate-500"
                    }`}
                  >
                    <div className="flex items-center justify-between mb-1.5">
                      <span className="text-sm font-semibold capitalize" style={{color: ROUTE_TYPE_COLORS[t]}}>
                        {r.label}
                      </span>
                      {selected === t && <span className="text-xs text-blue-400">Selected</span>}
                    </div>
                    <div className="grid grid-cols-2 gap-1 text-xs text-slate-400">
                      <span><Clock size={10} className="inline mr-1" />{r.duration_label}</span>
                      <span>{(r.distance_m/1000).toFixed(1)} km</span>
                      <span>⚠️ {r.defects_on_route} defects</span>
                      <span>Score {r.damage_score?.toFixed(0)}</span>
                    </div>
                    {r.warning && (
                      <div className="mt-1.5 flex items-center gap-1 text-xs text-red-400">
                        <AlertTriangle size={10} />{r.warning}
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          )}
        </div>

        {/* ── Right: Map ──────────────────────────────────────────── */}
        <div className="flex-1">
          {result ? (
            <div className="space-y-3">
              <div className="bg-slate-900 border border-slate-700 rounded-xl p-4 flex items-center gap-4 flex-wrap">
                <Ambulance size={20} className="text-red-400" />
                <div>
                  <p className="text-white text-sm font-semibold">{activeRoute?.label}</p>
                  <p className="text-slate-400 text-xs">{activeRoute?.description}</p>
                </div>
                <div className="ml-auto flex gap-6 text-center">
                  <div>
                    <p className="text-white font-bold">{activeRoute?.duration_label}</p>
                    <p className="text-slate-500 text-xs">Est. Time</p>
                  </div>
                  <div>
                    <p className="text-white font-bold">{((activeRoute?.distance_m??0)/1000).toFixed(1)} km</p>
                    <p className="text-slate-500 text-xs">Distance</p>
                  </div>
                  <div>
                    <p className="text-red-400 font-bold">{activeRoute?.defects_on_route}</p>
                    <p className="text-slate-500 text-xs">Defects on Route</p>
                  </div>
                </div>
              </div>
              <DamageMap geojson={null} height="calc(100vh - 280px)" />
            </div>
          ) : (
            <div className="h-full bg-slate-900 border border-slate-700 rounded-xl flex flex-col items-center justify-center gap-4">
              <Route size={48} className="text-slate-600" />
              <div className="text-center">
                <p className="text-white font-semibold">No Route Computed Yet</p>
                <p className="text-slate-400 text-sm mt-1">
                  Enter origin and destination on the left, then click Compute.
                </p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
