#!/usr/bin/env python3
"""
Embedding dimension contract check (Python ↔ web).

Canonical source: DuckDB `metadata` table key `embedding_dim`.

This script is intentionally lightweight: it imports DuckDB only if available.
If DuckDB isn't installed in the environment, provide `--dim` explicitly.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


FLOAT_DIM_LITERAL_RE = re.compile(r"FLOAT\[(\d+)\]")


def _read_web_source(web_file: Path) -> str:
    try:
        return web_file.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise SystemExit(f"ERROR: web file not found: {web_file}") from None


def _extract_float_dim_literals(ts_source: str) -> set[int]:
    return {int(m.group(1)) for m in FLOAT_DIM_LITERAL_RE.finditer(ts_source)}


def _read_dim_from_duckdb(db_path: Path) -> int:
    try:
        import duckdb  # type: ignore
    except Exception as e:  # pragma: no cover
        raise RuntimeError(
            "DuckDB is not available; install Python deps or pass --dim explicitly"
        ) from e

    if not db_path.exists():
        raise RuntimeError(f"Database does not exist: {db_path}")

    conn = duckdb.connect(str(db_path), read_only=True)
    try:
        row = conn.execute(
            "SELECT value FROM metadata WHERE key = 'embedding_dim' LIMIT 1"
        ).fetchone()
        if not row or not row[0]:
            raise RuntimeError("metadata.embedding_dim not found in DB")
        return int(row[0])
    finally:
        conn.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check embedding dimension contract")
    parser.add_argument(
        "--web-file",
        default="web-app/lib/motherduck.ts",
        help="Path to web app MotherDuck query file",
    )
    parser.add_argument(
        "--db",
        default="second_brain.duckdb",
        help="Path to DuckDB database file (used to read metadata.embedding_dim)",
    )
    parser.add_argument(
        "--dim",
        type=int,
        default=None,
        help="Embedding dimension override (use when DuckDB isn't available)",
    )
    args = parser.parse_args(argv)

    web_file = Path(args.web_file)
    ts_source = _read_web_source(web_file)
    literals = _extract_float_dim_literals(ts_source)

    # We accept dynamic dimension derivation (e.g. FLOAT[${dim}]) and do not
    # require a literal to exist in TS.
    if 1024 in literals:
        print(
            "ERROR: web-app/lib/motherduck.ts contains hardcoded FLOAT[1024]; "
            "derive dimension from metadata instead.",
            file=sys.stderr,
        )
        return 2

    dim = args.dim
    if dim is None:
        try:
            dim = _read_dim_from_duckdb(Path(args.db))
        except Exception as e:
            print(f"ERROR: unable to read embedding_dim: {e}", file=sys.stderr)
            return 3

    if dim <= 0:
        print(f"ERROR: invalid embedding_dim: {dim}", file=sys.stderr)
        return 4

    # If there are any FLOAT[N] literals, they must match the DB dim (e.g. other casts).
    mismatches = sorted(n for n in literals if n != dim)
    if mismatches:
        print(
            f"ERROR: Found FLOAT dimension literals {mismatches} that do not match DB dim {dim}",
            file=sys.stderr,
        )
        return 5

    print(f"OK: embedding_dim={dim}; web file has no conflicting FLOAT[N] literals")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

