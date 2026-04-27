---
phase: 03-local-semantic-hidden-connections
plan: 02
subsystem: ui
tags: [nextjs, react, typescript, semantic-search, resilience]

requires:
  - phase: 03-01
    provides: "Query API semantic/hidden endpoints return tags and have integration coverage"
provides:
  - "Web app semantic/hidden results type includes tags with rollout-safe defaulting"
  - "Embed-server 503/504 degrades to empty results + dismissible warning banner (Browse remains usable)"
affects: [web-app, semantic-search, hidden-connections, local-mode]

tech-stack:
  added: []
  patterns:
    - "Soft-failure classification helper for /api/embed error handling"
    - "UI separates warning vs error states for resilience"

key-files:
  created:
    - web-app/lib/embedFailure.ts
    - web-app/lib/embedFailure.test.ts
  modified:
    - web-app/lib/motherduck.ts
    - web-app/app/page.tsx

key-decisions:
  - "Treat /api/embed 503/504 as a non-fatal warning and clear only semantic/hidden results (D-04)."
  - "Default missing tags to [] at runtime to tolerate partial rollouts."

patterns-established:
  - "Use a pure classifier helper + node:test for status-based failure-mode behavior."

requirements-completed: [SEM-01, SEM-02]

duration: 5min
completed: 2026-04-23
---

# Phase 3 Plan 2: Embed soft-failure UX + tags-safe typing Summary

**Semantic Search + Hidden Connections now degrade gracefully on embed-server downtime (503/504) with a warning banner and empty results, while result typing includes `tags` with rollout-safe defaults.**

## Performance

- **Duration:** 5 min
- **Started:** 2026-04-23T14:03:49Z
- **Completed:** 2026-04-23T14:08:51Z
- **Tasks:** 2
- **Files modified:** 4

## Accomplishments

- Added `tags: string[]` to the web app `SearchResult` type and defaulted missing tags to `[]` for local Query API responses.
- Implemented embed-server soft-failure UX: `/api/embed` 503/504 yields empty semantic/hidden results + a dismissible warning banner (Browse remains usable).
- Added a minimal `node:test` check to lock in embed failure classification behavior.

## Task Commits

Each task was committed atomically:

1. **Task 1: Add `tags` to web `SearchResult` type (per D-06)** - `8ae05ce` (feat)
2. **Task 2: Implement embed-server soft-failure UX (per D-04)** - `629b9d2` (feat)

## Files Created/Modified

- `web-app/lib/motherduck.ts` - `SearchResult.tags` typing + runtime defaulting to `[]` during local Query API calls
- `web-app/app/page.tsx` - warning banner state + soft-failure handling for embed 503/504
- `web-app/lib/embedFailure.ts` - pure helper to classify embed soft-failures
- `web-app/lib/embedFailure.test.ts` - node:test coverage for the classifier

## Decisions Made

- Treat embed-server downtime/timeouts (503/504) as a warning, not a fatal error, to keep the app usable (D-04).
- Keep tags optional at runtime and default to `[]` for defense-in-depth during rollout.

## Deviations from Plan

None - plan executed exactly as written (with a small fix to add an explicit TS import extension so `node --test` resolves the module).

## Issues Encountered

- `node --test` could not resolve `./embedFailure` from a TypeScript test without an extension; updated the import to `./embedFailure.ts`.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Phase 3 user-facing resilience behavior for embed-server outages is in place for semantic/hidden flows.
- Ready for manual smoke (compose; stop embed-server; verify warning + empty results while Browse works).

## Self-Check: PASSED

- FOUND: `.planning/phases/03-local-semantic-hidden-connections/03-02-SUMMARY.md`
- FOUND: commits `8ae05ce`, `629b9d2`

