---
phase: 02-local-mode-data-access-browse-graph
reviewed: 2026-04-23T00:00:00Z
depth: standard
files_reviewed: 5
files_reviewed_list:
  - web-app/lib/motherduck.ts
  - web-app/.env.local.example
  - query-api/query_api/main.py
  - query-api/tests/conftest.py
  - query-api/tests/test_browse_endpoints.py
findings:
  critical: 1
  warning: 3
  info: 2
  total: 6
status: issues_found
---

# Phase 02: Code Review Report

**Reviewed:** 2026-04-23T00:00:00Z  
**Depth:** standard  
**Files Reviewed:** 5  
**Status:** issues_found

## Summary

Reviewed the Next.js MotherDuck client integration, sample env config, the FastAPI/DuckDB query service, and the browse/graph endpoint tests. The biggest concern is **credential exposure risk** from using a `NEXT_PUBLIC_*` token for MotherDuck access. There are also a few maintainability/correctness risks around SQL string interpolation and global connection reuse.

## Critical Issues

### CR-01: MotherDuck token is configured as a public (browser-exposed) secret

**File:** `web-app/.env.local.example:7-10` and `web-app/lib/motherduck.ts:52, 59, 96-103, 106-108`  
**Issue:** The code reads `process.env.NEXT_PUBLIC_MOTHERDUCK_TOKEN`, and the example config instructs setting it. In Next.js, `NEXT_PUBLIC_*` variables are embedded into client bundles and are **not secrets**. A MotherDuck token is effectively a database credential; exposing it enables unauthorized DB access if the app is deployed or shared.
**Fix:**
- Move the token to a **server-only** environment variable (e.g. `MOTHERDUCK_TOKEN` without `NEXT_PUBLIC_`).
- Ensure all MotherDuck queries run **server-side only** (e.g. in Next.js Route Handlers `/app/api/*` or a dedicated backend), and keep the browser talking only to your own API.

Example direction (high level):
- `web-app/.env.local.example`: replace `NEXT_PUBLIC_MOTHERDUCK_TOKEN` with `MOTHERDUCK_TOKEN`
- `web-app/lib/motherduck.ts`: stop importing `@motherduck/wasm-client` in client code; instead call your `/api/query/*` (or a new `/api/motherduck/*`) route that uses the server-only token.

## Warnings

### WR-01: SQL string interpolation is used for user-controlled text (fragile escaping)

**File:** `web-app/lib/motherduck.ts:130-132, 171-187, 191-206, 209-224, 226-276, 279-323, 377-433`  
**Issue:** Several queries interpolate strings like `slug` and `query` after applying `escapeSqlLiteral()`. While doubling quotes reduces obvious injection, it’s still easy to get subtle escaping bugs and it makes future modifications riskier (especially around `ILIKE '%...%'`, array/list literals, and complex CTEs).
**Fix:**
- Prefer **parameterized queries** (`?` placeholders / bound parameters) if the MotherDuck WASM client supports them.
- If parameter binding is not supported, centralize SQL construction and enforce strict allow-lists for identifiers, and treat all user input as parameters (never as SQL text).

### WR-02: Global singleton DB connection in a Next.js environment can leak across requests / runtimes

**File:** `web-app/lib/motherduck.ts:38-41, 92-114`  
**Issue:** `connection` is a module-level singleton. In Next.js, module singletons can be shared across concurrent requests in server runtimes, and can behave unexpectedly with hot reload, edge/runtime differences, or multi-tenant deployments. It also makes lifecycle handling (close/reconnect) hard.
**Fix:**
- If you keep a connection, scope it **server-side** and manage lifecycle explicitly (pooling or per-request).
- If this must remain client-side for local-only usage, ensure it’s never imported into server bundles (split files or enforce `use client` boundaries and/or dynamic imports that are client-only).

### WR-03: Query API vss extension installation is swallowed silently

**File:** `query-api/query_api/main.py:24-30`  
**Issue:** `_connect_readonly()` attempts `INSTALL vss; LOAD vss;` and swallows all exceptions. If the extension becomes required for some routes, failures will degrade into confusing runtime errors later (or silently change behavior).
**Fix:**
- Narrow the exception handling (catch expected DuckDB extension errors only).
- Emit a warning log when installation/loading fails, and/or gate vector endpoints with a clear 503/500 if the extension is unavailable.

## Info

### IN-01: Use of `any` types disables type safety at the DB boundary

**File:** `web-app/lib/motherduck.ts:33-36`  
**Issue:** `MDConnectionType` / `MDConnectionClass` are `any`, which makes it easier to accidentally mis-handle result shapes and introduces runtime-only failures.
**Fix:** Define minimal interfaces for what you use (`create`, `evaluateQuery`, result `data.toRows()`), or import proper types if available from `@motherduck/wasm-client`.

### IN-02: Tests are smoke-level only for graph endpoints

**File:** `query-api/tests/test_browse_endpoints.py:36-50`  
**Issue:** The test checks only `status_code == 200` and doesn’t validate response shape/content for the graph endpoints. This won’t catch regressions like missing fields (`path`, `depth`) or incorrect filtering.
**Fix:** Add a few assertions per endpoint (non-empty list, expected keys/types, and at least one known relationship from the seeded fixture).

---

_Reviewed: 2026-04-23T00:00:00Z_  
_Reviewer: Claude (gsd-code-reviewer)_  
_Depth: standard_

