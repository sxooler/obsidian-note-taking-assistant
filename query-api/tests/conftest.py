import sys
from pathlib import Path

import duckdb
import pytest

def pytest_configure() -> None:
    """
    Ensure `query_api` is importable when running `pytest query-api` from repo root.
    """
    repo_root = Path(__file__).resolve().parents[2]
    query_api_root = repo_root / "query-api"
    sys.path.insert(0, str(query_api_root))


@pytest.fixture()
def seeded_duckdb_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """
    Creates a minimal DuckDB file with the tables required by browse + graph endpoints
    and semantic search endpoints.
    """
    db_path = tmp_path / "second_brain.duckdb"

    conn = duckdb.connect(str(db_path))
    try:
        conn.execute(
            """
            CREATE TABLE notes (
              note_id BIGINT,
              slug VARCHAR,
              title VARCHAR,
              content VARCHAR,
              tags VARCHAR[],
              word_count BIGINT
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE links (
              source_slug VARCHAR,
              target_slug VARCHAR,
              link_text VARCHAR
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE hyperedges (
              hyperedge_id BIGINT,
              edge_type VARCHAR,
              edge_value VARCHAR
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE hyperedge_members (
              hyperedge_id BIGINT,
              note_id BIGINT
            );
            """
        )
        conn.execute("CREATE TABLE metadata (key VARCHAR, value VARCHAR);")
        conn.execute("INSERT INTO metadata VALUES ('embedding_dim', '1024');")

        # Tables required by Query API semantic/hidden endpoints
        conn.execute(
            """
            CREATE TABLE chunks (
              chunk_id BIGINT,
              note_id BIGINT,
              content VARCHAR
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE embeddings (
              chunk_id BIGINT,
              embedding FLOAT[1024]
            );
            """
        )

        conn.execute(
            """
            INSERT INTO notes VALUES
              (1, 'note-a', 'Alpha Note', 'alpha content', ['tag1', 'tag2'], 2),
              (2, 'note-b', 'Beta Note', 'beta content', ['tag2'], 2),
              (3, 'note-c', 'Gamma', 'gamma content', ['tag1'], 2);
            """
        )

        conn.execute(
            """
            INSERT INTO chunks VALUES
              (100, 1, 'alpha chunk'),
              (200, 2, 'beta chunk'),
              (300, 3, 'gamma chunk');
            """
        )
        # Deterministic embeddings of length 1024 with non-zero norms.
        dim = 1024
        emb_a = [0.0] * dim
        emb_a[0] = 1.0
        emb_b = [0.0] * dim
        emb_b[0] = 0.8
        emb_b[1] = 0.6
        emb_c = [0.0] * dim
        emb_c[0] = 0.6
        emb_c[1] = 0.8
        conn.executemany(
            "INSERT INTO embeddings VALUES (?, ?)",
            [(100, emb_a), (200, emb_b), (300, emb_c)],
        )
        conn.execute(
            """
            INSERT INTO links VALUES
              ('note-a', 'note-b', 'to beta'),
              ('note-b', 'note-c', 'to gamma');
            """
        )
        conn.execute(
            """
            INSERT INTO hyperedges VALUES
              (10, 'tag', 'tag1'),
              (11, 'tag', 'tag2');
            """
        )
        conn.execute(
            """
            INSERT INTO hyperedge_members VALUES
              (10, 1),
              (10, 3),
              (11, 1),
              (11, 2);
            """
        )
    finally:
        conn.close()

    monkeypatch.setenv("DB_PATH", str(db_path))
    return db_path

