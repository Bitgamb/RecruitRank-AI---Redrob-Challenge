import { CheckCircle2, Clock, Database, FileCheck2, Trophy } from "lucide-react";
import { DistributionCharts } from "@/components/charts";
import { DashboardOutput } from "@/components/dashboard-output";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { getJson, type DatasetStats, type LatestRun } from "@/lib/api";

export default async function DashboardPage() {
  const stats = await getJson<DatasetStats>("/api/candidates/stats", {});
  const latest = await getJson<LatestRun>("/api/ranking/latest", { rows: [], summary: {} });
  const topScore = latest.rows?.[0]?.score ?? latest.top_score;
  const tiles = [
    { label: "Total candidates loaded", value: stats.total_candidates?.toLocaleString() ?? "0", icon: Database },
    { label: "JD loaded", value: stats.jd_loaded ? "Yes" : "No", icon: FileCheck2 },
    { label: "Last ranking run", value: latest.created_at ? new Date(latest.created_at).toLocaleString() : "Not run", icon: Clock },
    { label: "Top candidate score", value: topScore ? topScore.toFixed(4) : "Not run", icon: Trophy }
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-3xl font-semibold">Dashboard</h1>
          <p className="mt-2 text-muted-foreground">Dataset status, ranking health, and top-100 composition.</p>
        </div>
        <Badge tone={latest.validator?.ok ? "good" : "warn"}>
          <CheckCircle2 className="mr-1 h-3.5 w-3.5" />
          {latest.validator?.ok ? "CSV validation passing" : "CSV validation pending"}
        </Badge>
      </div>

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {tiles.map((tile) => {
          const Icon = tile.icon;
          return (
            <Card key={tile.label}>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium text-muted-foreground">{tile.label}</CardTitle>
                <Icon className="h-4 w-4 text-primary" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-semibold">{tile.value}</div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      <DashboardOutput latest={latest} />

      <DistributionCharts summary={latest.summary} />
    </div>
  );
}
