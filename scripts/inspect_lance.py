#!/usr/bin/env python3
"""Print the tables, schemas, row counts and sample rows of a LanceDB database.

Usage:
    python scripts/inspect_lance.py [db_uri]

db_uri defaults to the LANCEDB_URI environment variable.
"""

import argparse
import os
import sys

try:
    import lancedb
except ImportError:
    print("ERROR: lancedb is not installed. Install with: pip install lancedb")
    sys.exit(1)


def inspect(db_path: str, sample_rows: int = 3) -> None:
    print(f"lancedb version: {lancedb.__version__}")
    db = lancedb.connect(db_path)
    names = db.table_names()
    print(f"\nDatabase path: {db_path}")
    print(f"Table names: {names}")

    for name in names:
        print(f"\n{'=' * 60}\nTable: {name}\n{'=' * 60}")
        table = db.open_table(name)

        schema = table.schema
        print(f"\nSchema ({len(schema)} columns):")
        for field in schema:
            print(f"  - {field.name}: {field.type}")

        print(f"\nTotal rows: {table.count_rows()}")

        # head() avoids loading large cell tables into memory
        df = table.head(sample_rows).to_pandas()
        print(f"\nSample data (first {sample_rows} rows):")
        print(df.to_string())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("db_uri", nargs="?", default=os.getenv("LANCEDB_URI"), help="LanceDB path or URI")
    parser.add_argument("--rows", type=int, default=3, help="sample rows per table")
    args = parser.parse_args()
    if not args.db_uri:
        parser.error("give a db_uri or set LANCEDB_URI")
    inspect(args.db_uri, args.rows)
