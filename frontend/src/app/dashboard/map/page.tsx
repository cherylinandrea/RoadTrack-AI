"use client";
/**
 * Live Detection Map — /dashboard/map
 * Shows all detected defects on an interactive Leaflet map
 * with filters for severity, class, and status.
 */
import { useEffect, useState, useCallback } from "react";
import dynamic from "next/dynamic";
import { Filter, Layers } from "lucide-react";

import TopBar      from "@/components/layout/TopBar";
import SeverityBadge from "@/components/ui/SeverityBadge";
import LoadingSpinner from "@/components/ui/LoadingSpinner";
import { getGeoJSON, type GeoJSON, type GeoJSONFeature, IMAGE_URL } from "@/lib/api";

// Leaflet cannot run on the server — load it only on the client
const DamageMap = dynamic(() => import("@/components/map/DamageMap"), { ssr: false });

const CLASS_OPTIONS = [
  { value: "",                      label: "All Types"            },
  { value: "pothole",               label: "Pothole"              },
  { value: "alligator_cracking",    label: "Alligator Cracking"   },
  { value: "longitudinal_cracking", label: "Longitudinal Cracking"},
  { value: "transverse_cracking",   label: "Transverse Cracking"  },
  { value: "edge_cracking",         label: "Edge Cracking"        },
  { value: "rutting",               label: "Rutting"              },
  { value: "patching",              label: "Patching"             },
];

export default function MapPage() {
  const [geojson,       setGeojson]       = useState<GeoJSON | null>(null);
  const [selectedDefect, setSelectedDefect] = useState<GeoJSONFeature | null>(null);
  const [loading,       setLoading]       = useState(true);
  const [minSeverity,   setMinSeverity]   = useState(0);
  const [lastUpdate,    setLastUpdate]    = useState("");

  const load = useCallback(async () => {
    try {
      const data = await getGeoJSON(minSeverity || undefined, "open");
      setGeojson(data);
      setLastUpdate(new Date().toLocaleTimeString("en-IN"));
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  }, [minSeverity]);

  useEffect(() => { load(); }, [load]);

  // Auto-refresh every 30 seconds
  useEffect(() => {
    const interval = setInterval(load, 30_000);
    return () => clearInterval(interval);
  }, [load]);

  const total  = geojson?.features.length ?? 0;
  const crit   = geojson?.features.filter((f) => f.properties.severity >= 76).length ?? 0;

  return (
    <div className="flex flex-col min-h-screen">
      <TopBar
        title="Live Detection Map"
        subtitle={`${total} defects shown${crit > 0 ? ` · ${crit} critical` : ""}`}
        onRefresh={load}
        lastUpdated={lastUpdate}
      />

      <div className="p-4 flex gap-4 flex-col lg:flex-row h-[calc(100vh-56px)]">

        {/* ── Map ─────────────────────────────────────────────────── */}
        <div className="flex-1 flex flex-col gap-3">
          {/* Filter bar */}
          <div className="flex items-center gap-3 bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 flex-wrap">
            <Filter size={14} className="text-slate-400" />
            <span className="text-slate-400 text-xs">Min Severity:</span>
            {[0, 20, 40, 60, 76].map((v) => (
              <button
                key={v}
                onClick={() => setMinSeverity(v)}
                className={`text-xs px-2.5 py-1 rounded transition-colors ${
                  minSeverity === v
                    ? "bg-blue-600 text-white"
                    : "bg-slate-800 text-slate-400 hover:bg-slate-700"
                }`}
              >
                {v === 0 ? "All" : v === 76 ? "Critical+" : `${v}+`}
              </button>
            ))}
            <span className="ml-auto text-xs text-slate-500">{total} defects on map</span>
          </div>

          {/* The map */}
          {loading ? (
            <div className="flex-1 flex items-center justify-center">
              <LoadingSpinner text="Loading map data..." />
            </div>
          ) : (
            <div className="flex-1">
              <DamageMap
                geojson={geojson}
                height="100%"
                onDefectClick={setSelectedDefect}
              />
            </div>
          )}
        </div>

        {/* ── Side panel: selected defect detail ──────────────────── */}
        <div className="w-full lg:w-72 bg-slate-900 border border-slate-700 rounded-xl flex flex-col">
          {selectedDefect ? (
            <div className="p-4 flex flex-col gap-4 overflow-y-auto">
              <div className="flex items-start justify-between">
                <div>
                  <p className="text-white font-semibold text-sm capitalize">
                    {selectedDefect.properties.class.replace(/_/g, " ")}
                  </p>
                  <p className="text-slate-400 text-xs mt-0.5">
                    Defect #{selectedDefect.properties.id}
                  </p>
                </div>
                <SeverityBadge label={selectedDefect.properties.label} />
              </div>

              {/* Severity bar */}
              <div>
                <div className="flex justify-between text-xs text-slate-400 mb-1.5">
                  <span>Severity Score</span>
                  <span className="text-white font-bold">
                    {selectedDefect.properties.severity.toFixed(1)} / 100
                  </span>
                </div>
                <div className="h-2 bg-slate-800 rounded-full">
                  <div
                    className="h-full rounded-full transition-all"
                    style={{
                      width: `${selectedDefect.properties.severity}%`,
                      background: selectedDefect.properties.color,
                    }}
                  />
                </div>
              </div>

              {/* Image */}
              {selectedDefect.properties.image_url && (
                <div>
                  <p className="text-xs text-slate-400 mb-1.5">Evidence Photo</p>
                  <img
                    src={IMAGE_URL(selectedDefect.properties.image_url) ?? ""}
                    alt="Road damage"
                    className="w-full h-36 object-cover rounded-lg border border-slate-700"
                    onError={(e) => { (e.target as HTMLImageElement).style.display = "none"; }}
                  />
                </div>
              )}

              {/* Meta */}
              <div className="space-y-2 text-xs">
                {[
                  ["Status",   selectedDefect.properties.status],
                  ["Coordinates", `${selectedDefect.geometry.coordinates[1].toFixed(5)}, ${selectedDefect.geometry.coordinates[0].toFixed(5)}`],
                  ["Detected", new Date(selectedDefect.properties.detected_at).toLocaleString("en-IN")],
                ].map(([label, val]) => (
                  <div key={label} className="flex justify-between">
                    <span className="text-slate-400">{label}</span>
                    <span className="text-white capitalize">{val}</span>
                  </div>
                ))}
              </div>

              {/* Actions */}
              <div className="flex gap-2 mt-auto pt-2">
                <button className="flex-1 bg-blue-600 hover:bg-blue-500 text-white text-xs py-2 rounded-lg transition-colors">
                  Assign Repair
                </button>
                <button className="flex-1 bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs py-2 rounded-lg transition-colors">
                  Mark Resolved
                </button>
              </div>
            </div>
          ) : (
            <div className="flex-1 flex flex-col items-center justify-center p-6 text-center">
              <Layers size={32} className="text-slate-600 mb-3" />
              <p className="text-slate-400 text-sm font-medium">Click any marker</p>
              <p className="text-slate-500 text-xs mt-1">
                Select a defect on the map to see full details, evidence photo, and actions.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
