---
phase: 01-foundation-hardening-devex-contract-safety
reviewed: 2026-04-22T00:00:00Z
depth: standard
files_reviewed: 11
files_reviewed_list:
  - pyproject.toml
  - scripts/ingest.py
  - scripts/query.py
  - scripts/contract_check.py
  - src/cli/ingest.py
  - src/cli/query.py
  - web-app/lib/motherduck.ts
  - web-app/app/api/embed/route.ts
  - api/embed_server.py
  - .github/workflows/ci.yml
  - .planning/phases/01-foundation-hardening-devex-contract-safety/01-01-PLAN.md
findings:
  critical: 1
  warning: 4
  info: 4
  total: 9
status: needs_fixes
---

# Phase 01: Code Review Report

**Reviewed:** 2026-04-22  
**Depth:** standard  
**Files Reviewed:** 11  
**Status:** needs_fixes  

## Summary

The phase delivers meaningful devex and safety improvements (installable CLIs, a contract check, basic payload limits, CI). The main correctness/security gap is **dynamic SQL construction with user-controlled strings** in both the Python CLI and the Next.js MotherDuck query layer, plus an `execute_sql` guard that can be bypassed.

## Critical Issues

### CR-01: `execute_sql` “SELECT/WITH only” guard can be bypassed (non-read-only SQL)

**File:** `src/cli/query.py:248-257`  
**Issue:** The guard permits queries starting with `WITH`, but DuckDB (and SQL generally) allows `WITH` to precede non-SELECT statements. This can allow destructive statements to slip through (e.g., `WITH x AS (...) DELETE ...`).  
**Fix:** Enforce **single-statement** queries and a conservative allowlist. At minimum:
- Reject any query containing `;` (multi-statement).
- Require the final statement keyword to be `SELECT` (or `WITH ... SELECT`), and reject any occurrence of `INSERT|UPDATE|DELETE|CREATE|DROP|ALTER|ATTACH|DETACH|COPY|CALL|EXPORT|IMPORT` (case-insensitive) outside of strings/comments.
- Prefer executing through a prepared/parameterized path (if feasible) or remove this command in favor of explicit, typed subcommands.

## Warnings

### WR-01: SQL injection risk via unescaped `tags` interpolation

**File:** `src/cli/query.py:62-67`  
**Issue:** `tags` are interpolated into SQL as `list_contains(n.tags, '{t}')` without escaping. A tag containing `'` can break out of the string literal and alter the query.  
**Fix:** Escape single quotes in each tag (like the slug handling in other functions) or use a parameterized approach. If DuckDB’s Python API supports list parameters here, pass tags as parameters rather than string-building.

### WR-02: SQL injection risk via `seed_slug` interpolation

**File:** `src/cli/query.py:124-155` and `194-246`  
**Issue:** `seed_slug` is passed as `$2` in some places (good), but other queries still build SQL with string interpolation for slugs in multiple commands (e.g. `graph_boosted_search` uses `$2`, but the overall codebase pattern is mixed). Risk accumulates if any future edits reintroduce unescaped slug usage.  
**Fix:** Standardize: **all user-supplied strings must be parameters**, not interpolated. Where parameters aren’t supported, escape with a single helper (e.g., `escape_sql_literal(s: str) -> str`) and use it everywhere.

### WR-03: Web SQL is built via template strings; escaping is partial and numeric params aren’t validated

**File:** `web-app/lib/motherduck.ts:98-330`  
**Issue:** Several functions construct SQL with interpolated values:
- `listNotes(limit)` uses `${limit}` without validating it is a safe integer (`web-app/lib/motherduck.ts:99-107`).
- `getConnections(hops)` uses `${hops}` without validation (`web-app/lib/motherduck.ts:152-195`).
- String escaping is done by replacing `'` → `''`, but this is fragile and scattered across functions.
Even if the UI currently controls inputs, this is a common future footgun.
**Fix:** Add **strict validation** for numeric interpolations (safe integer, min/max bounds) and centralize string-literal escaping into one helper. Prefer parameterized queries if MotherDuck’s WASM client supports them; if not, enforce strong constraints:
- `limit`: \(1 \le limit \le 200\)
- `hops`: \(1 \le hops \le 3\)
- `slug`: allowlist characters (e.g. `^[a-z0-9-_/]+$`) before using in SQL.

### WR-04: Contract check blocks only `FLOAT[1024]` hardcoding, but allows other conflicting literals unless DuckDB is available

**File:** `scripts/contract_check.py:80-112`  
**Issue:** In “no DB” mode (using `--dim`), the check can’t detect runtime-derived drift from DB metadata (expected), but it still only *special-cases* the literal `1024`. A hardcoded `FLOAT[768]` would be caught only if it appears literally (good), but the special-case makes the policy uneven and easy to misunderstand.  
**Fix:** Consider removing the `1024` special-case and relying purely on “any `FLOAT[N]` literals must match `dim`” (when `dim` is known), plus optionally add an explicit policy check that forbids *any* hardcoded `FLOAT[N]` in `web-app/lib/motherduck.ts` (stronger, simpler).

## Info

### IN-01: `pyproject.toml` includes `ruff` as an unpinned runtime dependency

**File:** `pyproject.toml:7-18`  
**Issue:** `ruff` is included under runtime `dependencies`. This is fine for dev tooling, but can bloat prod installs and create dependency resolution drift.  
**Fix:** Move `ruff` into an optional dependency group (e.g. `project.optional-dependencies.dev`) if this project distinguishes runtime vs dev.

### IN-02: `src/cli/query.py` mixes formatting, long lines, and dense logic in `SecondBrainQuery.__init__`

**File:** `src/cli/query.py:22-33`  
**Issue:** Long lines and broad `except Exception` reduce debuggability.  
**Fix:** Split metadata reads into a small helper with targeted exceptions (e.g., missing table vs conversion errors), and keep formatting consistent.

### IN-03: Next.js API route logs are intentionally minimal, but consider adding a request id

**File:** `web-app/app/api/embed/route.ts:64-91`  
**Issue:** `console.error("Embedding error")` provides little diagnostic value.  
**Fix:** Add a short request id and log only that + status class (no body), or log the upstream status code already surfaced in the error.

### IN-04: `api/embed_server.py` body size limit relies on `Content-Length` header

**File:** `api/embed_server.py:85-95`  
**Issue:** If a client omits `Content-Length`, the middleware won’t cap body size.  
**Fix:** Consider enforcing a maximum request body size via ASGI server/proxy settings or reading the body with a cap (implementation-dependent). For now, document this limitation.

---

_Reviewed: 2026-04-22_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: standard_

