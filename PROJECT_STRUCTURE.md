# Project Structure

```text
recruitrank-ai/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI app and route registration
│   │   ├── config.py                # Data/output path discovery
│   │   ├── db.py                    # SQLite persistence and artifact fallback
│   │   ├── schemas.py               # API response models
│   │   ├── ranking/                 # JD parsing, scoring, ranking, export, validation
│   │   └── routes/                  # API routes for JD, candidates, ranking, export
│   ├── data/                        # Place local challenge files here; raw dataset ignored
│   ├── outputs/
│   │   ├── team_xxx.csv             # Final validated top-100 submission
│   │   └── score_breakdown.json     # Safe demo/run artifact for dashboard fallback
│   ├── scripts/
│   │   ├── run_ranking.py           # Reproduce ranking output
│   │   ├── validate_output.py       # Validate final CSV
│   │   └── profile_runtime.py       # Runtime/memory profiling helper
│   └── requirements.txt
├── frontend/
│   ├── app/                         # Next.js App Router pages
│   ├── components/                  # Shared UI and dashboard components
│   ├── lib/                         # API helpers
│   ├── package.json
│   └── package-lock.json
├── Dockerfile
├── docker-compose.yml
├── README.md
├── SUBMISSION_CHECKLIST.md
├── PROJECT_STRUCTURE.md
├── submission_metadata.yaml
└── .env.example
```

Raw challenge files such as `candidates.jsonl`, DOCX files, local SQLite databases, caches, logs, and dependency folders are intentionally excluded from git.
