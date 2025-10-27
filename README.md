# SentinelGraph

This is a **runnable scaffold** for the SentinelGraph project covering:
- FastAPI gateway (`/ask`, `/healthz`)
- Hybrid retrieval stub (BM25 + dense placeholders)
- Simple Agent Orchestrator with tool routing (hybrid search + graph query stubs)
- Pydantic schemas and a tiny observability decorator
- Airflow DAG for OSINT ingestion (skeleton with stubbed callables)
- Docker Compose services: API, Elastic, Weaviate, Neo4j, Airflow (optional), Grafana (optional)
- Makefile shortcuts and `requirements.txt`

> Goal: You can `docker compose up` and hit `POST /ask` locally. Then iterate toward full GraphRAG, Langfuse, ArgoCD/EKS, etc.

## Quickstart (Local)
1) Install Python 3.11+ and Docker Desktop.
2) `make install`
3) `make compose-up` (brings up Elastic/Weaviate/Neo4j; API runs locally)
4) In one terminal: `make run-api`
5) Test: `curl -X POST http://localhost:8080/ask -H 'Content-Type: application/json' -d '{"query":"Connections between OrgX and PersonY in 2024 CA"}'`

### Env Vars
Create `.env` (optional) to override defaults:
```
OPENAI_API_KEY=sk-...
WEAVIATE_URL=http://localhost:8081
ES_URL=http://localhost:9200
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=neo4jpassword
```

### Next Steps
- Replace stubs in `services/retrieval` with real Elastic & Weaviate clients.
- Implement NER/RE and Neo4j upserts in `services/graph` (see TODOs).
- Add Langfuse instrumentation and RAGAS evaluation harness.
- Migrate infra to AWS (Terraform + EKS) and wire ArgoCD for GitOps.



## Ingest real data (DOJ RSS → Elastic + Weaviate + Neo4j)
Run the one-shot ingestion to fetch recent DOJ press releases, clean, chunk, and index:
```bash
. .venv/bin/activate 2>/dev/null || source .venv/bin/activate
python services/ingestion/jobs/doj_ingest.py --limit 10
```
> Requires Docker Compose services up (`make compose-up`). Weaviate's near_text uses its vectorizer; if set to `text2vec-openai`, export `OPENAI_API_KEY`.

## Web Console
Serve `web/console/index.html` (any static server). Or let FastAPI serve it (CORS enabled) by reverse proxying to API at http://localhost:8080.

## Playwright E2E (optional)
You can add Playwright and run the sample spec in `tests/e2e_playwright/ask.spec.ts` after hosting the console or by hitting API directly.
