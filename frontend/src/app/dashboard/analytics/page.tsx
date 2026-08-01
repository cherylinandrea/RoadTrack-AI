"use client";
import { useEffect, useState } from "react";
import TopBar from "@/components/layout/TopBar";
import TrendLine from "@/components/charts/TrendLine";
import DefectDonut from "@/components/charts/DefectDonut";
import { getTrend, getByClass } from "@/lib/api";

export default function AnalyticsPage() {
  const [trend, setTrend] = useState<any[]>([]);
  const [byClass, setByClass] = useState<any[]>([]);

  useEffect(() => {
    getTrend(90).then(r => setTrend(r.trend));
    getByClass().then(r => setByClass(r.data));
  }, []);

  return (
    <div className="flex flex-col min-h-screen">
      <TopBar title="Road Health Analytics" subtitle="90-day trend analysis" />
      <div className="p-6 grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-slate-900 border border-slate-700 rounded-xl p-5">
          <h3 className="text-white font-semibold text-sm mb-4">Detection Trend — Last 90 Days</h3>
          <TrendLine data={trend} />
        </div>
        <div className="bg-slate-900 border border-slate-700 rounded-xl p-5">
          <h3 className="text-white font-semibold text-sm mb-4">Defects by Type</h3>
          <DefectDonut data={byClass} />
        </div>
        <div className="lg:col-span-2 bg-slate-900 border border-slate-700 rounded-xl p-5">
          <h3 className="text-white font-semibold text-sm mb-2">Class Breakdown</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead><tr className="border-b border-slate-800 text-slate-400 text-xs">
                {["Damage Type","Count","Avg Severity","% of Total"].map(h => <th key={h} className="px-4 py-3 text-left">{h}</th>)}
              </tr></thead>
              <tbody>
                {byClass.map((c, i) => {
                  const total = byClass.reduce((s, x) => s + x.count, 0);
                  return <tr key={i} className="border-b border-slate-800/50">
                    <td className="px-4 py-3 text-white capitalize">{c.label}</td>
                    <td className="px-4 py-3 text-white">{c.count}</td>
                    <td className="px-4 py-3 text-white">{c.avg_severity?.toFixed(1)}</td>
                    <td className="px-4 py-3 text-slate-400">{total ? ((c.count/total)*100).toFixed(1) : 0}%</td>
                  </tr>;
                })}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
