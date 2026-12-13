# The hackathon

| | |
|---|---|
| Event | Bio x AI Hackathon, YC HQ, San Francisco |
| Date | Sunday March 8, 2026, one day (8 AM to 8 PM PT) |
| Hosts | Tamarind Bio and BioRender |
| Sponsors | Anthropic, OpenAI, Modal, Y Combinator |
| Format | Teams formed in the morning, submissions due 6:15 PM, three minute live demos to judges |
| Result | **Winner, Biological Data Infrastructure track** |
| Team | Kamil Seghrouchni (agent, skills, web app) and Ryan Conrad (data layer, atlas, resolvers) |

![Winner banner](../assets/README.jpg)

## Build timeline (March 8, Pacific time)

| Time | Milestone |
|---|---|
| 10:27 | Repository created; atlas ingestion and metadata standardization start |
| 13:22 | First LanceDB build merged |
| 13:43 | 19 skills added (11 pipeline skills, 8 analysis skills) with the master plan ([build_plan.md](build_plan.md)) |
| 14:11 | Skills wired to the LanceDB schema |
| 14:45 | Atlas query library (`src/ych/atlas_search.py`) |
| 15:56 | Web app: terminal style workflow view |
| 16:14 | Trigger descriptions added to the pipeline skills |
| 17:21 | Output modes: download, API endpoint, continue analysis |
| 17:22 | Skills and data layer merged into one repository |
| 18:04 | Last web app commit, eleven minutes before the submission deadline |
| 20:00 | Winners announced |

After the event (March 31 to April 2, 2026) the web app moved to the expanded 121 million cell atlas, gained the live dataset endpoint and summary panel, and the project got its name, pitch README, landing page and demo video.

## Context: AI in March 2026

| Date | Release | Why it matters here |
|---|---|---|
| Oct 2025 | Anthropic launches Agent Skills: folders with a `SKILL.md` that the model loads only when relevant | The format of all 21 PerturbDB skills |
| Oct 20, 2025 | Claude for Life Sciences: connectors to Benchling, PubMed, BioRender, 10x Genomics and Synapse, plus a single cell RNA QC skill | Biology becomes a stated priority for frontier labs; that QC skill ships in this repo |
| Nov 2025 | Anthropic engineering posts on code execution with MCP and the Tool Search tool: tool definitions can take 50,000+ tokens before any work starts | The context problem PerturbDB answers with skills loaded on demand |
| Dec 9, 2025 | MCP moves to the Linux Foundation's new Agentic AI Foundation, with more than 10,000 published MCP servers | MCP at its peak of adoption |
| Dec 18, 2025 | Agent Skills becomes an open standard, adopted by VS Code, GitHub, Cursor and Codex | Skills portable across agents |
| Jan 2026 | Claude Code adds tool search for MCP | MCP borrows the on demand pattern |
| Jan 30, 2026 | Claude Cowork plugins, including one for biology research | Agents sold as products for specific jobs |
| Feb 5, 2026 | Claude Opus 4.6, with a 1M token context window in beta and agent teams in Claude Code | Frontier model of the day |
| Feb 17, 2026 | Claude Sonnet 4.6 | |
| Feb 19, 2026 | Gemini 3.1 Pro | |
| Mar 5, 2026 | GPT 5.4, with a 1M token context window and tool search in the API | Three days before the hackathon |
| **Mar 8, 2026** | **This hackathon** | |

The hackathon landed at the peak of MCP: the protocol had just moved to a neutral foundation and counted more than 10,000 servers, while builders were hitting the cost of loading every tool definition into context. The answer of the moment was progressive disclosure, through tool search for MCP tools and skills for know how. PerturbDB sits on that line. It uses no MCP server: the agent discovers and loads only the skills a question needs, and data is served through a REST endpoint and a Python API built for agents.

The web app ran on Claude Sonnet 4 (May 2025) at the time; the model is now configurable.

### Sources

* [Introducing Claude Opus 4.6](https://www.anthropic.com/news/claude-opus-4-6), Anthropic
* [Donating the Model Context Protocol and establishing the Agentic AI Foundation](https://www.anthropic.com/news/donating-the-model-context-protocol-and-establishing-of-the-agentic-ai-foundation), Anthropic
* [Code execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp) and [Advanced tool use](https://www.anthropic.com/engineering/advanced-tool-use), Anthropic Engineering
* [Claude for Life Sciences](https://www.anthropic.com/news/claude-for-life-sciences), Anthropic
* [Agentic AI Foundation announcement](https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation), Linux Foundation
* [Anthropic opens the Agent Skills standard](https://venturebeat.com/ai/anthropic-launches-enterprise-agent-skills-and-opens-the-standard), VentureBeat
* [Introducing GPT 5.4](https://openai.com/index/introducing-gpt-5-4/), OpenAI
* [Gemini 3.1 Pro on Google Cloud](https://cloud.google.com/blog/products/ai-machine-learning/gemini-3-1-pro-on-gemini-cli-gemini-enterprise-and-vertex-ai), Google Cloud
* [Claude Cowork plugins and the software selloff](https://www.deeplearning.ai/the-batch/claude-cowork-plugins-trigger-a-saas-stock-selloff-but-partnerships-lead-to-slight-rebound), The Batch
