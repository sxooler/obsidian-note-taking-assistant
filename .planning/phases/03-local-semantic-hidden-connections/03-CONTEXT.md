---
status: ready_for_planning
phase: 03-local-semantic-hidden-connections
gathered: 2026-04-23
---

# Phase 3: Local semantic + hidden connections - Context

**Gathered:** 2026-04-23  
**Status:** Ready for planning

<domain>
## Phase Boundary

Make **Semantic Search** and **Hidden Connections** work locally end-to-end in the web app (web-app → embed-server → query-api → rendered results). This phase is about wiring and correctness for the local path (no MotherDuck token required), not UX polish beyond what is necessary for usable local results.

</domain>

<decisions>
## Implementation Decisions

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

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Roadmap + requirements
- `.planning/ROADMAP.md` — Phase 3 goal + success criteria (SEM-01, SEM-02)
- `.planning/REQUIREMENTS.md` — SEM-01 / SEM-02 requirement statements

### Web app semantic flow
- `web-app/app/page.tsx` — current UI calls for semantic + hidden connections
- `web-app/app/api/embed/route.ts` — embedding proxy contract (`EMBED_API_URL`, errors/timeouts)
- `web-app/lib/motherduck.ts` — `semanticSearch()` / `findHiddenConnections()` wiring to Query API
- `web-app/.env.local.example` — `EMBED_API_URL` configuration

### Query API semantic endpoints
- `query-api/query_api/main.py` — `/search/semantic` and hidden connections endpoint(s) + embedding-dimension checks

### Contract + ingestion sources
- `scripts/contract_check.py` — embedding dimension contract checks (DuckDB `metadata.embedding_dim`)
- `src/database/ingestion.py` — embeddings generation + storage pipeline
- `src/database/schema.py` — embeddings schema and metadata source of truth

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `web-app/app/api/embed/route.ts`: already wraps embed-server with a clear error payload (good base for warning banner behavior).
- `query-api/query_api/main.py`: already implements semantic SQL with dimension validation against `metadata.embedding_dim`.
- `web-app/lib/motherduck.ts`: already routes semantic calls through Query API in local/no-token scenarios.

### Established Patterns
- **Embedding dimension contract** is derived from DuckDB `metadata.embedding_dim` (avoid hard-coded dims in TS/SQL).
- Local-mode service access is via Next.js **route handlers** (e.g., `/api/query/*`, `/api/embed`) and environment-provided base URLs.

### Integration Points
- Web UI semantic interactions live in `web-app/app/page.tsx` and depend on `getEmbedding()` + Query API `/search/semantic`.
- Hidden Connections UI path is already present; Phase 3 focuses on local end-to-end correctness.

</code_context>

<specifics>
## Specific Ideas

No additional UI/UX specifics beyond the embed-server failure behavior decision.

</specifics>

<deferred>
## Deferred Ideas

- Any UX hardening beyond the warning banner (local mode indicators, “query-api down” actionable errors) is Phase 4 (UX-01/UX-02).

</deferred>

---

*Phase: 03-local-semantic-hidden-connections*  
*Context gathered: 2026-04-23*

