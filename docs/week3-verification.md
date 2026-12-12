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
- The actual locally generated `uv.lock` was committed and pushed to `main` on 12 December 2026. The resulting commit begins `67819f1`. The user's final `git status` confirmed the branch was up to date with `origin/main` and the working tree was clean.

## 6. Week 3 live evaluation — initial run

**Command:** `uv run python scripts/run_week3_eval.py`  
**Run date:** 12 December 2026 (local Windows PowerShell)

The script wrote 15 actual run records to the local `eval\\week3-results.csv`. The terminal output showed:

- **14 of 15** questions returned model results; **W3-06** failed with Gemini HTTP **503 `UNAVAILABLE`** because the model service reported temporary high demand.
- All **14 returned runs** reported `minimum_met=True` for their required search counts.
- W3-01 through W3-05 and W3-07 through W3-10 returned non-refusal answers; W3-11 through W3-15 returned `refused=True`, matching the intended refusal behavior for the five unanswerable questions.
- Citation IDs were emitted for the nine returned multi-hop answers. The five expected refusals emitted no citations in W3-12 through W3-15; W3-11 included D2 and D3 while still refusing.
- The evaluator explicitly printed: `Review each answer and source manually; no pass score is fabricated.` No overall correctness score is claimed here.

## 7. Week 3 live evaluation — second run

The user synchronized the local branch with GitHub, restored the uncommitted evaluation CSV, and reran `uv run python scripts/run_week3_eval.py` on 12 December 2026.

- **10 of 15** questions returned model results.
- **5 of 15** questions failed with Gemini HTTP **429 `RESOURCE_EXHAUSTED`**. The response identified the Gemini Free Tier `generate_content` requests-per-minute quota for `gemini-3.5-flash-lite`, with a reported limit of 15 requests per minute and retry delays between approximately 21 and 51 seconds.
- The rate-limited questions were **W3-06, W3-07, W3-08, W3-14, and W3-15**.
- All **10 successful runs** reported `minimum_met=True`.
- Seven multi-hop cases returned results: W3-01 through W3-05 and W3-09 through W3-10. Three unanswerable cases returned results and were refused: W3-11 through W3-13.
- W3-11 and W3-12 included citation IDs even though the final result was marked refused; W3-13 returned no citations. Manually inspect these refusal explanations and retrieved evidence rather than treating the flags alone as proof of correctness.
- The script overwrote the local CSV with this second run. It still printed that every answer and source requires manual review and that it does not fabricate a pass score.

The rate limit is an API quota response, not a local Git error. Do not repeatedly launch the full 15-question script in quick succession. Wait for the quota window to recover and rerun with controlled pacing or a retry-aware evaluator. The populated local CSV is not yet committed; the copy on GitHub remains the earlier blank template. To make recovery safer, `scripts/run_week3_eval.py` was updated on GitHub to support `--only` question IDs, merge rerun rows into existing results, and pause between question runs (20 seconds by default). After pulling the update and allowing the provider quota window to recover, rerun only the five failed IDs with:

```powershell
uv run python scripts/run_week3_eval.py --only W3-06,W3-07,W3-08,W3-14,W3-15 --delay-seconds 30
```

This preserves the ten successful results already present in the local CSV. The retry command should not be started immediately after a 429 response; wait at least the retry interval returned by Gemini, preferably a full minute after the last rate-limit response.

## 8. Remaining submission evidence

The following are still pending:

- Add the actual Inspector screenshots under `docs/screenshots/` (see that folder's README for filenames).
- Complete the live evaluation without quota errors; manually review all 15 answers, expected source coverage, citations, and refusal behavior; then commit the populated `eval/week3-results.csv`.
- Connect the server to a separate real MCP host (for example, Claude Desktop) and capture an interaction, if required by the assignment.
- Record and submit the required Week 3 demonstration video through the internship portal.

## 9. Reproduction commands

## 7. Remaining submission evidence

The following are still pending:

- Add the actual Inspector screenshots under `docs/screenshots/` (see that folder's README for filenames).
- Retry W3-06 after the temporary upstream 503 and manually review the full 15-question evaluation, including returned sources and citations; then commit the populated local `eval/week3-results.csv`.
- Connect the server to a separate real MCP host (for example, Claude Desktop) and capture an interaction, if required by the assignment.
- Record and submit the required Week 3 demonstration video through the internship portal.

## 8. Reproduction commands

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
