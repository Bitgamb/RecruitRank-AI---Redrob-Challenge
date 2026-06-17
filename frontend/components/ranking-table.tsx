import { Badge } from "@/components/ui/badge";
import type { RankingRow } from "@/lib/api";

export function RankingTable({ rows }: { rows: RankingRow[] }) {
  if (!rows.length) {
    return (
      <div className="rounded-lg border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
        No ranking run has been stored yet.
      </div>
    );
  }
  return (
    <div className="overflow-hidden rounded-lg border border-border">
      <div className="max-h-[620px] overflow-auto">
        <table className="w-full min-w-[920px] border-collapse text-sm">
          <thead className="sticky top-0 bg-muted text-left text-xs uppercase text-muted-foreground">
            <tr>
              <th className="px-4 py-3">Rank</th>
              <th className="px-4 py-3">Candidate</th>
              <th className="px-4 py-3">Score</th>
              <th className="px-4 py-3">Profile</th>
              <th className="px-4 py-3">Reasoning</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.candidate_id} className="border-t border-border bg-card align-top">
                <td className="px-4 py-3 font-semibold">{row.rank}</td>
                <td className="px-4 py-3">
                  <div className="font-medium">{row.candidate_id}</div>
                  <div className="text-xs text-muted-foreground">{row.summary?.location}</div>
                </td>
                <td className="px-4 py-3">
                  <Badge tone={row.score >= 0.75 ? "good" : row.score >= 0.45 ? "warn" : "neutral"}>
                    {row.score.toFixed(4)}
                  </Badge>
                </td>
                <td className="px-4 py-3">
                  <div className="font-medium">{row.summary?.current_title ?? "Candidate"}</div>
                  <div className="text-xs text-muted-foreground">
                    {row.summary?.years_of_experience?.toFixed(1)} yrs | {row.summary?.current_industry}
                  </div>
                </td>
                <td className="max-w-2xl px-4 py-3 text-muted-foreground">{row.reasoning}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
