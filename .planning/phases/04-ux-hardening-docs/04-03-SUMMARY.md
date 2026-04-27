---
phase: 04-ux-hardening-docs
plan: 03
subsystem: docs
tags: [docker-compose, nextjs, onboarding, troubleshooting]

# Dependency graph
requires:
  - phase: 02-local-mode-data-access-browse-graph
    provides: local compose stack (web/query-api/embed-server) and backend mode contract
provides:
  - Compose-first onboarding docs in `README.md`
  - Practical Local vs MotherDuck mode reference + troubleshooting in `web-app/README.md`
affects: [onboarding, local-dev, web-app]

# Tech tracking
tech-stack:
  added: []
  patterns: [compose-first docs, practical env-var tables]

key-files:
  created: [.planning/phases/04-ux-hardening-docs/04-03-SUMMARY.md]
  modified: [README.md, web-app/README.md]

key-decisions:
  - "Docs recommend `docker compose up` as the default local path; MotherDuck is optional and only used when configured."

patterns-established:
  - "Doc structure: quickstart in root README, deeper mode+troubleshooting in web-app README"

requirements-completed: [DOC-01]

# Metrics
duration: 15m
completed: 2026-04-27
---

# Phase 04 Plan 03: Local-compose-first docs Summary

**Compose-first local onboarding docs with clear Local vs MotherDuck mode selection, troubleshooting, and an env var table.**

## Performance

- **Duration:** 15m
- **Started:** 2026-04-27T10:11:00Z
- **Completed:** 2026-04-27T10:14:30Z
- **Tasks:** 2
- **Files modified:** 2

## Accomplishments

- Updated root `README.md` to recommend `docker compose up` as the default local path and link to deeper web app docs.
- Updated `web-app/README.md` with practical mode selection (`NEXT_PUBLIC_BACKEND_MODE`) and troubleshooting for `QUERY_API_URL`.
- Added a small env var table covering the core local-mode variables without embedding real secrets.

## Task Commits

Each task was committed atomically:

1. **Task 1: Update top-level `README.md` quickstart for compose-first local flow** - `b8f656d` (docs)
2. **Task 2: Update `web-app/README.md` with Local vs MotherDuck details + troubleshooting + env var table** - `274c410` (docs)

**Plan metadata:** (this commit) (docs: complete plan)

## Files Created/Modified

- `README.md` - Compose-first local quickstart + mode summary referencing `NEXT_PUBLIC_BACKEND_MODE`.
- `web-app/README.md` - Local recommended flow, mode selection details, troubleshooting, and env var table.

## Decisions Made

None - followed plan as specified.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Phase 4 docs are now aligned with the local compose wiring (`http://localhost:3000`, `QUERY_API_URL`, `EMBED_API_URL`).
- Ready to proceed with remaining Phase 4 plan(s) and run full-lint/typecheck verification.

## Self-Check: PASSED

- FOUND: `.planning/phases/04-ux-hardening-docs/04-03-SUMMARY.md`
- FOUND: `b8f656d`
- FOUND: `274c410`

