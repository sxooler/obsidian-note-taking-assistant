---
phase: 03-local-semantic-hidden-connections
created: 2026-04-23
status: active
---

# Phase 3: Local semantic + hidden connections - Validation Strategy

## Scope

This validation strategy ensures **SEM-01** (Semantic Search) and **SEM-02** (Hidden Connections) work locally end-to-end with the locked Phase 3 flow:

- Web app obtains embeddings via `/api/embed` (calls `EMBED_API_URL`)
- Web app calls Query API via `/api/query/*` (proxies to `QUERY_API_URL`)
- Query API queries DuckDB read-only and returns results shaped for the UI (`slug`, `title`, `similarity`, `tags`)

## Automated Checks

### Query API integration tests (pytest)

- **Quick smoke (semantic + hidden only):**
  - `pytest -q query-api/tests -k \"semantic_endpoints or semantic or hidden\" -x`
- **Full Query API tests:**
  - `pytest -q query-api/tests -x`

**Notes:**
- Tests MUST seed `chunks` + `embeddings` with vectors of length `metadata.embedding_dim`.
- `tags` is optional at runtime and should default to `[]` when missing/null.

### Local contract checks

- **Embedding dimension contract check (Python ↔ web):**
  - `python3 scripts/contract_check.py --web-file web-app/lib/motherduck.ts --db-path second_brain.duckdb`
  - (Or, if you don’t have the DB path handy during CI: pass `--dim <N>` explicitly.)

## Manual (Human) Verification

### Local compose + UI smoke

1. `docker compose up`
2. Open `http://localhost:3000`
3. **Semantic Search** tab:
   - With embed-server running, query returns non-empty for typical queries
   - If embed-server is down/slow: results show empty + warning banner (browse/graph remain usable)
4. **Hidden Connections** tab:
   - With a selected note, returns results (or empty) without errors
   - If embed-server is down/slow: results show empty + warning banner

## Requirements → Validation Map

| Requirement | What must be true | Automated | Manual |
|------------|--------------------|-----------|--------|
| SEM-01 | Semantic Search returns ranked results (or empty) locally, with `slug/title/similarity/tags` | ✅ pytest integration tests | ✅ compose + UI |
| SEM-02 | Hidden Connections returns results (or empty) locally for selected note; excludes linked notes; same result shape | ✅ pytest integration tests | ✅ compose + UI |

