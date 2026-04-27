import os
import logging
from typing import Any

import duckdb
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


logger = logging.getLogger(__name__)


def _get_db_path() -> str:
    db_path = os.environ.get("DB_PATH", "/data/second_brain.duckdb")
    if not db_path:
        raise RuntimeError("DB_PATH is not set")
    return db_path


def _connect_readonly() -> duckdb.DuckDBPyConnection:
    """
    DuckDB connections aren't safe to share across threads, so we open/close per request.
    """
    db_path = _get_db_path()
    conn = duckdb.connect(db_path, read_only=True)

    return conn


def _try_load_vss(conn: duckdb.DuckDBPyConnection) -> bool:
    """
    Semantic endpoints require the DuckDB `vss` extension.

    We only attempt to LOAD here (not INSTALL) because many deployments use read-only DB
    connections and/or disallow installation at runtime.
    """
    try:
        conn.execute("LOAD vss;")
        return True
    except Exception as load_err:
        auto_install = (os.environ.get("DUCKDB_VSS_AUTO_INSTALL", "1") or "").strip().lower()
        if auto_install in {"0", "false", "no", "off"}:
            logger.warning(
                "DuckDB vss extension not available and auto-install disabled: %s", load_err
            )
            return False

        # Best-effort local/dev: try INSTALL then LOAD.
        try:
            conn.execute("INSTALL vss;")
            conn.execute("LOAD vss;")
            logger.info("DuckDB vss extension installed and loaded successfully")
            return True
        except Exception as install_err:
            logger.warning(
                "DuckDB vss extension not available (semantic search disabled). "
                "LOAD failed: %s; INSTALL/LOAD failed: %s",
                load_err,
                install_err,
            )
            return False


def _embedding_dim(conn: duckdb.DuckDBPyConnection) -> int:
    try:
        row = conn.execute(
            "SELECT value FROM metadata WHERE key = 'embedding_dim' LIMIT 1"
        ).fetchone()
        if row and row[0]:
            return int(row[0])
    except Exception:
        pass
    # Legacy DBs may not have metadata.embedding_dim; attempt to infer from existing embeddings.
    try:
        inferred = conn.execute("SELECT len(embedding) FROM embeddings LIMIT 1").fetchone()
        if inferred and inferred[0]:
            return int(inferred[0])
    except Exception:
        pass
    
    raise RuntimeError("Embedding dimension not found")

def _rows_to_dicts(rows: list[tuple[Any, ...]], columns: list[str]) -> list[dict[str, Any]]:
    return [dict(zip(columns, row, strict=True)) for row in rows]


class Note(BaseModel):
    note_id: int
    slug: str
    title: str | None = None
    content: str | None = None
    tags: list[str] = Field(default_factory=list)
    word_count: int | None = None


class Connection(BaseModel):
    slug: str
    title: str | None = None
    depth: int
    path: list[str]


class SearchResult(BaseModel):
    note_id: int
    slug: str
    title: str | None = None
    tags: list[str] = Field(default_factory=list)
    chunk_content: str
    similarity: float


class SemanticSearchRequest(BaseModel):
    embedding: list[float] = Field(min_length=1)
    limit: int = Field(default=10, ge=1, le=50)


class HiddenSearchRequest(BaseModel):
    slug: str = Field(min_length=1)
    embedding: list[float] = Field(min_length=1)
    limit: int = Field(default=10, ge=1, le=50)


app = FastAPI(title="Second Brain Query API")


def _parse_allowed_origins() -> list[str]:
    # Comma-separated list. Empty entries ignored.
    raw = os.environ.get("ALLOWED_ORIGINS", "http://localhost:3000")
    origins = [o.strip() for o in raw.split(",") if o.strip()]
    return origins or ["http://localhost:3000"]


app.add_middleware(
    CORSMiddleware,
    allow_origins=_parse_allowed_origins(),
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, Any]:
    db_path = _get_db_path()
    try:
        conn = _connect_readonly()
        try:
            notes_count = conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0]
            return {"status": "ok", "db_path": db_path, "notes": notes_count}
        finally:
            conn.close()
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e)) from e


@app.get("/notes", response_model=list[Note])
def list_notes(limit: int = 50) -> list[Note]:
    if limit < 1 or limit > 500:
        raise HTTPException(status_code=400, detail="limit must be between 1 and 500")

    conn = _connect_readonly()
    try:
        rows = conn.execute(
            """
            SELECT note_id, slug, title, content, tags, word_count
            FROM notes
            ORDER BY title
            LIMIT ?
            """,
            [limit],
        ).fetchall()
        cols = ["note_id", "slug", "title", "content", "tags", "word_count"]
        return [Note(**d) for d in _rows_to_dicts(rows, cols)]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list notes: {e}") from e
    finally:
        conn.close()


@app.get("/notes/search", response_model=list[Note])
def search_notes(query: str) -> list[Note]:
    q = (query or "").strip()
    if not q:
        return []

    conn = _connect_readonly()
    try:
        like = f"%{q}%"
        rows = conn.execute(
            """
            SELECT note_id, slug, title, content, tags, word_count
            FROM notes
            WHERE title ILIKE ? OR slug ILIKE ?
            ORDER BY title
            LIMIT 20
            """,
            [like, like],
        ).fetchall()
        cols = ["note_id", "slug", "title", "content", "tags", "word_count"]
        return [Note(**d) for d in _rows_to_dicts(rows, cols)]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to search notes: {e}") from e
    finally:
        conn.close()


@app.get("/notes/{slug:path}/backlinks", response_model=list[Note])
def backlinks(slug: str) -> list[Note]:
    s = slug.strip()
    if not s:
        raise HTTPException(status_code=400, detail="slug is required")

    conn = _connect_readonly()
    try:
        rows = conn.execute(
            """
            SELECT DISTINCT n.note_id, n.slug, n.title, n.content, n.tags, n.word_count
            FROM links l
            JOIN notes n ON l.source_slug = n.slug
            WHERE l.target_slug = ?
            ORDER BY n.title
            """,
            [s],
        ).fetchall()
        cols = ["note_id", "slug", "title", "content", "tags", "word_count"]
        return [Note(**d) for d in _rows_to_dicts(rows, cols)]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load backlinks: {e}") from e
    finally:
        conn.close()


@app.get("/notes/{slug:path}/forward-links", response_model=list[Note])
def forward_links(slug: str) -> list[Note]:
    s = slug.strip()
    if not s:
        raise HTTPException(status_code=400, detail="slug is required")

    conn = _connect_readonly()
    try:
        rows = conn.execute(
            """
            SELECT DISTINCT n.note_id, n.slug, n.title, n.content, n.tags, n.word_count
            FROM links l
            JOIN notes n ON l.target_slug = n.slug
            WHERE l.source_slug = ?
            ORDER BY n.title
            """,
            [s],
        ).fetchall()
        cols = ["note_id", "slug", "title", "content", "tags", "word_count"]
        return [Note(**d) for d in _rows_to_dicts(rows, cols)]
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to load forward links: {e}"
        ) from e
    finally:
        conn.close()


@app.get("/notes/{slug:path}/connections", response_model=list[Connection])
def connections(slug: str, hops: int = 2) -> list[Connection]:
    s = slug.strip()
    if not s:
        raise HTTPException(status_code=400, detail="slug is required")
    if hops < 1 or hops > 5:
        raise HTTPException(status_code=400, detail="hops must be between 1 and 5")

    conn = _connect_readonly()
    try:
        rows = conn.execute(
            """
            WITH RECURSIVE connections AS (
              SELECT
                CASE WHEN l.source_slug = ? THEN l.target_slug ELSE l.source_slug END as slug,
                1 as depth,
                [?, CASE WHEN l.source_slug = ? THEN l.target_slug ELSE l.source_slug END] as path
              FROM links l
              WHERE l.source_slug = ? OR l.target_slug = ?

              UNION

              SELECT
                CASE WHEN l.source_slug = c.slug THEN l.target_slug ELSE l.source_slug END as slug,
                c.depth + 1 as depth,
                list_append(
                    c.path,
                    CASE WHEN l.source_slug = c.slug THEN l.target_slug ELSE l.source_slug END
                ) as path
              FROM connections c
              JOIN links l ON (l.source_slug = c.slug OR l.target_slug = c.slug)
              WHERE c.depth < ?
                AND NOT list_contains(
                    c.path,
                    CASE WHEN l.source_slug = c.slug THEN l.target_slug ELSE l.source_slug END
                )
            )
            SELECT DISTINCT ON (c.slug)
              c.slug,
              n.title,
              c.depth,
              c.path
            FROM connections c
            JOIN notes n ON c.slug = n.slug
            WHERE c.slug != ?
            ORDER BY c.slug, c.depth
            LIMIT 50
            """,
            [s, s, s, s, s, hops, s],
        ).fetchall()
        cols = ["slug", "title", "depth", "path"]
        return [Connection(**d) for d in _rows_to_dicts(rows, cols)]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load connections: {e}") from e
    finally:
        conn.close()


@app.get("/notes/{slug:path}/shared-tags", response_model=list[dict[str, Any]])
def shared_tags(slug: str, min_shared: int = 2) -> list[dict[str, Any]]:
    s = slug.strip()
    if not s:
        raise HTTPException(status_code=400, detail="slug is required")
    if min_shared < 1 or min_shared > 10:
        raise HTTPException(
            status_code=400, detail="min_shared must be between 1 and 10"
        )

    conn = _connect_readonly()
    try:
        rows = conn.execute(
            """
            WITH target_tags AS (
              SELECT hm.hyperedge_id, h.edge_value as tag
              FROM hyperedge_members hm
              JOIN hyperedges h ON hm.hyperedge_id = h.hyperedge_id
              JOIN notes n ON hm.note_id = n.note_id
              WHERE n.slug = ? AND h.edge_type = 'tag'
            ),
            shared AS (
              SELECT
                n2.slug,
                n2.title,
                list(DISTINCT tt.tag ORDER BY tt.tag) as shared_tags
              FROM target_tags tt
              JOIN hyperedge_members hm2 ON tt.hyperedge_id = hm2.hyperedge_id
              JOIN notes n2 ON hm2.note_id = n2.note_id
              WHERE n2.slug != ?
              GROUP BY n2.slug, n2.title
              HAVING COUNT(DISTINCT tt.tag) >= ?
            )
            SELECT * FROM shared
            ORDER BY len(shared_tags) DESC, title
            LIMIT 20
            """,
            [s, s, min_shared],
        ).fetchall()
        cols = ["slug", "title", "shared_tags"]
        return _rows_to_dicts(rows, cols)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load shared tags: {e}") from e
    finally:
        conn.close()


def _semantic_sql(dim: int) -> str:
    return f"""
    WITH query_vec AS (
      SELECT ?::FLOAT[{dim}] as qvec
    ),
    similarities AS (
      SELECT
        c.chunk_id,
        c.note_id,
        c.content as chunk_content,
        list_dot_product(e.embedding, q.qvec) /
        (sqrt(list_sum(list_transform(e.embedding, x -> x*x))) *
         sqrt(list_sum(list_transform(q.qvec, x -> x*x)))) as similarity
      FROM chunks c
      JOIN embeddings e ON c.chunk_id = e.chunk_id
      CROSS JOIN query_vec q
    )
    SELECT
      s.note_id,
      n.slug,
      n.title,
      COALESCE(n.tags, []::VARCHAR[]) as tags,
      s.chunk_content,
      s.similarity
    FROM similarities s
    JOIN notes n ON s.note_id = n.note_id
    ORDER BY s.similarity DESC
    LIMIT ?
    """


@app.post("/search/semantic", response_model=list[SearchResult])
def semantic_search(body: SemanticSearchRequest) -> list[SearchResult]:
    conn = _connect_readonly()
    try:
        if not _try_load_vss(conn):
            raise HTTPException(
                status_code=503,
                detail=(
                    "DuckDB vss extension is not available. Install/enable the `vss` extension "
                    "for semantic search support."
                ),
            )
        dim = _embedding_dim(conn)
        if len(body.embedding) != dim:
            raise HTTPException(
                status_code=400,
                detail=f"Embedding dimension mismatch: got {len(body.embedding)}, expected {dim}",
            )
        rows = conn.execute(_semantic_sql(dim), [body.embedding, body.limit]).fetchall()
        cols = ["note_id", "slug", "title", "tags", "chunk_content", "similarity"]
        return [SearchResult(**d) for d in _rows_to_dicts(rows, cols)]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Semantic search failed: {e}") from e
    finally:
        conn.close()


def _hidden_sql(dim: int) -> str:
    return f"""
    WITH query_vec AS (
      SELECT ?::FLOAT[{dim}] as qvec
    ),
    linked_notes AS (
      SELECT DISTINCT target_slug as slug FROM links WHERE source_slug = ?
      UNION
      SELECT DISTINCT source_slug as slug FROM links WHERE target_slug = ?
    ),
    similarities AS (
      SELECT
        c.chunk_id,
        c.note_id,
        c.content as chunk_content,
        list_dot_product(e.embedding, q.qvec) /
        (sqrt(list_sum(list_transform(e.embedding, x -> x*x))) *
         sqrt(list_sum(list_transform(q.qvec, x -> x*x)))) as similarity
      FROM chunks c
      JOIN embeddings e ON c.chunk_id = e.chunk_id
      JOIN notes n ON c.note_id = n.note_id
      CROSS JOIN query_vec q
      WHERE n.slug != ?
        AND n.slug NOT IN (SELECT slug FROM linked_notes)
    )
    SELECT
      s.note_id,
      n.slug,
      n.title,
      COALESCE(n.tags, []::VARCHAR[]) as tags,
      s.chunk_content,
      s.similarity
    FROM similarities s
    JOIN notes n ON s.note_id = n.note_id
    ORDER BY s.similarity DESC
    LIMIT ?
    """


@app.post("/search/hidden", response_model=list[SearchResult])
def hidden_connections(body: HiddenSearchRequest) -> list[SearchResult]:
    conn = _connect_readonly()
    try:
        if not _try_load_vss(conn):
            raise HTTPException(
                status_code=503,
                detail=(
                    "DuckDB vss extension is not available. Install/enable the `vss` extension "
                    "for hidden-connection search support."
                ),
            )
        dim = _embedding_dim(conn)
        if len(body.embedding) != dim:
            raise HTTPException(
                status_code=400,
                detail=f"Embedding dimension mismatch: got {len(body.embedding)}, expected {dim}",
            )
        rows = conn.execute(
            _hidden_sql(dim),
            [body.embedding, body.slug, body.slug, body.slug, body.limit],
        ).fetchall()
        cols = ["note_id", "slug", "title", "tags", "chunk_content", "similarity"]
        return [SearchResult(**d) for d in _rows_to_dicts(rows, cols)]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Hidden connections search failed: {e}"
        ) from e
    finally:
        conn.close()
