"use client";

import { Download, FileJson, Play, ShieldCheck } from "lucide-react";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { RankingTable } from "@/components/ranking-table";
import { apiUrl, type LatestRun, postJson } from "@/lib/api";

const stages = [
  "Load candidates",
  "Parse JD",
  "Build candidate documents",
  "Compute semantic/text similarity",
  "Compute structured feature scores",
  "Apply behavioral multipliers",
  "Penalize risky/trap profiles",
  "Generate top 100 reasoning",
  "Export CSV",
  "Validate CSV"
];

export function RankingWorkbench({ initial }: { initial: LatestRun }) {
  const [run, setRun] = useState<LatestRun>(initial);
  const [running, setRunning] = useState(false);
  const [validator, setValidator] = useState(initial.validator);

  async function runRanking() {
    setRunning(true);
    const next = await postJson<LatestRun>("/api/ranking/run", { rows: [], validator: { ok: false, output: "Run failed" } });
    setRun(next);
    setValidator(next.validator);
    setRunning(false);
  }

  async function validate() {
    const result = await postJson<{ ok: boolean; output: string }>("/api/export/validate", {
      ok: false,
      output: "Validation failed"
    });
    setValidator(result);
  }

  return (
    <div className="space-y-5">
      <Card>
        <CardHeader>
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <CardTitle>Ranking Run</CardTitle>
              <CardDescription>
                CPU-only deterministic ranker for the Senior AI Engineer founding-team JD.
              </CardDescription>
            </div>
            <div className="flex flex-wrap gap-2">
              <Button onClick={runRanking} disabled={running}>
                <Play className="h-4 w-4" />
                {running ? "Running" : "Run Ranking"}
              </Button>
              <Button variant="secondary" onClick={validate}>
                <ShieldCheck className="h-4 w-4" />
                Validator
              </Button>
              <a href={apiUrl("/api/export/csv")}>
                <Button variant="secondary" type="button">
                  <Download className="h-4 w-4" />
                  CSV
                </Button>
              </a>
              <a href={apiUrl("/api/export/breakdown")}>
                <Button variant="secondary" type="button">
                  <FileJson className="h-4 w-4" />
                  JSON
                </Button>
              </a>
            </div>
          </div>
        </CardHeader>
        <CardContent className="grid gap-3 md:grid-cols-2 xl:grid-cols-5">
          {stages.map((stage, index) => {
            const complete = Boolean(run.run_id) && (!running || index < stages.length - 1);
            return (
              <div key={stage} className="rounded-lg border border-border bg-muted/40 p-3">
                <div className="text-xs text-muted-foreground">{String(index + 1).padStart(2, "0")}</div>
                <div className="mt-1 text-sm font-medium">{stage}</div>
                <Badge className="mt-3" tone={complete ? "good" : running ? "warn" : "neutral"}>
                  {complete ? "Complete" : running ? "Working" : "Pending"}
                </Badge>
              </div>
            );
          })}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <CardTitle>Top 100 Ranked Candidates</CardTitle>
              <CardDescription>
                {run.run_id ? `${run.total_candidates ?? 0} candidates scanned in ${run.elapsed_seconds ?? 0}s` : "Awaiting first run"}
              </CardDescription>
            </div>
            <Badge tone={validator?.ok ? "good" : "warn"}>{validator?.ok ? "CSV valid" : "Validation pending"}</Badge>
          </div>
        </CardHeader>
        <CardContent>
          <RankingTable rows={run.rows ?? []} />
          {validator?.output ? (
            <pre className="mt-4 overflow-auto rounded-lg bg-muted p-4 text-xs text-muted-foreground">
              {validator.output}
            </pre>
          ) : null}
        </CardContent>
      </Card>
    </div>
  );
}
