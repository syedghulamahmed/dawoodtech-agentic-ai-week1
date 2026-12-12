# Week 3 Verification Record

**Project:** DawoodTech Agentic AI Assistant  
**Verification date:** 12 December 2026  
**Environment:** Windows PowerShell, Python project managed with `uv`, Gemini API, persistent Chroma, MCP Inspector

This record separates checks that were actually run from follow-up evidence that has not yet been captured. It is based on the terminal output and Inspector results recorded during the local verification session.

## 1. Environment and code quality

| Check | Recorded result |
|---|---|
| `uv --version` | `uv 0.13.13` |
| Dependencies | 123 packages installed |
| Automated tests | `uv run pytest` — **35 passed** in 17.08 seconds |
| Lint | `uv run ruff check .` — **All checks passed** |
| Gemini configuration | Local `.env` created; API key is not stored in this repository |
| Secret exclusion | `git check-ignore -v .env` matched the `.gitignore` rule |
| Sample ingestion | 15 document chunks upserted; persistent Chroma collection count: **15** |

The initial Ruff error came from accidentally concatenating two commands (`uv run ruff check .uv run ruff check .`). The corrected command, `uv run ruff check .`, passed.

## 2. Agentic RAG terminal test

**Command:** `uv run agentic-rag`

The client started and reported **15 indexed chunks**. It answered the question:

> Summarize the main points across the indexed sample documents. Cite the supporting source IDs and document names.

Recorded execution:

- Searches: **1**
- Tool used: `search_docs`
- Five retrieved source chunks were displayed.
- Sources included `project-operations.md`, `embeddings-rag.md`, and `context-management.md`.
- Displayed similarity values ranged from 0.6457 to 0.6821.
- The answer summarized project operations, embeddings/RAG, and context management.

This verifies one live Gemini-powered agentic RAG request with document retrieval. It is not a substitute for the full 15-question Week 3 evaluation.

## 3. MCP Inspector verification

The MCP server was launched through the Inspector using the local STDIO transport. The Inspector showed the server **DawoodTech Agentic RAG** as connected.

### Tools

| MCP tool | Recorded result |
|---|---|
| `search_docs` | Inspector tool call returned **OK** |
| `add_note` | Inspector tool call returned **OK** |
| `list_notes` | Inspector tool call returned **OK** |

The captured text for `search_docs` records the query about retrieval-augmented generation, embeddings, and vector search, with `k=3`. The result payload itself was not included in the captured text, so this record confirms successful tool invocation, not a review of every returned result.

### Resources

| MCP resource | Recorded result |
|---|---|
| `documents://catalog` | Resource read returned **OK** |
| `document://embeddings-rag.md` | Resource read returned **OK** and returned document text |

The `embeddings-rag.md` read returned indexed content about embeddings, cosine similarity, the two RAG phases, chunk size/overlap, Gemini embedding task types, and persistent Chroma storage. Three chunk identifiers were visible in the returned resource content.

### Prompt

| MCP prompt | Recorded result |
|---|---|
| `grounded_research` | `prompts/get` returned **OK** |

The generated prompt included instructions to use `search_docs`, rewrite or split queries, limit research to three searches, cite factual claims with returned source IDs, and refuse unsupported claims. The supplied question was included in the prompt output.

## 4. Repository CI verification

After the documentation and evidence-checklist commits, both GitHub Actions workflows completed successfully on the `main` branch:

- [Python checks — successful](https://github.com/syedghulamahmed/dawoodtech-agentic-ai-week1/actions/runs/48956634279)
- [Python tests — successful](https://github.com/syedghulamahmed/dawoodtech-agentic-ai-week1/actions/runs/48956634255)

The `Python tests` workflow completed its dependency installation, lint, and automated-test steps successfully. These CI results validate the committed repository revision; they do not replace the separate live Gemini evaluation or local screenshots.

## 5. Security and repository state

- `.gitignore` contains an explicit `.env` exclusion.
- The local Gemini credential must remain in `.env`; never paste it into issues, commits, screenshots, recordings, or this report.
- Inspector launch output contains a per-session authentication token. Do not publish that token or a full Inspector URL containing it.
- `uv.lock` was generated in the local working directory but was still untracked in the last recorded `git status --short` output (`?? uv.lock`). It was not present on the GitHub `main` branch when this report was prepared. Commit the actual local lockfile; do not replace it with a hand-written or placeholder file.

## 6. Remaining submission evidence

The following are intentionally not marked complete because no corresponding artifact or output has been recorded here:

- Add the actual Inspector screenshots under `docs/screenshots/` (see that folder's README for filenames).
- Commit the existing local `uv.lock` file to the repository.
- Run and review the complete 15-question live Week 3 evaluation using `uv run python scripts/run_week3_eval.py`.
- Connect the server to a separate real MCP host (for example, Claude Desktop) and capture an interaction, if required by the assignment.
- Record and submit the required demonstration video through the internship portal.

## 7. Reproduction commands

Run from the repository root on Windows PowerShell:

```powershell
uv sync --extra dev
uv run python scripts/ingest_samples.py
uv run agentic-rag
uv run pytest
uv run ruff check .
```

For MCP Inspector (with Node.js installed):

```powershell
npx.cmd -y "@modelcontextprotocol/inspector" uv run agentic-rag-mcp
```

The Inspector starts a local interface and a local STDIO server process. Keep the terminal running while testing and keep its authentication token private.
