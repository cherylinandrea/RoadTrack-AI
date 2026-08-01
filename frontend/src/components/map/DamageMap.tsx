"use client";
/**
 * DamageMap.tsx — Leaflet map showing all detected road defects
 *
 * Uses react-leaflet to render:
 *   - Colored circle markers per defect (color = severity)
 *   - Popup on click showing defect details + photo
 *   - Heatmap layer toggle (via leaflet.heat plugin)
 *
 * NOTE: Leaflet doesn't work with SSR (server-side rendering).
 * This component must be imported with dynamic() + ssr:false in pages.
 */
import { useEffect, useState } from "react";
import { MapContainer, TileLayer, CircleMarker, Popup, useMap } from "react-leaflet";
import type { GeoJSON, GeoJSONFeature } from "@/lib/api";
import { IMAGE_URL, SEVERITY_COLOR } from "@/lib/api";

// Fix Leaflet icon issue in Next.js
import L from "leaflet";
import "leaflet/dist/leaflet.css";

// Default center: Madurai, Tamil Nadu (your location)
const DEFAULT_CENTER: [number, number] = [9.9252, 78.1198];
const DEFAULT_ZOOM = 13;

interface Props {
  geojson: GeoJSON | null;
  height?: string;
  onDefectClick?: (feature: GeoJSONFeature) => void;
}

function getSeverityColor(severity: number): string {
  if (severity >= 76) return "#dc2626";   // red
  if (severity >= 61) return "#ea580c";   // orange
  if (severity >= 41) return "#ca8a04";   // yellow
  if (severity >= 21) return "#16a34a";   // green
  return "#6b7280";                        // gray
}

export default function DamageMap({ geojson, height = "500px", onDefectClick }: Props) {
  const features = geojson?.features ?? [];

  return (
    <div style={{ height }} className="rounded-xl overflow-hidden border border-slate-700">
      <MapContainer
        center={DEFAULT_CENTER}
        zoom={DEFAULT_ZOOM}
        style={{ height: "100%", width: "100%" }}
        className="z-0"
      >
        {/* Dark map tiles from CartoDB */}
        <TileLayer
          url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
          attribution='&copy; <a href="https://carto.com/">CARTO</a>'
          maxZoom={19}
        />

        {/* Plot each defect as a colored circle */}
        {features.map((f) => {
          const [lng, lat] = f.geometry.coordinates;
          const { id, class: cls, severity, label, color, image_url, detected_at } = f.properties;
          const markerColor = getSeverityColor(severity);

          return (
            <CircleMarker
              key={id}
              center={[lat, lng]}
              radius={severity >= 76 ? 12 : severity >= 61 ? 9 : 7}
              pathOptions={{
                color:       markerColor,
                fillColor:   markerColor,
                fillOpacity: 0.85,
                weight:      2,
              }}
              eventHandlers={{
                click: () => onDefectClick?.(f),
              }}
            >
              <Popup>
                <div className="min-w-[200px]">
                  {/* Severity badge */}
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-bold text-white">
                      {cls.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase())}
                    </span>
                    <span
                      className="text-xs px-2 py-0.5 rounded font-semibold"
                      style={{ background: markerColor + "33", color: markerColor }}
                    >
                      {label}
                    </span>
                  </div>

                  {/* Score */}
                  <div className="mb-2">
                    <div className="flex justify-between text-xs text-slate-400 mb-1">
                      <span>Severity Score</span>
                      <span className="font-bold" style={{ color: markerColor }}>
                        {severity.toFixed(1)} / 100
                      </span>
                    </div>
                    <div className="h-1.5 bg-slate-700 rounded-full">
                      <div
                        className="h-full rounded-full"
                        style={{ width: `${severity}%`, background: markerColor }}
                      />
                    </div>
                  </div>

                  {/* Photo */}
                  {image_url && (
                    <img
                      src={IMAGE_URL(image_url) ?? ""}
                      alt="Road damage"
                      className="w-full h-24 object-cover rounded mb-2"
                      onError={(e) => { (e.target as HTMLImageElement).style.display = "none"; }}
                    />
                  )}

                  {/* Meta */}
                  <p className="text-xs text-slate-500">
                    Detected: {new Date(detected_at).toLocaleString("en-IN")}
                  </p>
                  <p className="text-xs text-slate-500">Defect ID: #{id}</p>
                </div>
              </Popup>
            </CircleMarker>
          );
        })}
      </MapContainer>
    </div>
  );
}
