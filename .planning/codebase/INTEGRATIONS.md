# External Integrations

**Analysis Date:** 2026-04-22

## APIs & External Services

**Embedding service (self-hosted):**
- **FastAPI “BGE-M3 Embedding Server”** exposed as HTTP endpoint `/embed`  
  - Purpose: generate embeddings for semantic search used by the web app
  - Evidence: `api/embed_server.py` (`POST /embed`, `GET /health`), `web-app/app/api/embed/route.ts` (server-side proxy)
  - Deployment target: **Railway** (Dockerfile build)  
    - Evidence: `api/README.md`, `api/railway.json`, `api/Dockerfile`

**Model hosting / download:**
- **Hugging Face model hub** (one-time model download for `BAAI/bge-m3` via `sentence-transformers`)  
  - Evidence: `README.md` (model download note), `api/Dockerfile` (pre-download), `src/embeddings/embedder.py`
  - Assumption: outbound network required on first run / image build to fetch model artifacts.

## Data Storage

**Local database (default):**
- **DuckDB file** (local-first storage for notes, chunks, embeddings, graph tables)  
  - Evidence: `src/database/schema.py`, `scripts/ingest.py` (default `second_brain.duckdb`), `scripts/query.py` (connects read-only)
- Vector search uses **DuckDB VSS extension** and HNSW index  
  - Evidence: `src/database/schema.py` (`INSTALL/LOAD vss`, HNSW index)

**Hosted database (web app):**
- **MotherDuck Cloud** database `obsidian_rag` accessed from the browser via WASM client  
  - Evidence: `web-app/lib/motherduck.ts` (`USE obsidian_rag;`, `@motherduck/wasm-client`)
  - Data sync from local DuckDB → MotherDuck: `make sync-motherduck` (DuckDB `ATTACH 'md:obsidian_rag'`)  
    - Evidence: `Makefile`

**File storage:**
- **Local filesystem only** (Obsidian vault directory; markdown files)  
  - Evidence: `scripts/ingest.py` (vault path), `src/database/ingestion.py` (scans `*.md` via `rglob`)

**Caching / queues:**
- Not detected (no Redis/queue client libraries or brokers found in manifests).

## Authentication & Identity

**MotherDuck auth (frontend):**
- Token-based auth via `NEXT_PUBLIC_MOTHERDUCK_TOKEN` (client-side env)  
  - Evidence: `web-app/lib/motherduck.ts` (reads env + throws if missing), `web-app/README.md` (lists token requirement)
  - Security note: token is exposed to the browser by design (`NEXT_PUBLIC_...`). Assumption: token should be scoped read-only in MotherDuck.

**Embedding server auth:**
- Not detected (no API key / auth middleware in `api/embed_server.py`).

## Monitoring & Observability

**Logging:**
- Basic stdout logging via `print` (Python) and `console.error` (Next.js route)  
  - Evidence: `api/embed_server.py`, `web-app/app/api/embed/route.ts`

**Tracing / metrics / error tracking:**
- Not detected (no Sentry/Prometheus/OpenTelemetry instrumentation found in source; `@opentelemetry/api` appears only as a transitive Node dependency in `web-app/package-lock.json`).

## CI/CD & Deployment

**Frontend hosting:**
- **Vercel** (recommended in docs + Makefile deploy target)  
  - Evidence: `web-app/README.md`, `Makefile` (`web-deploy`, `web-redeploy-prod`), `api/embed_server.py` (CORS includes `*.vercel.app`)

**Embedding server hosting:**
- **Railway** using Dockerfile build  
  - Evidence: `api/README.md`, `api/railway.json`, `api/Dockerfile`

## Environment Configuration

**Expected environment variables (non-secret names only):**
- `NEXT_PUBLIC_MOTHERDUCK_TOKEN` (frontend)  
  - Evidence: `web-app/lib/motherduck.ts`, `web-app/README.md`
- `EMBED_API_URL` (frontend → embedding server URL)  
  - Evidence: `web-app/app/api/embed/route.ts`, `api/README.md`
- `ALLOWED_ORIGIN` (embedding server CORS allowlist extension)  
  - Evidence: `api/embed_server.py`
- Local CLI uses `.env` for configuration (values not inspected)  
  - Evidence: `Makefile` (includes `.env` if present), `README.md` (mentions copying `.env.example` to `.env`)

**Secrets location:**
- Repo contains `.env` and `.env.example` (contents not inspected).  
  - Evidence: repo root listing

## Webhooks & Callbacks

- Not detected (no webhook endpoints or outgoing webhook clients found).

## Open questions

- **MotherDuck token scope**: docs/code expect `NEXT_PUBLIC_MOTHERDUCK_TOKEN` client-side; unclear if the intended scope is strictly read-only to the `obsidian_rag` database. Assumption: token should be read-only and limited to required database(s).
- **Embedding server exposure**: `api/embed_server.py` has no auth; unclear if it’s intended to be public or protected behind platform controls (Railway private service, allowlist, or API gateway). Assumption: exposure is controlled via deployment settings and CORS is used as a basic browser guard.
- **Hugging Face inference path**: `@huggingface/inference` exists in `web-app/package.json`, but the active integration appears to be `EMBED_API_URL` proxying. Assumption: HF inference is optional/legacy and not required for current deployment.

---

*Integration audit: 2026-04-22*
