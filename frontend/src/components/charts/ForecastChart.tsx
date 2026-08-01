"use client";
/**
 * ForecastChart.tsx — 30-day road health prediction curve
 * Shows current score → predicted score with a gradient line
 */
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid,
  Tooltip, ReferenceLine, ResponsiveContainer, Legend,
} from "recharts";
import type { ForecastCurvePoint } from "@/lib/api_forecast_additions";

interface Props {
  data:          ForecastCurvePoint[];
  currentScore:  number;
  predictedScore:number;
  color:         string;
  segmentName:   string;
}

const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload?.length) return null;
  return (
    <div className="bg-slate-800 border border-slate-600 rounded-lg px-3 py-2">
      <p className="text-slate-400 text-xs mb-1">Day {label}</p>
      <p className="text-white font-bold text-sm">
        Score: {payload[0]?.value?.toFixed(1)}
      </p>
    </div>
  );
};

export default function ForecastChart({
  data, currentScore, predictedScore, color, segmentName,
}: Props) {
  if (!data?.length) return (
    <div className="flex items-center justify-center h-48 text-slate-500 text-sm">
      No forecast data available
    </div>
  );

  const drop = currentScore - predictedScore;

  return (
    <div>
      {/* Summary line */}
      <div className="flex items-center gap-6 mb-4 px-1">
        <div>
          <p className="text-xs text-slate-400">Today</p>
          <p className="text-xl font-bold text-white">{currentScore.toFixed(1)}</p>
        </div>
        <div className="flex-1 border-t-2 border-dashed border-slate-700 relative">
          <span className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2
                           bg-slate-950 px-2 text-xs text-slate-500">
            30 days
          </span>
        </div>
        <div className="text-right">
          <p className="text-xs text-slate-400">Predicted</p>
          <p className="text-xl font-bold" style={{ color }}>
            {predictedScore.toFixed(1)}
          </p>
        </div>
        <div
          className="text-right ml-2 px-3 py-1 rounded-lg"
          style={{ background: color + "22" }}
        >
          <p className="text-xs text-slate-400">Change</p>
          <p className="font-bold text-sm" style={{ color }}>
            {drop > 0 ? "-" : "+"}{Math.abs(drop).toFixed(1)}
          </p>
        </div>
      </div>

      {/* Curve */}
      <ResponsiveContainer width="100%" height={200}>
        <AreaChart data={data} margin={{ top: 5, right: 10, left: -20, bottom: 0 }}>
          <defs>
            <linearGradient id={`grad_${segmentName}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%"  stopColor={color} stopOpacity={0.25} />
              <stop offset="95%" stopColor={color} stopOpacity={0.02} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
          <XAxis
            dataKey="day"
            tick={{ fill: "#64748b", fontSize: 11 }}
            axisLine={false}
            label={{ value: "Days from today", position: "insideBottom", offset: -2, fill: "#64748b", fontSize: 11 }}
          />
          <YAxis
            domain={[Math.max(0, Math.min(currentScore, predictedScore) - 10), 100]}
            tick={{ fill: "#64748b", fontSize: 11 }}
            axisLine={false}
          />
          <Tooltip content={<CustomTooltip />} />
          {/* "Today" reference line */}
          <ReferenceLine x={0} stroke="#475569" strokeDasharray="4 4" label={{ value: "Now", fill: "#64748b", fontSize: 10 }} />
          {/* Critical threshold line */}
          <ReferenceLine y={30} stroke="#dc2626" strokeDasharray="4 4"
            label={{ value: "Critical (30)", fill: "#dc2626", fontSize: 10, position: "right" }} />
          <Area
            type="monotone"
            dataKey="score"
            name="Predicted Score"
            stroke={color}
            fill={`url(#grad_${segmentName})`}
            strokeWidth={2.5}
            dot={false}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
