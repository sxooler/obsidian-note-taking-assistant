from fastapi.testclient import TestClient

from query_api.main import app


def test_health_ok(seeded_duckdb_path) -> None:
    client = TestClient(app)
    res = client.get("/health")
    assert res.status_code == 200
    payload = res.json()
    assert payload["status"] == "ok"


def test_list_notes(seeded_duckdb_path) -> None:
    client = TestClient(app)
    res = client.get("/notes?limit=50")
    assert res.status_code == 200
    items = res.json()
    assert isinstance(items, list)
    assert len(items) >= 1
    first = items[0]
    assert "note_id" in first
    assert "slug" in first
    assert "title" in first


def test_search_notes_by_title(seeded_duckdb_path) -> None:
    client = TestClient(app)
    res = client.get("/notes/search?query=alp")
    assert res.status_code == 200
    items = res.json()
    assert isinstance(items, list)
    assert len(items) >= 1


def test_graph_endpoints_smoke(seeded_duckdb_path) -> None:
    client = TestClient(app)
    slug = "note-a"

    res = client.get(f"/notes/{slug}/backlinks")
    assert res.status_code == 200

    res = client.get(f"/notes/{slug}/forward-links")
    assert res.status_code == 200

    res = client.get(f"/notes/{slug}/connections?hops=2")
    assert res.status_code == 200

    res = client.get(f"/notes/{slug}/shared-tags?min_shared=1")
    assert res.status_code == 200

