# PerturbDB

**Public perturbation biology data, ready for agents.** Ask a question in plain language; PerturbDB finds the papers, has three assessors vet them, pulls the matching single cell data and hands it back as a file, a callable endpoint, or a follow up analysis.

> **Hackathon prototype.** Built in one day at the YC Bio x AI Hackathon (March 8, 2026) by Kamil Seghrouchni and Ryan Conrad. **Winner, Biological Data Infrastructure track.** [Live page and demo video](https://kamilseghrouchni.github.io/yc-hackathon/) · [Story and context](docs/HACKATHON.md)

![YC Bio x AI Hackathon, Biological Data Infrastructure track winner](./assets/README.jpg)

## Why

Thousands of single cell, CRISPR and drug perturbation datasets are public, but they were never built for AI agents. Papers point to their data loosely, experiments from different labs are never reconciled, preprocessing choices decide which signal survives, and finding the right dataset takes an expert. Long agent chains make it worse: a bad source at step one degrades every step after it.

PerturbDB is the missing layer: a curated atlas that links papers to their datasets and cells, plus an agent that sources, vets, preprocesses and delivers the data in one workflow.

## Demo

[Watch the demo](https://kamilseghrouchni.github.io/yc-hackathon/) (about 90 seconds): *"What genes are upregulated and downregulated in cells treated with vorinostat? How does this change across cell types and concentrations?"*

| Skills load, searches run | Three assessors converge | Data delivered as an endpoint |
|---|---|---|
| ![Workflow terminal](docs/screenshots/02_workflow_terminal.jpg) | ![Convergence panel](docs/screenshots/04_convergence_panel.jpg) | ![API endpoint](docs/screenshots/06_output_endpoint.jpg) |

Every feature, with what is real and what is simulated: [docs/FEATURES.md](docs/FEATURES.md).

## How it works

```mermaid
flowchart LR
  Q["Question"] --> A["Query understanding"] --> B["Paper search"] --> C["Three assessors"] --> D["Convergence"]
  D --> E["Router and preprocessing"] --> F["Output: file, endpoint, follow up, dataset skill"]
  B <--> DB[("LanceDB atlas")]
  E <--> DB
```

* **Data sourcing and vetting.** Three assessors score each paper on six weighted dimensions (design, data quality, perturbation characterization, reproducibility, biological relevance, analytical methods). A convergence check flags disagreement; red flags such as retraction or missing controls sink the score.
* **Skills on demand.** 21 agent skills (pipeline, resolvers, scanpy, scvi tools, PyDESeq2, RNA velocity and more). The agent loads only the ones a question needs.
* **Callable data.** After a run the app registers `GET /api/datasets/<name>`, returning real cells for the dataset, for scientists and downstream agents alike.
* **Analysis ready output.** QC, normalization, variable genes, PCA, UMAP, clustering and differential expression, delivered as `.h5ad`.

Atlas at demo time: 15 vetted papers, 45 datasets, about 121 million cells, 126k genetic perturbations and 548 small molecules, in LanceDB on S3. Details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Quickstart

All three entry points read the atlas location from `LANCEDB_URI` (see [`.env.example`](.env.example)). The hackathon buckets may no longer be reachable; any LanceDB built with [`src/ych/schema.py`](src/ych/schema.py) works.

**1. Claude Code (the full pipeline).** Open the repository in Claude Code and ask a perturbation biology question. [`CLAUDE.md`](CLAUDE.md) and [`.claude/skills/`](.claude/skills) do the rest: parallel assessor subagents, real preprocessing, a dataset skill for later sessions.

**2. Python API.**
```bash
pip install -e ".[dev]"
python scripts/db_connect.py          # connectivity check
python examples/resolve_vorinostat.py # find a compound, its cells and datasets
```
```python
import lancedb
from ych.atlas_search import DB_URI, query_cells, cells_to_anndata

db = lancedb.connect(DB_URI)
cells = query_cells(db, where="is_control = true", fts_query="GENE_ID:42", limit=500)
adatas = cells_to_anndata(db, cells)  # one AnnData per dataset
```

**3. Web app.**
```bash
cd webapp
cp .env.example .env.local   # add your Anthropic key and atlas location
npm ci && npm run dev        # http://localhost:3000
```

## Repository map

| Path | Contents |
|---|---|
| [`.claude/skills/`](.claude/skills) | The 21 agent skills |
| [`src/ych/`](src/ych) | LanceDB schema, ingestion helpers, query API |
| [`scripts/`](scripts) | Index builder, connection helper, database inspector |
| [`examples/`](examples) | Query scripts run during the hackathon |
| [`webapp/`](webapp) | Next.js chat app (Vercel AI SDK, Claude) |
| [`docs/`](docs) | Landing page, architecture, features, hackathon story, build plan, screenshots |
| [`tests/`](tests) | Smoke tests (`pytest`) |

## Real and simulated

This is a one day prototype. In the web app the three assessors are one model playing three personas, and preprocessing and file export are described rather than run; the Claude Code path runs real parallel subagents and the real preprocessing script. Endpoints are kept in memory. The full list is in [docs/FEATURES.md](docs/FEATURES.md#known-limitations).

## Stack

| Layer | Technology |
|---|---|
| Agent | Claude (Sonnet 4 at the hackathon, configurable), Vercel AI SDK `ToolLoopAgent`, Claude Code with Agent Skills |
| Frontend | Next.js 16, React 19, TypeScript, Tailwind CSS 4 |
| Data | LanceDB on S3 (vector, full text and scalar indexes), PyArrow, Polars, DuckDB |
| Analysis | scanpy, AnnData, scvi tools, PyDESeq2, scVelo |

## Credits

Kamil Seghrouchni built the agent pipeline, the pipeline skills and the web app. Ryan Conrad built the atlas, the data layer and the gene and molecule resolvers. Imported skills keep their authors and licenses: see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## License

MIT, see [LICENSE](LICENSE). Imported skills keep their own licenses, listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
