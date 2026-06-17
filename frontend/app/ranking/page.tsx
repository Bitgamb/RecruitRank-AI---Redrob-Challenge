import { RankingWorkbench } from "@/components/ranking-workbench";
import { getJson, type LatestRun } from "@/lib/api";

export default async function RankingPage() {
  const latest = await getJson<LatestRun>("/api/ranking/latest", { rows: [], validator: { ok: false, output: "" } });
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-semibold">Ranking</h1>
        <p className="mt-2 text-muted-foreground">
          Run the full deterministic pipeline, inspect the top 100, export CSV, and validate.
        </p>
      </div>
      <RankingWorkbench initial={latest} />
    </div>
  );
}

