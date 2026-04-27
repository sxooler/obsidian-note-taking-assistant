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


def test_list_notes_limit_out_of_bounds_returns_400(seeded_duckdb_path) -> None:
    client = TestClient(app)

    res_low = client.get("/notes?limit=0")
    assert res_low.status_code == 400
    assert "limit" in (res_low.json().get("detail") or "").lower()

    res_high = client.get("/notes?limit=1000")
    assert res_high.status_code == 400
    assert "limit" in (res_high.json().get("detail") or "").lower()


def test_search_notes_by_title(seeded_duckdb_path) -> None:
    client = TestClient(app)
    res = client.get("/notes/search?query=alp")
    assert res.status_code == 200
    items = res.json()
    assert isinstance(items, list)
    assert len(items) >= 1


def test_search_notes_by_title_empty_query_returns_empty_list(seeded_duckdb_path) -> None:
    client = TestClient(app)
    res = client.get("/notes/search?query=%20%20%20")
    assert res.status_code == 200
    items = res.json()
    assert items == []


def _assert_note_min_shape(item: dict) -> None:
    assert isinstance(item, dict)
    assert "slug" in item
    assert "title" in item


def test_graph_endpoints_smoke(seeded_duckdb_path) -> None:
    client = TestClient(app)
    slug = "note-a"

    res = client.get(f"/notes/{slug}/backlinks")
    assert res.status_code == 200
    backlinks = res.json()
    assert isinstance(backlinks, list)
    if backlinks:
        _assert_note_min_shape(backlinks[0])

    res = client.get(f"/notes/{slug}/forward-links")
    assert res.status_code == 200
    forward_links = res.json()
    assert isinstance(forward_links, list)
    if forward_links:
        _assert_note_min_shape(forward_links[0])

    res = client.get(f"/notes/{slug}/connections?hops=2")
    assert res.status_code == 200
    conns = res.json()
    assert isinstance(conns, list)
    if conns:
        first = conns[0]
        assert "slug" in first
        assert "depth" in first
        assert "path" in first
        assert 1 <= int(first["depth"]) <= 2
        assert isinstance(first["path"], list)

    res = client.get(f"/notes/{slug}/shared-tags?min_shared=1")
    assert res.status_code == 200
    shared = res.json()
    assert isinstance(shared, list)
    if shared:
        first = shared[0]
        assert "slug" in first
        assert "title" in first
        assert "shared_tags" in first
        assert isinstance(first["shared_tags"], list)
        assert len(first["shared_tags"]) >= 1


def test_graph_validation_errors(seeded_duckdb_path) -> None:
    client = TestClient(app)
    slug = "note-a"

    res_hops_low = client.get(f"/notes/{slug}/connections?hops=0")
    assert res_hops_low.status_code == 400
    assert "hops" in (res_hops_low.json().get("detail") or "").lower()

    res_hops_high = client.get(f"/notes/{slug}/connections?hops=10")
    assert res_hops_high.status_code == 400
    assert "hops" in (res_hops_high.json().get("detail") or "").lower()

    res_min_shared_low = client.get(f"/notes/{slug}/shared-tags?min_shared=0")
    assert res_min_shared_low.status_code == 400
    assert "min_shared" in (res_min_shared_low.json().get("detail") or "").lower()

    res_min_shared_high = client.get(f"/notes/{slug}/shared-tags?min_shared=99")
    assert res_min_shared_high.status_code == 400
    assert "min_shared" in (res_min_shared_high.json().get("detail") or "").lower()

