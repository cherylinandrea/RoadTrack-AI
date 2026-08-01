/**
 * lib/api.ts — Central API client
 * All calls to the FastAPI backend go through these functions.
 * Base URL = http://localhost:8000 (your running backend)
 */

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// ── Types matching your 7-class dataset ──────────────────────────────────

export type DefectClass =
  | "alligator_cracking"
  | "edge_cracking"
  | "longitudinal_cracking"
  | "patching"
  | "pothole"
  | "rutting"
  | "transverse_cracking";

export interface Defect {
  id: number;
  class: DefectClass;
  label: string;
  severity: number;
  severity_label: string; // "Emergency" | "Critical" | "High" | "Moderate" | "Low" | "Monitor"
  color: string;
  confidence: number;
  image_url: string | null;
  status: "open" | "assigned" | "resolved";
  reported_by: string;
  detected_at: string;
  lat?: number;
  lng?: number;
}

export interface GeoJSONFeature {
  type: "Feature";
  geometry: { type: "Point"; coordinates: [number, number] };
  properties: {
    id: number;
    class: string;
    severity: number;
    label: string;
    color: string;
    image_url: string | null;
    status: string;
    detected_at: string;
  };
}

export interface GeoJSON {
  type: "FeatureCollection";
  features: GeoJSONFeature[];
}

export interface DashboardOverview {
  total_defects: number;
  critical_defects: number;
  open_defects: number;
  resolved_defects: number;
  avg_severity: number;
  detected_today: number;
  city_health_score: number;
}

export interface RouteResult {
  origin: { lat: number; lng: number };
  destination: { lat: number; lng: number };
  routes: {
    fastest: RouteVariant;
    safest: RouteVariant;
    balanced: RouteVariant;
  };
  recommended: string;
}

export interface RouteVariant {
  route_type: string;
  label: string;
  description: string;
  geometry: { type: string; coordinates: [number, number][] };
  distance_m: number;
  duration_secs: number;
  duration_label: string;
  damage_score: number;
  defects_on_route: number;
  warning: string | null;
}

// ── Helper ────────────────────────────────────────────────────────────────

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const err = await res.text();
    throw new Error(`API ${path} failed (${res.status}): ${err}`);
  }
  return res.json();
}

// ── Dashboard ─────────────────────────────────────────────────────────────

export const getDashboardOverview = () =>
  apiFetch<DashboardOverview>("/api/v1/dashboard/overview");

export const getByClass = () =>
  apiFetch<{ data: { class: string; label: string; count: number; avg_severity: number }[] }>(
    "/api/v1/dashboard/by-class"
  );

export const getTrend = (days = 30) =>
  apiFetch<{ trend: { date: string; count: number; avg_severity: number }[] }>(
    `/api/v1/dashboard/trend?days=${days}`
  );

export const getTopRoads = (limit = 10) =>
  apiFetch<{ roads: any[] }>(`/api/v1/dashboard/top-roads?limit=${limit}`);

// ── Defects ───────────────────────────────────────────────────────────────

export const getDefects = (params?: {
  status?: string;
  min_severity?: number;
  defect_class?: string;
  limit?: number;
}) => {
  const qs = new URLSearchParams();
  if (params?.status) qs.set("status", params.status);
  if (params?.min_severity != null) qs.set("min_severity", String(params.min_severity));
  if (params?.defect_class) qs.set("defect_class", params.defect_class);
  if (params?.limit) qs.set("limit", String(params.limit));
  return apiFetch<{ total: number; defects: Defect[] }>(`/api/v1/defects?${qs}`);
};

export const getGeoJSON = (minSeverity?: number, status?: string) => {
  const qs = new URLSearchParams();
  if (minSeverity != null) qs.set("min_severity", String(minSeverity));
  if (status) qs.set("status", status);
  return apiFetch<GeoJSON>(`/api/v1/geojson?${qs}`);
};

export const getHeatmap = () =>
  apiFetch<{ points: [number, number, number][] }>("/api/v1/heatmap");

// ── Detection ─────────────────────────────────────────────────────────────

export async function detectDamage(
  file: File,
  lat?: number,
  lng?: number,
  roadClass = "urban_arterial"
) {
  const form = new FormData();
  form.append("image", file);
  if (lat != null) form.append("lat", String(lat));
  if (lng != null) form.append("lng", String(lng));
  form.append("road_class", roadClass);

  const res = await fetch(`${BASE_URL}/api/v1/detect`, { method: "POST", body: form });
  if (!res.ok) throw new Error(`Detection failed: ${await res.text()}`);
  return res.json();
}

export async function submitCitizenReport(
  file: File,
  lat: number,
  lng: number,
  description = ""
) {
  const form = new FormData();
  form.append("image", file);
  form.append("lat", String(lat));
  form.append("lng", String(lng));
  form.append("description", description);

  const res = await fetch(`${BASE_URL}/api/v1/reports`, { method: "POST", body: form });
  if (!res.ok) throw new Error(`Report failed: ${await res.text()}`);
  return res.json();
}

// ── Routing ───────────────────────────────────────────────────────────────

export const computeRoute = (body: {
  origin_lat: number;
  origin_lng: number;
  destination_lat: number;
  destination_lng: number;
  route_type?: string;
}) =>
  apiFetch<RouteResult>("/api/v1/route", {
    method: "POST",
    body: JSON.stringify(body),
  });

// ── Helpers ───────────────────────────────────────────────────────────────

export const IMAGE_URL = (path: string | null) =>
  path ? `${BASE_URL}${path}` : null;

export const SEVERITY_COLOR: Record<string, string> = {
  Emergency: "#7f1d1d",
  Critical:  "#dc2626",
  High:      "#ea580c",
  Moderate:  "#ca8a04",
  Low:       "#16a34a",
  Monitor:   "#6b7280",
};

// ============================================================
// ADD EVERYTHING BELOW THIS LINE TO THE BOTTOM OF:
// frontend/src/lib/api.ts
// (open api.ts, scroll to the very end, paste from here down)
// ============================================================

// ── Forecast types ────────────────────────────────────────────────────────

export interface SegmentForecast {
  segment_id:      number;
  segment_name:    string;
  road_class:      string;
  current_score:   number;
  predicted_score: number;
  score_change:    number;
  risk_category:   "Critical" | "High" | "Medium" | "Low";
  urgency:         string;
  color:           string;
  top_drivers:     { factor: string; detail: string; impact: string }[];
  model_used:      string;
}

export interface ForecastCurvePoint {
  day:   number;
  score: number;
}

// ── Forecast API functions ────────────────────────────────────────────────

export const getForecastSegments = (limit = 50) =>
  apiFetch<{
    forecast_horizon_days: number;
    total_segments:        number;
    segments:              SegmentForecast[];
  }>(`/api/v1/forecast/segments?limit=${limit}`);

export const getForecastSegment = (id: number) =>
  apiFetch<
    SegmentForecast & {
      forecast_curve:  ForecastCurvePoint[];
      input_features:  Record<string, number>;
    }
  >(`/api/v1/forecast/segment/${id}`);

export const getRiskSummary = () =>
  apiFetch<{
    total_segments: number;
    risk_counts:    Record<string, number>;
    critical_pct:   number;
  }>("/api/v1/forecast/risk-summary");

export const getModelInfo = () =>
  apiFetch<{
    loaded:      boolean;
    trained_at?: string;
    n_training?: number;
    metrics?:    Record<string, number>;
    message?:    string;
  }>("/api/v1/forecast/model-info");

export const predictCustom = (body: {
  current_score:          number;
  score_7d_ago:           number;
  score_30d_ago:          number;
  crack_density:          number;
  pothole_count:          number;
  rainfall_7d_mm:         number;
  rainfall_30d_mm:        number;
  road_age_years:         number;
  traffic_volume:         number;
  days_since_maintenance: number;
  road_type:              string;
}) =>
  apiFetch<{
    current_score:   number;
    predicted_score: number;
    score_change:    number;
    risk_category:   string;
    urgency:         string;
    color:           string;
    model_used:      string;
    top_drivers:     { factor: string; detail: string; impact: string }[];
  }>("/api/v1/forecast/predict", {
    method: "POST",
    body:   JSON.stringify(body),
  });