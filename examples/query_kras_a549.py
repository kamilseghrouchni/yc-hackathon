#!/usr/bin/env python3
# Example from the hackathon: run from the repository root with LANCEDB_URI and AWS credentials set.
"""Query LanceDB for KRAS knockout in A549 cells."""

import sys, json
sys.path.insert(0, "scripts")
from db_connect import get_db, search_text

db = get_db()

output = {"tables_available": db.table_names()}

# ── 1. Publications search ──────────────────────────────────────────────
pubs_df = db.open_table("publications").to_pandas()
output["publications"] = {
    "total_rows": len(pubs_df),
    "unique_papers": int(pubs_df["pmid"].nunique()),
    "columns": list(pubs_df.columns),
}

search_terms = ["KRAS", "A549", "knockout", "CRISPR"]
pub_hits = {}
for term in search_terms:
    mask = (
        pubs_df["section_text"].astype(str).str.contains(term, case=False, na=False)
        | pubs_df["title"].astype(str).str.contains(term, case=False, na=False)
    )
    hits = pubs_df[mask]
    pmids = [str(p) for p in hits["pmid"].unique()]
    titles = [str(t) for t in hits["title"].unique()]
    pub_hits[term] = {
        "matching_rows": len(hits),
        "unique_papers": len(pmids),
        "pmids": pmids[:20],
        "titles": titles[:20],
    }
output["publication_search"] = pub_hits

# Combined KRAS + context
kras_mask = pubs_df["section_text"].astype(str).str.contains("KRAS", case=False, na=False)
a549_mask = pubs_df["section_text"].astype(str).str.contains("A549", case=False, na=False)
ko_mask = pubs_df["section_text"].astype(str).str.contains("knockout", case=False, na=False)
crispr_mask = pubs_df["section_text"].astype(str).str.contains("CRISPR", case=False, na=False)
combo = pubs_df[kras_mask & (a549_mask | ko_mask | crispr_mask)]
combo_papers = []
for _, row in combo.drop_duplicates("pmid").iterrows():
    combo_papers.append({
        "pmid": str(row["pmid"]),
        "doi": str(row.get("doi", "")),
        "title": str(row["title"]),
        "journal": str(row.get("journal", "")),
    })
output["kras_contextual_papers"] = combo_papers

# ── 2. Genes search ────────────────────────────────────────────────────
genes_df = db.open_table("genes").to_pandas()
kras_genes = genes_df[genes_df["gene_name"].str.contains("KRAS", case=False, na=False)]
output["genes"] = {
    "total_genes": len(genes_df),
    "kras_matches": kras_genes.to_dict(orient="records"),
}

# ── 3. Datasets search ─────────────────────────────────────────────────
ds_df = db.open_table("datasets").to_pandas()
output["datasets"] = {
    "total_datasets": len(ds_df),
    "columns": list(ds_df.columns),
}

# Search dataset descriptions for KRAS or A549
ds_hits = {}
for term in ["KRAS", "A549", "knockout", "CRISPR"]:
    desc_mask = ds_df["dataset_description"].astype(str).str.contains(term, case=False, na=False)
    # Also check accession_id if present
    acc_mask = ds_df["accession_id"].astype(str).str.contains(term, case=False, na=False) if "accession_id" in ds_df.columns else desc_mask & False
    hits = ds_df[desc_mask | acc_mask]
    ds_hits[term] = {
        "matching_datasets": len(hits),
        "details": hits[["dataset_uid", "pmid", "doi", "cell_count", "feature_space", "accession_id", "dataset_description"]].head(20).to_dict(orient="records"),
    }
output["dataset_search"] = ds_hits

# Cross-reference: find datasets linked to KRAS-related papers
kras_pmids = set(pub_hits.get("KRAS", {}).get("pmids", []))
if kras_pmids:
    linked_ds = ds_df[ds_df["pmid"].astype(str).isin(kras_pmids)]
    output["datasets_linked_to_kras_papers"] = {
        "count": len(linked_ds),
        "details": linked_ds[["dataset_uid", "pmid", "cell_count", "feature_space", "accession_id", "dataset_description"]].to_dict(orient="records"),
    }

# ── 4. Gene expression search (LARGE TABLE - use .where()) ─────────────
gene_expr_table = db.open_table("gene_expression")
output["gene_expression"] = {"total_rows": gene_expr_table.count_rows()}

# Find KRAS gene_index from genes table
kras_indices = kras_genes["gene_index"].tolist() if len(kras_genes) > 0 else []
output["gene_expression"]["kras_gene_indices"] = kras_indices

# Search for KRAS perturbation data using perturbation_search_string
if kras_indices:
    for idx in kras_indices:
        search_str = f"GENE_ID:{idx}"
        try:
            kras_cells = gene_expr_table.search().where(
                f"perturbation_search_string LIKE '%{search_str}%'"
            ).limit(100).to_pandas()
            output["gene_expression"][f"kras_perturbation_gene_index_{idx}"] = {
                "cells_found": len(kras_cells),
                "sample_data": kras_cells[["cell_uid", "dataset_uid", "assay", "is_control",
                    "genetic_perturbation_method", "perturbation_search_string"]].head(20).to_dict(orient="records") if len(kras_cells) > 0 else [],
            }
        except Exception as e:
            output["gene_expression"][f"kras_perturbation_gene_index_{idx}"] = {"error": str(e)}

# Also try searching for KRAS by name pattern in perturbation_search_string
try:
    kras_name_cells = gene_expr_table.search().where(
        "perturbation_search_string LIKE '%KRAS%'"
    ).limit(100).to_pandas()
    output["gene_expression"]["kras_name_search"] = {
        "cells_found": len(kras_name_cells),
        "sample_data": kras_name_cells[["cell_uid", "dataset_uid", "assay", "is_control",
            "genetic_perturbation_method", "perturbation_search_string"]].head(20).to_dict(orient="records") if len(kras_name_cells) > 0 else [],
    }
except Exception as e:
    output["gene_expression"]["kras_name_search"] = {"error": str(e)}

# ── 5. Check for local .h5ad files ─────────────────────────────────────
import glob
h5ad_files = glob.glob("data/**/*.h5ad", recursive=True)
output["local_h5ad_files"] = h5ad_files

print(json.dumps(output, indent=2, default=str))
