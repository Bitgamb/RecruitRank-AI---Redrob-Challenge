import { Upload } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { getJson, type ParsedJobDescription } from "@/lib/api";

export default async function JobDescriptionPage() {
  const jd = await getJson<ParsedJobDescription>("/api/jd/parse", { raw_text: "", structured: {} });
  const structured = jd.structured ?? {};
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-3xl font-semibold">Job Description</h1>
          <p className="mt-2 text-muted-foreground">{structured.role_title ?? "Senior AI Engineer"}</p>
        </div>
        <Button variant="secondary">
          <Upload className="h-4 w-4" />
          Upload JD
        </Button>
      </div>

      <div className="grid gap-4 xl:grid-cols-[0.9fr_1.1fr]">
        <div className="space-y-4">
          <RequirementCard title="Must-Have Requirements" items={structured.must_have_requirements ?? []} tone="good" />
          <RequirementCard title="Preferred Requirements" items={structured.preferred_requirements ?? []} tone="default" />
          <RequirementCard title="Disqualifiers" items={structured.disqualifiers ?? []} tone="warn" />
        </div>
        <div className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Recruiter Interpretation</CardTitle>
              <CardDescription>What the JD means operationally for ranking.</CardDescription>
            </CardHeader>
            <CardContent className="text-sm leading-7 text-muted-foreground">
              {structured.recruiter_interpretation}
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle>Location And Logistics</CardTitle>
              <CardDescription>{structured.experience_expectation}</CardDescription>
            </CardHeader>
            <CardContent className="space-y-3 text-sm text-muted-foreground">
              {(structured.location_logistics ?? []).map((line: string) => (
                <p key={line}>{line}</p>
              ))}
            </CardContent>
          </Card>
        </div>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Parsed JD Text</CardTitle>
          <CardDescription>{jd.source_path}</CardDescription>
        </CardHeader>
        <CardContent>
          <pre className="max-h-[520px] whitespace-pre-wrap overflow-auto rounded-lg bg-muted p-4 text-sm leading-7 text-muted-foreground">
            {jd.raw_text}
          </pre>
        </CardContent>
      </Card>
    </div>
  );
}

function RequirementCard({ title, items, tone }: { title: string; items: string[]; tone: "default" | "good" | "warn" }) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>{title}</CardTitle>
      </CardHeader>
      <CardContent className="flex flex-wrap gap-2">
        {items.map((item) => (
          <Badge key={item} tone={tone}>{item}</Badge>
        ))}
      </CardContent>
    </Card>
  );
}
