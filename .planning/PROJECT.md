# PROJECT

## Obsidian Note Taking Assistant (Second Brain RAG)

**Goal:** Local-first ingestion and querying of an Obsidian vault using DuckDB + vector search, with an optional web UI (Next.js) querying a MotherDuck-hosted copy of the DB and an embedding microservice for query embeddings.

**Primary user workflows:**
- Ingest a vault locally into DuckDB
- Query locally via CLI (semantic + graph queries)
- (Optional) Sync to MotherDuck and query via web app

**Core constraints:**
- Local-first and privacy-preserving for vault ingestion/query
- DuckDB schema is the contract across Python + web app

**Key subsystems:**
- `scripts/` + `src/`: ingestion + query CLI
- `api/`: embedding microservice (FastAPI)
- `web-app/`: Next.js UI + MotherDuck WASM client

## Current State

- **Shipped:** v1.0 (2026-04-22)
- **What shipped:** installable CLIs for ingest/query, embedding-dimension contract check, hardened embedding routes, minimal CI rails

## Current Milestone: v1.1 Local Web App (no MotherDuck token)

**Goal:** Run full stack locally and browse/query notes in the web app without extra tokens.

**Target features:**
- Browse & Links shows notes from local DuckDB via `query-api`
- Semantic Search works locally end-to-end (embed-server → query-api → web app)
- Clear separation between MotherDuck mode and Local mode (query-api), with good UX when misconfigured/unreachable

**Out of scope (v1.1):**
- MotherDuck sync / cloud-first deploy polish
- Authentication / multi-user features
- Large performance projects (indexing, caching, etc.)

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd-transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---

*Last updated: 2026-04-23 after v1.1 milestone scope lock*

