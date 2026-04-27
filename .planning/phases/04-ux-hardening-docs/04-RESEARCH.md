# Phase 4: UX hardening + docs - Research

**Researched:** 2026-04-27  
**Domain:** Next.js UX hardening, actionable error handling, local-vs-MotherDuck docs  
**Confidence:** HIGH (codebase-verified)

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
## Implementation Decisions

### Local mode indicator (UX-01)
- **D-01:** When Local mode is active, show a **header badge/pill** (always visible, low-noise).
- **D-02:** Badge text is **"Local mode"**.
- **D-03:** When Local mode is active, the UI must **not** show a MotherDuck-token error banner (local mode should not scare users with irrelevant token messaging).

### Actionable Query API errors (UX-02)
- **D-04:** For Query API unreachable/misconfigured, show an **inline panel inside the affected tab** (Browse / Semantic / Hidden) so other parts of the UI remain usable.
- **D-05:** Error content must be **actionable**: state what failed, likely causes, and concrete fix steps (e.g., start compose / check `QUERY_API_URL` / confirm container is up).

### Documentation scope + location (DOC-01)
- **D-06:** Docs live in **both**:
  - Top-level `README.md` (quickstart + mode selection summary)
  - `web-app/README.md` (deeper Local vs MotherDuck explanation, troubleshooting, env vars)
- **D-07:** Docs should be **practical**: common flows + troubleshooting + a small env var table (avoid architecture-deep exposition unless necessary).

### Claude's Discretion
- Exact badge styling (colors/placement) as long as it’s clearly visible and consistent with existing UI.
- Exact copy for error panels as long as it remains actionable and references the correct environment variables and compose commands used by this repo.

### Deferred Ideas (OUT OF SCOPE)
## Deferred Ideas

None — discussion stayed within Phase 4 scope.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| UX-01 | When Local mode is active, the UI shows a clear indicator (and does not display a MotherDuck-token error banner) | Local-vs-MotherDuck is already determined by `NEXT_PUBLIC_BACKEND_MODE` + `NEXT_PUBLIC_MOTHERDUCK_TOKEN` in `web-app/lib/motherduck.ts` [VERIFIED: codebase]. This phase adds a visible header badge and ensures token-related messaging is suppressed when mode resolves to local [VERIFIED: codebase]. |
| UX-02 | If `query-api` is unreachable or misconfigured, the UI surfaces an actionable error message (what failed + likely fix) | All local reads go through `/api/query/*` (Next.js proxy) and then `fetchQueryApi()` in `web-app/lib/motherduck.ts` [VERIFIED: codebase]. The proxy currently lacks connection-error handling; mirror the existing `/api/embed` route’s “actionable 503” pattern and then render per-tab inline panels rather than top-level global errors [VERIFIED: codebase]. |
| DOC-01 | `web-app/README.md` and/or top-level docs document `docker compose up` as recommended local path and explain Local vs MotherDuck mode | `docker-compose.yml` already wires `QUERY_API_URL`/`EMBED_API_URL` for the web container, and `web-app/.env.local.example` documents the mode env vars; docs need to be re-centered on local compose and troubleshooting [VERIFIED: codebase]. |
</phase_requirements>

## Summary

Phase 4 is primarily a **frontend UX + docs** hardening pass. The code already supports local-vs-MotherDuck selection (`NEXT_PUBLIC_BACKEND_MODE` + token) and routes local data access through a Next.js proxy (`/api/query/*`). The gaps are (a) local mode is not explicitly visible in the UI, (b) Query API connection failures currently degrade into generic fetch errors and are rendered as a **global banner**, and (c) docs are still “cloud-first” in `web-app/README.md` and don’t clearly present local compose as the default.

**Primary recommendation:** implement a single “mode resolution” function (local vs motherduck) that the UI can display as a badge, add **proxy-side actionable error responses** for Query API connectivity/misconfiguration, and plumb those into **per-tab inline panels** with concrete remediation steps, then update both READMEs to make `docker compose up` the recommended path with a small env var + troubleshooting section. [VERIFIED: codebase]

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Local mode indicator badge (UX-01) | Browser / Client | — | Must be always visible in the UI; driven by mode resolution already available to the client via `process.env.NEXT_PUBLIC_*` [VERIFIED: codebase]. |
| Query API actionable connectivity errors (UX-02) | Frontend Server (Next.js route handlers) | Browser / Client | The proxy route can reliably detect upstream failures and attach actionable hints (e.g., `QUERY_API_URL`) before the client sees it; client then renders per-tab inline panel [VERIFIED: codebase]. |
| Docs: local compose + mode selection (DOC-01) | Docs | — | Changes are in `README.md` + `web-app/README.md` [VERIFIED: codebase]. |

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Next.js | 16.1.5 | Web app + route handlers (`/api/query/*`, `/api/embed`) | Already in use; route handlers are the correct place to implement proxy-side error shaping [VERIFIED: codebase]. |
| React | 19.2.3 | UI rendering and state management | Already in use; tab-level error state is straightforward [VERIFIED: codebase]. |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| Tailwind CSS | ^4 | Styling (badge + inline panels) | Reuse existing utility styling conventions in `page.tsx` [VERIFIED: codebase]. |
| `@motherduck/wasm-client` | ^0.8.1 | MotherDuck direct querying when enabled | Only when mode resolves to MotherDuck and token is present [VERIFIED: codebase]. |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Proxy-side error shaping in `/api/query/*` | Client-side heuristics on fetch errors | Proxy-side is more reliable and can include `QUERY_API_URL` and actionable guidance; client-side alone can only guess based on `TypeError: Failed to fetch` [VERIFIED: codebase]. |

## Architecture Patterns

### System Architecture Diagram

```text
Browser (Next.js UI)
  |
  | 1) Mode resolution:
  |    NEXT_PUBLIC_BACKEND_MODE + NEXT_PUBLIC_MOTHERDUCK_TOKEN
  v
UI tabs (Browse / Semantic / Hidden)
  |
  | 2) Local mode data access:
  |    fetch("/api/query/...") from motherduck.ts
  v
Next.js route handler /api/query/* (proxy)
  |
  | 3) Upstream call using server env:
  |    QUERY_API_URL -> http://query-api:8000 (compose) or localhost:8000 (dev default)
  v
query-api (FastAPI)

Parallel embedding flow (already soft-failure hardened):
UI -> /api/embed -> EMBED_API_URL -> embed-server
```

### Recommended Project Structure (for Phase 4 changes)
```
web-app/
├── app/
│   ├── page.tsx                      # Badge + per-tab inline panels
│   └── api/
│       ├── query/[...path]/route.ts  # Actionable 503/504 shaping
│       └── embed/route.ts            # Existing “actionable 503/504” pattern
└── lib/
    ├── motherduck.ts                 # Export mode resolution helper; typed errors
    └── embedFailure.ts               # Existing “soft failure” classifier
```

### Pattern 1: “Proxy shapes actionable upstream errors”
**What:** Route handler catches upstream connectivity/timeouts and returns a stable JSON error envelope with a helpful message and fix steps.  
**When to use:** Any upstream dependency configured by env vars (e.g., `QUERY_API_URL`) where raw fetch errors are not actionable.  
**Example source:** Existing `/api/embed` handler returns actionable 503/504 for connection/timeout failures [VERIFIED: codebase: `web-app/app/api/embed/route.ts`].

### Pattern 2: “Soft-failure vs hard-failure UX”
**What:** Degrade gracefully for non-critical dependencies (embedding server) while keeping app usable; but show **tab-scoped**, actionable errors for required dependencies (query-api).  
**When to use:** Semantic/Hidden already use a soft-failure warning for embed-server; extend the same principle to ensure Query API errors don’t block unrelated tabs.  
**Example source:** `classifyEmbedFailure()` + `warning` banner behavior in `page.tsx` [VERIFIED: codebase].

### Anti-Patterns to Avoid
- **Global “error banner for everything”:** Today `page.tsx` has a single `error` banner that can make the whole UI feel broken; Phase 4 requires per-tab inline error panels for Query API failures [VERIFIED: codebase + CONTEXT decisions].
- **Relying on token-missing errors to imply “local mode”:** Mode should be explicitly indicated; token errors should not appear when local mode resolves true (UX-01) [VERIFIED: CONTEXT decisions + codebase].

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Detecting embed-server “starting/offline” | Custom scattered heuristics in multiple UI handlers | `classifyEmbedFailure()` pattern | Keeps soft-failure policy centralized and testable [VERIFIED: codebase]. |
| Query API actionable errors | String-matching random `fetch` errors in the UI | Proxy-side shaping in `/api/query/*` + typed error mapping in `fetchQueryApi()` | Proxy knows `QUERY_API_URL` and can return stable status codes/messages; UI can render consistent panels [VERIFIED: codebase]. |

## Common Pitfalls

### Pitfall 1: Fetch rejects bypass `res.ok` logic
**What goes wrong:** When `query-api` is down, `fetch(targetUrl, init)` in the proxy route throws before you get a response, so current code returns a 500 and/or an unhelpful client error (“Failed to fetch”). [VERIFIED: codebase: `web-app/app/api/query/[...path]/route.ts` has no try/catch]  
**How to avoid:** Wrap upstream fetch with try/catch and return a 503 with actionable remediation steps; optionally add an abort timeout similar to `/api/embed` for long hangs. [VERIFIED: codebase]

### Pitfall 2: Mode logic duplication
**What goes wrong:** UI badge, banner suppression, and backend choice drift if multiple files implement “local vs MotherDuck” checks inconsistently. [VERIFIED: codebase: mode logic currently private to `motherduck.ts`]  
**How to avoid:** Export a single helper (e.g., `resolveBackendMode()` returning `{ mode: "local"|"motherduck", reason }`) from `web-app/lib/motherduck.ts` and consume it in `page.tsx`. [ASSUMED: implementation approach; recommended based on current structure]

### Pitfall 3: Inline panel accidentally blocks the whole app
**What goes wrong:** If tab errors still set the global `error` state, the user sees two competing error UIs and may assume the entire app is broken. [VERIFIED: codebase]  
**How to avoid:** Track `tabErrors: { browse?: string; semantic?: string; hidden?: string }` and only use global banner for cross-cutting issues (or keep global banner for non-Query API failures). [ASSUMED: exact state shape; consistent with D-04]

## Code Examples (from this repo)

### Example: Embed route produces actionable 503/504
Source: `web-app/app/api/embed/route.ts` [VERIFIED: codebase]

Key behavior to mirror for Query API:
- Connection errors (“ECONNREFUSED”, “fetch failed”, “Failed to fetch”) -> 503 with fix instructions.
- Abort timeout -> 504 with clear message.

### Example: Backend selection contract
Source: `web-app/lib/motherduck.ts` [VERIFIED: codebase]

- `NEXT_PUBLIC_BACKEND_MODE` in `{auto|local|motherduck}`
- MotherDuck is used only when mode requires it and token is present.
- Local mode uses Query API via `/api/query/*`.

## State of the Art (in this repo)

| Area | Current | Desired (Phase 4) | Impact |
|------|---------|-------------------|--------|
| Local mode UX | Implicit (no explicit UI indicator) | Always-visible “Local mode” badge | Reduces confusion; avoids irrelevant token messaging [VERIFIED: CONTEXT decisions]. |
| Query API failures | Generic errors; likely global banner | Tab-scoped inline panels + concrete fix steps | App remains usable; remediation is obvious [VERIFIED: CONTEXT decisions + codebase]. |
| Docs | `web-app/README.md` is MotherDuck/cloud oriented | Local compose-first docs + explicit mode selection guidance | Onboarding becomes reliable and consistent with v1.1 local-first goal [VERIFIED: codebase + requirements]. |

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | Export a single helper like `resolveBackendMode()` from `web-app/lib/motherduck.ts` and use it in `page.tsx` | Common Pitfalls | Low: alternative is duplicating the logic; but risk of drift increases. |
| A2 | Use a per-tab error state object to implement inline panels without global banner | Common Pitfalls | Low: any equivalent UI state approach is acceptable if it meets D-04. |

## Open Questions (RESOLVED)

1. **Should Query API proxy add an explicit timeout (abort) like `/api/embed`?**
   - **RESOLVED:** Yes — add an `AbortController` timeout in `web-app/app/api/query/[...path]/route.ts` for UX-02 reliability.
   - **Decision:** Use **15 seconds** as the initial timeout. On abort, return **HTTP 504** with a JSON `{ error: ... }` message that instructs local users to verify `docker compose up` and confirm `QUERY_API_URL` wiring.
   - **Rationale:** Mirrors the embed proxy’s existing 504-on-timeout UX and avoids “hung tab” behavior when `query-api` is slow/unreachable. This is safe because normal local queries should complete quickly; long-running queries can be revisited later if needed.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Docker | Local compose flow + troubleshooting docs | ✓ | 28.4.0 | — |
| Docker Compose | `docker compose up` success criteria + docs | ✓ | v2.39.4 | — |
| Node.js | web-app dev/build/lint | ✓ | v25.6.1 | — |
| npm | web-app deps/scripts | ✓ | 11.9.0 | — |
| Python | query-api + embed-server | ✓ | 3.14.3 | Use repo toolchain (uv) [ASSUMED: uv available; not checked here] |

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | `pytest` for `query-api` tests; Node built-in test runner for `web-app/lib/embedFailure.test.ts` [VERIFIED: codebase] |
| Config file | none detected (no `pytest.ini` in repo root) [VERIFIED: codebase scan] |
| Quick run command | `pytest -q query-api/tests/test_browse_endpoints.py -q` (or `pytest -q query-api/tests -q`) [ASSUMED: pytest available in env] |
| Full suite command | `pytest -q` (repo) + `cd web-app && npm run lint && npm run typecheck` [VERIFIED: package.json scripts + README CI section] |

### Phase Requirements → Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| UX-01 | “Local mode” badge visible; suppress token banner in local | e2e/manual | — (manual UI verification) | ✅ (manual) |
| UX-02 | Query API down/misconfigured shows per-tab actionable panel | e2e/manual + unit (route) | Manual + add unit tests for `/api/query/*` route error shaping | ❌ (route tests) |
| DOC-01 | Docs explain compose + mode selection | docs review | — | ✅ (docs files exist) |

### Wave 0 Gaps
- [ ] Add a minimal test strategy for the Next.js proxy route behavior (at least unit-level for the helper that maps upstream failures to `{status, message, hints}`), OR explicitly document that UX-02 is verified manually via “stop query-api container” procedure. [ASSUMED]

## Security Domain

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|--------------|---------|------------------|
| V5 Input Validation | yes | Route handlers validate request bodies (already done for `/api/embed`) [VERIFIED: codebase] |
| V8 Error Handling and Logging | yes | Avoid leaking secrets in error messages; keep messages actionable but not sensitive (e.g., safe to show `QUERY_API_URL` in local docs/UI) [ASSUMED: risk assessment] |

### Known Threat Patterns for this stack

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Error message leakage | Information Disclosure | Don’t log request bodies; don’t include tokens in error payloads (copy `/api/embed` pattern) [VERIFIED: codebase + ASSUMED extension]. |

## Sources

### Primary (HIGH confidence)
- `web-app/app/page.tsx` — current banner rendering + tab structure [VERIFIED: codebase]
- `web-app/lib/motherduck.ts` — mode resolution contract + Query API fetch wrapper [VERIFIED: codebase]
- `web-app/app/api/query/[...path]/route.ts` — current proxy (no connection-error shaping yet) [VERIFIED: codebase]
- `web-app/app/api/embed/route.ts` — existing actionable 503/504 pattern [VERIFIED: codebase]
- `docker-compose.yml` — local wiring for `QUERY_API_URL` + `EMBED_API_URL` [VERIFIED: codebase]
- `.planning/phases/04-ux-hardening-docs/04-CONTEXT.md` — locked decisions for UX-01/UX-02/DOC-01 [VERIFIED: codebase]
- `.planning/REQUIREMENTS.md` — requirement statements [VERIFIED: codebase]

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — extracted from `web-app/package.json` [VERIFIED: codebase]
- Architecture: HIGH — extracted from Next.js route handlers + client usage [VERIFIED: codebase]
- Pitfalls: MEDIUM — derived from current code paths; exact failure strings vary by runtime [VERIFIED: codebase + ASSUMED]

**Research date:** 2026-04-27  
**Valid until:** 2026-05-27

