# SCRPQA test suite

Automated tests for the SCRPQA RAG system, in three layers.

| Layer | Files | Needs | Speed |
|---|---|---|---|
| Fast tests (API, ARR logic, scoring, citations, quality-gate maths) | `test_api.py`, `test_adaptive_retrieval.py`, `test_scoring.py`, `test_citations.py`, `test_quality_gate.py` | Python deps only. Groq, ChromaDB and the embedding models are faked. | about 5 s |
| Browser tests (login, asking a question, scores, simple mode, notes, history) | `test_ui.py` | Node + `npm install` in `frontend/`, Playwright Chromium | about 30 s |
| Live RAG regression (real pipeline on a golden question set) | `test_live_quality.py`, `golden_questions.json`, `baseline.json` | `GROQ_API_KEY` and a built ChromaDB index | a few minutes |

## Setup

```bash
pip install -r requirements-dev.txt
playwright install chromium          # once, for the browser tests
cd frontend && npm install && cd ..  # once, for the browser tests
```

## Running

```bash
pytest                       # fast + browser tests (live tests are excluded by default)
pytest -m "not ui"           # fast tests only
pytest -m ui                 # browser tests only (starts the Vite dev server for you)
pytest -m ui --headed        # watch the browser while it runs
pytest -m live -s            # live RAG quality run, prints a score table
pytest -m live -s --update-baseline   # same, and saves the scores as the new baseline
```

## How the live regression test works

1. It runs the real pipeline (retrieve, rerank, generate, score faithfulness, ARR) on the 12 questions in `golden_questions.json`.
2. Per question it records faithfulness, answer relevancy, whether a retrieved verse came from an expected chapter, and whether the answer cited a verse.
3. It averages them and checks two things:
   - **Floors**: faithfulness and relevancy at least 0.70, retrieval hit rate at least 0.75, citation rate at least 0.80. Override with `SCRPQA_FLOOR_FAITHFULNESS=0.8` and similar.
   - **Baseline**: no metric may fall more than 0.05 below the numbers in `baseline.json`.
4. It also checks that two off-topic questions are refused rather than answered.

The scores come from an LLM judge, so they vary a little run to run. That is why the baseline has a tolerance.

Your first real run will show where the floors should sit. Adjust them to numbers you can defend, then run with `--update-baseline` and commit `tests/baseline.json`. Per-question results go to `tests/reports/last_run.json`, which is git-ignored.

## Known bugs these tests document

- `test_citations.py` has two `xfail` tests. `_extract_cited_verses` matches the bare text `2:47`, so a citation of `BG 12:47` marks verse 2:47 as cited, and a citation of `BG 2:47` marks verse 2:4 as cited. When it is fixed, those tests start passing and pytest reports them, so the markers can be removed.
- `test_scoring.py::test_api_failure_scores_zero` records that a Groq failure returns a faithfulness of 0.0, so an outage looks like unfaithful answers and triggers ARR on every query.

## What the browser tests fake

Google sign-in is replaced by a stub that supplies a fake token, and the backend routes (`/query`, `/notes`, `/recommendations`) are answered inside the tests. All other external requests are blocked. So these tests check the frontend's behaviour, not the backend or Google.
