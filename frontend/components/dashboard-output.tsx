"use client";

import { Download, FileJson, ShieldCheck } from "lucide-react";
import { useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { apiUrl, postJson, type LatestRun } from "@/lib/api";

type ValidatorResult = { ok: boolean; output: string; returncode?: number };

export function DashboardOutput({ latest }: { latest: LatestRun }) {
  const [validator, setValidator] = useState<ValidatorResult | undefined>(latest.validator);
  const [validating, setValidating] = useState(false);
  const rows = latest.rows ?? [];

  async function runValidator() {
    setValidating(true);
    const result = await postJson<ValidatorResult>("/api/export/validate", {
      ok: false,
      output: "Validator request failed"
    });
    setValidator(result);
    setValidating(false);
  }

  return (
    <div className="grid gap-4 xl:grid-cols-[0.95fr_1.05fr]">
      <Card>
        <CardHeader>
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <CardTitle>Ranking Output</CardTitle>
              <CardDescription>
                Latest backend run, exported CSV, and downloadable score breakdown.
              </CardDescription>
            </div>
            <Badge tone={rows.length === 100 ? "good" : "warn"}>{rows.length} rows</Badge>
          </div>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-3 text-sm sm:grid-cols-2">
            <OutputStat label="Run ID" value={latest.run_id ?? "No run yet"} />
            <OutputStat label="Elapsed" value={latest.elapsed_seconds ? `${latest.elapsed_seconds}s` : "Not run"} />
            <OutputStat label="Candidates scanned" value={latest.total_candidates?.toLocaleString() ?? "0"} />
            <OutputStat label="Top score" value={latest.top_score?.toFixed(4) ?? rows[0]?.score?.toFixed(4) ?? "Not run"} />
          </div>
          <div className="flex flex-wrap gap-2">
            <a href={apiUrl("/api/export/csv")}>
              <Button variant="secondary" type="button">
                <Download className="h-4 w-4" />
                Download CSV
              </Button>
            </a>
            <a href={apiUrl("/api/export/breakdown")}>
              <Button variant="secondary" type="button">
                <FileJson className="h-4 w-4" />
                Score JSON
              </Button>
            </a>
            <Button onClick={runValidator} disabled={validating}>
              <ShieldCheck className="h-4 w-4" />
              {validating ? "Validating" : "Run Validator"}
            </Button>
          </div>
          <pre className="max-h-32 overflow-auto rounded-lg bg-muted p-3 text-xs text-muted-foreground">
            {validator?.output ?? "Run ranking to create backend/outputs/team_xxx.csv."}
          </pre>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Top Ranked Candidates</CardTitle>
          <CardDescription>First five rows currently served by the backend ranking output.</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="overflow-hidden rounded-lg border border-border">
            <table className="w-full min-w-[620px] border-collapse text-sm">
              <thead className="bg-muted text-left text-xs uppercase text-muted-foreground">
                <tr>
                  <th className="px-3 py-2">Rank</th>
                  <th className="px-3 py-2">Candidate</th>
                  <th className="px-3 py-2">Profile</th>
                  <th className="px-3 py-2">Score</th>
                </tr>
              </thead>
              <tbody>
                {rows.slice(0, 5).map((row) => (
                  <tr key={row.candidate_id} className="border-t border-border">
                    <td className="px-3 py-3 font-semibold">{row.rank}</td>
                    <td className="px-3 py-3 font-medium">{row.candidate_id}</td>
                    <td className="px-3 py-3 text-muted-foreground">
                      {row.summary?.current_title ?? "Candidate"} | {row.summary?.years_of_experience?.toFixed(1) ?? "-"} yrs
                    </td>
                    <td className="px-3 py-3">{row.score.toFixed(4)}</td>
                  </tr>
                ))}
                {!rows.length ? (
                  <tr>
                    <td className="px-3 py-6 text-center text-muted-foreground" colSpan={4}>
                      No backend ranking output has been loaded yet.
                    </td>
                  </tr>
                ) : null}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

function OutputStat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg border border-border bg-background/80 p-3">
      <div className="text-xs text-muted-foreground">{label}</div>
      <div className="mt-1 truncate font-semibold">{value}</div>
    </div>
  );
}

