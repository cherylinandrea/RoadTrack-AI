"use client";
import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from "recharts";

// Colors per defect class matching your 7-class dataset
const CLASS_COLORS: Record<string, string> = {
  "alligator_cracking":    "#dc2626",
  "edge_cracking":         "#ea580c",
  "longitudinal_cracking": "#ca8a04",
  "patching":              "#16a34a",
  "pothole":               "#7c3aed",
  "rutting":               "#0891b2",
  "transverse_cracking":   "#db2777",
};

interface Props {
  data: { class: string; label: string; count: number; avg_severity: number }[];
}

export default function DefectDonut({ data }: Props) {
  if (!data.length) return (
    <div className="flex items-center justify-center h-64 text-slate-500 text-sm">
      No defects detected yet
    </div>
  );

  return (
    <ResponsiveContainer width="100%" height={280}>
      <PieChart>
        <Pie
          data={data}
          dataKey="count"
          nameKey="label"
          cx="50%"
          cy="50%"
          innerRadius={60}
          outerRadius={100}
          paddingAngle={2}
          label={({ label, percent }) =>
            percent > 0.05 ? `${(percent * 100).toFixed(0)}%` : ""
          }
          labelLine={false}
        >
          {data.map((entry) => (
            <Cell
              key={entry.class}
              fill={CLASS_COLORS[entry.class] ?? "#64748b"}
            />
          ))}
        </Pie>
        <Tooltip
          contentStyle={{ background: "#1e293b", border: "1px solid #334155", borderRadius: 8 }}
          labelStyle={{ color: "#e2e8f0" }}
          formatter={(value: number, name: string) => [
            `${value} defects`, name
          ]}
        />
        <Legend
          formatter={(value) => (
            <span style={{ color: "#94a3b8", fontSize: 12 }}>{value}</span>
          )}
        />
      </PieChart>
    </ResponsiveContainer>
  );
}
