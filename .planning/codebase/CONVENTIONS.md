# Coding Conventions

**Analysis Date:** Wednesday Apr 22, 2026

## Naming Patterns

**Files:**
- Python modules use `snake_case.py` (examples: `src/database/ingestion.py`, `src/parsers/markdown_parser.py`, `api/embed_server.py`).
- Scripts are entrypoints under `scripts/` (examples: `scripts/ingest.py`, `scripts/query.py`).

**Functions:**
- `snake_case` for functions/methods (examples: `src/parsers/markdown_parser.py` `extract_frontmatter`, `parse_note`; `src/database/schema.py` `init_database`).

**Variables:**
- `snake_case` locals/attrs; constants are `UPPER_SNAKE_CASE` (examples: `src/database/schema.py` `MODEL_CONFIGS`, `DEFAULT_MODEL`).

**Types:**
- Type hints are present but not consistently enforced; code mixes `typing.List`/`typing.Dict` with built-in generics (examples: `src/embeddings/embedder.py` uses `List[...]` while `api/embed_server.py` uses `list[float]`).

## Code Style

**Formatting:**
- Not detected as enforced by config. No `ruff.toml`, `pyproject.toml` tool sections (e.g. `[tool.ruff]`), `black` config, `.editorconfig`, `setup.cfg`, or `tox.ini` detected in repo root (`pyproject.toml` only contains project metadata and a `tool.uv.index` block).

**Linting:**
- Not detected for Python (no `ruff/flake8/pylint` configs found).
- Frontend linting uses ESLint 9 via `web-app/eslint.config.mjs`, extending Next.js presets:
  - `web-app/eslint.config.mjs`
  - `web-app/package.json` script `"lint": "eslint"`

## Import Organization

**Order:**
- Python files generally follow: stdlib → third-party → local imports, but not strictly consistent (examples: `src/embeddings/embedder.py`, `src/database/ingestion.py`).

**Path Aliases:**
- Frontend TypeScript path alias `@/*` is configured in `web-app/tsconfig.json`:
  - `"paths": { "@/*": ["./*"] }`

## Error Handling

**Patterns:**
- CLI-style scripts prefer `print()` + `sys.exit(1)` for user-facing errors (example: `scripts/ingest.py` validates vault path and exits).
- Backend code sometimes uses broad exception handling with fallback defaults (example: `scripts/query.py` wraps metadata reads in `try/except Exception` and falls back to default model/dimension).
- FastAPI server converts unexpected exceptions to HTTP 500 with `HTTPException`, but logs via `print()` (example: `api/embed_server.py`).
- Domain exceptions are not centralized (no custom exception hierarchy detected).

## Logging

**Framework:** `print()` (Python) and framework defaults (Next.js).

**Patterns:**
- Python uses `print()` for lifecycle and progress messages (examples: `src/database/schema.py`, `src/database/ingestion.py`, `api/embed_server.py`, `scripts/query.py`).
- Progress bars use `tqdm` (examples: `src/database/ingestion.py`, `src/embeddings/embedder.py`).
- No `logging` module configuration detected.

## Comments

**When to Comment:**
- Modules and public functions/classes tend to have docstrings describing intent and usage (examples: `scripts/ingest.py`, `scripts/query.py`, `src/parsers/markdown_parser.py`).

**JSDoc/TSDoc:**
- Not detected as a required pattern. TypeScript relies on types and Next.js conventions (configs: `web-app/tsconfig.json`, `web-app/eslint.config.mjs`).

## Function Design

**Size:**
- Several functions are large and multi-responsibility in scripts and ingestion pipeline (notably `scripts/query.py` and `src/database/ingestion.py`), suggesting “script-first” ergonomics over strict SRP.

**Parameters:**
- Defaults are common for CLI UX and batch processing (examples: `scripts/ingest.py` flags; `src/database/ingestion.py` `batch_size`, `embedding_batch_size`).

**Return Values:**
- Data structures are returned as `dict`/`list[dict]` for convenience in scripts (example: `scripts/query.py` methods return `List[dict]`).

## Module Design

**Exports:**
- Python package structure under `src/` uses package `__init__.py` files (examples: `src/__init__.py`, `src/database/__init__.py`), but does not expose a formal public API boundary.

**Barrel Files:**
- Not applicable for Python; for web app, module boundaries follow Next.js conventions (see `web-app/README.md` for high-level architecture).

## Configuration & Environment

**Python dependency management:**
- `pyproject.toml` uses PEP 621 `[project]` metadata; dependency locking managed by `uv.lock`.
- Tooling suggests `uv` usage in `Makefile` (`uv run ...`) and docs (`README.md` uses `uv sync`).

**Runtime version:**
- Python version is pinned to 3.13 (`.python-version`, `pyproject.toml` `requires-python = ">=3.13"`, `uv.lock` `requires-python = ">=3.13"`).
- Note: `api/Dockerfile` uses `python:3.11-slim`, which diverges from repo Python pin.

**Environment variables:**
- `.env` is loaded by `Makefile` if present; variables used include `VAULT_PATH`, `DB_PATH`, `MODEL` (see `Makefile` and `README.md`).
- Web app uses `.env.local` pattern and requires `NEXT_PUBLIC_MOTHERDUCK_TOKEN` and `EMBED_API_URL` (documented in `web-app/README.md`; values not committed).

## How to run (developer workflows)

**Python (repo root):**
- Install/sync deps: `uv sync` (documented in `README.md`)
- Ingest vault: `make ingest` (runs `uv run python scripts/ingest.py "$(VAULT_PATH)" --model "$(MODEL)"`; see `Makefile`)
- Run query commands: `uv run python scripts/query.py <command> ...` (see `README.md`, `Makefile`)
- Start embedding server locally: `make embed-server` (FastAPI/uvicorn; see `Makefile`)

**Web app (`web-app/`):**
- Install deps: `make web-install` (or `cd web-app && npm install`; see `Makefile`)
- Dev server: `make web-dev` (or `cd web-app && npm run dev`; see `Makefile`, `web-app/package.json`)
- Lint: `make web-lint` (or `cd web-app && npm run lint`; see `Makefile`, `web-app/package.json`)

## Gaps / Risks (quality)

- No automated Python lint/format/type-check configuration detected (no ruff/black/mypy/pyright configs in repo root).
- Logging is primarily `print()`; structured logging and log levels are not configured.
- Python runtime pin (3.13) diverges from API Docker image base (3.11); this can hide incompatibilities.
- Scripts modify `sys.path` for imports (`scripts/ingest.py`, `scripts/query.py`), which can complicate packaging and testing.

---

*Convention analysis: Wednesday Apr 22, 2026*
