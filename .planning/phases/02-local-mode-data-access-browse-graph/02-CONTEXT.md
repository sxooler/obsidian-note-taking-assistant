# Phase 2: Local mode data access (browse + graph) - Context

**Gathered:** 2026-04-23  
**Status:** Ready for planning  
**Source:** Roadmap + Requirements (no prior discuss-phase)

<domain>
## Phase Boundary

Deliver local-first data access for the web app’s Browse & Links experience:
- Browse notes list (non-empty when DB has notes)
- Title search
- Selecting a note loads backlinks, forward-links, connections, and shared-tags
- All of the above must work **without** a MotherDuck token, using `query-api` via the Next.js proxy route

Out of scope for this phase:
- Semantic Search + Hidden Connections end-to-end local (Phase 3)
- UX hardening and docs (Phase 4)
</domain>

<decisions>
## Implementation Decisions

### Backend selection contract (LOCAL-02)
- The web app MUST support an explicit backend selection behavior:
  - **Local mode** uses `query-api` through the Next.js route `/api/query/*` (proxy → `QUERY_API_URL`)
  - **MotherDuck mode** is used only when a token is configured
- Add an explicit selection env var to avoid “implicit magic” when a token exists:
  - `NEXT_PUBLIC_BACKEND_MODE` in `{auto, local, motherduck}`
  - Default: `auto`
  - `auto`: use MotherDuck iff `NEXT_PUBLIC_MOTHERDUCK_TOKEN` is set; otherwise local
  - `local`: always use Query API (even if MotherDuck token is set)
  - `motherduck`: require MotherDuck token; if missing, error clearly

### Local mode query contract (LOCAL-01/03/04)
- Local mode must call Query API endpoints via the Next.js proxy:
  - `GET /api/query/notes?limit=N`
  - `GET /api/query/notes/search?query=...`
  - `GET /api/query/notes/{slug}/backlinks`
  - `GET /api/query/notes/{slug}/forward-links`
  - `GET /api/query/notes/{slug}/connections?hops=...`
  - `GET /api/query/notes/{slug}/shared-tags?min_shared=...`
</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Web app (data access + proxy)
- `web-app/lib/motherduck.ts` — Data access layer; add explicit backend selection and ensure local-mode endpoints are used
- `web-app/app/api/query/[...path]/route.ts` — Query API proxy route (builds upstream URL from `QUERY_API_URL`)
- `web-app/app/page.tsx` — Browse UI uses `listNotes`, `searchNotesByTitle`, and graph fetchers

### Query API (local DuckDB)
- `query-api/query_api/main.py` — FastAPI endpoints for notes list/search and graph queries

### Orchestration
- `docker-compose.yml` — Local compose stack wiring (`web` → `query-api` via `QUERY_API_URL`)
</canonical_refs>

<specifics>
## Specific Ideas

- Keep local-mode behavior fully functional even if MotherDuck WASM client fails to load (e.g., token absent or import error).
- Preserve existing response shapes between MotherDuck SQL path and Query API path to avoid UI changes.
</specifics>

<deferred>
## Deferred Ideas

- User-visible local-mode indicator and better actionable errors (Phase 4).
- Local semantic + hidden connections end-to-end (Phase 3).
</deferred>

---

*Phase: 02-local-mode-data-access-browse-graph*  
*Context gathered: 2026-04-23*
