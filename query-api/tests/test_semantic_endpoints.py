from __future__ import annotations

from fastapi.testclient import TestClient

from query_api.main import app


def _embedding(dim: int) -> list[float]:
    # Non-zero vector to avoid division-by-zero in cosine similarity math.
    vec = [0.0] * dim
    vec[0] = 1.0
    return vec


def _assert_result_shape(item: dict) -> None:
    assert isinstance(item, dict)
    assert "slug" in item
    assert "title" in item
    assert "similarity" in item
    assert "tags" in item
    assert isinstance(item["tags"], list)


def _vss_available() -> bool:
    """
    Semantic endpoints require DuckDB `vss`. In some environments the extension can't be
    installed/downloaded, so we conditionally skip behavior tests.
    """
    import os

    import duckdb

    db_path = os.environ.get("DB_PATH")
    if not db_path:
        return False
    conn = duckdb.connect(db_path, read_only=True)
    try:
        try:
            conn.execute("LOAD vss;")
            return True
        except Exception:
            # Best-effort local/dev: attempt install then load (matches API behavior).
            try:
                conn.execute("INSTALL vss;")
                conn.execute("LOAD vss;")
                return True
            except Exception:
                return False
    finally:
        conn.close()


def test_semantic_search_returns_503_if_vss_missing(seeded_duckdb_path) -> None:
    if _vss_available():
        return

    client = TestClient(app)
    res = client.post("/search/semantic", json={"embedding": _embedding(1024), "limit": 10})
    assert res.status_code == 503
    assert "vss" in (res.json().get("detail") or "").lower()


def test_semantic_search_returns_tags_and_ranked_results(seeded_duckdb_path) -> None:
    if not _vss_available():
        import pytest

        pytest.skip("DuckDB vss extension not available in this environment")

    client = TestClient(app)
    res = client.post(
        "/search/semantic",
        json={"embedding": _embedding(1024), "limit": 10},
    )
    assert res.status_code == 200

    items = res.json()
    assert isinstance(items, list)
    assert len(items) >= 1

    _assert_result_shape(items[0])

    # Ensure similarity is descending (ties allowed).
    sims = [float(x["similarity"]) for x in items]
    assert sims == sorted(sims, reverse=True)


def test_hidden_connections_excludes_linked_notes_and_includes_tags(
    seeded_duckdb_path,
) -> None:
    if not _vss_available():
        import pytest

        pytest.skip("DuckDB vss extension not available in this environment")

    client = TestClient(app)
    res = client.post(
        "/search/hidden",
        json={"slug": "note-a", "embedding": _embedding(1024), "limit": 50},
    )
    assert res.status_code == 200

    items = res.json()
    assert isinstance(items, list)
    assert len(items) >= 1

    _assert_result_shape(items[0])

    slugs = {x["slug"] for x in items}

    # "linked_notes" excludes notes directly linked to note-a.
    assert "note-b" not in slugs
    # Query excludes the selected note itself.
    assert "note-a" not in slugs


def test_semantic_dimension_mismatch_400(seeded_duckdb_path) -> None:
    if not _vss_available():
        import pytest

        pytest.skip("DuckDB vss extension not available in this environment")

    client = TestClient(app)
    res = client.post(
        "/search/semantic",
        json={"embedding": _embedding(1023), "limit": 10},
    )
    assert res.status_code == 400
    assert "dimension" in (res.json().get("detail") or "").lower()


def test_hidden_dimension_mismatch_400(seeded_duckdb_path) -> None:
    if not _vss_available():
        import pytest

        pytest.skip("DuckDB vss extension not available in this environment")

    client = TestClient(app)
    res = client.post(
        "/search/hidden",
        json={"slug": "note-a", "embedding": _embedding(1023), "limit": 10},
    )
    assert res.status_code == 400
    assert "dimension" in (res.json().get("detail") or "").lower()


def test_semantic_search_missing_embedding_returns_422(seeded_duckdb_path) -> None:
    client = TestClient(app)
    res = client.post("/search/semantic", json={})
    assert res.status_code == 422
    body = res.json()
    assert isinstance(body, dict)
    assert "detail" in body
    assert isinstance(body["detail"], list)
    assert any("embedding" in str(err.get("loc", [])) for err in body["detail"])


def test_semantic_search_empty_embedding_returns_422(seeded_duckdb_path) -> None:
    client = TestClient(app)
    res = client.post("/search/semantic", json={"embedding": [], "limit": 10})
    assert res.status_code == 422
    body = res.json()
    assert isinstance(body, dict)
    assert "detail" in body
    assert isinstance(body["detail"], list)


def test_semantic_search_limit_out_of_bounds_returns_422(seeded_duckdb_path) -> None:
    client = TestClient(app)

    res_low = client.post("/search/semantic", json={"embedding": _embedding(1024), "limit": 0})
    assert res_low.status_code == 422

    res_high = client.post(
        "/search/semantic",
        json={"embedding": _embedding(1024), "limit": 201},
    )
    assert res_high.status_code == 422


def test_hidden_connections_empty_slug_returns_422(seeded_duckdb_path) -> None:
    client = TestClient(app)
    res = client.post(
        "/search/hidden",
        json={"slug": "", "embedding": _embedding(1024), "limit": 10},
    )
    assert res.status_code == 422

