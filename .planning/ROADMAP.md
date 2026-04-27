# Roadmap: Obsidian Note Taking Assistant (Second Brain RAG)

## Milestones

- ✅ **v1.0 milestone** — Phase 1 (shipped 2026-04-22) — see `.planning/milestones/v1.0-ROADMAP.md`

## Next Milestone (v1.1) — Planned: Local Web App (no MotherDuck token)

**Goal:** Run full stack locally and browse/query notes in the web app without extra tokens.

### Phase 2: Local mode data access (browse + graph)

**Goal:** Local web app can browse/search notes and load graph views via `query-api` without MotherDuck token.  
**Depends on:** Phase 1  
**Requirements:** LOCAL-01, LOCAL-02, LOCAL-03, LOCAL-04  
**Success criteria:**
- `docker compose up` → `http://localhost:3000` shows a non-empty notes list when DB has notes
- Title search returns results (or empty set) without errors
- Selecting a note loads backlinks/forward-links/connections/shared-tags without a MotherDuck token

### Phase 3: Local semantic + hidden connections

**Goal:** Semantic Search and Hidden Connections work locally end-to-end.  
**Depends on:** Phase 2  
**Requirements:** SEM-01, SEM-02  
**Plans:** 2 plans
**Success criteria:**
- Semantic Search returns ranked results for a query (non-empty for typical queries)
- Hidden Connections returns results for a selected note (or empty set) without errors

Plans:
- [x] 03-01-PLAN.md — Query API contract alignment (`tags`) + semantic/hidden endpoint tests
- [x] 03-02-PLAN.md — Web app soft-failure UX for embed-server + result type alignment (`tags`)

### Phase 4: UX hardening + docs

**Goal:** Local mode is obvious, errors are actionable, and docs explain local vs MotherDuck mode.  
**Depends on:** Phase 2  
**Requirements:** UX-01, UX-02, DOC-01  
**Plans:** 3 plans
**Success criteria:**
- Local mode indicator is shown; MotherDuck token banner is not shown in local mode
- If `query-api` is down, the UI shows a concrete fix (e.g. “start compose / check QUERY_API_URL”)
- Docs explain local compose flow and mode selection

Plans:
- [x] 04-01-PLAN.md — Local mode badge/pill + suppress token banner in local mode
- [ ] 04-02-PLAN.md — Query API actionable 503/504 + per-tab inline error panels
- [ ] 04-03-PLAN.md — Local-compose-first docs in README.md + web-app/README.md

---

Out of scope (v1.1):
- MotherDuck sync / cloud-first deploy polish
- Authentication / multi-user
- Large performance projects (indexing/caching)


