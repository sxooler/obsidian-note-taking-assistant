# Phase 4: UX hardening + docs - Context

**Gathered:** 2026-04-27  
**Status:** Ready for planning

<domain>
## Phase Boundary

Make local mode obvious, make errors actionable (especially Query API down/misconfigured), and update docs so local compose is the recommended path with a clear explanation of Local vs MotherDuck mode.

</domain>

<decisions>
## Implementation Decisions

### Local mode indicator (UX-01)
- **D-01:** When Local mode is active, show a **header badge/pill** (always visible, low-noise).
- **D-02:** Badge text is **"Local mode"**.
- **D-03:** When Local mode is active, the UI must **not** show a MotherDuck-token error banner (local mode should not scare users with irrelevant token messaging).

### Actionable Query API errors (UX-02)
- **D-04:** For Query API unreachable/misconfigured, show an **inline panel inside the affected tab** (Browse / Semantic / Hidden) so other parts of the UI remain usable.
- **D-05:** Error content must be **actionable**: state what failed, likely causes, and concrete fix steps (e.g., start compose / check `QUERY_API_URL` / confirm container is up).

### Documentation scope + location (DOC-01)
- **D-06:** Docs live in **both**:
  - Top-level `README.md` (quickstart + mode selection summary)
  - `web-app/README.md` (deeper Local vs MotherDuck explanation, troubleshooting, env vars)
- **D-07:** Docs should be **practical**: common flows + troubleshooting + a small env var table (avoid architecture-deep exposition unless necessary).

### Claude's Discretion
- Exact badge styling (colors/placement) as long as it’s clearly visible and consistent with existing UI.
- Exact copy for error panels as long as it remains actionable and references the correct environment variables and compose commands used by this repo.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Phase scope + requirements
- `.planning/ROADMAP.md` — Phase 4 goal + success criteria
- `.planning/REQUIREMENTS.md` — UX-01 / UX-02 / DOC-01 requirement statements

### Existing local-mode contract decisions (Phase 2)
- `.planning/phases/02-local-mode-data-access-browse-graph/02-CONTEXT.md` — Local vs MotherDuck mode selection contract (`NEXT_PUBLIC_BACKEND_MODE`)

### Existing embed warning behavior (Phase 3)
- `.planning/phases/03-local-semantic-hidden-connections/03-CONTEXT.md` — Embed-server soft failure warning behavior (do not break Browse)

### Web app implementation points
- `web-app/app/page.tsx` — Current UI banners, tab structure, error/warning rendering
- `web-app/lib/motherduck.ts` — Backend selection (`NEXT_PUBLIC_BACKEND_MODE`) and Query API fetch error behavior
- `web-app/README.md` — Existing setup docs (needs local-first + mode docs)
- `docker-compose.yml` — Local compose environment wiring (`QUERY_API_URL`, `EMBED_API_URL`)

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `web-app/app/page.tsx`: already has top-level **warning** and **error** banners; can reuse styling patterns for the Local mode badge and per-tab inline panels.
- `web-app/lib/motherduck.ts`: already centralizes Query API fetching via `fetchQueryApi()` and has a backend mode switch.

### Established Patterns
- Local vs MotherDuck is controlled via `NEXT_PUBLIC_BACKEND_MODE` (`auto|local|motherduck`) and token presence.
- Query API calls go through the Next.js proxy route `/api/query/*` (configured via `QUERY_API_URL`).

### Integration Points
- Badge likely belongs in `web-app/app/page.tsx` header area (near tab selection or top of main container).
- Actionable Query API failures should map cleanly from thrown errors in `web-app/lib/motherduck.ts` into per-tab UI state in `web-app/app/page.tsx`.

</code_context>

<deferred>
## Deferred Ideas

None — discussion stayed within Phase 4 scope.

</deferred>

---

*Phase: 04-ux-hardening-docs*  
*Context gathered: 2026-04-27*
