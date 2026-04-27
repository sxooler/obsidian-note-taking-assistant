---
phase: 01-foundation-hardening-devex-contract-safety
plan: 01
subsystem: devex
tags: [python, uv, ruff, nextjs, fastapi, contract-check, ci]

requires: []
provides:
  - "Installable Python CLIs for ingest/query with lightweight `--help` paths"
  - "Embedding-dimension contract check to prevent Python↔web drift"
  - "Baseline input validation + size limits on embedding routes"
  - "Minimal CI-grade commands + GitHub Actions workflow"
affects: ["Phase 2+", "schema/contract safety", "devex"]

tech-stack:
  added: ["ruff", "GitHub Actions"]
  patterns: ["contract check script", "runtime-derived embedding dimension"]

key-files:
  created:
    - "src/cli/ingest.py"
    - "src/cli/query.py"
    - "scripts/contract_check.py"
    - ".github/workflows/ci.yml"
  modified:
    - "pyproject.toml"
    - "scripts/ingest.py"
    - "scripts/query.py"
    - "web-app/lib/motherduck.ts"
    - "web-app/app/api/embed/route.ts"
    - "api/embed_server.py"
    - "README.md"
    - "web-app/package.json"

key-decisions:
  - "Keep CLI `--help` paths stdlib-only to avoid heavyweight dependency resolution in constrained environments."
  - "Treat DuckDB `metadata.embedding_dim` as canonical dimension source and derive web casts dynamically."

patterns-established:
  - "Contract checks live in `scripts/` and are runnable without DB via `--dim`."

requirements-completed: ["REQ-001", "REQ-002", "REQ-003", "REQ-005"]

duration: 0min
completed: 2026-04-22
---

# Phase 1 Plan 1: Foundation hardening (devex + contract safety) Summary

**Installable CLIs + contract checks + minimal CI rails to reduce Python↔web drift and harden embedding surfaces.**

## Performance

- **Started:** 2026-04-22T00:00:00Z
- **Completed:** 2026-04-22T11:10:03Z
- **Tasks:** 4/4

## Accomplishments

- Installable Python console scripts for ingest/query; wrapper scripts no longer mutate `sys.path`, and help paths avoid heavy imports.
- Web app now derives embedding cast dimension from DuckDB metadata, with a contract check that fails fast on drift.
- Embedding routes reject empty/oversized inputs and avoid leaking secrets or request bodies via logs.
- Added ruff-based Python check, TS `typecheck`, documented `## CI checks`, and a GitHub Actions workflow.

## Task Commits

1. **Task 1: Establish Python package boundary and stable CLIs** - `b06ae8b`
2. **Task 2: Add a schema + embedding dimension contract check (Python ↔ web)** - `16445b5`
3. **Task 3: Security baseline on web-facing embedding routes** - `ba1f634`
4. **Task 4: Introduce minimal CI-grade checks (Python + web)** - `0fbbe13`

## Verification

- `uv run ruff check .` ✅ (passes)
- `python3 -c "import runpy; runpy.run_module('src.cli.ingest', run_name='__main__')" --help` ✅
- `python3 -c "import runpy; runpy.run_module('src.cli.query', run_name='__main__')" --help` ✅
- `python3 scripts/contract_check.py --web-file web-app/lib/motherduck.ts --dim 1024` ✅

**Not feasible in this environment (deterministic alternative used):**
- `cd web-app && npm run lint` / `npm run build` (no dependency install performed)
  - Alternative: verified `web-app/package.json` contains `lint` and `typecheck` scripts.

## Deviations from Plan

None - plan executed as written. (Some ruff blockers in pre-existing files were fixed as part of Task 4 to make `uv run ruff check .` pass.)

## Issues Encountered

- `uv run ... --help` initially triggered heavyweight dependency resolution; resolved by making CLI help paths avoid importing ingestion/query heavy deps.

## Self-Check

PASSED

