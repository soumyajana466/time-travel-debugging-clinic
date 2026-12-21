# Time-Travel Debugging Clinic

A runnable FastAPI + LangGraph loan-screening demo with a visual debugging dashboard, PostgreSQL-backed checkpoints, history inspection, checkpoint replay, optional Gemini LLM risk analysis, regression tests, and bug postmortems.

> Teaching/demo application only. The rules and 12 applications are synthetic, not suitable for real credit decisions.

- **Live deployment (Railway):** https://time-travel-debugging-clinic-production.up.railway.app/
- **Demo recording:** `demo_video/Screen Recording 2026-12-21 175557-compressed.mp4`

## Included
- Visual dashboard at `GET /` (`app/ui/index.html`) with live LangGraph SVG flow highlighting, batch/single runner, checkpoint timeline, state inspector, and one-click replay with `state_edit`.
- Parallel credit, income, and risk checks in LangGraph using a `merge_checks` reducer so parallel outputs accumulate without duplicating on re-runs.
- Optional Gemini advisory risk analysis (`google-genai`, `gemini-3.5-flash-lite` default) in `risk_check` when `GEMINI_API_KEY` is configured, with deterministic `risk_points` scoring and offline fallback.
- PostgreSQL `PostgresSaver` persistence.
- `GET /threads/{thread_id}/history` (newest first, with resolved node names and snapshot `details`).
- `POST /threads/{thread_id}/replay` (checkpoint + optional state edit).
- Twelve synthetic applications and batch screening.
- Eight regression & API/UI tests (`pytest.ini` configures `pythonpath = .`) and intentionally faulty baseline snippets.
- Three postmortems.

## Architecture

```mermaid
flowchart TD
 A[12 synthetic applications] --> B[FastAPI]
 B --> C[Intake]
 C --> D[Credit check]
 C --> E[Income check]
 C --> F[Risk check]
 D --> G[Decision router]
 E --> G
 F --> G
 G --> H{Route}
 H --> I[Approve]
 H --> J[Manual review]
 H --> K[Reject]
 I --> L[Finalize]
 J --> L
 K --> L
 C -. snapshots .-> M[(PostgreSQL checkpointer)]
 D -. snapshots .-> M
 E -. snapshots .-> M
 F -. snapshots .-> M
 G -. snapshots .-> M
 L -. snapshots .-> M
 M --> N[History API]
 M --> O[Replay API]
```

## Run locally
Requires Docker with Compose.

```bash
cp .env.example .env
docker compose up --build
```

Open `http://localhost:8000/` for the visual dashboard, or `http://localhost:8000/docs`, `http://localhost:8000/health`, and `http://localhost:8000/applications`.

To enable live Gemini advisory risk assessments locally, set `GEMINI_API_KEY` in `.env` (optional `GEMINI_MODEL`, defaults to `gemini-3.5-flash-lite`) before running `docker compose up --build`.

Run all 12 applications:

```bash
curl -X POST http://localhost:8000/screen/batch
```

Run one:

```bash
curl -X POST http://localhost:8000/screen/loan-007
```

Inspect history:

```bash
curl http://localhost:8000/threads/loan-007/history
```

Replay using a checkpoint ID from the history response:

```bash
curl -X POST http://localhost:8000/threads/loan-007/replay \
  -H 'Content-Type: application/json' \
  -d '{"checkpoint_id":"PASTE_CHECKPOINT_ID","state_edit":{"applicant":{"risk_flags":["identity_mismatch"]}}}'
```

## API
- `GET /` — visual debugging dashboard (`app/ui/index.html`).
- `GET /health` — health check.
- `GET /applications` — sample dataset.
- `POST /screen/batch` — execute all 12.
- `POST /screen/{application_id}` — execute one application.
- `GET /threads/{thread_id}/history` — newest-first checkpoint list, producing node, step, state summary, and `details`.
- `POST /threads/{thread_id}/replay` — body: `{"checkpoint_id":"...", "state_edit": {...}}`. `state_edit` is optional.

Replay uses LangGraph `update_state` and resumes with `invoke(None, config)`. For an edit, the checkpoint's node is used as `as_node` when node-write metadata is available.

## Tests
For a local Python environment:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest -q
```

Tests use LangGraph's `MemorySaver` (with Gemini calls mocked or skipped when no key is set); the API uses PostgreSQL persistence. The 8-test suite covers all three defects, all 12 expected outcomes, Gemini prompt/LLM integration, and the dashboard/replay API flow.

## Deploy
Push this repository to GitHub/GitLab, create a Railway PostgreSQL service, deploy the Dockerfile, set `DATABASE_URL` to the Railway PostgreSQL URL and `APP_ENV=production` (plus optional `GEMINI_API_KEY` and `GEMINI_MODEL=gemini-3.5-flash-lite`), then generate a public domain on port `8000`. Verify `/`, `/health`, `/docs`, batch screening, history, and replay. Keep the deployment live until grading. Do not commit `.env` or API keys.

Deterministic `risk_points` scoring works without an API key (skipping the external call cleanly). When `GEMINI_API_KEY` is provided, `risk_check` sends the rendered `risk_prompt` to Gemini and stores `llm_model` and `llm_assessment` in checkpoints and results.

## Demo recording outline (5–8 minutes)
1. On the public URL, run a screening and open its history.
2. Explain the first checkpoint where state or routing diverges.
3. Replay from the checkpoint immediately before the faulty node with a state edit.
4. Show the corrected result and `pytest -q`.
5. Explain the three postmortems. Record at 1080p with your own voice, check the first 20 seconds of audio, and do not expose secrets.

## Checkpoint note
`metadata.writes`, `metadata.source`, `metadata.step`, and `StateSnapshot.next` (via parent-checkpoint lookup when `metadata.writes` is empty in newer LangGraph releases) are used to describe checkpoint provenance and pending work. LangGraph checkpoint metadata can vary slightly by library version; inspect the returned history if upgrading LangGraph.
