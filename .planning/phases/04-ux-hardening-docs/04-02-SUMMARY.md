---
phase: 04-ux-hardening-docs
plan: 02
subsystem: ui
tags: [nextjs, react, route-handlers, ux, error-handling]

requires:
  - phase: 04-ux-hardening-docs/04-01
    provides: "Local mode UI context and UX conventions"
provides:
  - "Actionable 503/504 JSON envelopes for Query API proxy failures"
  - "Tab-scoped inline error panels for Query API outages/misconfiguration"
affects: ["web-app", "local-mode", "troubleshooting"]

tech-stack:
  added: []
  patterns:
    - "Proxy-side actionable error shaping for upstream dependencies"
    - "Tab-scoped error state for partial UI degradation"

key-files:
  created: []
  modified:
    - web-app/app/api/query/[...path]/route.ts
    - web-app/lib/motherduck.ts
    - web-app/app/page.tsx

key-decisions:
  - "Add AbortController timeout (15s) in `/api/query/*` to avoid hung upstream calls and surface stable 504 responses."

patterns-established:
  - "Pattern: Next.js proxy routes catch upstream connectivity/timeouts and return stable `{error|detail}` JSON with remediation steps."
  - "Pattern: UI renders Query API failures inline per-tab (Browse/Semantic/Hidden) instead of using a global blocking error banner."

requirements-completed: [UX-02]

duration: 3m
completed: 2026-04-27
---

# Phase 04 Plan 02: Query API actionable errors Summary

**Actionable Query API 503/504 proxy errors with per-tab inline panels (Browse/Semantic/Hidden) so the rest of the UI stays usable.**

## Performance

- **Duration:** 3m
- **Started:** 2026-04-27T10:16:42Z
- **Completed:** 2026-04-27T10:19:16Z
- **Tasks:** 2
- **Files modified:** 3

## Accomplishments
- `/api/query/*` now returns stable, actionable JSON errors for upstream connectivity failures (503) and upstream timeouts (504).
- UI now tracks Query API failures per tab and renders inline, actionable remediation panels (includes `docker compose up` and `QUERY_API_URL`) without blocking other tabs.
- Centralized Query API failure classification in `web-app/lib/motherduck.ts` to avoid duplicating heuristics in the UI.

## Task Commits

Each task was committed atomically:

1. **Task 1: Shape `/api/query/*` upstream failures into actionable 503/504 JSON** - `ac52f55` (fix)
2. **Task 2: Add tab-scoped inline panels for Query API failures** - `23a51a7` (feat)

Follow-up (within plan scope):
- **Lint compliance refactor (hooks/class placement)** - `0a0c190` (refactor)

## Files Created/Modified
- `web-app/app/api/query/[...path]/route.ts` - Adds upstream timeout + shapes unreachable/timeout failures into stable JSON envelopes.
- `web-app/lib/motherduck.ts` - Adds `QueryApiError` and `classifyQueryApiFailure()` for UI-friendly error routing.
- `web-app/app/page.tsx` - Adds tab-scoped error state and renders inline per-tab Query API panels.

## Decisions Made
- Used a 15s upstream abort timeout (mirrors the existing `/api/embed` pattern) so Query API hangs become a stable 504 with actionable guidance.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered
- ESLint warnings required moving an inline `class` declaration out of the React component and fixing hook dependency arrays; resolved via a small refactor commit.

## Known Stubs

None found.

## Self-Check: PASSED

- FOUND: `.planning/phases/04-ux-hardening-docs/04-02-SUMMARY.md`
- FOUND: `ac52f55` `23a51a7` `0a0c190`

