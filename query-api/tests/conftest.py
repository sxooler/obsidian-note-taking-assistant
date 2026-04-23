import sys
from pathlib import Path


def pytest_configure() -> None:
    """
    Ensure `query_api` is importable when running `pytest query-api` from repo root.
    """
    repo_root = Path(__file__).resolve().parents[2]
    query_api_root = repo_root / "query-api"
    sys.path.insert(0, str(query_api_root))

