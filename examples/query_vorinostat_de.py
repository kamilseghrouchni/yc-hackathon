#!/usr/bin/env python3
# Example from the hackathon: run from the repository root with LANCEDB_URI and AWS credentials set.
"""Query vorinostat-treated cells: find up/downregulated genes across cell types and concentrations."""
import sys; sys.path.insert(0, "scripts")
import numpy as np
import pandas as pd
from db_connect import get_db

db = get_db()

VORI_UID = "1cc9893f-4998-4445-9da4-2d65823b2477"
print(f"Vorinostat sample_uid: {VORI_UID}")
print(f"  IUPAC: N'-hydroxy-N-phenyloctanediamide  (PubChem CID 5311)")

# --- Step 1: Find vorinostat-treated cells ---
print("\n" + "=" * 60)
print("STEP 1: Find vorinostat-treated cells")
print("=" * 60)

ge_table = db.open_table("gene_expression")
treated_df = ge_table.search().where(
    f"perturbation_search_string LIKE '%SM:{VORI_UID}%'"
).limit(100000).to_pandas()

print(f"Vorinostat-treated cells: {len(treated_df)}")
if len(treated_df) == 0:
    print("No treated cells found. Exiting.")
    sys.exit(0)

print(f"Datasets: {treated_df['dataset_uid'].nunique()}")
print(f"Assays: {treated_df['assay'].unique().tolist()}")

# Concentrations
def get_conc(x):
    if isinstance(x, list) and len(x) > 0:
        return x[0]
    return None

treated_df["conc"] = treated_df["chemical_perturbation_concentration"].apply(get_conc)
print(f"Concentrations (uM): {sorted(treated_df['conc'].dropna().unique())}")

# --- Step 2: Get control cells from same datasets ---
print("\n" + "=" * 60)
print("STEP 2: Get control cells from same datasets")
print("=" * 60)

dataset_uids = treated_df["dataset_uid"].unique()
ds_df = db.open_table("datasets").to_pandas()

all_controls = []
for ds_uid in dataset_uids:
    ctrl = ge_table.search().where(
        f"dataset_uid = '{ds_uid}' AND is_control = true"
    ).limit(50000).to_pandas()
    if not ctrl.empty:
        all_controls.append(ctrl)
        ds_meta = ds_df[ds_df["dataset_uid"] == ds_uid]
        desc = str(ds_meta["dataset_description"].values[0])[:80] if not ds_meta.empty else "?"
        print(f"  Dataset {ds_uid[:12]}...: {len(ctrl)} controls, {desc}")

if not all_controls:
    print("No control cells found.")
    sys.exit(0)

control_df = pd.concat(all_controls, ignore_index=True)
print(f"Total control cells: {len(control_df)}")

# --- Step 3: Compute differential expression (overall) ---
print("\n" + "=" * 60)
print("STEP 3: Compute differential expression (all vorinostat vs control)")
print("=" * 60)

genes_df = db.open_table("genes").to_pandas()
n_genes = genes_df["gene_index"].max() + 1
gene_names = genes_df.set_index("gene_index")["gene_name"]
print(f"Gene space: {n_genes} genes")

def mean_expression(df, n_genes, max_cells=3000):
    """Compute mean expression vector from sparse cell records."""
    if len(df) > max_cells:
        df = df.sample(max_cells, random_state=42)
    total = np.zeros(n_genes, dtype=np.float64)
    count = 0
    for _, row in df.iterrows():
        try:
            indices = np.frombuffer(row["gene_indices"], dtype=np.int32)
            values = np.frombuffer(row["counts"], dtype=np.float32)
            valid = indices < n_genes
            total[indices[valid]] += values[valid]
            count += 1
        except Exception:
            continue
    if count > 0:
        total /= count
    return total, count

print("Computing mean expression for treated cells...")
treated_mean, treated_n = mean_expression(treated_df, n_genes)
print(f"  Used {treated_n} cells")

print("Computing mean expression for control cells...")
control_mean, control_n = mean_expression(control_df, n_genes)
print(f"  Used {control_n} cells")

pseudo = 0.1
lfc = np.log2((treated_mean + pseudo) / (control_mean + pseudo))

top_up_idx = np.argsort(lfc)[-20:][::-1]
top_down_idx = np.argsort(lfc)[:20]

print(f"\n{'='*60}")
print(f"TOP 20 UPREGULATED GENES (vorinostat vs control)")
print(f"{'='*60}")
print(f"{'Gene':<15} {'Log2FC':>10} {'Treated':>12} {'Control':>12}")
print("-" * 50)
for idx in top_up_idx:
    name = gene_names.get(idx, f"gene_{idx}")
    print(f"{name:<15} {lfc[idx]:>10.2f} {treated_mean[idx]:>12.3f} {control_mean[idx]:>12.3f}")

print(f"\n{'='*60}")
print(f"TOP 20 DOWNREGULATED GENES (vorinostat vs control)")
print(f"{'='*60}")
print(f"{'Gene':<15} {'Log2FC':>10} {'Treated':>12} {'Control':>12}")
print("-" * 50)
for idx in top_down_idx:
    name = gene_names.get(idx, f"gene_{idx}")
    print(f"{name:<15} {lfc[idx]:>10.2f} {treated_mean[idx]:>12.3f} {control_mean[idx]:>12.3f}")

# --- Step 4: Breakdown by concentration ---
print(f"\n{'='*60}")
print("STEP 4: Breakdown by concentration")
print(f"{'='*60}")

conc_groups = treated_df.groupby("conc")
for conc, group in sorted(conc_groups, key=lambda x: x[0] if x[0] is not None else -1):
    if conc is None:
        continue
    print(f"\n--- Concentration: {conc} ---")
    print(f"  Cells: {len(group)}")
    g_mean, g_n = mean_expression(group, n_genes, max_cells=2000)
    g_lfc = np.log2((g_mean + pseudo) / (control_mean + pseudo))

    top5_up = np.argsort(g_lfc)[-5:][::-1]
    top5_down = np.argsort(g_lfc)[:5]

    print(f"  Top 5 UP:   ", end="")
    print(", ".join(f"{gene_names.get(i, '?')}({g_lfc[i]:.1f})" for i in top5_up))
    print(f"  Top 5 DOWN: ", end="")
    print(", ".join(f"{gene_names.get(i, '?')}({g_lfc[i]:.1f})" for i in top5_down))

# --- Step 5: Breakdown by dataset (cell type proxy) ---
print(f"\n{'='*60}")
print("STEP 5: Breakdown by dataset / cell type")
print(f"{'='*60}")

for ds_uid in dataset_uids:
    ds_meta = ds_df[ds_df["dataset_uid"] == ds_uid]
    desc = str(ds_meta["dataset_description"].values[0])[:120] if not ds_meta.empty else "unknown"
    ds_treated = treated_df[treated_df["dataset_uid"] == ds_uid]
    ds_control = control_df[control_df["dataset_uid"] == ds_uid]

    print(f"\n--- Dataset: {ds_uid[:12]}... ---")
    print(f"  Description: {desc}")
    print(f"  Treated: {len(ds_treated)}, Control: {len(ds_control)}")

    if len(ds_treated) >= 10 and len(ds_control) >= 10:
        t_mean, _ = mean_expression(ds_treated, n_genes, max_cells=2000)
        c_mean, _ = mean_expression(ds_control, n_genes, max_cells=2000)
        ds_lfc = np.log2((t_mean + pseudo) / (c_mean + pseudo))

        top5_up = np.argsort(ds_lfc)[-5:][::-1]
        top5_down = np.argsort(ds_lfc)[:5]

        print(f"  Top 5 UP:   ", end="")
        print(", ".join(f"{gene_names.get(i, '?')}({ds_lfc[i]:.1f})" for i in top5_up))
        print(f"  Top 5 DOWN: ", end="")
        print(", ".join(f"{gene_names.get(i, '?')}({ds_lfc[i]:.1f})" for i in top5_down))
    else:
        print("  (Too few cells for per-dataset DE)")

print(f"\n{'='*60}")
print("ANALYSIS COMPLETE")
print(f"{'='*60}")
