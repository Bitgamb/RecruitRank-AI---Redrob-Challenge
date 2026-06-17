import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

const blocks = [
  ["JD Understanding", "DOCX text is parsed into role intent, must-have skills, preferred signals, disqualifiers, location, and a recruiter interpretation."],
  ["Candidate Synthesis", "Each candidate is converted into a rich profile document from headline, summary, current role, career descriptions, skills, education, certifications, and Redrob signals."],
  ["Hybrid Retrieval", "A fast CPU lexical ranker scores production retrieval, ranking, search, evaluation, and product-engineering evidence, then keeps the top 2,000 for deeper scoring."],
  ["Structured Scoring", "Deterministic features score experience fit, AI/ML depth, retrieval systems, evaluation rigor, Python, product-company fit, startup scrappiness, location, stability, seniority, coding, and domain relevance."],
  ["Behavioral Scoring", "Open-to-work, recency, recruiter response, response speed, completeness, notice period, relocation, GitHub activity, recruiter saves, interview reliability, offer acceptance, and verification become an availability score."],
  ["Risk Penalties", "Keyword stuffing, non-engineering titles with AI-only skills, shallow LLM wrappers, pure research without deployment, inactivity, low response, long notice, suspicious skill overload, and services-only backgrounds are penalized."],
  ["Final Ranker", "Rows are sorted by final score descending with deterministic candidate_id tie-breaks. Export scores are normalized and made monotonic to satisfy the challenge validator."]
];

export default function MethodologyPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-semibold">Methodology</h1>
        <p className="mt-2 max-w-3xl text-muted-foreground">
          The ranker favors real production evidence over skill-list density, then adjusts for recruiter availability and trap-profile risk.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Scoring Formula</CardTitle>
          <CardDescription>Transparent, deterministic, CPU-only, and reproducible.</CardDescription>
        </CardHeader>
        <CardContent>
          <pre className="overflow-auto rounded-lg bg-muted p-4 text-sm leading-7 text-muted-foreground">
{`final_score =
  0.25 * semantic_match_score
+ 0.25 * technical_depth_score
+ 0.15 * production_retrieval_score
+ 0.10 * evaluation_score
+ 0.10 * product_startup_fit_score
+ 0.10 * behavioral_availability_score
+ 0.05 * location_logistics_score

final_score = final_score * (1 - risk_penalty)`}
          </pre>
        </CardContent>
      </Card>

      <div className="grid gap-4 md:grid-cols-2">
        {blocks.map(([title, description], index) => (
          <Card key={title}>
            <CardHeader>
              <div className="flex items-center gap-3">
                <Badge tone="neutral">{index + 1}</Badge>
                <CardTitle>{title}</CardTitle>
              </div>
            </CardHeader>
            <CardContent className="text-sm leading-7 text-muted-foreground">{description}</CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
