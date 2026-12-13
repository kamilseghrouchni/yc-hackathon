# Third party notices

PerturbDB bundles agent skills written by others. They keep their original
authors and licenses; only the skills listed under "Built for PerturbDB" were
written for this project.

## Imported skills

| Skill folder (`.claude/skills/`) | Source | License |
|---|---|---|
| `anndata`, `cellxgene-census`, `pydeseq2`, `scanpy`, `scvelo`, `scvi-tools`, `umap-learn` | [K-Dense-AI/claude-scientific-skills](https://github.com/K-Dense-AI/claude-scientific-skills) (now `scientific-agent-skills`) | MIT for the collection; each `SKILL.md` also names the license of the library it documents |
| `single-cell-rna-qc` | [anthropics/life-sciences](https://github.com/anthropics/life-sciences), released with Claude for Life Sciences (October 2025) | Apache 2.0 |

The libraries these skills drive (scanpy, AnnData, scvi-tools, scVelo,
CELLxGENE Census, umap-learn, PyDESeq2) are separate projects under their own
licenses and are not redistributed here.

## Built for PerturbDB

Pipeline skills by Kamil Seghrouchni: `agent-spawning-protocol`,
`concurrent-assessment-workflow`, `dataset-preprocessing-workflow`,
`downstream-agent-skills-generator`, `output-routing-workflow`,
`paper-search-workflow`, `perturbation-type-router`, `quality-rubric`,
`query-understanding-workflow`, `result-schema-validator`.

Data skills by Ryan Conrad: `gene-resolver`, `molecule-resolver`;
`lancedb-query` by both.
