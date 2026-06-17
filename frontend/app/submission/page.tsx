import { Download, FileJson, ListChecks } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { apiUrl, getJson, type LatestRun } from "@/lib/api";

const checklist = [
  "GitHub repo ready",
  "CSV has 100 rows",
  "no duplicate IDs",
  "score order valid",
  "reasoning present",
  "no hosted LLM calls during ranking"
];

export default async function SubmissionPage() {
  const latest = await getJson<LatestRun>("/api/ranking/latest", { rows: [], validator: { ok: false, output: "" } });
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-3xl font-semibold">Submission</h1>
          <p className="mt-2 text-muted-foreground">Required CSV format, generated files, validator output, and final checklist.</p>
        </div>
        <Badge tone={latest.validator?.ok ? "good" : "warn"}>{latest.validator?.ok ? "Ready" : "Needs validation"}</Badge>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>CSV Format</CardTitle>
            <CardDescription>Generated file: backend/outputs/team_xxx.csv</CardDescription>
          </CardHeader>
          <CardContent>
            <pre className="overflow-auto rounded-lg bg-muted p-4 text-sm text-muted-foreground">
candidate_id,rank,score,reasoning
            </pre>
            <div className="mt-4 flex flex-wrap gap-2">
              <a href={apiUrl("/api/export/csv")}>
                <Button type="button">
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
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Checklist</CardTitle>
            <CardDescription>Submission readiness checks from the PRD and challenge spec.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {checklist.map((item) => (
              <div key={item} className="flex items-center gap-3 rounded-lg border border-border p-3">
                <ListChecks className="h-4 w-4 text-primary" />
                <span className="text-sm">{item}</span>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Validator Output</CardTitle>
          <CardDescription>{latest.run_id ? `Latest run: ${latest.run_id}` : "No ranking run yet"}</CardDescription>
        </CardHeader>
        <CardContent>
          <pre className="overflow-auto rounded-lg bg-muted p-4 text-sm text-muted-foreground">
            {latest.validator?.output || "Run ranking to create and validate the CSV."}
          </pre>
        </CardContent>
      </Card>
    </div>
  );
}
