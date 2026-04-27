---
phase: 01-foundation-hardening-devex-contract-safety
verified: 2026-04-22T11:18:17Z
status: passed
score: 4/4 must-haves verified
overrides_applied: 0
---

# Phase 1: Foundation hardening (devex + contract safety) Verification Report

**Phase Goal:** Make the project easier to run reliably and reduce schema/contract drift risk between Python ingestion and the web app.
**Verified:** 2026-04-22T11:18:17Z
**Status:** passed
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---:|---|---|---|
| 1 | Scripts/CLIs are installable and no longer rely on `sys.path` mutation | ✓ VERIFIED | `pyproject.toml` defines `second-brain-ingest` / `second-brain-query` console scripts; repo-wide `sys.path.insert` not found. `python3 -m src.cli.ingest --help` and `python3 -m src.cli.query --help` both exit 0. |
| 2 | Contract check exists and fails fast on embedding dimension drift | ✓ VERIFIED | `scripts/contract_check.py` exists and detects `FLOAT[N]` literals; `python3 scripts/contract_check.py --web-file web-app/lib/motherduck.ts --dim 1024` exits 0 with `OK: embedding_dim=1024...`. |
| 3 | Web-facing embedding endpoints validate input and avoid leaking secrets | ✓ VERIFIED | Next.js route validates JSON + non-empty + max length (8k), returns 4xx/413, sets upstream timeout; logs only `"Embedding error"` without request body. FastAPI uses Pydantic `Field(min_length=1, max_length=MAX_TEXT_CHARS)` plus `Content-Length` gate; CORS is allow-list (not `*`). |
| 4 | Minimal CI-grade commands exist for Python + web and are documented | ✓ VERIFIED | `README.md` contains `## CI checks` with `ruff check`, `compileall`, contract check, and `npm run lint/typecheck`. `.github/workflows/ci.yml` runs these checks on push/PR. |

**Score:** 4/4 truths verified

### Required Artifacts

| Artifact | Expected | Status | Details |
|---|---|---|---|
| `pyproject.toml` | Console scripts + ruff config | ✓ VERIFIED | `[project.scripts]` includes `second-brain-ingest` / `second-brain-query`; `[tool.ruff]` present. |
| `src/cli/ingest.py` | Importable CLI entrypoint with lightweight `--help` | ✓ VERIFIED | `build_parser()` avoids heavy deps; heavy imports happen after arg parse. `python3 -m src.cli.ingest --help` exits 0. |
| `src/cli/query.py` | Importable CLI entrypoint with safe query primitives | ✓ VERIFIED | `--help` works; `execute_sql()` blocks non-`SELECT` and forbidden SQL keywords; reads `metadata.embedding_dim` for cast dimension. |
| `scripts/ingest.py` / `scripts/query.py` | Wrapper scripts without `sys.path` hacks | ✓ VERIFIED | Import `src.cli.*` and `sys.exit(_main())`; no `sys.path.insert`. |
| `src/database/schema.py` | Canonical schema init writes `metadata.embedding_dim` | ✓ VERIFIED | Creates `metadata` table and writes `('embedding_dim', ?)` during `init_database()`. |
| `scripts/contract_check.py` | Runnable contract check script | ✓ VERIFIED | Rejects `FLOAT[1024]` literal specifically; validates any other `FLOAT[N]` literals match DB/`--dim`. |
| `web-app/lib/motherduck.ts` | Web query layer derives embedding cast dimension from DB metadata | ✓ VERIFIED | Queries `SELECT value FROM metadata WHERE key = 'embedding_dim'` and constructs `::FLOAT[${dim}]`; no `FLOAT[1024]` literal present. |
| `web-app/app/api/embed/route.ts` | Input validation + bounded upstream call | ✓ VERIFIED | Validates JSON + non-empty + max length; sets abort timeout; returns typed error codes without echoing request body. |
| `api/embed_server.py` | Input validation + DoS mitigation | ✓ VERIFIED | Pydantic validation (`min_length=1`, `max_length`), `Content-Length` size gate, and CORS allow-list. |
| `.github/workflows/ci.yml` | Deterministic CI checks for Python + web | ✓ VERIFIED | Runs `ruff check`, `compileall`, contract check; runs `npm run lint` and `npm run typecheck`. |
| `README.md` | CI checks documented | ✓ VERIFIED | Includes `## CI checks` with exact commands, including contract check. |
| `web-app/package.json` | `lint` + `typecheck` scripts | ✓ VERIFIED | `scripts.lint` and `scripts.typecheck` present. |

### Key Link Verification

| From | To | Via | Status | Details |
|---|---|---|---|---|
| `src/database/schema.py` | DuckDB `metadata.embedding_dim` | `INSERT OR REPLACE INTO metadata ... ('embedding_dim', ?)` | ✓ WIRED | Ingestion calls `init_database()`, which writes `embedding_dim` into `metadata`. |
| `web-app/lib/motherduck.ts` | DuckDB `metadata.embedding_dim` | `SELECT value FROM metadata WHERE key = 'embedding_dim'` | ✓ WIRED | Web derives `dim` at runtime and uses it in `::FLOAT[${dim}]` casts. |
| `scripts/contract_check.py` | `web-app/lib/motherduck.ts` | Regex scan for `FLOAT[N]` literals | ✓ WIRED | Prevents accidental reintroduction of hardcoded literal dimensions and flags mismatches. |
| Next.js `/api/embed` | FastAPI `/embed` | `fetch(EMBED_API_URL)` with timeout | ✓ WIRED | `route.ts` makes bounded POST and returns embedding JSON, with deterministic error mapping (503/504/500). |

### Data-Flow Trace (Level 4)

| Artifact | Data Variable | Source | Produces Real Data | Status |
|---|---|---|---|---|
| `web-app/lib/motherduck.ts` | `dim` | MotherDuck query: `metadata.embedding_dim` | Yes (or explicit fallback) | ✓ FLOWING (fallback to 1024 if missing) |
| `src/cli/query.py` | `self.embedding_dim` | DuckDB query: `metadata.embedding_dim` | Yes (or explicit fallback) | ✓ FLOWING (fallback to 384 for legacy DBs) |

### Behavioral Spot-Checks

All checks are read-only / no servers started.

| Behavior | Command | Result | Status |
|---|---|---|---|
| Python syntax sanity | `python3 -m compileall src scripts api` | exit 0 | ✓ PASS |
| CLI help path is lightweight and importable | `python3 -m src.cli.ingest --help` / `python3 -m src.cli.query --help` | exit 0 | ✓ PASS |
| Contract check runnable | `python3 scripts/contract_check.py --web-file web-app/lib/motherduck.ts --dim 1024` | prints OK; exit 0 | ✓ PASS |

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|---|---|---|---|---|
| REQ-001 | `01-01-PLAN.md` | Reproducible local development | ✓ SATISFIED | `Makefile` provides canonical commands; installable CLIs exist via `pyproject.toml` scripts; README documents setup and usage. |
| REQ-002 | `01-01-PLAN.md` | Stable DuckDB schema contract | ✓ SATISFIED | `metadata.embedding_dim` written by schema init; web derives dim from metadata; contract check prevents literal drift. |
| REQ-003 | `01-01-PLAN.md` | Security baseline for web-facing surfaces | ✓ SATISFIED | Next.js route validates input and avoids logging body; FastAPI validates input and caps request size; CORS not wildcard. |
| REQ-005 | `01-01-PLAN.md` | Minimal CI-quality hygiene | ✓ SATISFIED | GitHub Actions runs Python + web checks; README documents `## CI checks`; ruff + TS `lint/typecheck` scripts exist. |

### Anti-Patterns Found

No blocker anti-patterns found in phase key files. Notable items:

| File | Line | Pattern | Severity | Impact |
|---|---:|---|---|---|
| `web-app/app/api/embed/route.ts` | 66 | `console.error("Embedding error")` | ℹ️ Info | Minimal error log (does not include request body/secrets). |
| `web-app/app/page.tsx` | (various) | `placeholder="..."` | ℹ️ Info | UI placeholder text only (not implementation stub). |

### Human Verification Required

None. (All phase must-haves are verifiable via repository artifacts and the spot-check commands above.)

---

_Verified: 2026-04-22T11:18:17Z_
_Verifier: Claude (gsd-verifier)_
