# Codebase Structure

**Analysis Date:** 2026-04-22

## Directory Layout

```
obsidian-note-taking-assistant/
├── README.md
├── pyproject.toml
├── .env.example
├── Makefile
├── scripts/                      # Local CLI entrypoints (ingest, query)
│   ├── ingest.py
│   └── query.py
├── src/                          # Python library code (parsers, embeddings, db)
│   ├── __init__.py
│   ├── database/
│   │   ├── __init__.py
│   │   ├── ingestion.py
│   │   └── schema.py
│   ├── embeddings/
│   │   ├── __init__.py
│   │   └── embedder.py
│   └── parsers/
│       ├── __init__.py
│       ├── chunker.py
│       ├── link_extractor.py
│       └── markdown_parser.py
├── api/                          # Embedding microservice (FastAPI) + deploy assets
│   ├── README.md
│   ├── requirements.txt
│   ├── Dockerfile
│   └── embed_server.py
└── web-app/                       # Next.js UI + MotherDuck WASM client queries
    ├── README.md
    ├── package.json
    ├── next.config.ts
    ├── tsconfig.json
    ├── eslint.config.mjs
    ├── lib/
    │   └── motherduck.ts
    └── app/
        ├── layout.tsx
        ├── page.tsx
        ├── globals.css
        └── api/
            └── embed/
                └── route.ts
```

## Directory Purposes

## `scripts/`
- **Purpose:** User-facing CLI entrypoints (thin wrappers around `src/`).
- **Key files:**
  - `scripts/ingest.py`: orchestrates ingestion via `src.database.ingestion.SecondBrainIngester`
  - `scripts/query.py`: read-only query CLI; includes query implementations and formatting

## `src/`
- **Purpose:** Python “library” modules for parsing, embedding, and database ingestion/schema.
- **Where core logic lives:**
  - Database ingestion: `src/database/ingestion.py`
  - Schema/VSS/HNSW index: `src/database/schema.py`
  - Embedding generator wrapper: `src/embeddings/embedder.py`
  - Markdown parsing: `src/parsers/markdown_parser.py`
  - Chunking: `src/parsers/chunker.py`
  - Wikilink extraction: `src/parsers/link_extractor.py`

## `api/`
- **Purpose:** Standalone FastAPI service that exposes a `/embed` endpoint for BGE-M3 embeddings.
- **Key files:**
  - `api/embed_server.py`: FastAPI app (CORS configured; lazy model load)
  - `api/Dockerfile`: container packaging for deployment
  - `api/requirements.txt`: minimal runtime deps for deployment
  - `api/README.md`: Railway deployment notes + env var used by frontend (`EMBED_API_URL`)

## `web-app/`
- **Purpose:** Next.js UI for browsing and querying the knowledge base hosted on MotherDuck.
- **Key files:**
  - `web-app/app/page.tsx`: main UI (client-side state + calls to `lib/motherduck.ts`)
  - `web-app/lib/motherduck.ts`: MotherDuck WASM connection + SQL query functions
  - `web-app/app/api/embed/route.ts`: server route that proxies embedding requests to FastAPI
  - `web-app/app/layout.tsx`, `web-app/app/globals.css`: app shell + styling

## Key File Locations

## Entry Points

**CLI:**
- `scripts/ingest.py`: ingest vault → write local DuckDB DB file
- `scripts/query.py`: query local DuckDB DB file (read-only)

**Backend service:**
- `api/embed_server.py`: FastAPI embedding service (deployable to Railway)

**Web app:**
- `web-app/app/page.tsx`: UI entry
- `web-app/app/api/embed/route.ts`: embedding proxy route

## Configuration

**Local CLI env/config:**
- `.env.example`: documents `VAULT_PATH`, `DB_PATH`
- `Makefile`: reads `.env` if present; provides `make ingest`, `make sync-motherduck`, `make embed-server`, and web-app helpers

**Web app env/config:**
- `web-app/README.md`: documents `NEXT_PUBLIC_MOTHERDUCK_TOKEN` and `EMBED_API_URL`
- `web-app/next.config.ts`: sets COOP/COEP headers required by WASM usage

## Core Logic
- Ingestion pipeline (parse → links → chunk → embed → insert → index): `src/database/ingestion.py`
- Schema contract + VSS/HNSW index: `src/database/schema.py`
- Embedding runtime wrapper used by ingestion: `src/embeddings/embedder.py`

## Where to Add New Code

## New ingestion behavior (new fields, new derived relations)
- **Primary code:** `src/database/ingestion.py`
- **Schema changes:** `src/database/schema.py`
- **Parsing changes:** `src/parsers/markdown_parser.py` and/or `src/parsers/link_extractor.py`

## New CLI query mode
- **Implementation:** extend `SecondBrainQuery` in `scripts/query.py`
- **Formatting/output:** add formatter helpers in `scripts/query.py`

## New web query mode / UI feature
- **Data access:** add function to `web-app/lib/motherduck.ts`
- **UI wiring:** call it from `web-app/app/page.tsx`
- **If embeddings required:** use `web-app/app/api/embed/route.ts` as the single browser-to-service interface

## Naming Conventions (as observed)

**Python modules:**
- Snake case files and functions (`src/database/ingestion.py`, `chunk_markdown`, `extract_wikilinks`)

**Next.js app router:**
- `app/` directory structure for routes (`web-app/app/api/embed/route.ts`)
- React components in `*.tsx` (`web-app/app/page.tsx`, `web-app/app/layout.tsx`)

## Special / Generated Directories

**`web-app/.next/`**
- Purpose: Next.js build/dev output (generated)
- Committed: Should be treated as generated output; repository already contains `.next` artifacts locally in this workspace

---
*Structure analysis: 2026-04-22*
