#!/usr/bin/env python3
"""Shared LanceDB connection helper used by the skills and examples.

Usage from any script or skill (run from the repository root):

    import sys; sys.path.insert(0, "scripts")
    from db_connect import get_db, search_text

    db = get_db()
    hits = search_text(db, "publications", "title", "Perturb-seq")

Configuration comes from the environment only (see .env.example):

    LANCEDB_URI            LanceDB location, local path or s3:// URI
    AWS_ACCESS_KEY_ID      needed for s3:// URIs
    AWS_SECRET_ACCESS_KEY  needed for s3:// URIs
    AWS_DEFAULT_REGION     defaults to us-east-2

Run this file directly for a connectivity check: python scripts/db_connect.py
"""

import os
import warnings

warnings.filterwarnings("ignore", message=".*table_names.*deprecated.*")
warnings.filterwarnings("ignore", message=".*boto.*")

os.environ.setdefault("AWS_DEFAULT_REGION", "us-east-2")

# The atlas built during the hackathon. It may no longer be reachable;
# point LANCEDB_URI at your own LanceDB (see src/ych/schema.py) if so.
DEFAULT_DB_URI = "s3://ychackathon-cell-data/yclance/"
DB_URI = os.getenv("LANCEDB_URI", DEFAULT_DB_URI)

# Tables too large to load with .to_pandas() without filtering first.
LARGE_TABLES = {"gene_expression", "image_feature_vectors", "cells"}


def get_db(uri: str | None = None):
    """Return a LanceDB connection."""
    import lancedb

    return lancedb.connect(uri or DB_URI)


def search_text(db, table_name: str, column: str, query: str, *, case: bool = False, limit: int | None = None):
    """Substring search with pandas on a small table.

    This downloads the whole table, so it refuses the large cell tables.
    Use a LanceDB .where() filter for those.
    """
    if table_name in LARGE_TABLES:
        raise ValueError(
            f"'{table_name}' has millions of rows: do not call .to_pandas() on it. "
            "Filter with LanceDB .where() first."
        )
    df = db.open_table(table_name).to_pandas()
    mask = df[column].astype(str).str.contains(query, case=case, na=False)
    result = df[mask]
    return result.head(limit) if limit else result


if __name__ == "__main__":
    db = get_db()
    names = db.table_names()
    print(f"Connected to {DB_URI}")
    print(f"Tables ({len(names)}):")
    for name in names:
        count = db.open_table(name).count_rows()
        tag = "  [large: filter before loading]" if name in LARGE_TABLES else ""
        print(f"  {name}: {count:,} rows{tag}")
