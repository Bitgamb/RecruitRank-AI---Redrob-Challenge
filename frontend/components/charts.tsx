"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import type { RankingSummary } from "@/lib/api";

const colors = ["#0f9f8f", "#f5a524", "#2f80ed", "#d64f45", "#667085"];

export function DistributionCharts({ summary }: { summary?: RankingSummary }) {
  const score = summary?.score_distribution ?? {};
  const scores = [
    { name: "Min", value: Number(score.min ?? 0) },
    { name: "Average", value: Number(score.average ?? 0) },
    { name: "Max", value: Number(score.max ?? 0) }
  ];
  const experience = Object.entries(summary?.experience_distribution ?? {}).map(([name, value]) => ({
    name,
    value: Number(value)
  }));
  const skills = Object.entries(summary?.skill_match_distribution ?? {}).map(([name, value]) => ({
    name,
    value: Number(value)
  }));
  const behavior = Object.entries(summary?.behavioral_availability_distribution ?? {}).map(([name, value]) => ({
    name,
    value: Number(value)
  }));

  return (
    <div className="grid gap-4 xl:grid-cols-2">
      <ChartCard title="Score Distribution" description="Submission score spread across top 100">
        <ResponsiveContainer width="100%" height={240}>
          <BarChart data={scores}>
            <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
            <XAxis dataKey="name" />
            <YAxis domain={[0, 1]} />
            <Tooltip />
            <Bar dataKey="value" fill="#0f9f8f" radius={[6, 6, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </ChartCard>
      <ChartCard title="Experience Distribution" description="Top candidate years of experience">
        <ResponsiveContainer width="100%" height={240}>
          <PieChart>
            <Pie data={experience} dataKey="value" nameKey="name" innerRadius={56} outerRadius={90}>
              {experience.map((_, index) => (
                <Cell key={index} fill={colors[index % colors.length]} />
              ))}
            </Pie>
            <Tooltip />
          </PieChart>
        </ResponsiveContainer>
      </ChartCard>
      <ChartCard title="Skill Match Distribution" description="Evidence categories found in top 100">
        <ResponsiveContainer width="100%" height={240}>
          <BarChart data={skills}>
            <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
            <XAxis dataKey="name" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="value" fill="#2f80ed" radius={[6, 6, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </ChartCard>
      <ChartCard title="Behavioral Availability" description="Signals that affect recruiter reachability">
        <ResponsiveContainer width="100%" height={240}>
          <BarChart data={behavior}>
            <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
            <XAxis dataKey="name" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="value" fill="#f5a524" radius={[6, 6, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </ChartCard>
    </div>
  );
}

function ChartCard({
  title,
  description,
  children
}: {
  title: string;
  description: string;
  children: React.ReactNode;
}) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>{title}</CardTitle>
        <CardDescription>{description}</CardDescription>
      </CardHeader>
      <CardContent>{children}</CardContent>
    </Card>
  );
}
