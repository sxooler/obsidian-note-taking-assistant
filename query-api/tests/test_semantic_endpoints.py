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


def test_semantic_search_returns_tags_and_ranked_results(seeded_duckdb_path) -> None:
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
    client = TestClient(app)
    res = client.post(
        "/search/semantic",
        json={"embedding": _embedding(1023), "limit": 10},
    )
    assert res.status_code == 400
    assert "dimension" in (res.json().get("detail") or "").lower()


def test_hidden_dimension_mismatch_400(seeded_duckdb_path) -> None:
    client = TestClient(app)
    res = client.post(
        "/search/hidden",
        json={"slug": "note-a", "embedding": _embedding(1023), "limit": 10},
    )
    assert res.status_code == 400
    assert "dimension" in (res.json().get("detail") or "").lower()

