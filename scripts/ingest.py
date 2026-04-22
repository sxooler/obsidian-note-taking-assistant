#!/usr/bin/env python3
"""
Ingest Obsidian vault into DuckDB with vector embeddings.

Usage:
    python scripts/ingest.py <vault_path> [--db database.duckdb] [--model MODEL]

Example:
    python scripts/ingest.py /path/to/obsidian/vault
    python scripts/ingest.py ~/Documents/MyVault --db my_brain.duckdb
    python scripts/ingest.py ~/Documents/MyVault --model BAAI/bge-m3  # Higher quality, slower
    python scripts/ingest.py ~/Documents/MyVault --model all-MiniLM-L6-v2  # Fast default
"""
import sys

from src.cli.ingest import main as _main


if __name__ == "__main__":
    sys.exit(_main())
