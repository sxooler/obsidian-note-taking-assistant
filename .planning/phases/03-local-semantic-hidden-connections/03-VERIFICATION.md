---
phase: 03-local-semantic-hidden-connections
verified: 2026-04-23T14:13:50Z
status: human_needed
score: 6/6 must-haves verified
overrides_applied: 0
human_verification:
  - test: "Local compose smoke: Semantic Search returns ranked results"
    expected: "With `docker compose up` and embed-server running, Semantic Search returns a non-empty ranked list for a typical query, with each row containing slug/title/similarity (and tags when present)."
    why_human: "Requires running full stack + real DuckDB data; verifier does not start services."
  - test: "Local compose smoke: Hidden Connections returns results (or empty) without errors"
    expected: "After selecting a note in Browse, Hidden Connections returns results (or an empty set) without hard errors; results are rendered."
    why_human: "Requires running UI interaction + real data path."
  - test: "Embed-server soft failure UX"
    expected: "If embed-server is offline/cold-starting (503/504), Semantic/Hidden show an empty results set and a dismissible warning banner; Browse remains usable."
    why_human: "Requires controlling embed-server availability and observing UI behavior."
---

# Phase 3: Local semantic + hidden connections — Verification Report

**Phase Goal:** Semantic Search and Hidden Connections work locally end-to-end.
**Verified:** 2026-04-23T14:13:50Z
**Status:** human_needed
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | Semantic Search returns ranked results with `slug`, `title`, `similarity`, and `tags` (when available) | ✓ VERIFIED | Query API returns `SearchResult(tags)` via `POST /search/semantic` and defaults null tags to `[]` (`COALESCE(n.tags, []::VARCHAR[])`). See `_semantic_sql()` + `semantic_search()` in `query-api/query_api/main.py`. |
| 2 | Hidden Connections returns ranked results with same shape and excludes notes directly linked to the selected note | ✓ VERIFIED | Query API `POST /search/hidden` excludes directly linked notes via `linked_notes` CTE and `NOT IN` filter; integration test asserts `note-b` excluded for slug `note-a`. See `_hidden_sql()` + `hidden_connections()` in `query-api/query_api/main.py` and `test_hidden_connections_excludes_linked_notes...` in `query-api/tests/test_semantic_endpoints.py`. |
| 3 | Embedding dimension mismatch is rejected with HTTP 400 and clear error | ✓ VERIFIED | Both endpoints compare `len(body.embedding)` vs `_embedding_dim(conn)` and raise `HTTPException(400, detail="Embedding dimension mismatch: ...")`. Verified in `query-api/query_api/main.py` and in tests `test_*_dimension_mismatch_400`. |
| 4 | If embed-server is unavailable/slow, Semantic Search shows empty results + warning banner, and Browse remains usable | ✓ VERIFIED | UI catches embed failures via `classifyEmbedFailure(err)` and, on soft failure, sets `semanticResults=[]` + `warning`, without setting fatal `error`. Browse behavior is separate and unaffected. See `handleSemanticSearch()` in `web-app/app/page.tsx`. |
| 5 | If embed-server is unavailable/slow, Hidden Connections shows empty results + warning banner, and Browse remains usable | ✓ VERIFIED | Same soft-failure path clears `hiddenResults=[]` + sets `warning`, without setting `error`. See `handleHiddenConnections()` in `web-app/app/page.tsx`. |
| 6 | Local end-to-end wiring exists: UI → `/api/embed` → embed-server; UI → `/api/query/*` → Query API; results rendered in UI | ✓ VERIFIED | `/api/embed` route proxies `EMBED_API_URL` and returns 503/504 for upstream failures (`web-app/app/api/embed/route.ts`), UI calls it via `fetch("/api/embed")` (`web-app/app/page.tsx`). UI calls Query API via `fetch("/api/query${path}")` in `fetchQueryApi()` (`web-app/lib/motherduck.ts`), which proxies to `QUERY_API_URL` (`web-app/app/api/query/[...path]/route.ts`). Results are rendered in Semantic + Hidden tabs (`web-app/app/page.tsx`). |

**Score:** 6/6 truths verified

## Required Artifacts

| Artifact | Expected | Status | Details |
|---------|----------|--------|---------|
| `query-api/query_api/main.py` | Semantic + hidden endpoints, tags included, dim mismatch 400 | ✓ VERIFIED | Endpoints implemented; tags included; dim mismatch handled; no placeholder behavior observed. |
| `query-api/tests/conftest.py` | Seeded DuckDB fixture includes `chunks`, `embeddings`, and `metadata.embedding_dim` | ✓ VERIFIED | Fixture creates required tables and seeds deterministic 1024-dim embeddings + link graph for exclusion testing. |
| `query-api/tests/test_semantic_endpoints.py` | Integration tests for SEM-01/SEM-02 contract | ✓ VERIFIED | Tests assert response shape includes `tags`, ranking order for semantic, exclusion behavior for hidden, and 400s for dim mismatch. |
| `web-app/app/page.tsx` | Warning banner + soft-failure behavior, renders results | ✓ VERIFIED | Warning state exists; embed 503/504 → empty results + warning; results list renders `slug/title/similarity/chunk_content`. |
| `web-app/lib/motherduck.ts` | Web `SearchResult` includes tags; local API calls wired | ✓ VERIFIED | `SearchResult.tags` is typed and local calls map missing tags to `[]` defensively. |
| `web-app/lib/embedFailure.ts` | Pure classifier helper | ✓ VERIFIED | Classifies 503/504 (and known messages) as soft failures. |
| `web-app/lib/embedFailure.test.ts` | Minimal automated coverage | ✓ VERIFIED | `node --test web-app/lib/embedFailure.test.ts` passes. |

## Key Link Verification

| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| `query-api/query_api/main.py` | DuckDB `metadata.embedding_dim` | `_embedding_dim(conn)` | ✓ VERIFIED | Query `SELECT value FROM metadata WHERE key = 'embedding_dim' LIMIT 1`. |
| `query-api/query_api/main.py` | `notes.tags` | SQL select | ✓ VERIFIED | Both `_semantic_sql` and `_hidden_sql` select `COALESCE(n.tags, []::VARCHAR[]) as tags`. |
| `query-api/tests/test_semantic_endpoints.py` | `query_api.main:app` | `TestClient(app)` | ✓ VERIFIED | Imports `app` and uses FastAPI TestClient. |
| `web-app/app/page.tsx` | `/api/embed` | `fetch("/api/embed")` | ✓ VERIFIED | `getEmbedding()` posts to `/api/embed`. |
| `web-app/lib/motherduck.ts` | `/api/query/search/semantic` | `fetchQueryApi("/search/semantic")` | ✓ VERIFIED | Local semantic calls go through `/api/query${path}` wrapper. |
| `web-app/lib/motherduck.ts` | `/api/query/search/hidden` | `fetchQueryApi("/search/hidden")` | ✓ VERIFIED | Local hidden calls go through `/api/query${path}` wrapper. |

## Data-Flow Trace (Level 4)

| Artifact | Data Variable | Source | Produces Real Data | Status |
|---------|---------------|--------|--------------------|--------|
| `web-app/app/page.tsx` | `semanticResults` | `semanticSearch(embedding, limit)` → `/api/query/search/semantic` | Yes (Query API returns DB-backed results) | ✓ FLOWING |
| `web-app/app/page.tsx` | `hiddenResults` | `findHiddenConnections(slug, embedding, limit)` → `/api/query/search/hidden` | Yes (Query API returns DB-backed results + exclusion) | ✓ FLOWING |
| `query-api/query_api/main.py` | semantic/hidden rows | DuckDB `chunks` + `embeddings` + `notes` (+ `links` for hidden) | Yes | ✓ FLOWING |

## Behavioral Spot-Checks

| Behavior | Command | Result | Status |
|---------|---------|--------|--------|
| Embed failure classifier works | `node --test web-app/lib/embedFailure.test.ts` | pass (3 tests) | ✓ PASS |
| Query API semantic endpoint tests run | `python3 -m pytest -q query-api/tests/test_semantic_endpoints.py -x` | `No module named pytest` in current environment | ? SKIP |

## Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|------------|------------|-------------|--------|----------|
| SEM-01 | `03-01-PLAN.md`, `03-02-PLAN.md` | Semantic Search works locally end-to-end (web app → embed-server → query-api → results rendered) | ? NEEDS HUMAN | All wiring exists (UI → `/api/embed` → embed-server; UI → `/api/query/*` → query-api). Query API contract is tested against seeded DuckDB; UI renders results. Full end-to-end with live services requires manual compose smoke. |
| SEM-02 | `03-01-PLAN.md`, `03-02-PLAN.md` | Hidden Connections works locally end-to-end (selected note; results rendered) | ? NEEDS HUMAN | Query API exclusion behavior is covered by integration tests; UI requires selected note and renders results. Full end-to-end requires manual compose smoke. |

**Cross-reference check:** Both plans declare `requirements: [SEM-01, SEM-02]`. `.planning/REQUIREMENTS.md` defines SEM-01/SEM-02 and maps them to Phase 3. No orphaned requirement IDs detected for this phase.

## Anti-Patterns Found

No obvious stubs/placeholder implementations detected in phase-modified files (no `TODO/FIXME/PLACEHOLDER`, no `return null`, no console-only handlers).

## Human Verification Required

### 1. Local compose smoke: Semantic Search returns ranked results

**Test:** Run `docker compose up`, open the web app, go to **Semantic Search**, query something common.  
**Expected:** Non-empty ranked results for typical queries; each row has slug/title/similarity and renders without errors.  
**Why human:** Requires running services + real DuckDB content.

### 2. Local compose smoke: Hidden Connections works for selected note

**Test:** In **Browse**, select a note, then run **Hidden Connections** (button or tab).  
**Expected:** Results (or empty set) render; no hard error. Directly linked notes should not appear.  
**Why human:** Requires UI interaction + real graph data.

### 3. Embed-server soft failure UX

**Test:** Stop embed-server (or simulate timeout), then try Semantic + Hidden.  
**Expected:** Empty results + **warning** banner (dismissible); Browse still works; no fatal red error for this case.  
**Why human:** Requires changing runtime availability and observing UI behavior.

---

_Verified: 2026-04-23T14:13:50Z_  
_Verifier: Claude (gsd-verifier)_

