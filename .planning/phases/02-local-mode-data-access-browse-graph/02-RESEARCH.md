# Phase 2 — Research: Local mode data access (browse + graph)

## Current Implementation Snapshot (as of 2026-04-23)

### Web app: local fallback exists today

- `web-app/app/api/query/[...path]/route.ts` proxies `/api/query/*` to upstream `QUERY_API_URL`.
- `web-app/lib/motherduck.ts` already routes many calls to Query API when no MotherDuck token is present:
  - `listNotes`, `searchNotesByTitle`
  - `getBacklinks`, `getForwardLinks`, `getConnections`, `getSharedTags`
  - (also semantic/hidden, but Phase 3 owns end-to-end behavior)

This is a strong baseline for Phase 2; remaining work is primarily to:
- make backend selection **explicit** (LOCAL-02), not only “token present => MotherDuck”,
- ensure the docker-compose local path (`web` + `query-api`) works end-to-end for browse + graph without token.

### Query API: endpoints exist today

`query-api/query_api/main.py` defines:
- `GET /notes` (limit)
- `GET /notes/search` (query)
- `GET /notes/{slug}/backlinks`
- `GET /notes/{slug}/forward-links`
- `GET /notes/{slug}/connections` (hops)
- `GET /notes/{slug}/shared-tags` (min_shared)

These match the web app’s local-mode calls.

## Risks / Failure Modes to plan for

- **Backend selection ambiguity (LOCAL-02):** With a token configured in some environments, local development might unintentionally use MotherDuck instead of local query-api. A dedicated `NEXT_PUBLIC_BACKEND_MODE` removes ambiguity.
- **Next.js env evaluation:** `process.env.NEXT_PUBLIC_*` values are compile-time substituted for client bundles. Backend selection must be computed in a way that is stable for the client runtime (purely from `NEXT_PUBLIC_*`).
- **Proxy error propagation:** Query API connectivity errors are currently surfaced as generic “Query API error”. UX hardening is Phase 4, but Phase 2 should ensure errors don’t crash the app and still meet success criteria.

## Validation Architecture

### What to validate

- **LOCAL-01:** With `docker compose up` and a DuckDB file mounted, the home page renders a non-empty notes list.
- **LOCAL-03:** Title search works (returns results or empty list), no uncaught errors.
- **LOCAL-04:** Selecting a note loads backlinks, forward-links, connections, and shared-tags via Query API without MotherDuck token.
- **LOCAL-02:** Backend selection behaves per spec:
  - `NEXT_PUBLIC_BACKEND_MODE=local` uses Query API even if token is set.
  - `NEXT_PUBLIC_BACKEND_MODE=motherduck` requires token and uses MotherDuck path.
  - `NEXT_PUBLIC_BACKEND_MODE=auto` uses MotherDuck iff token set; otherwise Query API.

### How to validate

- **Unit-level (web app):** test backend selection decision function and URL routing (fast, deterministic).
- **Integration-level (compose):** bring up compose with a seeded `second_brain.duckdb` and verify the UI loads notes and graph panels make successful calls (manual or lightweight scripted HTTP checks).

## Notes on scope

This phase is primarily “make local mode the default path without tokens, and make selection explicit”. Deeper UX, docs, and semantic/hidden flows belong to later phases.

## RESEARCH COMPLETE
