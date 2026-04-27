---
phase: 04-ux-hardening-docs
plan: 01
subsystem: ui
tags: [nextjs, react, tailwind, motherduck]

# Dependency graph
requires:
  - phase: 02-local-mode-data-access-browse-graph
    provides: Local-vs-MotherDuck mode contract and Query API fallback
provides:
  - UI-consumable backend mode resolution helper
  - Always-visible "Local mode" header badge when local mode is active
  - Local-mode UX without token-missing error wording
affects: [04-ux-hardening-docs, error-ux, local-mode]

# Tech tracking
tech-stack:
  added: []
  patterns: ["Single exported UI mode resolver built on existing getBackendMode()/shouldUseMotherDuck()"]

key-files:
  created: []
  modified:
    - web-app/lib/motherduck.ts
    - web-app/app/page.tsx
    - web-app/lib/embedFailure.test.ts

key-decisions:
  - "Exported resolveUiBackendMode() with a stable, non-throwing return shape for UI consumption."
  - "Removed token-missing wording from local-mode code paths to avoid alarming UX in local-first flows."
  - "Placed the Local mode pill in the persistent nav/header region so it remains visible across tab switches."

patterns-established:
  - "UI mode decisions should consume resolveUiBackendMode() rather than duplicating env parsing."

requirements-completed: [UX-01]

# Metrics
duration: 2min
completed: 2026-04-27
---

# Phase 4 Plan 01 Summary

**A UI mode resolver and a persistent “Local mode” header pill that avoids irrelevant token-missing messaging in local mode.**

## Performance

- **Duration:** 2 min
- **Started:** 2026-04-27T10:08:11Z
- **Completed:** 2026-04-27T10:08:52Z
- **Tasks:** 2
- **Files modified:** 3

## Accomplishments
- Exported a stable UI helper to resolve Local vs MotherDuck mode.
- Rendered an always-visible "Local mode" pill in the header when local mode is active.
- Removed token-missing wording from local-mode paths to prevent irrelevant UI alarm.

## Task Commits

Each task was committed atomically:

1. **Task 1: Export backend mode resolution for UI** - `b2a26ce` (feat)
2. **Task 2: Render always-visible “Local mode” badge/pill in header** - `1a9f128` (feat)

## Files Created/Modified
- `web-app/lib/motherduck.ts` - Export `resolveUiBackendMode()` and adjust `getConnection()` errors to avoid token-missing wording in local mode.
- `web-app/app/page.tsx` - Render "Local mode" pill in the persistent nav/header region when local mode resolves true.
- `web-app/lib/embedFailure.test.ts` - Fix TypeScript import style so `npm run typecheck` succeeds.

## Decisions Made
- None - followed plan as specified (with one blocking fix noted below).

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Fixed TypeScript import extension in existing test**
- **Found during:** Task 1 verification (`npm run typecheck`)
- **Issue:** `tsc` rejected an import ending in `.ts` without `allowImportingTsExtensions`.
- **Fix:** Removed the `.ts` suffix in `web-app/lib/embedFailure.test.ts`.
- **Files modified:** `web-app/lib/embedFailure.test.ts`
- **Verification:** `cd web-app && npm run typecheck`
- **Committed in:** `c45c228` (separate fix commit)

---

**Total deviations:** 1 auto-fixed (1 blocking)
**Impact on plan:** Necessary to run required verification; no scope creep.

## Issues Encountered
- Typecheck failed due to a `.ts` import extension in an existing test; fixed as a blocking issue to proceed with required verification.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- Ready to proceed to Phase 4 Plan 02 (query-api actionable errors + per-tab inline error panels).

---
*Phase: 04-ux-hardening-docs*  
*Completed: 2026-04-27*

## Self-Check: PASSED

- Confirmed `04-01-SUMMARY.md` exists on disk.
- Confirmed commits exist: `c45c228`, `b2a26ce`, `1a9f128`.
