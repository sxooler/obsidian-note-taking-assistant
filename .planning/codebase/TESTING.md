# Testing Patterns

**Analysis Date:** Wednesday Apr 22, 2026

## Test Framework

**Runner:**
- Not detected for Python: no `pytest.ini`, `tox.ini`, `noxfile.py`, or pytest configuration sections in `pyproject.toml` were found.
- Not detected for the frontend: no Jest/Vitest/Playwright/Cypress config files found; `web-app/package.json` contains no `test` script.

**Assertion Library:**
- Not applicable (no automated test suite detected).

**Run Commands (current “test” story):**
- The repo uses **smoke-test style query commands** wired into `Makefile` targets rather than unit/integration tests.

```bash
make test-semantic        # Runs a semantic search query (see Makefile)
make test-backlinks       # Runs backlinks query (see Makefile)
make test-connections     # Runs connections query (see Makefile)
make test-hidden          # Runs hidden connections query (see Makefile)
make test-shared-tags     # Runs shared tags query (see Makefile)
make test-graph-boosted   # Runs graph-boosted query (see Makefile)
make test-sql             # Runs a raw SQL query (see Makefile)
make test-all             # Runs all of the above (see Makefile)
```

## Test File Organization

**Location:**
- Not detected: no `tests/` directory and no `*_test.py` / `test_*.py` / `*.spec.py` / `*.test.py` patterns detected in the repository root (based on file search results).

**Naming:**
- Not applicable (no test files detected).

**Structure:**
- Not applicable (no test files detected).

## Test Structure

**Suite Organization:**
- Not applicable (no test files detected).

**Patterns (current validation approach):**
- Manual/CLI-driven validation via `scripts/query.py` and Make targets in `Makefile`.
- “Happy path + fallback” behavior exists in code but is not codified in tests (examples: `scripts/query.py` metadata fallback; `src/parsers/markdown_parser.py` YAML parse fallback).

## Mocking

**Framework:** Not applicable (no test suite detected).

## Fixtures and Factories

**Test Data:**
- Not detected as formal fixtures.
- In practice, the “fixture” is an Obsidian vault directory and a generated DuckDB file (`second_brain.duckdb` by default), driven via `scripts/ingest.py` and `Makefile` (`VAULT_PATH`, `DB_PATH`).

## Coverage

**Requirements:** None enforced.

**Coverage signals:**
- `web-app/.gitignore` ignores `/coverage`, implying coverage tooling may be expected on the frontend eventually, but no runner/config is present.

## Test Types

**Unit Tests:**
- Not detected.

**Integration Tests:**
- Not detected as automated. The closest equivalents are end-to-end flows run manually:
  - Ingest vault → run query commands against DuckDB (`scripts/ingest.py`, `scripts/query.py`, `Makefile` targets)
  - Run embedding server (`api/embed_server.py`, `Makefile` `embed-server`) and hit `/health` or `/embed`

**E2E Tests:**
- Not detected (no Playwright/Cypress configs; no `test` scripts in `web-app/package.json`).

## How to run (developer verification)

**Python ingestion + query smoke tests (repo root):**

```bash
uv sync                          # install/sync deps (README.md)
make ingest                       # builds DuckDB from VAULT_PATH (Makefile, README.md)
make test-all                     # run all query “tests” (Makefile)
make stats                        # quick DB sanity counts (Makefile)
```

**Embedding server checks:**

```bash
make embed-server                 # starts FastAPI/uvicorn on :8001 (Makefile)
# then GET http://localhost:8001/health (see api/embed_server.py)
```

**Web app lint (frontend quality gate):**

```bash
make web-install                  # npm install in web-app/ (Makefile)
make web-lint                     # eslint (Makefile, web-app/package.json, web-app/eslint.config.mjs)
```

## Gaps / Risks (testing)

- No automated test runner configuration for Python (pytest/tox/nox) and no test files detected.
- No CI workflows detected (no `.github/workflows/*`), so even basic linting/smoke tests are not enforced on PRs.
- Current Makefile “tests” depend on:
  - a real vault (`VAULT_PATH`) and a generated DB (`DB_PATH`)
  - model downloads and non-deterministic embedding results
  - external connectivity for first-time model downloads (documented in `README.md`)
- The Python version pin (3.13) vs API Docker base (3.11) can mask failures until deployment.

---

*Testing analysis: Wednesday Apr 22, 2026*
