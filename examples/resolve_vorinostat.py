#!/usr/bin/env python3
# Example from the hackathon: run from the repository root with LANCEDB_URI and AWS credentials set.
"""Resolve vorinostat/SAHA as a molecule identifier in LanceDB."""

import sys

sys.path.insert(0, "scripts")
from db_connect import get_db, search_text

db = get_db()

# 1. List all tables
tables = db.table_names()
print("=== TABLES ===")
for name in tables:
    tbl = db.open_table(name)
    print(f"  {name}: {tbl.count_rows():,} rows")

# 2. Search molecules table for vorinostat/SAHA
print("\n=== MOLECULES: searching for vorinostat/SAHA ===")
mol_df = db.open_table("molecules").to_pandas()
print(f"Total molecules: {len(mol_df)}")
print(f"Columns: {list(mol_df.columns)}")

# Search across all columns
mask_vor = mol_df.apply(lambda row: row.astype(str).str.contains("vorinostat", case=False, na=False).any(), axis=1)
mask_saha = mol_df.apply(lambda row: row.astype(str).str.contains("saha", case=False, na=False).any(), axis=1)
mask_sub = mol_df.apply(lambda row: row.astype(str).str.contains("suberoylanilide", case=False, na=False).any(), axis=1)

hits = mol_df[mask_vor | mask_saha | mask_sub]
if len(hits) > 0:
    print(f"\nFound {len(hits)} matching molecule(s):")
    for i, row in hits.iterrows():
        print(f"  Row {i}:")
        for col in mol_df.columns:
            print(f"    {col}: {row[col]}")
else:
    print("\nNo direct matches found. Printing all iupac_names:")
    print(mol_df[["iupac_name", "pubchem_cid", "sample_uid"]].to_string())

# 3. If we found molecules, get the sample_uid(s) and check gene_expression
if len(hits) > 0:
    sample_uids = hits["sample_uid"].tolist()
    print(f"\n=== Vorinostat sample_uid(s): {sample_uids} ===")

    # Check gene_expression for cells treated with this molecule
    ge_tbl = db.open_table("gene_expression")
    for uid in sample_uids:
        search_str = f"SM:{uid}"
        print(f"\nSearching gene_expression for perturbation_search_string LIKE '%{search_str}%'...")
        cells = ge_tbl.search().where(
            f"perturbation_search_string LIKE '%{search_str}%'"
        ).limit(10).to_pandas()
        print(f"  Found {len(cells)} cells (showing up to 10)")
        if len(cells) > 0:
            dataset_uids = cells["dataset_uid"].unique()
            print(f"  Dataset UIDs: {list(dataset_uids)}")

            # Look up those datasets
            ds_df = db.open_table("datasets").to_pandas()
            for ds_uid in dataset_uids:
                ds_row = ds_df[ds_df["dataset_uid"] == ds_uid]
                if len(ds_row) > 0:
                    row = ds_row.iloc[0]
                    print(f"\n  Dataset: {ds_uid}")
                    print(f"    PMID: {row.get('pmid', 'N/A')}")
                    print(f"    DOI: {row.get('doi', 'N/A')}")
                    print(f"    Accession: {row.get('accession_database', 'N/A')} / {row.get('accession_id', 'N/A')}")
                    print(f"    Feature space: {row.get('feature_space', 'N/A')}")
                    print(f"    Cell count: {row.get('cell_count', 'N/A')}")
                    desc = str(row.get("dataset_description", "N/A"))[:200]
                    print(f"    Description: {desc}")

# 4. Also check datasets table directly for vorinostat references
print("\n=== DATASETS: checking descriptions for vorinostat/SAHA references ===")
ds_df = db.open_table("datasets").to_pandas()
mask_ds = ds_df["dataset_description"].astype(str).str.contains("vorinostat|SAHA|saha", case=False, na=False)
ds_hits = ds_df[mask_ds]
if len(ds_hits) > 0:
    print(f"Found {len(ds_hits)} dataset(s) referencing vorinostat/SAHA in description:")
    for i, row in ds_hits.iterrows():
        print(f"  dataset_uid: {row['dataset_uid']}")
        print(f"    accession: {row.get('accession_id', 'N/A')}")
        print(f"    cell_count: {row.get('cell_count', 'N/A')}")
        desc = str(row.get("dataset_description", "N/A"))[:200]
        print(f"    description: {desc}")
else:
    print("No datasets directly reference vorinostat/SAHA in their description.")

# 5. Also search publications for vorinostat
print("\n=== PUBLICATIONS: checking for vorinostat/SAHA mentions ===")
pub_hits = search_text(db, "publications", "section_text", "vorinostat", limit=5)
if len(pub_hits) > 0:
    unique_pmids = pub_hits["pmid"].unique()
    print(f"Found {len(pub_hits)} section(s) across {len(unique_pmids)} paper(s) mentioning vorinostat:")
    for pmid in unique_pmids:
        paper = pub_hits[pub_hits["pmid"] == pmid].iloc[0]
        print(f"  PMID {pmid}: {paper['title'][:100]}")
else:
    print("No publications mention vorinostat.")
