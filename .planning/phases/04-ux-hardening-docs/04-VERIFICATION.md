---
phase: 04-ux-hardening-docs
verified: 2026-04-27T10:48:00Z
status: human_needed
score: 3/3 must-haves verified
overrides_applied: 0
human_verification:
  - test: Local mode badge is obvious
    expected: With `NEXT_PUBLIC_BACKEND_MODE=local` (or `auto` with no token), a persistent header pill reads exactly "Local mode" and remains visible across tab switches.
    why_human: Visual prominence/placement cannot be verified via static code inspection alone.
  - test: Token banner suppression in local mode
    expected: In local mode, no MotherDuck token-missing/global error messaging is shown to the user (normal browsing works without token).
    why_human: Requires running the UI with env settings to confirm actual rendered messaging paths.
  - test: Query API outage UX is actionable and tab-scoped
    expected: When `query-api` is stopped or `QUERY_API_URL` is wrong, the active tab shows an inline panel with concrete fixes (includes "docker compose up" and `QUERY_API_URL`), while other tabs remain usable.
    why_human: Runtime-only behavior (network failures, tab interaction) cannot be fully proven without executing the app.
---
 
# Phase 4: UX hardening + docs Verification Report
 
**Phase Goal:** Local mode is obvious, errors are actionable, and docs explain local vs MotherDuck mode.
**Verified:** 2026-04-27T10:48:00Z
**Status:** human_needed
**Re-verification:** No — initial verification
 
## Goal Achievement
 
### Observable Truths
 
| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | Local mode indicator is shown; MotherDuck token banner is not shown in local mode | ✓ VERIFIED | `web-app/app/page.tsx` renders a persistent header pill with literal text "Local mode" gated by `resolveUiBackendMode().isLocal` (`web-app/app/page.tsx`, `web-app/lib/motherduck.ts`). Token-missing wording is not present in the UI codepath for local mode. |
| 2 | If `query-api` is down, the UI shows a concrete fix (e.g. “start compose / check QUERY_API_URL”) | ✓ VERIFIED | `/api/query/*` proxy returns stable 503/504 JSON with actionable remediation including "docker compose up" + `QUERY_API_URL` (`web-app/app/api/query/[...path]/route.ts`). UI renders tab-scoped inline panel and appends fix steps (same two strings) (`web-app/app/page.tsx`). |
| 3 | Docs explain local compose flow and mode selection | ✓ VERIFIED | Root `README.md` recommends `docker compose up` and summarizes local vs MotherDuck with `NEXT_PUBLIC_BACKEND_MODE` behavior; `web-app/README.md` has local-compose-first, `NEXT_PUBLIC_BACKEND_MODE` values, troubleshooting for `QUERY_API_URL`, and env var table including required vars. |
 
**Score:** 3/3 truths verified
 
### Required Artifacts
 
| Artifact | Expected | Status | Details |
|--------|----------|--------|---------|
| `web-app/lib/motherduck.ts` | UI-consumable backend mode resolver + Query API failure classification | ✓ VERIFIED | Exports `resolveUiBackendMode()` (non-throwing) and `classifyQueryApiFailure()`; Query API errors are typed via `QueryApiError`. |
| `web-app/app/page.tsx` | Header badge + per-tab actionable inline error panels | ✓ VERIFIED | Uses `resolveUiBackendMode().isLocal` to show "Local mode" pill; maintains `tabErrors` with `renderQueryApiPanel()` per tab; Query API failures routed via `classifyQueryApiFailure()` into `setTabError(...)`. |
| `web-app/app/api/query/[...path]/route.ts` | Actionable 503/504 JSON shaping for Query API upstream failures | ✓ VERIFIED | Proxies to `QUERY_API_URL`, adds `AbortController` timeout (15s), maps abort to 504 and connectivity failures to 503 with actionable JSON `error` strings. |
| `README.md` | Compose-first quickstart + mode summary | ✓ VERIFIED | Includes "Local quickstart (recommended)" with `docker compose up`, web URL, and `NEXT_PUBLIC_BACKEND_MODE` summary pointing to `web-app/README.md`. |
| `web-app/README.md` | Deeper mode selection + troubleshooting + env var table | ✓ VERIFIED | Documents `NEXT_PUBLIC_BACKEND_MODE` values (`auto|local|motherduck`), token semantics, `QUERY_API_URL` troubleshooting including `docker compose up`, and env var table with `NEXT_PUBLIC_BACKEND_MODE`, `NEXT_PUBLIC_MOTHERDUCK_TOKEN`, `QUERY_API_URL`, `EMBED_API_URL`. |
 
### Key Link Verification
 
| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| `web-app/app/page.tsx` | `web-app/lib/motherduck.ts` | `resolveUiBackendMode()` | ✓ WIRED | Imported and used to compute `isLocalMode`. |
| `web-app/lib/motherduck.ts` | `/api/query/*` | `fetchQueryApi()` | ✓ WIRED | `fetchQueryApi()` calls `fetch(\`/api/query\${path}\`)`; local-mode operations call `fetchQueryApi(...)` when `shouldUseMotherDuck()` is false. |
| `web-app/app/page.tsx` | Tab-scoped error state | `tabErrors` + `renderQueryApiPanel()` | ✓ WIRED | Query API failures set `setTabError(<tab>, ...)` and panels render inside each tab (`renderQueryApiPanel("browse"|"semantic"|"hidden")`). |
| `web-app/app/api/query/[...path]/route.ts` | `QUERY_API_URL` | proxy target | ✓ WIRED | Reads `process.env.QUERY_API_URL` and builds `targetUrl` via `buildTargetUrl(...)`. |
 
### Data-Flow Trace (Level 4)
 
| Artifact | Data Variable | Source | Produces Real Data | Status |
|----------|--------------|--------|--------------------|--------|
| `web-app/app/page.tsx` | `tabErrors[tab]` | `classifyQueryApiFailure(err)` | Yes | ✓ FLOWING — uses `QueryApiError.detail` populated from `/api/query/*` JSON `{error|detail}`; panel renders message + fix steps. |
| `web-app/app/api/query/[...path]/route.ts` | `error` JSON | caught upstream failures | Yes | ✓ FLOWING — on abort/connectivity failures it returns non-empty actionable strings; on success it passes through upstream body. |
 
### Behavioral Spot-Checks
 
| Behavior | Command | Result | Status |
|----------|---------|--------|--------|
| Local mode pill visible in header | (manual) | Not executed | ? SKIP (requires running UI) |
| Query API down shows inline actionable panel | (manual) | Not executed | ? SKIP (requires running UI + stopping container) |
 
### Requirements Coverage
 
| Requirement | Source Plan | Description | Status | Evidence |
|------------|------------|-------------|--------|----------|
| UX-01 | `04-01-PLAN.md` | Local mode indicator + suppress token banner in local | ✓ SATISFIED | `resolveUiBackendMode().isLocal` gates "Local mode" pill in `page.tsx`; local mode uses Query API paths (`shouldUseMotherDuck()` false) and no token-missing banner logic exists in UI. |
| UX-02 | `04-02-PLAN.md` | Actionable Query API unreachable/misconfigured handling | ✓ SATISFIED | `/api/query/*` returns actionable 503/504 JSON and `page.tsx` renders inline per-tab panel with concrete fix steps referencing `docker compose up` + `QUERY_API_URL`. |
| DOC-01 | `04-03-PLAN.md` | Docs explain compose-first local + local vs MotherDuck | ✓ SATISFIED | Root `README.md` and `web-app/README.md` updated with compose-first instructions, mode selection, troubleshooting, and env var table. |
 
### Anti-Patterns Found
 
No obvious stub markers found in the Phase 4 touched surfaces (no `TODO/FIXME/PLACEHOLDER` hits in `web-app/` for this scan; no token-missing strings matched).
 
### Human Verification Required
 
#### 1) Local mode badge is obvious
 
**Test:** Run the web app with `NEXT_PUBLIC_BACKEND_MODE=local` (or `auto` with no token), load the UI, switch tabs.  
**Expected:** A persistent header pill reads exactly "Local mode" and remains visible across tab switches.  
**Why human:** Visual prominence/placement is a UX requirement.
 
#### 2) Token banner suppression in local mode
 
**Test:** Run with `NEXT_PUBLIC_BACKEND_MODE=local` and no token; browse notes.  
**Expected:** No MotherDuck token-missing/global error messaging appears; local browsing is not blocked by token configuration.  
**Why human:** Depends on runtime error propagation and UI rendering paths.
 
#### 3) Query API outage is actionable and tab-scoped
 
**Test:** Start stack, then stop `query-api` (or set `QUERY_API_URL` incorrectly). Trigger actions in Browse / Semantic / Hidden.  
**Expected:** Active tab shows inline panel with concrete fix steps including "docker compose up" and `QUERY_API_URL`; other tabs remain usable.  
**Why human:** Requires real network failure behavior and tab interactions.
 
### Gaps Summary
 
No code-level gaps found relative to Phase 4 roadmap success criteria and plan must-haves. Remaining verification is **human UX confirmation** (badge visibility, suppression of irrelevant token messaging, and tab-scoped error behavior under real outage conditions).
 
---
 
_Verified: 2026-04-27T10:48:00Z_  
_Verifier: Claude (gsd-verifier)_
