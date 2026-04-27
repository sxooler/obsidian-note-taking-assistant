---
phase: 02-local-mode-data-access-browse-graph
verified: 2026-04-23T00:00:00Z
status: human_needed
score: 3/3 must-haves verified
overrides_applied: 0
human_verification:
  - test: "Compose + UI smoke (local mode, no MotherDuck token)"
    expected: "`docker compose up` then `http://localhost:3000` shows a non-empty notes list when DB has notes; title search works; selecting a note loads backlinks/forward-links/connections/shared-tags without errors"
    why_human: "Requires running the stack + browser interaction; verifier environment lacks runnable `pytest` and does not start servers."
---

# Phase 2: Local mode data access (browse + graph) Verification Report

**Phase Goal:** Local web app can browse/search notes and load graph views via `query-api` without MotherDuck token.  
**Verified:** 2026-04-23  
**Status:** human_needed  
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths (Roadmap Success Criteria)

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | `docker compose up` → `http://localhost:3000` shows a non-empty notes list when DB has notes | ? NEEDS HUMAN | Code wiring exists: `web-app/app/page.tsx` calls `listNotes()` on mount, which routes to Query API in local/no-token mode; `docker-compose.yml` sets `QUERY_API_URL=http://query-api:8000` for `web`. |
| 2 | Title search returns results (or empty set) without errors | ✓ VERIFIED (code) | `web-app/app/page.tsx` calls `searchNotesByTitle(query)` on input change; Query API implements `GET /notes/search` returning `[]` for empty query and parameterized ILIKE queries for non-empty. |
| 3 | Selecting a note loads backlinks/forward-links/connections/shared-tags without a MotherDuck token | ✓ VERIFIED (code) | `web-app/app/page.tsx` `selectNote()` calls `getBacklinks/getForwardLinks/getConnections/getSharedTags` concurrently; in local/no-token mode these call `/api/query/notes/...` via `fetchQueryApi()`, and `query-api` implements all required endpoints. |

**Score:** 3/3 truths verified (code-level).  

### Required Artifacts (Exists + Substantive + Wired)

| Artifact | Expected | Status | Details |
|---------|----------|--------|---------|
| `web-app/lib/motherduck.ts` | Explicit backend selection + Query API fallback for browse/graph | ✓ VERIFIED | Implements `BackendMode = "auto"|"local"|"motherduck"`, `shouldUseMotherDuck()`, and local-mode fetches via `/api/query...` for list/search/backlinks/forward-links/connections/shared-tags. |
| `web-app/app/api/query/[...path]/route.ts` | Next.js proxy `/api/query/*` → `QUERY_API_URL` | ✓ VERIFIED | Builds target URL from trusted base `QUERY_API_URL`, preserves query string, and deletes `host` header before forwarding. |
| `docker-compose.yml` | Wire `web` → `query-api` for local mode | ✓ VERIFIED | `web` environment includes `QUERY_API_URL: "http://query-api:8000"`, and `query-api` exposes `8000:8000` with read-only DuckDB volume mount. |
| `query-api/query_api/main.py` | Browse + graph endpoints backed by parameterized DuckDB queries | ✓ VERIFIED | Defines `/notes`, `/notes/search`, `/notes/{slug}/backlinks`, `/forward-links`, `/connections`, `/shared-tags` with input validation and parameterized SQL. |
| `query-api/tests/conftest.py` + `query-api/tests/test_browse_endpoints.py` | Smoke tests for browse + graph endpoints using temp DuckDB + `DB_PATH` | ✓ VERIFIED (static) | Tests create minimal schema + seeded data, set `DB_PATH`, and validate endpoint 200s and non-empty list/search results. Runtime execution couldn’t be performed here (see Spot-Checks). |
| `web-app/.env.local.example` | Documents `NEXT_PUBLIC_BACKEND_MODE` + local env keys | ✓ VERIFIED | Contains `NEXT_PUBLIC_BACKEND_MODE=auto` and allowed values plus `NEXT_PUBLIC_MOTHERDUCK_TOKEN`, `EMBED_API_URL`, `QUERY_API_URL`. |

### Key Link Verification (Wiring)

| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| `web-app/app/page.tsx` | `web-app/lib/motherduck.ts` | imports + direct calls | ✓ WIRED | Page imports `listNotes/searchNotesByTitle/getBacklinks/getForwardLinks/getConnections/getSharedTags` and invokes them on mount/search/select. |
| `web-app/lib/motherduck.ts` | `web-app/app/api/query/[...path]/route.ts` | `fetch("/api/query${path}")` | ✓ WIRED | `fetchQueryApi()` calls `/api/query...`, which is served by the proxy route. |
| `web-app` proxy | `query-api` | `QUERY_API_URL` | ✓ WIRED | Proxy uses `process.env.QUERY_API_URL`; compose sets it to `http://query-api:8000`. |
| `query-api` endpoints | DuckDB | `duckdb.connect(DB_PATH, read_only=True)` | ✓ WIRED | Endpoints connect per request and query real tables (not static JSON). |

### Data-Flow Trace (Level 4)

| Artifact | Data Variable | Source | Produces Real Data | Status |
|---------|---------------|--------|--------------------|--------|
| `web-app/app/page.tsx` | `notes` | `listNotes()` → `fetchQueryApi("/notes?...")` | Yes (DB-backed) | ✓ FLOWING (by design) |
| `web-app/app/page.tsx` | `backlinks/forwardLinks/connections/sharedTags` | graph fetchers → `fetchQueryApi("/notes/{slug}/...")` | Yes (DB-backed) | ✓ FLOWING (by design) |

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
|----------|---------|--------|--------|
| Query API smoke tests run | `python3 -m pytest -q query-api` | Python is available but `pytest` module is missing in this environment | ? SKIPPED |

### Requirements Coverage (LOCAL-01..04)

| Requirement | Source Plan | Description | Status | Evidence |
|------------|-------------|-------------|--------|----------|
| LOCAL-01 | `02-01-PLAN.md` | Web app loads notes from local DuckDB via `query-api` with only compose (no MotherDuck token) | ? NEEDS HUMAN | Code path exists (`listNotes()` local fallback + compose wiring). Requires running compose + seeded DB to assert non-empty UI list. |
| LOCAL-02 | `02-01-PLAN.md` | Explicit backend selection: local via `/api/query/*`; MotherDuck only when token configured | ✓ SATISFIED | `BackendMode` + `shouldUseMotherDuck()` implements `auto/local/motherduck`; `local` forces Query API; `auto` selects MotherDuck iff token set; `motherduck` errors clearly if token missing. |
| LOCAL-03 | `02-01-PLAN.md` | Browse & Links supports title search and displays results | ✓ SATISFIED (code) | `handleSearch()` calls `searchNotesByTitle()`, which uses Query API in local/no-token mode; Query API `/notes/search` returns list or `[]` without raising for empty query. |
| LOCAL-04 | `02-01-PLAN.md` | Selecting note loads backlinks/forward-links/connections/shared-tags from local `query-api` | ✓ SATISFIED (code) | `selectNote()` calls all four graph fetchers; each fetcher uses Query API in local/no-token mode; Query API endpoints exist and are DB-backed. |

### Anti-Patterns Found

No obvious stub/placeholder patterns found in the key runtime files for this phase (`motherduck.ts`, `page.tsx`, `query_api/main.py`).

## Human Verification Required

### 1. Compose + UI smoke (local mode, no MotherDuck token)

**Test:** Run `docker compose up` with a seeded `second_brain.duckdb` mounted, then open `http://localhost:3000`.  
**Expected:** Notes list is non-empty; title search returns results (or empty) without errors; selecting a note loads backlinks/forward-links/connections/shared-tags.  
**Why human:** Requires running services + browser; not verifiable from static code inspection alone.

---

_Verified: 2026-04-23_  
_Verifier: Claude (gsd-verifier)_
