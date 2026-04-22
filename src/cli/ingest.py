from __future__ import annotations

import argparse
import sys
from pathlib import Path


def build_parser() -> argparse.ArgumentParser:
    # Keep `--help` lightweight: avoid importing duckdb / sentence-transformers.
    # This duplicates the stable model config used by ingestion/schema.
    model_configs = {
        "all-MiniLM-L6-v2": 384,
        "BAAI/bge-m3": 1024,
        "BAAI/bge-small-en-v1.5": 384,
        "BAAI/bge-base-en-v1.5": 768,
        "BAAI/bge-large-en-v1.5": 1024,
    }
    default_model = "all-MiniLM-L6-v2"

    available_models = ", ".join(model_configs.keys())
    parser = argparse.ArgumentParser(
        description="Ingest Obsidian vault into DuckDB with vector embeddings",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
Available models (or use any sentence-transformers model):
  {available_models}

Default: {default_model}
        """,
    )
    parser.add_argument("vault_path", help="Path to Obsidian vault")
    parser.add_argument(
        "--db",
        default="second_brain.duckdb",
        help="Output database path (default: second_brain.duckdb)",
    )
    parser.add_argument(
        "--model",
        default=default_model,
        help=f"Embedding model (default: {default_model})",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=100,
        help="Notes to process per batch (default: 100)",
    )
    parser.add_argument(
        "--embedding-batch-size",
        type=int,
        default=64,
        help="Texts per embedding batch (default: 64, use 128+ for GPU)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    vault_path = Path(args.vault_path)
    if not vault_path.exists():
        print(f"Error: Vault path does not exist: {vault_path}", file=sys.stderr)
        return 1

    db_path = str(Path(args.db))

    print(f"Vault: {vault_path}")
    print(f"Database: {db_path}")
    print(f"Model: {args.model}")
    print()

    from src.database.ingestion import SecondBrainIngester

    ingester = SecondBrainIngester(db_path, model_name=args.model)
    try:
        ingester.ingest_vault(
            str(vault_path),
            batch_size=args.batch_size,
            embedding_batch_size=args.embedding_batch_size,
        )
    finally:
        ingester.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

