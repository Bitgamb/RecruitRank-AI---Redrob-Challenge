# RecruitRank AI

RecruitRank AI is a full-stack ranking system for the Redrob Intelligent Candidate Discovery and Ranking Challenge. It parses the Senior AI Engineer founding-team job description, ranks the candidate pool with deterministic CPU-only logic, exports the top 100 candidates, and validates the final CSV.

## Overview

The project contains a FastAPI backend, a Next.js dashboard, a reproducible ranking pipeline, and the generated challenge submission file:

```text
backend/outputs/team_xxx.csv
```

The large `candidates.jsonl` dataset is intentionally not committed. Place it in `backend/data/` or point the backend to it with an environment variable before regenerating the ranking.

## Challenge Objective

Rank only the top 100 candidates for:

```text
Senior AI Engineer - Founding Team at Redrob AI
```

The final CSV must contain exactly these columns:

```csv
candidate_id,rank,score,reasoning
```

Rank 1 is the best candidate, scores must be non-increasing, candidate IDs must be unique, and there must be exactly 100 data rows plus the header.

## What The System Does

- Parses the Redrob job description from DOCX/TXT/PDF.
- Streams candidate records from `candidates.jsonl`.
- Builds evidence-rich candidate documents from profile, career history, skills, education, certifications, and Redrob behavioral signals.
- Scores candidates using lexical/semantic match, structured ML/search/retrieval features, behavioral availability, and risk penalties.
- Generates concise truthful reasoning for each top-100 candidate.
- Exports `backend/outputs/team_xxx.csv`.
- Runs the supplied `validate_submission.py` through backend and CLI workflows.
- Displays dataset, ranking, validation, and chart summaries in a Next.js dashboard.

## Architecture

- **Frontend:** Next.js 15, TypeScript, Tailwind CSS, Recharts.
- **Backend:** FastAPI, Pydantic, SQLite for local run history, streaming JSONL loading.
- **Ranking:** Python modules under `backend/app/ranking`.
- **Scripts:** Reproducible CLI commands under `backend/scripts`.
- **Outputs:** Safe submission/demo outputs under `backend/outputs`.
- **Deployment:** Dockerfile and docker-compose for local/container runs.

## Ranking Methodology

The ranker favors production evidence over keyword density:

1. Parse the JD into must-have skills, preferred signals, disqualifiers, experience expectations, and location/logistics.
2. Build candidate documents from profile summary, career descriptions, titles, industries, skills, education, certifications, and platform signals.
3. Prefilter with fast CPU lexical/semantic scoring for retrieval, search, ranking, embeddings, Python, evaluation, product, and availability evidence.
4. Score structured features such as experience fit, AI/ML depth, search/retrieval depth, evaluation experience, Python, product-company exposure, startup scrappiness, location fit, career stability, seniority, hands-on coding, and domain relevance.
5. Apply behavioral availability scoring from open-to-work, recency, recruiter response rate, notice period, relocation, GitHub activity, interview completion, offer acceptance, and verified contact signals.
6. Penalize traps such as keyword stuffing, non-engineering AI profiles, shallow wrapper projects, pure research without deployment, inactivity, long notice period, suspicious skill overload, services-only backgrounds, and title mismatch.

## Scoring Formula

```text
final_score =
  0.25 * semantic_match_score
+ 0.25 * technical_depth_score
+ 0.15 * production_retrieval_score
+ 0.10 * evaluation_score
+ 0.10 * product_startup_fit_score
+ 0.10 * behavioral_availability_score
+ 0.05 * location_logistics_score

final_score = final_score * (1 - risk_penalty)
```

Export scores are normalized to `0..1`, formatted to four decimals, sorted descending, and tie-broken deterministically by `candidate_id`.

## Dataset Instructions

The challenge dataset is not committed because it is large. To regenerate output locally, place the files here:

```text
backend/data/candidates.jsonl
backend/data/job_description.docx
backend/data/validate_submission.py
```

Or use environment variables:

```bash
RECRUITRANK_CANDIDATES_PATH=/path/to/candidates.jsonl
RECRUITRANK_JD_PATH=/path/to/job_description.docx
RECRUITRANK_VALIDATOR_PATH=/path/to/validate_submission.py
RECRUITRANK_TEAM_ID=team_xxx
```

## How To Run Locally

Backend:

```bash
cd backend
python -m venv .venv
.venv/Scripts/activate  # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Open:

```text
http://localhost:3000
```

## How To Generate Ranked Output

From the repo root:

```bash
python backend/scripts/run_ranking.py --candidates backend/data/candidates.jsonl
```

For a quick smoke test:

```bash
python backend/scripts/run_ranking.py --limit 5000 --pool-size 500
```

Generated files:

```text
backend/outputs/team_xxx.csv
backend/outputs/score_breakdown.json
```

## How To Validate Submission

```bash
python backend/scripts/validate_output.py backend/outputs/team_xxx.csv
```

The backend also exposes:

```text
POST /api/export/validate
```

Current included CSV validation status:

```text
Submission is valid.
```

## How To Run Frontend

```bash
cd frontend
npm install
npm run build
npm run dev
```

Set a backend URL when needed:

```bash
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000 npm run dev
```

The dashboard reads live backend output from `GET /api/ranking/latest`. If the SQLite run database is absent, the backend falls back to the committed `backend/outputs/score_breakdown.json` demo artifact.

## Files Included In Submission

- Backend FastAPI app and ranking modules.
- Frontend Next.js app.
- CLI scripts for ranking, validation, and profiling.
- `backend/requirements.txt`.
- `frontend/package.json` and `frontend/package-lock.json`.
- `backend/outputs/team_xxx.csv`.
- `backend/outputs/score_breakdown.json`.
- Dockerfile and docker-compose.
- Submission metadata template.
- Project documentation.

## Files Intentionally Excluded

- `backend/data/candidates.jsonl` and other raw JSONL datasets.
- `.env` files and private credentials.
- `node_modules/`, `.next/`, Python virtual environments, caches, and logs.
- SQLite databases and temporary/debug outputs.
- Raw challenge bundle files and large local-only artifacts.

## CPU-Only / No Hosted LLM Compliance

The ranking step is deterministic, CPU-only, and does not call hosted LLM APIs. Optional dependencies are installed locally. No OpenAI, Anthropic, Cohere, Gemini, Hugging Face hosted inference, or other network model API is called during candidate scoring.

## API Endpoints

- `GET /health`
- `GET /api/jd/parse`
- `POST /api/jd/parse`
- `GET /api/candidates/stats`
- `GET /api/candidates`
- `GET /api/candidates/{candidate_id}`
- `POST /api/ranking/run`
- `GET /api/ranking/latest`
- `GET /api/ranking/{candidate_id}/explain`
- `GET /api/export/csv`
- `GET /api/export/breakdown`
- `POST /api/export/validate`

## Docker

```bash
docker compose up --build
```

Backend: `http://localhost:8000`
Frontend: `http://localhost:3000`

Mount or copy challenge files into `backend/data` before regenerating full ranking in Docker.
