---
phase: 2
plan: 1
title: "Local mode browse + graph via query-api"
subsystem: ["web-app", "query-api"]
status: complete
tags: ["local-mode", "query-api", "browse", "graph", "nextjs", "fastapi", "duckdb"]
requires: []
provides:
  - "Deterministic backend selection for browse/graph data access"
  - "Query API smoke tests for browse + graph endpoints"
affects:
  - web-app/lib/motherduck.ts
  - query-api/query_api/main.py
tech_stack:
  added: ["NEXT_PUBLIC_BACKEND_MODE", "pytest smoke tests", "FastAPI TestClient"]
key_files:
  created:
    - web-app/.env.local.example
    - query-api/tests/conftest.py
    - query-api/tests/test_browse_endpoints.py
    - .planning/phases/02-local-mode-data-access-browse-graph/02-01-VERIFICATION.md
  modified:
    - web-app/lib/motherduck.ts
    - web-app/.gitignore
    - query-api/query_api/main.py
decisions:
  - "Backend selection is explicit via NEXT_PUBLIC_BACKEND_MODE={auto,local,motherduck}; default auto."
metrics:
  completed_date: 2026-04-23
---

# Phase 2 Plan 1: Local mode browse + graph via query-api — Summary

Implemented explicit backend-mode selection in the web app (local vs MotherDuck) and added Query API smoke tests for browse + graph endpoints, including a bugfix for `/connections` parameter binding.

## Completed Tasks

1. **02-01-01** Implement explicit backend selection in web app data access — `b69564f`
2. **02-01-02** Add local-mode env example for backend selection — `7fb73ae`
3. **02-01-03** Add Query API smoke tests for browse + graph endpoints (TDD) — `3024e2f` (RED), `c27bed7` (GREEN)
4. **02-01-04** Compose smoke verification (local mode) — `6fa220e`

## Verification

- **Query API tests:** `pytest` smoke suite added; verified passing locally in a venv with `python -m pytest -q query-api`.
- **Compose smoke:** recorded in `02-01-VERIFICATION.md` (query-api `/health`, web `/api/query/notes`).

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixed `/notes/{slug}/connections` parameter binding mismatch**
- **Found during:** Task 02-01-03 (GREEN)
- **Issue:** DuckDB raised “Parameter argument/count mismatch”
- **Fix:** Corrected SQL parameter list in `query_api/main.py`
- **Commit:** `c27bed7`

## Threat Model Notes

- **T-02-01 (confused deputy):** `NEXT_PUBLIC_BACKEND_MODE=local` forces Query API even if token exists; `motherduck` requires token with explicit error.
- **T-02-02 (SSRF via proxy):** Proxy remains path-only and does not forward `Host` (confirmed unchanged in `web-app/app/api/query/[...path]/route.ts`).

## Known Stubs

None identified in the files modified for this plan.

## Self-Check: PASSED

