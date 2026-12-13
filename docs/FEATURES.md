# Features

Everything the prototype does, where it lives, and how honest each piece is. Screenshots come from the demo video on the [landing page](https://kamilseghrouchni.github.io/yc-hackathon/), recorded in April 2026.

## The demo, step by step

The video runs one question: which genes go up and down in cells treated with vorinostat, and how does that change across cell types and concentrations. The run takes 22 tool steps and 104.9 seconds; the video is sped up.

| Video time | What happens | Screenshot |
|---|---|---|
| 0:00 | Welcome card with four example questions; the question is typed | [01](screenshots/01_welcome.jpg) |
| 0:12 | Workflow terminal opens: skills discovered and loaded (gene resolver, scanpy), then the analysis plan | [02](screenshots/02_workflow_terminal.jpg) |
| 0:21 | Eight database searches: publications, small molecules, paper sections, datasets | [02](screenshots/02_workflow_terminal.jpg) |
| 0:30 | Three assessors score the sciPlex paper (Srivatsan et al., Science); Assessor Alpha's card shows six score bars and a justification | [03](screenshots/03_assessor_card.jpg) |
| 0:45 | Convergence panel: strong agreement, consensus 4.37 of 5, one dot per assessor on each dimension, recommendation INCLUDE | [04](screenshots/04_convergence_panel.jpg) |
| 0:48 | Dataset matching and cell sampling, then preprocessing | [04](screenshots/04_convergence_panel.jpg) |
| 1:03 | Output options open by themselves: A549 vorinostat dataset (24,262 cells by 19,177 genes), Download tab | [05](screenshots/05_output_download.jpg) |
| 1:10 | API Endpoint tab: `query_vorinostat_cells`, argument table, curl example | [06](screenshots/06_output_endpoint.jpg) |
| 1:18 | Summary: paper verdict, dataset facts, findings, next steps, limitations, confidence | [07](screenshots/07_summary.jpg) |

Built but not shown in the video: the plan card, paper cards and dataset table behind each step, the Beta and Gamma assessor cards, Try it live on the endpoint, and the Continue Analysis tab.

## Web app

**Chat and layout**
* Welcome card with four example questions that send on click.
* Sidebar with New Analysis (reloads the page) and three explainer cards.
* Input that grows with the text, Enter to send, Shift Enter for a new line, Stop while the agent runs.
* Error banner when the stream fails; light markdown rendering for answers.

**Workflow terminal**
* Every tool call becomes a terminal line, grouped into eight phases: Loading Skills, Analysis Plan, Database Search, Paper Assessment, Convergence Check, Gene Expression Analysis, Preprocessing, Output Options.
* Live timer, per step and per phase durations, completed of total steps.
* Agent narration before the first tool shows as log lines; the final write up moves into a Summary panel.
* The running phase and the last phase stay open; the output step opens when done.
* Assessor calls for a paper sit under one parent line.
* Any finished step expands into a card: plan, paper cards, dataset table, assessor card, convergence panel, dataset matches and cell sample, output options.

**Agent steps**
| Step | What it does | Real or simulated |
|---|---|---|
| Skill discovery and loading | Scores 21 skills by keyword, loads the matching `SKILL.md` files from disk | Real |
| Analysis plan | Numbered plan with a perturbation type badge | Written by the model |
| Database search | Full text search with a SQL LIKE fallback over publications, sections, datasets, genetic perturbations and small molecules | Real queries |
| Paper assessment | Three personas (alpha: statistics and design; beta: biology; gamma: data quality and methods) score six dimensions; the weighted score is computed in code | Scores written by one model playing three roles |
| Convergence | Per dimension standard deviation, agreement level, consensus score, majority recommendation, aggregated red flags | Real math |
| Gene expression | Matches datasets by description and samples up to 20 real cells from the chosen one | Real data; no differential expression here |
| Preprocessing | Lists the steps that would run | Simulated in the web app; real in Claude Code |
| Output options | Download, API Endpoint and Continue tabs | See below |

**Output modes**
* Download: planned `.h5ad` path and dataset `SKILL.md` path with Copy Path buttons. The web app does not write these files; the Claude Code pipeline does.
* API Endpoint: registers `GET /api/datasets/<name>` that returns real cells for the dataset (50 rows by default, at most 100). Shows the argument table, a curl example, Try it live, Show Example and Copy cURL.
* Continue Analysis: one card per follow up analysis with a Run button that sends that analysis back into the chat.

**Routes**
* `POST /api/chat` streams the agent.
* `GET /api/datasets` lists registered endpoints.
* `GET /api/datasets/<name>` returns cells. Filters the cells table rejects are dropped and reported in the response.

## Claude Code skills pack

* `CLAUDE.md` protocol: status lines only in the main thread, heavy work in subagents, assessors in parallel, scripts written to files then removed.
* Pipeline skills: query understanding, paper search, concurrent assessment, quality rubric, agent spawning protocol, perturbation type router, dataset preprocessing, result schema validator, output routing, downstream skills generator, LanceDB query.
* Quality rubric: six dimensions weighted 0.20, 0.20, 0.20, 0.15, 0.15, 0.10 (experimental design, data quality, perturbation characterization, reproducibility, biological relevance, analytical methods); red flags such as retraction or missing controls force a score of 1. Assessors research the platforms and methods a paper used and list confounders.
* Router: chemical, CRISPR, RNAi and combinatorial routes, each with preprocessing parameters and an analysis focus.
* Preprocessing script: QC filters, normalization, 3,000 variable genes, PCA, UMAP, Leiden clustering, Wilcoxon or t test differential expression.
* Schema validator script: checks QC columns, layers, embeddings, metadata and differential expression fields, returns pass or fail JSON.
* Dataset skill generator: writes a `SKILL.md` per processed dataset and an index of them.
* Resolvers: gene identifiers through Bionty ontologies, compounds to PubChem CIDs.
* Imported analysis skills: scanpy, AnnData, scvi tools, scVelo, CELLxGENE Census, UMAP, PyDESeq2, single cell RNA QC.

## Python data API

`query_cells`, `cells_to_anndata`, `fetch_dataset_context`, `save_query_results`, `find_datasets_by_molecule`, `find_datasets_by_gene`, `get_cells_for_molecule`, and `AtlasQuery` with concentration filters through DuckDB. See [ARCHITECTURE.md](ARCHITECTURE.md).

## Known limitations

* The three assessors in the web app are one model called three times with different personas; real parallel assessors exist only in the Claude Code path.
* Preprocessing and file export are simulated in the web app.
* Endpoints live in memory and vanish when the server restarts; there is no chat history.
* The atlas buckets were created for the hackathon and may no longer be reachable.
* One question costs about 22 tool steps and close to two minutes.
