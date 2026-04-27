# Phase 3: Local semantic + hidden connections - Research

**Researched:** 2026-04-23  
**Domain:** Local semantic search + “hidden connections” (Next.js → embed-server → Query API → DuckDB)  
**Confidence:** HIGH

## User Constraints (from CONTEXT.md)

### Locked Decisions
### Semantic search flow (ownership + contracts)
- **D-01:** The **web app** generates query embeddings via `web-app/app/api/embed/route.ts` (calling `EMBED_API_URL`) and sends the **embedding vector** to Query API.
- **D-02:** The **Query API** owns semantic ranking and returns result rows (no semantic ranking in the browser).
- **D-03:** The canonical semantic endpoint contract remains **`POST /search/semantic`** with `{ embedding: number[], limit: number }` (and response shaped for the UI).

### Embed-server failure behavior (local mode)
- **D-04:** If embed-server is **unavailable/slow**, the UI should show an **empty result set with a warning banner** (browse/graph remain usable). No automatic lexical fallback is required in Phase 3.

### Semantic result shape (for rendering + future filtering)
- **D-05:** Semantic results must include at minimum: **`slug`, `title`, `similarity`**.
- **D-06:** Include **`tags`** in semantic results when available so UI can display and later filter/group.

### Claude's Discretion
- Exact banner copy/text and placement for embed-server failures.
- Whether tags are computed from an existing normalized table or derived from note metadata during query (must remain read-only).

### Deferred Ideas (OUT OF SCOPE)
- Any UX hardening beyond the warning banner (local mode indicators, “query-api down” actionable errors) is Phase 4 (UX-01/UX-02).

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| SEM-01 | Semantic Search works locally end-to-end (web app → embed-server → query-api → results rendered) | Contracts and wiring already exist (`/api/embed` proxy; Query API `POST /search/semantic`). Remaining work is result-shape alignment (`tags`) + UI soft-failure behavior for embed-server + tests. |
| SEM-02 | Hidden Connections works locally end-to-end (requires a selected note; results rendered) | Contracts and wiring already exist (`findHiddenConnections()` → Query API `POST /search/hidden`). Remaining work mirrors SEM-01: include `tags`, ensure “selected note” flow doesn’t hard-error on embed-server downtime, and add tests. |
</phase_requirements>

## Project Constraints (from .cursor/rules/)

- None found (no `.cursor/rules/` directory in repo at research time). [VERIFIED: codebase]

## Summary

Phase 3 is primarily an **integration correctness** phase: the web UI already requests embeddings via `POST /api/embed`, and the Query API already provides `POST /search/semantic` and `POST /search/hidden` against DuckDB embeddings. The key gaps for planning are (a) meeting the **result shape contract** (must include `tags`) and (b) implementing the **soft-empty + warning banner** behavior when embed-server is unavailable/slow, without breaking browse/graph.

**Primary recommendation:** Keep “Flow 1” (UI embeds; Query API ranks) and implement **result-shape + soft-failure** with minimal surface-area changes; add focused Query API tests that seed `chunks`+`embeddings` to validate both endpoints end-to-end locally.

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Generate query embedding | Frontend Server (Next.js route handler `/api/embed`) | Embed-server | Locked by D-01; keeps browser free of secrets / CORS issues and centralizes upstream timeouts. [VERIFIED: codebase] |
| Semantic ranking (top-k) | API / Backend (`query-api`) | Database (DuckDB) | Locked by D-02/D-03; server enforces embedding dimension and ranking logic. [VERIFIED: codebase] |
| Hidden connections (exclude linked notes) | API / Backend (`query-api`) | Database (DuckDB) | Requires graph exclusions (`links` table) and semantic ranking. [VERIFIED: codebase] |
| Failure-mode UX on embed-server down | Browser / Client | Frontend Server | D-04 requires “soft empty + warning”; client owns display state. [VERIFIED: codebase] |
| Tags on results | API / Backend | Database (DuckDB) | D-06 requires tags in semantic results; DB `notes.tags` is canonical source. [VERIFIED: codebase] |

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Next.js | 16.1.5 (repo), latest 16.2.4 | Web app + route handlers (`/api/embed`, `/api/query/*`) | The app is already implemented on Next; Phase 3 is wiring/contract correctness, not framework changes. [VERIFIED: codebase] [VERIFIED: npm registry] |
| FastAPI | `>=0.115.0` | Query API + embed-server HTTP APIs | Already used in both services and matches current endpoint contracts. [VERIFIED: codebase] |
| DuckDB (Python) | `duckdb>=1.0.0` (query-api) | Local read-only semantic and graph queries | Current Query API uses DuckDB fixed-size arrays and metadata contract. [VERIFIED: codebase] |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| `sentence-transformers` | `>=3.0.0` (embed-server) / `>=5.2.0` (pyproject) | Embedding model hosting / ingestion embeddings | Embed-server uses `SentenceTransformer("BAAI/bge-m3")` and returns `embedding: float[]`. [VERIFIED: codebase] |
| DuckDB `vss` extension | (DuckDB extension) | Optional acceleration via HNSW | Ingestion creates HNSW index; Query API currently uses brute-force cosine; index acceleration is optional and can be deferred if correctness is the only goal. [VERIFIED: codebase] [CITED: https://duckdb.org/docs/current/core_extensions/vss.html] |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Client-side similarity math in browser | Browser ranking | Forbidden by D-02; also heavy compute and harder to validate. [VERIFIED: codebase] |
| Query API generating embeddings internally | “Flow 2” | Adds coupling + service-to-service calls; rejected in discussion. [VERIFIED: codebase] |

**Version verification (npm registry):** [VERIFIED: npm registry]  
- `next`: latest `16.2.4` (repo pins `16.1.5`)  
- `react`: latest `19.2.5` (repo pins `19.2.3`)  
- `react-dom`: latest `19.2.5` (repo pins `19.2.3`)  
- `@motherduck/wasm-client`: latest `0.8.1` (repo `^0.8.1`)  
- `@huggingface/inference`: latest `4.13.15` (repo `^4.13.10`)  
- `tailwindcss`: latest `4.2.4` (repo `^4`)  
- `eslint`: latest `10.2.1` (repo `^9`)  
- `typescript`: latest `6.0.3` (repo `^5`)

## Architecture Patterns

### System Architecture Diagram

```mermaid
flowchart LR
  U[User in Browser] -->|Semantic query / Hidden button| UI[Next.js client UI]
  UI -->|POST /api/embed {text}| NEmbed[Next.js route handler]
  NEmbed -->|POST EMBED_API_URL /embed| ES[embed-server (FastAPI + sentence-transformers)]
  ES -->|{embedding: float[]}| NEmbed -->|embedding vector| UI

  UI -->|POST /api/query/search/semantic {embedding, limit}| NQ[Next.js query proxy]
  NQ -->|POST QUERY_API_URL /search/semantic| QA[query-api (FastAPI)]
  QA -->|DuckDB readonly queries| DB[(DuckDB file)]
  QA -->|[{slug,title,similarity,tags,...}]| NQ --> UI

  UI -->|POST /api/query/search/hidden {slug, embedding, limit}| NQ
  NQ -->|POST QUERY_API_URL /search/hidden| QA
  QA -->|excludes linked notes via links table| DB
```

**Key data-flow constraints:**
- Embedding generation must be via `/api/embed` (D-01). [VERIFIED: codebase]
- Ranking must be performed in Query API (D-02). [VERIFIED: codebase]
- Embed-server failures must degrade to empty results + warning, not hard-error (D-04). [VERIFIED: codebase]

### Recommended Project Structure (relevant parts)
```
web-app/
├── app/
│   ├── api/
│   │   ├── embed/route.ts           # proxy → embed-server
│   │   └── query/[...path]/route.ts # proxy → query-api
│   └── page.tsx                     # UI: browse + semantic + hidden
└── lib/motherduck.ts                # client API (local Query API vs MotherDuck)

query-api/
└── query_api/main.py                # endpoints: /search/semantic, /search/hidden

api/
└── embed_server.py                  # embed-server: /embed, /health
```

### Pattern 1: “Embedding dimension is a DB contract”
**What:** The canonical embedding dimension is stored in DuckDB `metadata.embedding_dim`; APIs validate vector length against that value (server-side).  
**When to use:** Always; never hard-code 1024 in TS/SQL.  
**Example:** Dimension validation in Query API and “no hardcoded FLOAT[1024] literals” contract check. [VERIFIED: codebase]

### Anti-Patterns to Avoid
- **Hard-failing the whole UI for embed-server downtime:** D-04 requires “soft empty + warning banner.” [VERIFIED: codebase]
- **Ranking in the browser:** violates D-02; keep UI as orchestrator only. [VERIFIED: codebase]
- **Hard-coded embedding dims in TypeScript or SQL:** breaks when model changes and violates the metadata contract. [VERIFIED: codebase]

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Embedding generation | Custom tokenization / embedding math | `sentence-transformers` + `SentenceTransformer.encode()` | Correctness + model compatibility; avoids subtle embedding mismatches. [VERIFIED: codebase] |
| Vector index mechanics | Custom ANN index | DuckDB `vss` extension (`CREATE INDEX ... USING HNSW`) | When performance matters, rely on maintained index and explain-plan verification. [CITED: https://duckdb.org/docs/current/core_extensions/vss.html] |
| Embedding dim “guessing” | Heuristics in UI | DuckDB `metadata.embedding_dim` + server-side validation | Keeps contracts stable across ingestion/model updates. [VERIFIED: codebase] |

**Key insight:** The phase’s main risk is **contract drift** (dims and result shape), not algorithm choice. Preserve the “metadata-as-source-of-truth” rule and validate at boundaries.

## Common Pitfalls

### Pitfall 1: Embed-server cold start / timeout looks like “semantic broken”
**What goes wrong:** First request loads BGE-M3 and can take 30–60s; `/api/embed` currently times out after 20s and returns a 504.  
**Why it happens:** Model is loaded lazily on first request; UI treats errors as hard failure today. [VERIFIED: codebase]  
**How to avoid:** Implement D-04 “soft empty + warning banner” on semantic/hidden tabs when `/api/embed` returns 503/504; do not block browse/graph. [VERIFIED: codebase]  
**Warning signs:** UI shows red error banner and results never appear; server logs show “Loading embedding model…”. [VERIFIED: codebase]

### Pitfall 2: Result shape mismatch (tags missing)
**What goes wrong:** UI expects (or will soon expect) tags for grouping/filter; Query API response currently omits tags entirely (`SearchResult` has no tags).  
**How to avoid:** Add `tags` to Query API semantic/hidden responses by joining `notes.tags`; update TS `SearchResult` type accordingly. (Read-only.) [VERIFIED: codebase]

### Pitfall 3: Seed DB in tests lacks `chunks`/`embeddings`
**What goes wrong:** Existing tests seed only browse/graph tables; semantic endpoints require `chunks` + `embeddings` with correct fixed-size array length.  
**How to avoid:** Extend test fixture to create `chunks` and `embeddings` and insert at least a few embeddings of length `metadata.embedding_dim` (default 1024). [VERIFIED: codebase]

## Code Examples

### DuckDB VSS HNSW index + query pattern (official)
```sql
-- Source: https://duckdb.org/docs/current/core_extensions/vss.html
INSTALL vss;
LOAD vss;

CREATE INDEX my_hnsw_cosine_index
ON my_vector_table
USING HNSW (vec)
WITH (metric = 'cosine');

SELECT *
FROM my_vector_table
ORDER BY array_cosine_distance(vec, [1, 2, 3]::FLOAT[3])
LIMIT 3;
```

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | Adding `tags` to semantic/hidden responses can be done by joining `notes.tags` without schema changes | Common Pitfalls / Result shape | If tags aren’t in `notes.tags` in the deployed DB, UI may still lack tags (but can remain optional). |

## Open Questions (RESOLVED)

1. **Should `tags` on semantic results be optional or required at runtime?**
   - **Resolution:** Treat `tags` as **optional** at runtime; default to `[]` when unavailable/null.
   - **Why:** D-06 is “include tags when available”; this avoids breaking older/partial DBs while still enabling UI display/filter when tags exist.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Docker | `docker compose up` local stack | ✓ | 28.4.0 | — |
| Docker Compose | Local stack orchestration | ✓ | v2.39.4 | — |
| Node.js | web-app build/runtime | ✓ | v25.6.1 | — |
| npm | web-app deps | ✓ | 11.9.0 | — |
| Python | query-api + embed-server | ✓ | 3.14.3 | Use Docker images (preferred) |
| pytest | automated Query API tests | ✗ | — | Install into dev env (blocking for local test runs) |

**Missing dependencies with no fallback:**
- `pytest` for local automated testing outside Docker. (Planner should add an install step or wire tests to run in container.)

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | `pytest` (Query API) |
| Config file | none (tests run as-is) [VERIFIED: codebase] |
| Quick run command | `pytest -q query-api/tests -x` |
| Full suite command | `pytest -q` (repo root, if pytest installed) |

### Phase Requirements → Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| SEM-01 | `POST /search/semantic` returns ranked rows with `slug`, `title`, `similarity`, `tags` | integration | `pytest -q query-api/tests -k semantic -x` | ❌ Wave 0 |
| SEM-02 | `POST /search/hidden` excludes linked notes and returns same shape | integration | `pytest -q query-api/tests -k hidden -x` | ❌ Wave 0 |

### Sampling Rate
- **Per task commit:** `pytest -q query-api/tests -x`
- **Per wave merge:** `pytest -q query-api/tests`
- **Phase gate:** Both semantic endpoint tests green + a manual smoke via `docker compose up` and UI tabs.

### Wave 0 Gaps
- [ ] `query-api/tests/test_semantic_endpoints.py` — covers SEM-01/SEM-02
- [ ] Extend `seeded_duckdb_path` fixture to create `chunks` + `embeddings` tables and seed 2–3 vectors of correct dim
- [ ] Provide a dev install path for `pytest` (either add to `query-api/requirements.txt` or create a dev requirements file)

## Security Domain

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|------------------|
| V2 Authentication | no | Local single-user, no auth surface in Phase 3 |
| V3 Session Management | no | N/A |
| V4 Access Control | no | N/A |
| V5 Input Validation | yes | Pydantic models (`EmbedRequest`, `SemanticSearchRequest`, `HiddenSearchRequest`), length/timeouts, limit ranges. [VERIFIED: codebase] |
| V6 Cryptography | no | N/A |

### Known Threat Patterns for this stack

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Large request body DoS (embedding) | DoS | Content-Length guard in embed-server middleware; `MAX_BODY_BYTES`. [VERIFIED: codebase] |
| Unvalidated embedding vectors (NaN/Inf) | Tampering | Keep server-side dimension validation; consider finite-number checks in Query API if needed. [VERIFIED: codebase] |
| Error detail leakage | Information Disclosure | Embed-server returns generic 500; Next `/api/embed` avoids logging bodies; Query API uses `detail=f"...{e}"` (planner should ensure it doesn’t leak secrets). [VERIFIED: codebase] |

## Sources

### Primary (HIGH confidence)
- Repo code inspection: `web-app/app/page.tsx`, `web-app/app/api/embed/route.ts`, `web-app/app/api/query/[...path]/route.ts`, `web-app/lib/motherduck.ts`, `api/embed_server.py`, `query-api/query_api/main.py`, `src/database/schema.py`, `src/database/ingestion.py`, `scripts/contract_check.py`. [VERIFIED: codebase]
- npm registry version checks (selected packages). [VERIFIED: npm registry]

### Secondary (MEDIUM confidence)
- DuckDB `vss` extension documentation (HNSW creation/query patterns, persistence flag). [CITED: https://duckdb.org/docs/current/core_extensions/vss.html]

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — directly derived from `package.json`, `requirements.txt`, and `pyproject.toml` plus npm registry checks. [VERIFIED: codebase] [VERIFIED: npm registry]
- Architecture: HIGH — end-to-end flow already implemented; Phase is primarily contract alignment and UI failure-mode. [VERIFIED: codebase]
- Pitfalls: HIGH — derived from current timeouts, lazy model loading, and missing test fixtures. [VERIFIED: codebase]

**Research date:** 2026-04-23  
**Valid until:** 2026-05-23 (stack stable; npm versions may move faster)

