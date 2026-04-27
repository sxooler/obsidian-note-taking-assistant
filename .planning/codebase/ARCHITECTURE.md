# Architecture

**Analysis Date:** 2026-04-22

## Pattern Overview

**Overall:** Dual-runtime system:
- **Local-first ingestion/query CLI (Python + DuckDB/VSS)** that builds a knowledge base from an Obsidian vault.
- **Browser UI (Next.js)** that queries a **MotherDuck-hosted** copy of that DuckDB database via **DuckDB WASM**.
- **Embedding microservice (FastAPI)** used by the browser app to compute query embeddings (BGE-M3) without running the model in the browser.

**Key Characteristics:**
- Local vault parsing and embedding generation happen offline in Python (`scripts/ingest.py`, `src/database/ingestion.py`).
- Query surface exists in **two places**: Python CLI (`scripts/query.py`) and browser UI (`web-app/lib/motherduck.ts` + `web-app/app/page.tsx`).
- Data model is relational with vector search and graph traversal in SQL (`src/database/schema.py`).

## Major Components & Boundaries

### Vault ingestion pipeline (Python)
- **Entrypoint:** `scripts/ingest.py`
- **Core orchestration:** `src/database/ingestion.py` (`SecondBrainIngester`)
- **Parsing:** `src/parsers/markdown_parser.py` (`parse_note`)
- **Link extraction:** `src/parsers/link_extractor.py` (`extract_wikilinks`)
- **Chunking:** `src/parsers/chunker.py` (`chunk_markdown`)
- **Embeddings:** `src/embeddings/embedder.py` (`EmbeddingGenerator`)
- **Persistence:** DuckDB schema + VSS/HNSW index in `src/database/schema.py`

**Boundary:** This pipeline owns the canonical schema and the offline “truth” derived from the Obsidian vault.

### Query CLI (Python)
- **Entrypoint:** `scripts/query.py`
- **Responsibilities:**
  - Connect to DuckDB read-only (`duckdb.connect(..., read_only=True)`)
  - Load VSS extension (`LOAD vss;`)
  - Execute query-mode SQL (semantic, backlinks, connections, hidden, shared-tags, graph-boosted, raw SQL)

**Boundary:** Read-only analytical interface; implements query semantics directly in SQL strings.

### Database schema + indexing (DuckDB)
- **Schema source of truth:** `src/database/schema.py`
- **Tables:** `notes`, `links`, `chunks`, `embeddings`, `hyperedges`, `hyperedge_members`, `metadata`
- **Vector search:** `embeddings.embedding FLOAT[{dim}]` with HNSW index (`create_hnsw_index`)
- **Graph traversal:** recursive CTEs in queries (examples in `scripts/query.py`, plus browser equivalents in `web-app/lib/motherduck.ts`)

**Boundary:** DuckDB is the shared contract for both Python and the web app; the schema (and embedding dimension) must remain consistent across runtimes.

### Embedding microservice (FastAPI)
- **Entrypoint:** `api/embed_server.py`
- **Endpoints:**
  - `POST /embed` → returns `{"embedding": [float, ...]}`
  - `GET /health`, `GET /`
- **Runtime model:**
  - Lazy global model load on first request (`get_model()` loads `SentenceTransformer("BAAI/bge-m3")`)
  - Designed for deployment as a standalone service (Railway per `api/README.md`)

**Boundary:** Provides embeddings for the browser app; does not query DuckDB directly.

### Web app (Next.js)
- **UI entrypoint:** `web-app/app/page.tsx` (client component)
- **App shell:** `web-app/app/layout.tsx`
- **Server route (backend-for-frontend):** `web-app/app/api/embed/route.ts`
  - Proxies embedding requests to external FastAPI embedding service (`process.env.EMBED_API_URL`)
- **Data access layer:** `web-app/lib/motherduck.ts`
  - Uses `@motherduck/wasm-client` to run SQL directly from the browser
  - Singleton connection + `USE obsidian_rag;` database selection
  - Implements “browse/graph” queries and semantic scoring in SQL

**Boundary:** Web app assumes a remote MotherDuck database exists and is populated with the same schema as the local DuckDB (see sync workflow in `Makefile` target `sync-motherduck`).

## Data Flow

### Flow A: Build knowledge base (local ingestion)
1. User runs ingestion (`scripts/ingest.py`, or `make ingest` in `Makefile`).
2. `SecondBrainIngester.ingest_vault()` (`src/database/ingestion.py`):
   - Scans `*.md` under vault path
   - Parses frontmatter + body (`src/parsers/markdown_parser.py`)
   - Extracts wikilinks (`src/parsers/link_extractor.py`)
   - Chunks markdown (`src/parsers/chunker.py`)
   - Generates embeddings (`src/embeddings/embedder.py`)
   - Inserts into DuckDB (`src/database/schema.py` for schema; bulk inserts in `src/database/ingestion.py`)
   - Builds HNSW index (`src/database/schema.py:create_hnsw_index`)
3. Result is a local DuckDB file (default `second_brain.duckdb`, configured via `.env` / `.env.example` and `Makefile`).

### Flow B: Publish database to MotherDuck (optional sync)
1. User runs `make sync-motherduck` (`Makefile`).
2. DuckDB attaches MotherDuck database and copies tables:
   - `ATTACH 'md:obsidian_rag' AS md;`
   - `CREATE OR REPLACE TABLE md.<table> AS SELECT * FROM <table>;`
3. Result is a MotherDuck-hosted `obsidian_rag` database with the same tables.

### Flow C: Web app semantic search (browser + embedding service)
1. User types query in UI (`web-app/app/page.tsx`).
2. UI calls Next route `POST /api/embed` (`web-app/app/api/embed/route.ts`).
3. Next route calls FastAPI embedding service (`api/embed_server.py` deployed elsewhere) to get embedding vector.
4. UI calls `semanticSearch()` (`web-app/lib/motherduck.ts`) passing query embedding.
5. DuckDB WASM executes SQL against MotherDuck data; returns ranked chunks + note metadata to UI.

### Flow D: Web app graph queries (browser only)
1. UI selects a note (`web-app/app/page.tsx`).
2. UI calls `getBacklinks`, `getForwardLinks`, `getConnections`, `getSharedTags` (`web-app/lib/motherduck.ts`).
3. DuckDB WASM runs SQL (joins + recursive CTE) against MotherDuck data.

## Runtime Model

**Python CLI runtime:**
- Single-process scripts invoked by `uv run` (`Makefile`, `README.md`)
- Uses local filesystem access to parse vault and write DB (`scripts/ingest.py`)
- Embedding model runs in-process during ingestion (`src/embeddings/embedder.py`)

**Embedding service runtime:**
- Long-lived FastAPI process (`api/embed_server.py`)
- Keeps transformer model in memory after first request (global `model`)

**Browser runtime:**
- Next.js app; UI mostly client-side (`web-app/app/page.tsx` is `"use client"`)
- Browser executes SQL via `@motherduck/wasm-client` (`web-app/lib/motherduck.ts`)
- Next route acts as a minimal proxy to embedding service (`web-app/app/api/embed/route.ts`)

## Key Entrypoints

**Ingestion:**
- `scripts/ingest.py` (CLI)
- `src/database/ingestion.py` (`SecondBrainIngester`)

**Query:**
- `scripts/query.py` (CLI)

**Embedding API:**
- `api/embed_server.py` (FastAPI app)

**Web UI:**
- `web-app/app/page.tsx` (main UI)
- `web-app/app/api/embed/route.ts` (server route)
- `web-app/lib/motherduck.ts` (SQL data access)

## Coupling / Layering Issues (Observed)

- **Scripts bypass packaging/layering via `sys.path` hacks:** both `scripts/ingest.py` and `scripts/query.py` insert repo root into `sys.path`, coupling “application entrypoints” to repo layout rather than a proper installable package boundary.
- **Schema contract duplicated across runtimes:** browser SQL in `web-app/lib/motherduck.ts` hardcodes `FLOAT[1024]` for semantic queries, while Python supports multiple models/dimensions and stores the chosen dimension in `metadata` (`src/database/schema.py`). If ingestion uses a non-1024 model, the browser semantic query contract breaks.
- **Query logic is duplicated:** Python (`scripts/query.py`) and TypeScript (`web-app/lib/motherduck.ts`) both implement similar graph/semantic queries with separate SQL strings, increasing drift risk.
- **Data access mixes concerns:** `web-app/lib/motherduck.ts` is both a connection manager and query builder/executor, and uses string interpolation for user input escaping (manual `.replace(/'/g, "''")`), coupling security/escaping correctness to each function.
- **Deployment split increases configuration surface:** the web app depends on both `NEXT_PUBLIC_MOTHERDUCK_TOKEN` and `EMBED_API_URL` (`web-app/lib/motherduck.ts`, `web-app/app/api/embed/route.ts`), while ingestion depends on `VAULT_PATH` / `DB_PATH` (`.env.example`, `Makefile`).

## Extension Points (Where to add new behavior)

- **New ingestion transforms:** add to `src/database/ingestion.py` pipeline phases (parse → links → chunks → embeddings → inserts).
- **New parsed metadata:** extend `src/parsers/markdown_parser.py` and persist via `src/database/schema.py` + insertion code in `src/database/ingestion.py`.
- **New query modes (CLI):** add method(s) to `SecondBrainQuery` in `scripts/query.py`.
- **New query modes (web):** add functions in `web-app/lib/motherduck.ts` and wire into `web-app/app/page.tsx`.

---
*Architecture analysis: 2026-04-22*
