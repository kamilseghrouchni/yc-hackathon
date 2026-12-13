# Architecture

PerturbDB has one data layer and two ways in: a Claude Code skills pack and a Next.js web app. Both drive the same pipeline.

```mermaid
flowchart LR
  Q["Scientist question"] --> A
  subgraph Agent["Agent: Claude Code skills or the web app"]
    A["Query understanding"] --> B["Paper search"]
    B --> C["Three assessors"]
    C --> D["Convergence check"]
    D --> E["Perturbation type router"]
    E --> F["Preprocessing"]
    F --> G["Schema validation"]
    G --> H["Output routing"]
  end
  B <--> DB[("LanceDB atlas on S3")]
  F <--> DB
  H --> O1["h5ad, CSV, JSON files"]
  H --> O2["REST endpoint"]
  H --> O3["Follow up analysis"]
  H --> O4["Dataset SKILL.md for later sessions"]
```

## Repository map

| Path | What it holds |
|---|---|
| `.claude/skills/` | 21 agent skills: 11 pipeline skills, 2 resolvers, 8 imported analysis skills ([notices](../THIRD_PARTY_NOTICES.md)) |
| `CLAUDE.md` | How Claude Code runs the pipeline: subagents for heavy work, assessors in parallel, status lines only in the main thread |
| `src/ych/` | Python data layer: LanceDB schema, ingestion helpers, query API for agents |
| `scripts/` | Index builder, connection helper, database inspector |
| `examples/` | Query scripts run during the hackathon (vorinostat, KRAS in A549) |
| `webapp/` | Next.js chat app that runs the pipeline with the Vercel AI SDK |
| `docs/` | Landing page (GitHub Pages), these docs, screenshots, the build plan |
| `tests/` | Smoke tests that run without the atlas |

## Data layer

LanceDB on S3 stores papers, datasets and cells side by side, so an agent can go from a question to a paper to the cells it describes without leaving one database.

**Schema** (`src/ych/schema.py`):

| Table | One row per | Notes |
|---|---|---|
| `publications` | paper section | Denormalized: title, journal and date repeat on each section, so text search needs no join |
| `datasets` | dataset and feature space | Accession, description, cell count, measured feature indices; linked to papers by PMID |
| `gene_expression` | cell | Sparse counts stored as bytes (int32 gene indices, float32 counts) plus perturbation metadata |
| `image_feature_vectors` | cell | Dense image features, same metadata |
| `genes`, `image_features`, `molecules` | feature or compound | Registries: gene index and Ensembl ID, PubChem CID |

**Perturbation tokens.** Every cell row carries a generated string such as `SM:<molecule uid> GENE_ID:42 METHOD:CRISPRi`. A full text index on it (whitespace tokenizer, no stemming, no lowercasing) turns "all cells treated with vorinostat" into a single indexed lookup. Scalar indexes cover dataset, assay and the control flag (bitmap). `scripts/create_indexes.py` builds them all.

**Query API** (`src/ych/atlas_search.py`): `query_cells` (SQL WHERE plus token search), `cells_to_anndata` (rebuilds AnnData per dataset), `fetch_dataset_context` (dataset plus every section of its paper, ready for an LLM), `find_datasets_by_molecule`, `find_datasets_by_gene`, `get_cells_for_molecule`.

**Two layouts.** The Python package and skills use the schema above. The web app, since its March 31, 2026 update, reads an expanded atlas with tables `publications`, `publication_sections`, `datasets`, `genetic_perturbations`, `small_molecules` and a 121 million row `cells` table. Both locations come from `LANCEDB_URI`. The S3 buckets were set up for the hackathon and may not be reachable any more; any LanceDB built with this schema works.

## Web app

```mermaid
sequenceDiagram
  participant U as Browser
  participant R as /api/chat
  participant M as Claude (ToolLoopAgent)
  participant T as Tools
  participant L as LanceDB
  U->>R: question (useChat stream)
  R->>M: system prompt and 9 tools, up to 40 steps
  loop each step
    M->>T: tool call
    T->>L: query (60 s timeout)
    L-->>T: rows
    T-->>M: result
    M-->>U: streamed tool part, drawn as a terminal line
  end
  M->>T: routeOutput registers /api/datasets/<name>
  U->>R: GET /api/datasets/<name> returns real cells
```

* **Tools** (`webapp/src/lib/ai/tools.ts`): `discoverSkills`, `loadSkill`, `planAnalysis`, `queryDatabase`, `assessPaper`, `convergenceCheck`, `analyzeGeneExpression`, `preprocessDataset`, `routeOutput`.
* **Skills on demand** (`webapp/src/lib/ai/skills.ts`): a registry of the 21 skills scored by keyword match; `loadSkill` reads the real `SKILL.md` from the repository root, so only the skills a question needs enter the context.
* **Scoring** (`webapp/src/lib/scoring/`): weighted rubric score per assessor and per dimension standard deviation across assessors; strong agreement below 0.5 on every dimension, moderate below 1.0, divergent otherwise.
* **Workflow view** (`webapp/src/lib/workflow/phases.ts`): maps every tool call to one of eight phases and groups assessor calls under their paper.
* **Endpoint registry** (`webapp/src/lib/endpoint-registry.ts`): in memory, cleared on restart.

## Claude Code path

Open the repository in Claude Code and ask a perturbation biology question. `CLAUDE.md` tells Claude to run the pipeline skills in order, spawn the three assessors as parallel subagents with web search for methods research, run `dataset-preprocessing-workflow/scripts/preprocess.py` on real data, validate the result, and write a dataset skill so later sessions know the processed data exists.

## Configuration

| Variable | Used by | Purpose |
|---|---|---|
| `LANCEDB_URI` | Python, web app | Atlas location (local folder or `s3://` URI) |
| `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_DEFAULT_REGION` | Python, web app | Needed for S3 |
| `ANTHROPIC_API_KEY` or `ANTHROPIC_GATEWAY_API_KEY` with `ANTHROPIC_BASE_URL` | web app | Model access |
| `ANTHROPIC_MODEL` | web app | Orchestrator model; the hackathon used `claude-sonnet-4-20250514` |
| `LANCEDB_QUERY_TIMEOUT_MS` | web app | Per query timeout, default 60000 |

Templates: [`.env.example`](../.env.example) and [`webapp/.env.example`](../webapp/.env.example).
