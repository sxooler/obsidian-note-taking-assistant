# Codebase Concerns

**Analysis Date:** 2026-04-22

## Tech Debt

**Python version + dependency drift:**
- Issue: The repo claims Python 3.11+ in docs, but the root `pyproject.toml` requires Python `>=3.13`, and there is a separate `api/requirements.txt` with overlapping deps.
- Files: `README.md`, `pyproject.toml`, `api/requirements.txt`
- Impact: Broken local dev setups, inconsistent runtime behavior between CLI/ingestion and deployed embed API, and harder reproducibility across environments/CI.
- Fix approach:
  - Align on a single supported Python range (e.g. `>=3.11,<3.13` or intentionally `>=3.13`) and update both `README.md` and `pyproject.toml`.
  - Prefer one dependency source of truth (either root `pyproject.toml` for everything or separate per-component lockfiles) and document it in `README.md` and `api/README.md`.

**Runtime extension install on every DB init:**
- Issue: DB initialization installs the DuckDB `vss` extension at runtime.
- Files: `src/database/schema.py`
- Impact: Non-deterministic network dependency during “local-first” workflows, slower startup, and increased supply-chain risk (extension download/installation at runtime).
- Fix approach:
  - Pin/verify DuckDB extension source and/or pre-provision the extension in the build/runtime image when deploying.
  - Add a “no-network” mode / clearer failure message when extension installation fails.

## Known Bugs

**Destructive re-ingestion behavior by default:**
- Symptoms: Ingestion drops all tables and re-initializes the schema on every run.
- Files: `src/database/ingestion.py`, `src/database/schema.py`, `scripts/ingest.py`
- Trigger: Running `scripts/ingest.py` (or any path that calls `SecondBrainIngester.ingest_vault`).
- Workaround: None in code; users must back up the `.duckdb` file manually.
- Fix approach:
  - Add a `--reset/--no-reset` flag defaulting to safe behavior (no drop) and implement incremental upserts keyed by `file_path` + `modified_date`.
  - Write to a temp DB then swap atomically to avoid partial/corrupt DBs on crash.

## Security Considerations

**Secret-handling hygiene: `.env` present in repo root:**
- Risk: A real `.env` file exists in the repository root. It is ignored by `.gitignore`, but it is still easy to accidentally commit or leak via tooling/backups.
- Files: `.env` (present), `.env.example`, `.gitignore`, `README.md`
- Current mitigation: `.gitignore` ignores `.env`; docs instruct copying `.env.example` to `.env`.
- Recommendations:
  - Add a pre-commit/CI guard that fails if `.env` (or other forbidden secret files) are staged.
  - Prefer `.env.local` naming for local-only configs and keep examples minimal and clearly non-secret.
  - Document “never commit `.env`” prominently in `README.md`.

**Unauthenticated embedding API + permissive CORS:**
- Risk: The embedding server exposes `/embed` without authentication, rate limits, request size limits, or abuse controls. CORS allows any `https://*.vercel.app` origin via regex.
- Files: `api/embed_server.py`, `api/README.md`, `web-app/app/api/embed/route.ts`
- Impact:
  - Compute/availability abuse (free public embedding endpoint, DoS via large payloads / many requests).
  - Data exposure risk if clients mistakenly send sensitive note content to a third-party deployed embed server.
- Recommendations:
  - Require an API key (header-based) for `/embed` and implement rate limiting.
  - Replace `allow_origin_regex=r"https://.*\.vercel\.app"` with an explicit allow-list of known frontends (or disable CORS entirely if not needed).
  - Enforce request limits (max text length, timeouts) and return generic error messages (avoid `detail=str(e)`).

**Potential SSRF via configurable embedding URL in server-side route:**
- Risk: The Next.js API route fetches `process.env.EMBED_API_URL` directly. If environment config is compromised/mis-set, the server can be made to fetch internal network resources.
- Files: `web-app/app/api/embed/route.ts`
- Impact: SSRF against internal metadata endpoints or private services from the Vercel runtime, depending on deployment/network.
- Recommendations:
  - Validate `EMBED_API_URL` at startup against an allow-list of expected hosts (Railway domain, localhost in dev).
  - Add explicit fetch timeouts and restrict schemes to `https` in production.

**SQL construction with string interpolation (injection + correctness risks):**
- Risk: Queries are built with template literals including interpolated values for `LIMIT`, `hops`, and string values escaped only for single quotes.
- Files: `web-app/lib/motherduck.ts`
- Impact:
  - If any interpolated values can be influenced at runtime (e.g. from query params), this risks SQL injection or broken queries.
  - Even without injection, malformed values can cause query failures (reliability).
- Recommendations:
  - Use parameterized queries if supported by the MotherDuck client.
  - Enforce runtime validation for all interpolated numeric parameters (finite integer range checks) before building SQL.

**Information leakage via exception detail propagation:**
- Risk: The embed API returns `HTTPException(detail=str(e))` which can leak internal exception messages and environment details.
- Files: `api/embed_server.py`, `web-app/app/api/embed/route.ts` (logs error text)
- Impact: Exposes operational details to clients; increases attack surface for targeted exploitation.
- Recommendations:
  - Return generic error details externally; log structured internal errors server-side.
  - Add request correlation IDs for tracing.

## Performance Bottlenecks

**Memory-heavy ingestion and embedding generation:**
- Problem: Ingestion materializes all vault files (`files = list(...)`) and all chunk texts (`texts_for_embedding = [...]`) before embedding, which can blow memory on large vaults.
- Files: `src/database/ingestion.py`
- Cause: Batch processing is implemented for DB commits but not for chunk generation + embedding; everything is accumulated in-memory.
- Improvement path:
  - Stream files and chunks; generate embeddings incrementally in bounded batches and insert per batch.
  - Add backpressure and configurable caps (max files, max chunks).

**Embedding model load and request throughput:**
- Problem: The embedding server loads a large model lazily on the first request and uses synchronous encode calls in the request path.
- Files: `api/embed_server.py`
- Cause: Model initialization and encoding happen inside request handler without concurrency controls.
- Improvement path:
  - Load model on startup in a separate thread/process (or document cold-start explicitly and set proper timeouts).
  - Add concurrency limits and request queueing; consider a worker pool for CPU-heavy encoding.

**MotherDuck client-side query patterns may be expensive:**
- Problem: Some queries compute similarity via manual dot-product over potentially large tables and include `LIMIT` only at the end.
- Files: `web-app/lib/motherduck.ts`
- Cause: Query shape may force larger scans; depends on MotherDuck indexing and table sizes.
- Improvement path:
  - Prefer DuckDB VSS index (`HNSW`) query operators where possible instead of manual similarity computation.
  - Add server-side pagination and strict upper bounds on scan-heavy queries.

## Fragile Areas

**Global mutable model singleton in API server:**
- Files: `api/embed_server.py`
- Why fragile: Uses a global `model` variable with lazy init; behavior under multi-worker deployments, reloads, or concurrent first requests is not controlled.
- Safe modification: Add an initialization lock and define the expected deployment mode (single process vs multi-worker) in `api/README.md`.
- Test coverage: No tests for concurrent cold-start behavior or load-shedding.

## Scaling Limits

**Local DuckDB file is a single-writer bottleneck:**
- Current capacity: Single writer; concurrent ingestion/query usage depends on DuckDB locking.
- Files: `src/database/schema.py`, `src/database/ingestion.py`, `scripts/query.py`
- Limit: Large vaults and frequent re-ingestion can block reads; file growth can become substantial due to embedding vectors.
- Scaling path:
  - Separate ingestion DB from query DB (staging + publish).
  - Consider partitioning embeddings or pruning old content; expose maintenance commands (vacuum, index rebuild).

## Dependencies at Risk

**Private Python package index configured:**
- Risk: `pyproject.toml` points `uv` to a private index (`nexus.ampx.cloud`). This can break builds for contributors and is a supply-chain surface if not controlled.
- Files: `pyproject.toml`, `uv.lock` (present)
- Impact: Reproducibility and availability risks; developers may silently pull packages from an unexpected source.
- Migration plan:
  - Document the index requirement and how to override it, or default to PyPI and only use private indexes in internal environments.

## Missing Critical Features

**No explicit privacy boundary between “local-first” and deployed components:**
- Problem: The system positions itself as local/private, but the web-app architecture explicitly supports MotherDuck cloud + a deployed embed API.
- Blocks: Users can mistakenly upload sensitive note content if they deploy or point to remote services.
- Files: `README.md`, `web-app/README.md`, `api/README.md`, `web-app/app/api/embed/route.ts`, `web-app/lib/motherduck.ts`
- Recommendations:
  - Add a “privacy mode” section explaining which deployments send data where.
  - Enforce a “local-only” default configuration and require explicit opt-in for remote services.

## Test Coverage Gaps

**No automated tests for parsers, ingestion, query correctness, or API security controls:**
- What's not tested: Markdown parsing edge cases, slug normalization, chunking correctness, ingestion idempotency, SQL query safety, embed API CORS/auth limits.
- Files: `src/parsers/markdown_parser.py`, `src/parsers/link_extractor.py`, `src/parsers/chunker.py`, `src/database/ingestion.py`, `scripts/query.py`, `api/embed_server.py`, `web-app/lib/motherduck.ts`
- Risk: Silent data corruption (wrong slugs/links), broken search results, and security regressions.
- Priority: High

---

*Concerns audit: 2026-04-22*

