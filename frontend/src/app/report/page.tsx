"use client";
/**
 * Citizen Report Page — /report
 * Standalone page (no sidebar) for public road damage reporting.
 */
import { useState, useRef } from "react";
import { Camera, MapPin, Send, CheckCircle, AlertTriangle } from "lucide-react";
import { submitCitizenReport } from "@/lib/api";

type State = "idle" | "uploading" | "success" | "error";

export default function ReportPage() {
  const [file,      setFile]      = useState<File | null>(null);
  const [preview,   setPreview]   = useState<string | null>(null);
  const [lat,       setLat]       = useState("");
  const [lng,       setLng]       = useState("");
  const [desc,      setDesc]      = useState("");
  const [state,     setState]     = useState<State>("idle");
  const [result,    setResult]    = useState<any>(null);
  const [locStatus, setLocStatus] = useState("");
  const inputRef = useRef<HTMLInputElement>(null);

  function onFileChange(e: React.ChangeEvent<HTMLInputElement>) {
    const f = e.target.files?.[0];
    if (!f) return;
    setFile(f);
    setPreview(URL.createObjectURL(f));
  }

  function getLocation() {
    setLocStatus("Getting location…");
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setLat(pos.coords.latitude.toFixed(6));
        setLng(pos.coords.longitude.toFixed(6));
        setLocStatus("✅ Location captured");
      },
      () => setLocStatus("❌ Location denied — please enter manually")
    );
  }

  async function handleSubmit() {
    if (!file) return;
    if (!lat || !lng) { setLocStatus("⚠️ Please add your location first"); return; }

    setState("uploading");
    try {
      const res = await submitCitizenReport(file, parseFloat(lat), parseFloat(lng), desc);
      setResult(res);
      setState("success");
    } catch (e: any) {
      setState("error");
    }
  }

  if (state === "success") {
    return (
      <div className="min-h-screen bg-slate-950 flex items-center justify-center p-4">
        <div className="bg-slate-900 border border-slate-700 rounded-2xl p-8 max-w-md w-full text-center">
          <CheckCircle size={48} className="text-green-400 mx-auto mb-4" />
          <h2 className="text-white text-xl font-bold mb-2">Report Submitted!</h2>
          <p className="text-slate-400 text-sm mb-4">{result?.message}</p>
          {result?.class && (
            <div className="bg-slate-800 rounded-xl p-4 text-left mb-4 space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-slate-400">Detected</span>
                <span className="text-white capitalize">{result.class.replace(/_/g," ")}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-slate-400">Severity</span>
                <span className={`font-bold ${
                  result.severity >= 76 ? "text-red-400" :
                  result.severity >= 61 ? "text-orange-400" :
                  result.severity >= 41 ? "text-yellow-400" : "text-green-400"
                }`}>{result.label} ({result.severity?.toFixed(1)})</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-slate-400">Report ID</span>
                <span className="text-white font-mono">#{result.defect_id}</span>
              </div>
            </div>
          )}
          <button
            onClick={() => { setState("idle"); setFile(null); setPreview(null); setResult(null); }}
            className="w-full bg-blue-600 hover:bg-blue-500 text-white py-2.5 rounded-xl text-sm font-medium"
          >
            Report Another Issue
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-950 flex flex-col items-center justify-center p-4">
      <div className="w-full max-w-md space-y-4">
        {/* Header */}
        <div className="text-center mb-6">
          <div className="w-12 h-12 bg-orange-600 rounded-xl flex items-center justify-center mx-auto mb-3">
            <AlertTriangle size={22} className="text-white" />
          </div>
          <h1 className="text-white text-xl font-bold">Report Road Damage</h1>
          <p className="text-slate-400 text-sm mt-1">Help improve roads in your city</p>
        </div>

        {/* Photo upload */}
        <div
          onClick={() => inputRef.current?.click()}
          className={`border-2 border-dashed rounded-xl p-6 text-center cursor-pointer transition-colors ${
            preview ? "border-blue-600" : "border-slate-600 hover:border-slate-500"
          }`}
        >
          {preview ? (
            <img src={preview} alt="Preview" className="w-full h-48 object-cover rounded-lg" />
          ) : (
            <>
              <Camera size={32} className="text-slate-500 mx-auto mb-2" />
              <p className="text-slate-400 text-sm">Tap to take a photo or upload</p>
              <p className="text-slate-600 text-xs mt-1">JPG or PNG, max 20MB</p>
            </>
          )}
          <input
            ref={inputRef}
            type="file"
            accept="image/jpeg,image/png"
            className="hidden"
            onChange={onFileChange}
            capture="environment"
          />
        </div>

        {/* Location */}
        <div className="bg-slate-900 border border-slate-700 rounded-xl p-4 space-y-3">
          <button
            onClick={getLocation}
            className="w-full flex items-center gap-2 justify-center bg-blue-600/20 hover:bg-blue-600/30 border border-blue-800 text-blue-400 py-2.5 rounded-lg text-sm transition-colors"
          >
            <MapPin size={15} /> Use My Current Location
          </button>
          {locStatus && <p className="text-xs text-center text-slate-400">{locStatus}</p>}
          <div className="grid grid-cols-2 gap-2">
            <div>
              <label className="text-xs text-slate-400 mb-1 block">Latitude</label>
              <input value={lat} onChange={(e) => setLat(e.target.value)}
                placeholder="9.9252"
                className="w-full bg-slate-800 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm outline-none focus:border-blue-500" />
            </div>
            <div>
              <label className="text-xs text-slate-400 mb-1 block">Longitude</label>
              <input value={lng} onChange={(e) => setLng(e.target.value)}
                placeholder="78.1198"
                className="w-full bg-slate-800 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm outline-none focus:border-blue-500" />
            </div>
          </div>
        </div>

        {/* Description */}
        <textarea
          value={desc}
          onChange={(e) => setDesc(e.target.value)}
          placeholder="Describe the damage (optional)…"
          rows={3}
          className="w-full bg-slate-900 border border-slate-700 rounded-xl px-4 py-3 text-white text-sm outline-none focus:border-blue-500 resize-none"
        />

        {/* Submit */}
        <button
          onClick={handleSubmit}
          disabled={!file || state === "uploading"}
          className="w-full bg-orange-600 hover:bg-orange-500 disabled:opacity-50 text-white font-semibold py-3 rounded-xl flex items-center justify-center gap-2 transition-colors"
        >
          {state === "uploading" ? (
            <><div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" /> Analyzing with AI...</>
          ) : (
            <><Send size={16} /> Submit Report</>
          )}
        </button>
        {state === "error" && (
          <p className="text-red-400 text-sm text-center">Submission failed. Check your connection and try again.</p>
        )}
      </div>
    </div>
  );
}
