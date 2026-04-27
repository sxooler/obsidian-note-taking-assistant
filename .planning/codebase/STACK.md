# Technology Stack

**Analysis Date:** 2026-04-22

## Languages

**Primary:**
- **Python** (declared `>=3.13`): ingestion + query CLI, local-first DuckDB workflow  
  - Evidence: `pyproject.toml`, `.python-version`, `scripts/ingest.py`, `scripts/query.py`, `src/`
- **TypeScript**: Next.js web UI + API route proxying to embedding server  
  - Evidence: `web-app/package.json`, `web-app/tsconfig.json`, `web-app/app/`

**Secondary:**
- **SQL (DuckDB dialect)**: reusable query snippets  
  - Evidence: `queries/*.sql`

## Runtime

**Python:**
- Version pin: `3.13` via `.python-version`
- Dependency manager / runner: **uv**  
  - Evidence: `uv.lock`, `README.md` (mentions `uv sync`), `Makefile` (uses `uv run ...`)

**Node.js:**
- Package manager: **npm**  
  - Evidence: `web-app/package-lock.json`, `Makefile` targets `web-install`, `web-dev`, `web-build`, `web-start`

## Frameworks & Major Libraries

**Backend / CLI (Python):**
- **DuckDB** (local file DB + SQL engine)  
  - Evidence: `pyproject.toml` (dependency), `src/database/schema.py`, `src/database/ingestion.py`, `scripts/query.py`
- **DuckDB VSS extension** (vector similarity search + HNSW index)  
  - Evidence: `src/database/schema.py` (`INSTALL vss;`, `LOAD vss;`, HNSW index creation), `scripts/query.py` (`LOAD vss;`)
- **sentence-transformers** (embeddings; default and BGE models)  
  - Evidence: `pyproject.toml`, `src/embeddings/embedder.py`, `scripts/query.py`
- **FastAPI + Uvicorn** (optional embedding service)  
  - Evidence: `api/requirements.txt`, `api/embed_server.py`, `api/Dockerfile`
- **Pydantic** (request/response models for FastAPI)  
  - Evidence: `api/requirements.txt`, `api/embed_server.py`
- Common data utilities: **numpy**, **pandas**, **pyyaml**, **tqdm**, **tabulate**  
  - Evidence: `pyproject.toml`, `src/embeddings/embedder.py`, `src/database/ingestion.py`

**Frontend (Next.js / React):**
- **Next.js 16.1.5** (App Router)  
  - Evidence: `web-app/package.json`, `web-app/app/`
- **React 19.2.3**  
  - Evidence: `web-app/package.json`
- **MotherDuck WASM client** (`@motherduck/wasm-client`)  
  - Evidence: `web-app/package.json`, `web-app/lib/motherduck.ts`
- Styling: **Tailwind CSS v4** via PostCSS plugin  
  - Evidence: `web-app/package.json` (devDependencies), `web-app/postcss.config.mjs`

## Tooling (Lint/Format/Typecheck)

**TypeScript:**
- Typechecking: `typescript` with `strict: true`  
  - Evidence: `web-app/tsconfig.json`
- Linting: **ESLint v9** + `eslint-config-next`  
  - Evidence: `web-app/package.json`, `web-app/eslint.config.mjs`

**Python:**
- Lint/format tooling: **Not detected** (no `ruff.toml`, `pyproject` tool config, `mypy.ini`, `pytest.ini`, `tox.ini` found at repo root)  
  - Evidence: root file inventory + `pyproject.toml` contents

## Packaging / Build

**Python packaging:**
- PEP 621-style project metadata in `pyproject.toml` (no build backend explicitly configured in-file)  
  - Evidence: `pyproject.toml`
- Custom Python package index configured for uv  
  - Evidence: `pyproject.toml` (`[[tool.uv.index]] ... nexus.ampx.cloud ...`)

**Embedding server containerization:**
- Dockerfile-based build (Railway) with pre-download of BGE-M3 model during image build  
  - Evidence: `api/Dockerfile`, `api/railway.json`

**Web app build:**
- Next.js build/start scripts (`next dev|build|start`)  
  - Evidence: `web-app/package.json`
- Deployment command hints: Vercel CLI (`npx vercel`)  
  - Evidence: `Makefile` targets `web-deploy`, `web-redeploy-prod`

## Local Dev / Ops Commands

- CLI ingestion: `make ingest`  
  - Evidence: `Makefile`
- Query CLI: `uv run python scripts/query.py ...`  
  - Evidence: `README.md`, `Makefile`
- Start embedding server (local): `make embed-server` (Uvicorn on port 8001)  
  - Evidence: `Makefile`
- Web app: `make web-dev` / `make web-build` / `make web-start` / `make web-lint`  
  - Evidence: `Makefile`

## Open questions

- **Python version alignment**: `pyproject.toml` + `.python-version` indicate Python 3.13, but the deploy Docker image is `python:3.11-slim` (`api/Dockerfile`) and `README.md` states “Python 3.11+”. Assumption: local development targets 3.13, deployment targets 3.11 for hosting compatibility.
- **Private PyPI index requirement**: uv is configured to use `https://nexus.ampx.cloud/...` (`pyproject.toml`). Assumption: contributors outside that network may need an alternative index configuration to install dependencies.
- **`@huggingface/inference` usage**: present in `web-app/package.json`, but the web app path shown uses a self-hosted embed proxy (`web-app/app/api/embed/route.ts`). Assumption: Hugging Face inference is optional/legacy or used in earlier iterations.

---

*Stack analysis: 2026-04-22*
