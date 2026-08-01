"use client";
import { useEffect, useState } from "react";
import TopBar from "@/components/layout/TopBar";
import SeverityBadge from "@/components/ui/SeverityBadge";
import { getDefects, type Defect, IMAGE_URL } from "@/lib/api";

export default function ReportsPage() {
  const [defects, setDefects] = useState<Defect[]>([]);
  useEffect(() => { getDefects({ status: "open", limit: 50 }).then(r => setDefects(r.defects.filter(d => d.reported_by === "citizen"))); }, []);

  return (
    <div className="flex flex-col min-h-screen">
      <TopBar title="Citizen Reports" subtitle="Crowd-sourced road damage submissions" />
      <div className="p-6">
        <div className="bg-slate-900 border border-slate-700 rounded-xl overflow-hidden">
          <table className="w-full text-sm">
            <thead><tr className="border-b border-slate-800 text-slate-400 text-xs">
              {["Photo","Type","Severity","Submitted","Status","Action"].map(h => <th key={h} className="px-4 py-3 text-left">{h}</th>)}
            </tr></thead>
            <tbody>
              {defects.length === 0 ? (
                <tr><td colSpan={6} className="px-4 py-12 text-center text-slate-500">No citizen reports yet. Share /report with the public.</td></tr>
              ) : defects.map(d => (
                <tr key={d.id} className="border-b border-slate-800/50 hover:bg-slate-800/30">
                  <td className="px-4 py-3">
                    {d.image_url && <img src={IMAGE_URL(d.image_url)??""}  alt="" className="w-12 h-10 object-cover rounded" />}
                  </td>
                  <td className="px-4 py-3 text-white capitalize">{d.class?.replace(/_/g," ")}</td>
                  <td className="px-4 py-3"><SeverityBadge label={d.severity_label ?? "Monitor"} /></td>
                  <td className="px-4 py-3 text-slate-400 text-xs">{d.detected_at ? new Date(d.detected_at).toLocaleDateString("en-IN") : "—"}</td>
                  <td className="px-4 py-3"><span className="text-xs text-orange-300 bg-orange-900/40 px-2 py-0.5 rounded">{d.status}</span></td>
                  <td className="px-4 py-3">
                    <button className="text-xs text-blue-400 border border-blue-900 px-2 py-1 rounded">Verify</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
