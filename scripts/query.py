#!/usr/bin/env python3
"""
Query Second Brain knowledge base.

Usage:
    python scripts/query.py semantic "search query" [--limit N]
    python scripts/query.py backlinks "note-slug"
    python scripts/query.py connections "note-slug" [--hops N]
    python scripts/query.py hidden "query" --seed "note-slug"
    python scripts/query.py shared-tags "note-slug" [--min-shared N]
    python scripts/query.py graph-boosted "query" --seed "note-slug" [--boost N]
    python scripts/query.py sql "SELECT * FROM notes LIMIT 5"

Examples:
    python scripts/query.py semantic "semantic layer data modeling" --limit 10
    python scripts/query.py backlinks "functional-data-engineering"
    python scripts/query.py connections "data-contracts" --hops 2
    python scripts/query.py hidden "Python pipelines" --seed "functional-data-engineering"
    python scripts/query.py shared-tags "data-contracts" --min-shared 2
    python scripts/query.py graph-boosted "data modeling" --seed "data-contracts" --boost 1.3
"""
import argparse
import sys
from src.cli.query import main as _main


if __name__ == "__main__":
    sys.exit(_main())
