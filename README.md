# Production RAG & Evals Reference

**[Try it live →](https://production-rag-evals.vercel.app)** — ask the seeded corpus a question and
watch it cite its sources, then ask it something outside the corpus and watch it abstain.

Small, runnable reference for an LLM application retrieval layer: document ingestion,
overlapping chunks, deterministic embeddings, lexical search, Reciprocal Rank Fusion,
citations, abstention, offline evaluation, tests, CI, and Docker.

This repository makes one deliberate tradeoff: CI uses a deterministic local embedding
adapter, so every test runs without API keys. Replace `hashed_embedding` with an embedding
provider or pgvector adapter in a deployed system; retrieval and evaluation contracts stay
the same.

## Demo

```bash
docker compose up --build
```

Open [http://localhost:8000](http://localhost:8000). Interactive API docs:
[http://localhost:8000/docs](http://localhost:8000/docs).

![Demo UI](docs/demo.png)

## Architecture

```mermaid
flowchart LR
    D[Documents] --> C[Overlapping chunker]
    C --> E[Embedding adapter]
    C --> L[Lexical index]
    E --> V[Vector ranking]
    L --> K[Keyword ranking]
    V --> R["Reciprocal Rank Fusion"]
    K --> R
    Q[Question] --> V
    Q --> K
    R --> G[Grounding gate]
    G --> A["Answer + citations"]
    G --> X[Abstain]
    T[Eval dataset] --> M["Hit@3 + MRR"]
    R --> M
```

## What this proves

- Retrieval behavior has tests, not screenshots.
- Vector and lexical rankings combine through RRF; score scales do not need manual tuning.
- Query responses expose document/chunk citations.
- Weak context returns an explicit abstention instead of invented output.
- Offline evaluation reports Hit@3 and mean reciprocal rank.
- App ships as a non-root Docker image with a health check and GitHub Actions CI.

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Ingest:

```bash
curl -X POST http://localhost:8000/documents \
  -H "content-type: application/json" \
  -d '{"id":"ops","title":"Operations","text":"Backups are retained for 30 days."}'
```

Query:

```bash
curl -X POST http://localhost:8000/query \
  -H "content-type: application/json" \
  -d '{"question":"How long are backups retained?","top_k":3}'
```

## Evaluation

```bash
python scripts/run_eval.py
```

Current deterministic fixture:

```json
{
  "cases": 3,
  "hit_rate_at_3": 1.0,
  "mrr": 1.0
}
```

Fixture metrics validate the pipeline, not real-world quality. A production rollout should
add domain queries, hard negatives, answer-grounding labels, latency percentiles, and cost.

## Tests

```bash
pytest -q
ruff check .
```

Coverage targets:

- chunk overlap
- hybrid retrieval ranking
- idempotent document replacement
- API health
- cited answer contract
- no-context abstention

## Production extension path

1. Replace in-memory chunks with PostgreSQL + pgvector.
2. Add an async ingestion queue and parser adapters for PDF/DOCX.
3. Add tenant filters before retrieval.
4. Replace extractive answer with an LLM using a structured answer schema.
5. Log trace IDs, retrieval latency, token cost, grounding scores, and feedback.
6. Run domain evals in CI and block regressions.

## Author

[Huseyin Kaplan](https://www.linkedin.com/in/huseyin-kaplan/) ·
[GitHub](https://github.com/huseyinkaplandev) ·
[Portfolio](https://huseyinkaplan.dev)
