import Link from "next/link";
import { ArrowRight, BarChart3, Play, ShieldCheck } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { getJson, type DatasetStats, type LatestRun } from "@/lib/api";

export default async function HomePage() {
  const stats = await getJson<DatasetStats>("/api/candidates/stats", {});
  const latest = await getJson<LatestRun>("/api/ranking/latest", { rows: [] });
  return (
    <div className="space-y-6">
      <section className="recruit-grid overflow-hidden rounded-lg border border-border bg-card">
        <div className="grid gap-8 p-6 lg:grid-cols-[1.2fr_0.8fr] lg:p-10">
          <div className="max-w-3xl">
            <Badge tone="good">Senior AI Engineer | Founding Team</Badge>
            <h1 className="mt-5 text-4xl font-semibold tracking-normal text-foreground sm:text-5xl">
              RecruitRank AI
            </h1>
            <p className="mt-5 text-lg leading-8 text-muted-foreground">
              Keyword filters over-rank profile stuffing and miss the engineers who have actually shipped
              retrieval, ranking, and evaluation systems. This app reads the Redrob JD, scores the 100K
              candidate pool, and exports a validator-ready top-100 CSV.
            </p>
            <div className="mt-6 flex flex-wrap gap-3">
              <Link href="/ranking">
                <Button>
                  <Play className="h-4 w-4" />
                  Run Ranking
                </Button>
              </Link>
              <Link href="/dashboard">
                <Button variant="secondary">
                  <BarChart3 className="h-4 w-4" />
                  View Dashboard
                </Button>
              </Link>
            </div>
          </div>
          <div className="grid content-end gap-3">
            {[
              ["Candidates", stats.total_candidates?.toLocaleString() ?? "100,000"],
              ["Latest top score", latest.top_score?.toFixed(4) ?? "Not run"],
              ["CSV validation", latest.validator?.ok ? "Passing" : "Pending"],
              ["Ranking mode", "CPU only"]
            ].map(([label, value]) => (
              <div key={label} className="rounded-lg border border-border bg-background/80 p-4">
                <div className="text-xs uppercase text-muted-foreground">{label}</div>
                <div className="mt-1 text-2xl font-semibold">{value}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      <div className="grid gap-4 md:grid-cols-3">
        <Card>
          <CardHeader>
            <CardTitle>Semantic Ranking</CardTitle>
            <CardDescription>Hybrid lexical and evidence scoring, grounded in career history.</CardDescription>
          </CardHeader>
          <CardContent>
            <Link href="/methodology" className="inline-flex items-center gap-2 text-sm font-medium text-primary">
              Review formula <ArrowRight className="h-4 w-4" />
            </Link>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Behavioral Signals</CardTitle>
            <CardDescription>Availability, response rate, notice period, relocation, and verification.</CardDescription>
          </CardHeader>
          <CardContent>
            <Link href="/dashboard" className="inline-flex items-center gap-2 text-sm font-medium text-primary">
              Inspect charts <ArrowRight className="h-4 w-4" />
            </Link>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Trustworthy Export</CardTitle>
            <CardDescription>Exactly 100 rows with stable ranks, concise reasoning, and validator output.</CardDescription>
          </CardHeader>
          <CardContent>
            <Link href="/submission" className="inline-flex items-center gap-2 text-sm font-medium text-primary">
              Submission checklist <ShieldCheck className="h-4 w-4" />
            </Link>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
