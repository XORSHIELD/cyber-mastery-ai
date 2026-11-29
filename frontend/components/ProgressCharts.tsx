"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export interface CategoryDatum {
  category: string;
  mastery: number;
  topics: number;
}

export default function ProgressCharts({ data }: { data: CategoryDatum[] }) {
  if (data.length === 0) {
    return (
      <p className="text-sm text-slate-600 dark:text-slate-400">
        No progress yet — work through a topic to see your chart.
      </p>
    );
  }
  return (
    <div className="h-64 w-full" role="img" aria-label="Mastery by category chart">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 8, right: 8, bottom: 8, left: 0 }}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="category" tick={{ fontSize: 11 }} interval={0} angle={-18} dy={8} height={52} />
          <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
          <Tooltip />
          <Bar dataKey="mastery" name="Mastery %" fill="#0e7490" isAnimationActive={false} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
