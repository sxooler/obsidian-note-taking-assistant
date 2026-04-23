import os

from fastapi.testclient import TestClient

from query_api.main import app


def test_health_ok_requires_seeded_db(tmp_path) -> None:
    """
    RED (expected to fail): we haven't seeded DB_PATH yet.
    """
    os.environ["DB_PATH"] = str(tmp_path / "second_brain.duckdb")
    client = TestClient(app)
    res = client.get("/health")
    assert res.status_code == 200

