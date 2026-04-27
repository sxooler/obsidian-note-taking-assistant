---
status: complete
phase: 04-ux-hardening-docs
source: [04-VERIFICATION.md]
started: 2026-04-27T10:48:30Z
updated: 2026-04-27T11:39:00Z
---

## Current Test

[testing complete]

## Tests

### 1. Local mode badge is obvious
expected: With `NEXT_PUBLIC_BACKEND_MODE=local` (or `auto` with no token), a persistent header pill reads exactly "Local mode" and remains visible across tab switches.
result: pass

### 2. Token banner suppression in local mode
expected: In local mode, no MotherDuck token-missing/global error messaging is shown to the user (normal browsing works without token).
result: pass

### 3. Query API outage UX is actionable and tab-scoped
expected: When `query-api` is stopped or `QUERY_API_URL` is wrong, the active tab shows an inline panel with concrete fixes (includes "docker compose up" and `QUERY_API_URL`), while other tabs remain usable.
result: pass

## Summary

total: 3
passed: 3
issues: 0
pending: 0
skipped: 0
blocked: 0

## Gaps

