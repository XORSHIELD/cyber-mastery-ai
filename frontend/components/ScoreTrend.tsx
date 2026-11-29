"use client";

import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export interface ScoreDatum {
  date: string;
  score_pct: number;
  mode: string;
}

export default function ScoreTrend({ data }: { data: ScoreDatum[] }) {
  if (data.length === 0) {
    return (
      <p className="text-sm text-slate-600 dark:text-slate-400">
        No attempts yet — your score trend appears after your first set.
      </p>
    );
  }
  return (
    <div className="h-56 w-full" role="img" aria-label="Score history chart">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ top: 8, right: 8, bottom: 8, left: 0 }}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="date" tick={{ fontSize: 11 }} />
          <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
          <Tooltip />
          <Line
            type="monotone"
            dataKey="score_pct"
            name="Score %"
            stroke="#0e7490"
            strokeWidth={2}
            dot={{ r: 3 }}
            isAnimationActive={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
