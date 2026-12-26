# Baseline audit

Baseline commit `f71d32d` contains a five-role LangGraph graph, a legacy case table, a synchronous response contract wrapped in an async route, and a PostgreSQL/pgvector Docker setup. The graph, role boundaries, original case data, and legacy route remain available.

| Findings | Baseline evidence | Change |
|---|---|---|
| F1–F4 | Stubbed graph had no Archivist predecessor. A forced-guilty run hit three rounds. Retry prompts lacked the prior draft and the Judge lacked the requirement. | Archivist is reachable, prior draft and context reach the Defense, requirement reaches the advisory Judge, exhaustion has no passing verdict. |
| F5, F14–F16 | FastAPI absent from baseline manifest and lock. Setup, Makefile and Docker did not share a locked dependency path. | Locked dependencies, setup script, explicit migration command, current Compose commands. |
| F6–F7 | Legacy solutions entered embedding memory without verification. Working context was not read by the proposer. | No embedding writes at legacy completion. Existing data remains with `precedent_verified=false`. Only eligible cases may be retrieved. |
| F8–F9 | Investigator wrote visual content into the original requirement. Prosecutor had a required number of accusations. | Separate visual analysis and review findings with zero findings allowed. |
| F10–F13 | Stored rounds were omitted. Raw provider errors and request text were exposed in errors or logs. Async handler performed blocking service calls. Wildcard CORS included credentials. | Store real round count, use explicit execution state, return generic errors, run the synchronous legacy endpoint in FastAPI's thread pool, protect owner routes and restrict CORS. |
| F17 | pgvector extension depended on initialization SQL. | First Alembic migration installs the extension. Local PostgreSQL upgrade and downgrade were exercised. |
| F18 | README claimed MIT and no license file was present. | License confirmation remains an owner decision. |
| F19 | LangGraph message accumulator and empty routing module had no callers. | Remove the unused accumulator. Keep the empty baseline module outside active routing. |

The supported Groq model documentation lists `openai/gpt-oss-120b`, `openai/gpt-oss-20b`, and the preview multimodal `qwen/qwen3.8-27b`. Configured names can be overridden. Account-level availability and response formats still require live validation. [Groq supported models](https://console.groq.com/docs/models)
