"use client";

import { Search } from "lucide-react";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { API_BASE, type CandidateSummary } from "@/lib/api";

type Response = { total_scanned: number; returned: number; items: CandidateSummary[] };

export function CandidateSearch() {
  const [filters, setFilters] = useState({
    candidate_id: "",
    location: "",
    country: "",
    current_title: "",
    current_industry: "",
    skill: "",
    min_years: "",
    max_years: "",
    max_notice_days: "",
    min_response_rate: ""
  });
  const [items, setItems] = useState<CandidateSummary[]>([]);
  const [searched, setSearched] = useState(false);

  function update(key: keyof typeof filters, value: string) {
    setFilters((current) => ({ ...current, [key]: value }));
  }

  async function search() {
    const params = new URLSearchParams({ limit: "30" });
    Object.entries(filters).forEach(([key, value]) => {
      if (value) params.set(key, value);
    });
    const res = await fetch(`${API_BASE}/api/candidates?${params.toString()}`);
    const json = (await res.json()) as Response;
    setItems(json.items);
    setSearched(true);
  }

  return (
    <div className="space-y-5">
      <Card>
        <CardHeader>
          <CardTitle>Candidate Explorer</CardTitle>
          <CardDescription>Search the 100K profile pool by profile, location, skills, and availability.</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-5">
            <Input placeholder="candidate_id" value={filters.candidate_id} onChange={(event) => update("candidate_id", event.target.value)} />
            <Input placeholder="location" value={filters.location} onChange={(event) => update("location", event.target.value)} />
            <Input placeholder="country" value={filters.country} onChange={(event) => update("country", event.target.value)} />
            <Input placeholder="current title" value={filters.current_title} onChange={(event) => update("current_title", event.target.value)} />
            <Input placeholder="industry" value={filters.current_industry} onChange={(event) => update("current_industry", event.target.value)} />
            <Input placeholder="skill" value={filters.skill} onChange={(event) => update("skill", event.target.value)} />
            <Input placeholder="min years" value={filters.min_years} onChange={(event) => update("min_years", event.target.value)} />
            <Input placeholder="max years" value={filters.max_years} onChange={(event) => update("max_years", event.target.value)} />
            <Input placeholder="max notice days" value={filters.max_notice_days} onChange={(event) => update("max_notice_days", event.target.value)} />
            <Input placeholder="min response rate" value={filters.min_response_rate} onChange={(event) => update("min_response_rate", event.target.value)} />
          </div>
          <Button className="mt-4" onClick={search}>
            <Search className="h-4 w-4" />
            Search
          </Button>
        </CardContent>
      </Card>

      <div className="grid gap-4 xl:grid-cols-2">
        {items.map((candidate) => (
          <Card key={candidate.candidate_id}>
            <CardHeader>
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div>
                  <CardTitle className="text-base">{candidate.candidate_id}</CardTitle>
                  <CardDescription>{candidate.headline}</CardDescription>
                </div>
                <Badge tone={candidate.open_to_work ? "good" : "neutral"}>
                  {candidate.open_to_work ? "Open" : "Passive"}
                </Badge>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid gap-3 text-sm sm:grid-cols-2">
                <div>
                  <div className="text-muted-foreground">Current title</div>
                  <div className="font-medium">{candidate.current_title}</div>
                </div>
                <div>
                  <div className="text-muted-foreground">Experience</div>
                  <div className="font-medium">{candidate.years_of_experience.toFixed(1)} years</div>
                </div>
                <div>
                  <div className="text-muted-foreground">Location</div>
                  <div className="font-medium">{candidate.location}, {candidate.country}</div>
                </div>
                <div>
                  <div className="text-muted-foreground">Behavioral signals</div>
                  <div className="font-medium">
                    {candidate.notice_period_days}d notice | {(candidate.recruiter_response_rate * 100).toFixed(0)}% response
                  </div>
                </div>
              </div>
              <div className="flex flex-wrap gap-2">
                {candidate.top_skills.slice(0, 6).map((skill) => (
                  <Badge key={skill} tone="neutral">{skill}</Badge>
                ))}
              </div>
              {candidate.reasoning ? <p className="text-sm text-muted-foreground">{candidate.reasoning}</p> : null}
            </CardContent>
          </Card>
        ))}
      </div>

      {searched && !items.length ? (
        <div className="rounded-lg border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
          No candidates matched those filters.
        </div>
      ) : null}
    </div>
  );
}
