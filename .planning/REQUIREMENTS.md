# Requirements: Obsidian Note Taking Assistant (Second Brain RAG)

**Defined:** 2026-04-23  
**Core Value:** Local-first ingestion and querying of an Obsidian vault with a stable DuckDB schema contract across Python + web app.

## v1.1 Requirements

Requirements for milestone v1.1: **Local Web App (no MotherDuck token)**.

### Local Mode (Web App)

- [x] **LOCAL-01
**: With only `docker compose up`, the web app loads notes from local DuckDB via `query-api` (no MotherDuck token required)
- [x] **LOCAL-02
**: Web app supports an explicit backend selection behavior:
  - Local mode uses `/api/query/*` (proxy → `QUERY_API_URL`)
  - MotherDuck mode is used only when a token is configured
- [x] **LOCAL-03
**: Browse & Links tab supports title search against local notes and displays results
- [x] **LOCAL-04
**: Selecting a note loads backlinks, forward-links, connections, and shared-tags from local `query-api`

### Semantic Search (Local)

- [x] **SEM-01
**: Semantic Search works locally end-to-end (web app → embed-server → query-api → results rendered)
- [x] **SEM-02
**: Hidden Connections works locally end-to-end (requires a selected note; results rendered)

### UX + Hardening

- [x] **UX-01
**: When Local mode is active, the UI shows a clear indicator (and does not display a MotherDuck-token error banner)
- [x] **UX-02
**: If `query-api` is unreachable or misconfigured, the UI surfaces an actionable error message (what failed + likely fix)

### Documentation

- [x] **DOC-01
**: `web-app/README.md` and/or top-level docs document `docker compose up` as the recommended local path and explain Local vs MotherDuck mode

## v2+ (Deferred)

### Observability (carry-over)

- **OBS-01**: REQ-004 observability hooks (structured logging, metrics, tracing hook points) across Python services

## Out of Scope (v1.1)

| Feature | Reason |
|---------|--------|
| MotherDuck sync / cloud-first deploy polish | Explicitly deferred; local-first milestone |
| Authentication / multi-user | Not needed for local single-user workflows |
| Large performance projects (indexing/caching) | Scope control; revisit after stable local UX |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| LOCAL-01 | Phase 2 | Complete |
| LOCAL-02 | Phase 2 | Complete |
| LOCAL-03 | Phase 2 | Complete |
| LOCAL-04 | Phase 2 | Complete |
| SEM-01 | Phase 3 | Pending |
| SEM-02 | Phase 3 | Pending |
| UX-01 | Phase 4 | Pending |
| UX-02 | Phase 4 | Pending |
| DOC-01 | Phase 4 | Pending |

**Coverage:**
- v1.1 requirements: 9 total
- Mapped to phases: 9
- Unmapped: 0 ✓

---
*Requirements defined: 2026-04-23*  
*Last updated: 2026-04-23 after v1.1 initial definition*

