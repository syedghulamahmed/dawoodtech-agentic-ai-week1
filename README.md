# Agentic AI Assistant — DawoodTech Weeks 1–3

A progressive Python agent system developed across three phases: a hand-written LLM tool-calling assistant (Week 1), document-grounded RAG with persistent Chroma retrieval and user-scoped SQLite memory (Week 2), and model-directed multi-hop Agentic RAG exposed through a Model Context Protocol (MCP) server (Week 3). Gemini powers the live LLM and embedding workflows; Python validates tool arguments, bounds search operations, and checks source citations.

> **Security:** This repository contains no API keys. Put credentials in a local `.env` file. Never commit that file or publish secrets.



## Current project status — Week 3

**Week 3: Agentic RAG and MCP is implemented and has passed the recorded local functional checks.** The repository includes the agentic retrieval loop, Gemini embeddings, persistent Chroma indexing, source-aware citations/refusals, SQLite memory access, and an MCP server.

| Verified locally on 12 December 2026 | Recorded evidence |
|---|---|
| Environment | `uv 0.13.13`; 123 packages installed |
| Automated tests | `uv run pytest` — **35 passed** |
| Lint | `uv run ruff check .` — **All checks passed** |
| Document ingestion | **15 chunks** in the persistent Chroma collection |
| Agentic RAG CLI | Live Gemini answer; one `search_docs` call; five source chunks returned |
| MCP tools | `search_docs`, `add_note`, and `list_notes` returned successful Inspector calls |
| MCP resources | `documents://catalog` and `document://embeddings-rag.md` read successfully |
| MCP prompt | `grounded_research` returned successfully through `prompts/get` |

Detailed evidence, commands, scope, and outstanding items: [docs/week3-verification.md](docs/week3-verification.md).

**Still outstanding for submission:** add the supplied seven MCP Inspector screenshots to `docs/screenshots/` and push them; complete any required separate MCP-host demonstration; and record/submit the Week 3 demo video. The actual `uv.lock` and populated evaluation CSV are committed. All 15 evaluation answers have been checked against their expected source documents; ten multi-hop answers are source-supported and five unanswerable questions were appropriately refused. Row-level qualitative review notes are in `eval/week3-results.csv` and the verification report. No numeric correctness score is fabricated.

## Features

- Gemini via Google's OpenAI-compatible API, or Ollama via its OpenAI-compatible local endpoint.
- Three required tool categories:
  - **Weather:** current conditions from Open-Meteo.
  - **Calculator:** restricted AST arithmetic; no Python `eval()`.
  - **SQLite notes:** save and search notes.
- Four callable functions: `get_weather`, `calculate`, `save_note`, and `search_notes`.
- Pydantic-generated JSON schemas for tool arguments.
- Hand-written agent loop with tool-call IDs, tool execution, observations, error handling, and a configurable step limit.
- Final Pydantic `AnswerSummary` with `answer`, `tools_used`, and `confidence`.
- Fifteen live evaluation prompts, three-run capture, and system-prompt comparison scripts.
- Deterministic offline mock demo for testing application plumbing without an API key.

## Architecture

```mermaid
flowchart TD
    U[User] --> A[Python Agent Loop]
    A --> L[Gemini or Ollama]
    L -->|Tool call + JSON args| V[Pydantic validation]
    V --> R[Tool registry]
    R --> W[Open-Meteo]
    R --> C[Safe calculator]
    R --> S[SQLite notes]
    W --> O[Observation]
    C --> O
    S --> O
    O -->|Tool result + matching call ID| A
    L -->|Final JSON| P[Pydantic AnswerSummary]
    P --> F[Validated answer]
```

The model does not execute Python. It requests a named function and JSON arguments; the application validates and runs the function, then sends the result back with the corresponding tool-call ID.

## Requirements

- Python 3.11+
- [uv](https://docs.astral.sh/uv/)
- One provider: [Gemini API key](https://aistudio.google.com/app/apikey) or local [Ollama](https://ollama.com/)

## Windows setup — Gemini

Open PowerShell in the repository directory:

```powershell
uv sync --extra dev
Copy-Item .env.example .env
notepad .env
```

Set your private key in `.env`:

```dotenv
LLM_PROVIDER=gemini
LLM_API_KEY=YOUR_PRIVATE_GEMINI_KEY
LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
LLM_MODEL=gemini-3.5-flash-lite
```

Then run:

```powershell
uv run agentic-assistant
```

Try these prompts:

- What is the current weather in Multan, Pakistan?
- Calculate (235 * 17) + 918.
- Remember that the Week 1 assignment is due on 23 November 2026.
- Find my note about the Week 1 assignment.

The validated response has this shape:

```json
{
  "answer": "The requested result...",
  "tools_used": ["calculate"],
  "confidence": 0.95
}
```

The application replaces the model's `tools_used` field with the names of tools actually executed.

## Alternative setup — Ollama

Install Ollama and pull a tool-capable model. A small starting point is Qwen 3 4B:

```powershell
ollama pull qwen3:4b
Copy-Item .env.example .env
```

Set these values in `.env`:

```dotenv
LLM_PROVIDER=ollama
LLM_API_KEY=ollama
OLLAMA_BASE_URL=http://localhost:11434/v1
LLM_MODEL=qwen3:4b
```

Keep Ollama running, then execute `uv run agentic-assistant`. The client omits `tool_choice` for Ollama compatibility.

## Offline demo — no API key

```powershell
uv run agentic-assistant --demo
```

This uses a deterministic mock provider to exercise calculator and SQLite flows. **It is not a live Gemini/Ollama inference and must not be presented as such.**

## Week 1 learning notes

The learning-phase summaries, workflows-versus-agents reading notes, Gemini OpenAI-compatibility feature notes, and ReAct reason/act/observe explanation are in [docs/learning-notes.md](docs/learning-notes.md). Detailed provider compatibility notes are in [docs/gemini-compatibility.md](docs/gemini-compatibility.md).

## Tests and live evidence

Run unit tests:

```powershell
uv run pytest
```

Run all 15 questions against your configured live provider:

```powershell
uv run python scripts/run_eval.py
```

This generates `tests/results.json` and `tests/results.md`, recording the actual tools executed. The expected tools in `tests/questions.md` are expectations, not proof of execution. Review answers and tool results, not just PASS counts.

Capture three real provider runs (weather, calculator, SQLite):

The script also inserts the actual timestamped provider outputs into the README under a generated section, satisfying the task's three-run log requirement. It never fabricates logs; the section appears only after a successful live capture.

```powershell
uv run python scripts/capture_live_runs.py
```

Compare three system prompts on the same user request:

```powershell
uv run python scripts/compare_prompts.py
```

These scripts require a configured live provider. Reviewed evaluation, run-log, and prompt-comparison evidence from 17 November 2026 is versioned in this repository. Local secrets, SQLite data, virtual environments, and raw agent logs remain excluded.

## Project layout

```text
.
├── .env.example
├── .gitignore
├── README.md
├── pyproject.toml
├── src/agentic_assistant/
│   ├── agent.py
│   ├── cli.py
│   ├── config.py
│   ├── mock_provider.py
│   ├── models.py
│   └── tools.py
├── scripts/
│   ├── capture_live_runs.py
│   ├── compare_prompts.py
│   └── run_eval.py
├── tests/
│   ├── questions.json
│   ├── questions.md
│   ├── test_agent_loop.py
│   ├── test_tools.py
│   └── test_weather.py
└── docs/
    ├── demo-recording-guide.md
    ├── gemini-compatibility.md
    ├── implementation-report.md
    ├── learning-notes.md
    └── prompt-comparison.md
```

## Configuration

| Variable | Purpose | Default |
|---|---|---|
| `LLM_PROVIDER` | `gemini` or `ollama` | `gemini` |
| `LLM_API_KEY` | Private provider key | Required for Gemini |
| `LLM_BASE_URL` | Gemini compatible endpoint | Google endpoint |
| `OLLAMA_BASE_URL` | Local Ollama endpoint | `http://localhost:11434/v1` |
| `LLM_MODEL` | Provider model | `gemini-3.5-flash-lite` / `qwen3:4b` |
| `LLM_TEMPERATURE` | Sampling control | `0.2` |
| `LLM_MAX_TOKENS` | Output token limit | `900` |
| `MAX_AGENT_STEPS` | Agent loop bound | `6` |
| `SQLITE_PATH` | Notes database | `.data/notes.db` |
| `LOG_PATH` | Runtime log | `logs/agent.log` |

## Security and reliability

- `.env`, virtual environments, local SQLite data, runtime logs, and generated provider outputs are excluded by `.gitignore`.
- Never commit API keys, personal notes, private prompts, or screenshots containing credentials.
- Pydantic validates tool arguments before execution.
- Calculator parses a restricted AST and does not execute arbitrary Python.
- SQLite uses parameterized SQL.
- Network calls have timeouts.
- The OpenAI client retries transient provider errors up to four times using its backoff policy; persistent HTTP 503 responses can still occur during provider-capacity incidents.
- The OpenAI-compatible client retries transient provider failures up to four times; persistent 503 responses can still occur during Google service-capacity incidents.
- The agent loop has a configurable maximum step count.
- Final output is parsed and validated with Pydantic.

## Learning references

- [Gemini API — OpenAI compatibility](https://ai.google.dev/gemini-api/docs/openai)
- [Gemini API — Function calling](https://ai.google.dev/gemini-api/docs/function-calling)
- [Anthropic — Building effective agents](https://www.anthropic.com/research/building-effective-agents)
- [Yao et al. — ReAct paper](https://arxiv.org/abs/2210.03629)
- [Open-Meteo API](https://open-meteo.com/en/docs)
- [Ollama OpenAI compatibility](https://github.com/ollama/ollama/blob/main/docs/api/openai-compatibility.mdx)

## Internship submission checklist

- [x] Configure Gemini and complete a genuine live request using gemini-3.5-flash-lite.
- [x] Run all 15 live evaluation questions: **15/15 expected-tool checks passed** (tests/results.md).
- [x] Run the three-prompt comparison and record observations (docs/prompt-comparison-results.md).
- [x] Capture three real provider runs: weather, calculator, and SQLite notes (logs/live_runs.md).
- [x] Record a terminal demonstration with the API key hidden (41-second screen recording captured on 17 November 2026; submit the MP4 separately through TaskDesk).
- [x] Publish source code and reviewed evidence in a public GitHub repository.
- [ ] Submit the repository and demo video through TaskDesk and request supervisor approval.

## Verified live evidence — 17 November 2026

- **Provider:** Google Gemini OpenAI-compatible API
- **Model:** gemini-3.5-flash-lite
- **Local automated tests:** 14 passed on the Windows environment.
- **Live evaluation:** 15/15 expected-tool selection checks passed; no request errors were recorded. See tests/results.md and tests/results.json.
- **Live tool demonstrations:** weather (get_weather), arithmetic (calculate), and note creation (save_note) completed through the model-driven agent loop. See logs/live_runs.md.
- **Prompt comparison:** three system prompts were tested against the same BFS/DFS request. See docs/prompt-comparison-results.md.

The 15/15 result measures expected tool selection, not comprehensive factual correctness. Review the recorded answers before relying on them. A 41-second terminal screen recording demonstrating all three tools was captured on 17 November 2026; it is to be attached separately when completing the TaskDesk submission.

<!-- BEGIN GENERATED LIVE RUN LOGS -->
## Live provider run logs

> Actual runs against the configured provider. These are live Gemini responses, not offline mock-provider output.

- **Provider:** gemini
- **Model:** gemini-3.5-flash-lite
- **Timestamp:** 2026-11-17T20:31:45+05:00

## Run 1 — Weather

**User request:** What is the current weather in Multan, Pakistan?

**Validated output:**

~~~json
{
  "answer": "The current weather in Multan, Pakistan is 23.3°C with clear skies (0% cloud cover), relative humidity at 30%, wind speed at 11.2 km/h from the east-northeast, and no precipitation.",
  "tools_used": ["get_weather"],
  "confidence": 1.0
}
~~~

## Run 2 — Calculator

**User request:** Calculate (235 * 17) + 918.

**Validated output:**

~~~json
{
  "answer": "4913",
  "tools_used": ["calculate"],
  "confidence": 1.0
}
~~~

## Run 3 — SQLite notes

**User request:** Save a note titled 'DawoodTech live demo' with content 'The agent loop executed on a live provider'.

**Validated output:**

~~~json
{
  "answer": "Successfully saved the note titled 'DawoodTech live demo'.",
  "tools_used": ["save_note"],
  "confidence": 1.0
}
~~~
<!-- END GENERATED LIVE RUN LOGS -->


---

# Week 2 — Context, Memory and RAG

The Week 2 extension adds a document-grounded assistant to the Week 1 agent project. It uses Gemini text embeddings, a persistent local Chroma collection, SQLite memory scoped by user ID, citation checks, refusal behavior, history compaction, and a Streamlit interface.

## Week 2 architecture

```mermaid
flowchart TD
  D[PDF / DOCX / TXT / MD] --> E[Text extraction]
  E --> C[Chunking + source metadata]
  C --> V[Gemini RETRIEVAL_DOCUMENT embeddings]
  V --> DB[(Persistent Chroma)]
  Q[User question] --> QE[Gemini RETRIEVAL_QUERY embedding]
  QE --> R[Top-k cosine retrieval]
  DB --> R
  R --> P[Grounded prompt + source IDs]
  M[(SQLite user memory)] --> P
  H[Conversation history] --> T[Token budget check]
  T -->|Over budget| S[Summarize older turns]
  S --> P
  T -->|Within budget| P
  P --> L[Gemini chat model]
  L --> A[JSON answer + citation IDs]
  A --> X[Validate citation IDs]
  X --> O[Answer with sources or refusal]
```

## What's implemented

- **Document ingestion:** PDF, DOCX, TXT, and Markdown extraction; page/source metadata; deterministic overlapping chunk IDs.
- **Persistent retrieval:** Chroma `PersistentClient`, cosine distance, Gemini `gemini-embedding-001`, `RETRIEVAL_DOCUMENT` for chunks and `RETRIEVAL_QUERY` for user searches.
- **Grounded answers:** top-k retrieval, source IDs, filename/page/chunk citations, and a configurable similarity threshold.
- **Refusal path:** refuses unsupported answers and rejects citations that do not correspond to retrieved source IDs.
- **Long-term memory:** SQLite upsert/search/delete tools keyed by the application-provided user ID; the model-facing tool schema deliberately has no user-ID parameter.
- **Context compaction:** token estimate, LLM summary for older messages, recent messages kept verbatim, and before/after token measurements.
- **Simple UI:** Streamlit uploads, indexing, document chat, citation display, memory controls, and compaction metrics.
- **Learning/evaluation material:** six sample documents, ten-sentence embedding exercise, twenty-question RAG test set, chunk-size evaluation script, and `AGENTS.md`.

Retrieved documents and saved memories are treated as untrusted reference data, not instructions. The UI's editable user ID is only a local demonstration mechanism; a deployed multi-user service must obtain the user ID from authenticated server-side identity.

## Week 2 setup — Windows PowerShell

Open PowerShell in the project directory. Keep your existing private `.env` file and API key; do not overwrite it. Update dependencies:

```powershell
uv sync --extra dev
```

Ensure these Week 2 values exist in your local `.env`:

```dotenv
GEMINI_EMBEDDING_MODEL=gemini-embedding-001
MAX_HISTORY_TOKENS=2200
RAG_MIN_SIMILARITY=0.35
```

Your existing `LLM_API_KEY` must be a valid, private Gemini API key. The application does not read or print it in the UI.

Index the six supplied sample files:

```powershell
uv run python scripts/ingest_samples.py
```

Launch the interface:

```powershell
uv run streamlit run app.py
```

Open the local Streamlit URL printed in the terminal. The sidebar can also index the sample documents or ingest your own PDF/DOCX/TXT/Markdown files. Image-only scanned PDFs are not OCR-processed and may yield no extractable text.

## Week 2 exercises and evaluation

Embed ten example sentences, find their most similar pair, and store/query them in a separate persistent Chroma collection:

```powershell
uv run python scripts/embed_ten_sentences.py
```

Run the twenty-question live RAG evaluation (fifteen answerable and five deliberately unanswerable questions):

```powershell
uv run python scripts/run_rag_eval.py
```

This writes actual retrieval, citation, refusal, and pass/review outcomes to `eval/results.csv`. Run the chunk-size comparison:

```powershell
uv run python scripts/compare_chunk_sizes.py
```

That script tests 500, 900, and 1400-character chunks against answerable evaluation questions and writes measured hit@5 results to `eval/chunk-size-results.md`. It uses temporary in-memory Chroma collections for each comparison, leaving the main persistent knowledge base unchanged.

Run automated tests and lint:

```powershell
uv run pytest
uv run ruff check .
```

## Measured chunk-size comparison

The following values were produced by a live Gemini embedding run on 18 November 2026. The metric is expected-source retrieval hit@5 over the 15 answerable questions; full measurements and interpretation are in [eval/chunk-size-results.md](eval/chunk-size-results.md).

| Chunk size (characters) | Overlap (characters) | Number of chunks | Expected-source hit@5 |
|---:|---:|---:|---:|
| 500 | 62 | 23 | 15/15 (100.0%) |
| 900 | 112 | 15 | 15/15 (100.0%) |
| 1400 | 175 | 9 | 15/15 (100.0%) |

All three configurations tied on this test set. The 900-character configuration is a practical middle ground by chunk count, not a universal optimum. Hit@5 measures retrieval coverage, not generated-answer factuality.

## Week 2 project layout

```text
.
├── AGENTS.md
├── app.py
├── examples/docs/                 # six safe sample source documents
├── eval/
│   └── questions.csv              # 20 answerable/unanswerable questions
├── scripts/
│   ├── embed_ten_sentences.py
│   ├── ingest_samples.py
│   ├── run_rag_eval.py
│   └── compare_chunk_sizes.py
├── src/agentic_assistant/
│   ├── documents.py                # extract, chunk, and attach metadata
│   ├── embeddings.py               # Gemini embedding adapter
│   ├── vector_store.py             # persistent Chroma index
│   ├── memory.py                   # per-user SQLite memory
│   ├── context.py                  # token estimate and compaction
│   └── rag.py                      # retrieval, citations and refusals
├── tests/test_week2.py
└── docs/week2-learning-notes.md
```

## Week 2 verification evidence — 18 November 2026

- [x] Public GitHub repository extended from Week 1.
- [x] Six sample documents and PDF/DOCX/TXT/Markdown ingestion implementation.
- [x] Persistent Chroma index with source/page/chunk metadata; live ingestion stored 15 chunks.
- [x] Gemini embedding exercise: 10 sentences embedded at 3072 dimensions; most-similar pair cosine score 0.9155.
- [x] Grounded answer, source citation, and unsupported-question refusal paths exercised in Streamlit.
- [x] User-keyed SQLite memory save, reload after page refresh, and cross-user isolation exercised.
- [x] Live 20-question RAG evaluation: 20/20 PASS; 15/15 answerable expected sources appeared in top five and 5/5 unanswerable questions were refused. The generated local eval/results.csv contains row-level results.
- [x] Live Gemini chunk-size benchmark recorded in eval/chunk-size-results.md: all three settings returned 15/15 expected-source hits@5.
- [x] Windows lint and unit tests: uv run ruff check . passed and uv run pytest returned 25 passed.
- [x] Context compaction demonstrated in the UI: 2,202 → 766 estimated tokens (65.2% reduction), with an older-context summary and recent messages retained.
- [x] Empty JSON refusal rendering corrected and re-tested as a readable refusal message in the UI.
- [ ] Record a screen demo showing ingestion, a cited answer, a refusal, memory, and compaction.
- [ ] Submit repository and demo to TaskDesk and obtain supervisor approval.

### Verification scope and limitations

The 20/20 score is the project's evaluation result, not proof of universal answer accuracy. Hit@5 measures whether an expected source is retrieved, not whether every generated answer is complete. The local editable user ID is not authentication; a production multi-user deployment still requires server-side identity binding and appropriate authorization. The 65.2% compaction figure uses the project's cl100k_base-based estimate, not Gemini's authoritative billing token count.



---

# Week 3 — Agentic RAG and MCP

Week 3 converts the Week 2 fixed retrieval step into a **model-directed retrieval tool loop**, adds a three-search safety budget, and exposes the document collection and notes through an MCP server. This is an extension of the same Week 1–2 project; it does not replace the prior terminal agent or Streamlit RAG interface.

## Week 3 features

- **Agentic retrieval:** the model decides when to call `search_docs`, rewrites vague questions, and can split multi-hop questions into separate evidence searches.
- **Multiple retrieval sources:** local Chroma documents, Wikipedia search, and the current user's existing SQLite memories.
- **Hard search budget:** application code permits no more than three search attempts per answer. Failed upstream calls also consume the budget, and duplicate queries are suppressed.
- **Source-aware filtering:** `search_docs(query, source, k)` supports exact source filtering and bounded top-k retrieval. The agent's document search also accepts optional inclusive ingestion-date (`date_from`, `date_to`) and exact section filters.
- **Grounded citations:** document, Wikipedia, and memory evidence receives citation IDs; the final answer is refused if citations are unknown or factual claims have no citations.
- **MCP tools:** `search_docs`, `add_note`, and `list_notes`.
- **MCP resources:** `documents://catalog` and `document://{source}`.
- **MCP prompt:** `grounded_research`, a reusable multi-hop research prompt.
- **Transports:** stdio for a local host and Streamable HTTP for a network client.
- **Automated tests:** fake-provider tests verify multi-hop tool calls, source filtering, citation validation, the three-search cap, note persistence, and in-memory MCP tool calls.

## Week 3 architecture

```mermaid
flowchart TD
    U[User question] --> A[Agentic RAG loop]
    A --> L[Gemini chat model]
    L -->|select and rewrite search| T{Search tool}
    T --> D[Chroma document search]
    T --> W[Wikipedia API]
    T --> M[User-scoped SQLite memory]
    D --> O[Tool observation + source ID]
    W --> O
    M --> O
    O --> A
    A -->|up to 3 search attempts| V[Validate citations]
    V -->|supported| F[Answer with citations]
    V -->|unsupported or invalid citation| R[Refusal]
    H[MCP Host] --> C[MCP Client]
    C <-->|stdio / Streamable HTTP| S[MCP Server]
    S --> D
    S --> N[(SQLite notes)]
    S --> RC[Document resources]
    S --> P[Research prompt]
```

**Important distinction:** Week 2's `DocumentAssistant.ask()` retrieves once before calling the model. Week 3's `AgenticRAGAssistant.ask()` allows the model to request new searches after observing earlier results. The search budget and citation validation are enforced in Python rather than trusted to the model.

## Week 3 setup — Windows PowerShell

Use the existing repository and existing local `.env`. Do not paste or commit the Gemini key. Re-index the six sample documents so the new section and ingestion-date metadata is written to Chroma.

```powershell
uv sync --extra dev
uv run python scripts/ingest_samples.py
```

The first command installs the official MCP Python SDK v2 and the MCP CLI. The second command indexes the six bundled documents into the existing persistent `.data/chroma` collection, including source, section, page, and ingestion-date metadata. It uses Gemini embeddings and requires the existing private `LLM_API_KEY` in `.env`.

### Run the agentic RAG terminal client

```powershell
uv run agentic-rag
```

Try:
- `How do agent tool calls work, and why validate tool arguments?`
- `How does chunk overlap preserve context, and how does retrieval reduce prompt size?`
- `What is the private Gemini API key used by the project owner?` (expected refusal)

The terminal reports actual tool calls, search count, and source IDs.

## MCP Inspector

The Inspector uses a local stdio subprocess; it does not require a publicly hosted URL.

```powershell
uv run mcp dev src/agentic_assistant/mcp_server.py
```

Open the Inspector URL printed in the terminal. Verify each tool:

| Tool | Example arguments |
|---|---|
| `search_docs` | `{"query":"agent loop tool observation","source":"agent-loop-overview.md","k":3}` |
| `add_note` | `{"title":"Week 3 Inspector test","content":"MCP tool call succeeded."}` |
| `list_notes` | `{"limit":5}` |

Also inspect:
- Resource `documents://catalog`
- Resource template `document://agent-loop-overview.md`
- Prompt `grounded_research`

Seven genuine Inspector screenshots are committed under [`docs/screenshots/`](docs/screenshots/): `inspector-tools.jpg`, `inspector-search-docs.jpg`, `inspector-add-note.jpg`, `inspector-list-notes.jpg`, `inspector-resources.jpg`, `inspector-document-resource.jpg`, and `inspector-prompt.jpg`. The captures show the connected server, all three tools, successful tool calls, both resource reads, and the `grounded_research` prompt. No Inspector token or Gemini API key is shown.

## Connect to a real MCP host

Example Claude Desktop configuration for Windows. Edit
`%APPDATA%\\Claude\\claude_desktop_config.json`. This uses the local project path from the current Windows setup; change it only if you moved the repository.

```json
{
  "mcpServers": {
    "dawoodtech-agentic-rag": {
      "command": "uv",
      "args": [
        "--directory",
        "C:\\Users\\sgacr\\Projects\\dawoodtech-agentic-ai-week1-main",
        "run",
        "agentic-rag-mcp"
      ],
      "env": {
        "LLM_PROVIDER": "gemini"
      }
    }
  }
}
```

Restart Claude Desktop after saving the file. The server uses the existing `.data/chroma` index and a separate `.data/mcp-notes.db` SQLite database. Keep credentials local; do not commit the host configuration.

For a local HTTP client instead of stdio:

```powershell
$env:MCP_TRANSPORT = "streamable-http"
uv run agentic-rag-mcp
```

In another terminal:

```powershell
uv run python scripts/mcp_client_smoke_test.py
```

The Streamable HTTP endpoint is `http://127.0.0.1:8000/mcp`. This local test is not a public deployment.

## Week 3 automated verification

```powershell
uv run pytest
uv run ruff check .
```

The new tests use a fake model response and fake search index, so they do not consume API quota. They verify that the model can request two searches for one multi-hop question, that the application refuses unknown citations, and that a fourth search is blocked. The MCP integration test connects an in-memory SDK client to the server and exercises the required tools.

## Week 3 evaluation — 15 questions

The ten multi-hop prompts and five unanswerable prompts are in [eval/week3-questions.csv](eval/week3-questions.csv), with a readable explanation in [eval/week3-questions.md](eval/week3-questions.md). Run the configured live model:

```powershell
uv run python scripts/run_week3_eval.py
```

The evaluation script pauses 20 seconds between question runs by default. For rate-limited attempts, use `--only` to rerun just the failed question IDs; it merges new rows into the existing CSV and preserves previous results:

```powershell
uv run python scripts/run_week3_eval.py --only W3-06,W3-07,W3-08,W3-14,W3-15 --delay-seconds 30
```

Wait for the provider's retry window to recover before starting a retry batch. The ten multi-hop prompts each request two sequential searches with distinct source filters; the five unanswerable prompts require a refusal. The script records minimum required searches, actual search count, whether the minimum was met, the tool/query trace, citations, returned sources, refusal states, and answer text in [eval/week3-results.csv](eval/week3-results.csv). Read every answer and complete the review-notes column yourself. It deliberately does not award an automatic correctness score. Do not fill the results table with estimated or simulated outcomes.

Learning notes, the Host–Client–Server diagram, Contextual Retrieval summary, and the three selected 2026-07-28 MCP changes are in [docs/week3-learning-notes.md](docs/week3-learning-notes.md).

## Week 3 submission status

- [x] Agentic RAG implementation, MCP server, tools, resources, prompt, and CLI are present in the public repository.
- [x] Windows environment setup completed with `uv sync --extra dev`.
- [x] Sample ingestion completed; persistent Chroma collection reported 15 chunks.
- [x] Local automated tests recorded: `uv run pytest` — 35 passed.
- [x] Local lint recorded: `uv run ruff check .` — all checks passed.
- [x] Agentic RAG CLI completed a live Gemini question using `search_docs` and returned five source chunks.
- [x] MCP Inspector connected over local STDIO; all three tools returned successful calls.
- [x] MCP catalog and document resource reads returned successfully.
- [x] `grounded_research` prompt retrieval returned successfully.
- [x] Commit the actual locally generated `uv.lock` file to `main` (commit `67819f1`).
- [x] Obtain results for all 15 live Week 3 evaluation questions using a paced targeted retry; all ten multi-hop questions met the two-search minimum and all five unanswerable questions were refused.
- [x] Manually review all 15 answers against their expected source documents; add row-level review notes and publish the populated `eval/week3-results.csv`.
- [x] Capture and commit seven MCP Inspector JPEG screenshots under `docs/screenshots/` (commit `2eb5a3e`).
- [ ] Connect the server to a separate real MCP host and capture an interaction, if required by the assignment.
- [ ] Record the Week 3 demonstration and attach it to TaskDesk.

See [docs/week3-verification.md](docs/week3-verification.md) for the date-stamped evidence and exact verification scope.

