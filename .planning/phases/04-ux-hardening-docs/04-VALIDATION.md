---
phase: 4
slug: ux-hardening-docs
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-04-27
---

# Phase 4 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | Next.js app verification via `npm` scripts (typecheck/lint). (No dedicated frontend test runner required for this phase.) |
| **Config file** | `web-app/package.json` scripts |
| **Quick run command** | `cd web-app && npm run typecheck` |
| **Full suite command** | `cd web-app && npm run lint && npm run typecheck` |
| **Estimated runtime** | ~30–120 seconds (machine dependent) |

---

## Sampling Rate

- **After every task commit:** Run `cd web-app && npm run typecheck`
- **After every plan wave:** Run `cd web-app && npm run lint && npm run typecheck`
- **Before `/gsd-verify-work`:** Full suite must be green
- **Max feedback latency:** 120 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 04-01-01 | 01 | 1 | UX-01 | — | No token leakage in UI errors; local mode suppresses token banner | static/type | `cd web-app && npm run typecheck` | ✅ | ⬜ pending |
| 04-01-02 | 01 | 1 | UX-01 | — | Badge and “local mode” UX does not surface irrelevant MotherDuck token warnings | static/type | `cd web-app && npm run typecheck` | ✅ | ⬜ pending |
| 04-02-01 | 02 | 2 | UX-02 | — | Actionable, non-sensitive error payloads from `/api/query/*` (503/504) | static/type | `cd web-app && npm run typecheck` | ✅ | ⬜ pending |
| 04-02-02 | 02 | 2 | UX-02 | — | Query API failures render as **tab-scoped** inline panels; other tabs remain usable | static/type | `cd web-app && npm run typecheck` | ✅ | ⬜ pending |
| 04-03-01 | 03 | 1 | DOC-01 | — | Docs clearly describe local compose flow and mode selection | docs review | — | ✅ | ⬜ pending |
| 04-03-02 | 03 | 1 | DOC-01 | — | Troubleshooting includes `QUERY_API_URL` and concrete compose steps | docs review | — | ✅ | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] If Phase 4 introduces new shared error-shaping helpers, ensure they are **pure/typed** so they can be unit-tested later (optional for this phase).

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| “Local mode” badge is always visible in header when mode resolves to local | UX-01 | Visual UX requirement | Set `NEXT_PUBLIC_BACKEND_MODE=local` (or `auto` with no token), load the app, confirm a header badge reads “Local mode”. |
| MotherDuck token banner is not shown when in local mode | UX-01 | Visual UX requirement | Set `NEXT_PUBLIC_BACKEND_MODE=local` and leave token unset; confirm no MotherDuck token error banner appears. |
| Query API down shows **inline** actionable panel inside active tab (Browse/Semantic/Hidden) | UX-02 | Depends on runtime failure mode | Bring UI up with compose, then stop the `query-api` container; trigger a query in each tab; confirm the error panel includes concrete fix steps (start compose / check `QUERY_API_URL`) and does not disable other tabs. |

---

## Validation Sign-Off

- [ ] All tasks have automated verify steps (typecheck/lint) or are explicitly manual-only
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] No watch-mode flags
- [ ] Feedback latency < 120s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending

