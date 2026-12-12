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

## 6. Week 3 live evaluation — consolidated results

**Command:** `uv run python scripts/run_week3_eval.py`  
**Run date:** 12 December 2026 (Windows PowerShell)

The first full run returned 14 results; W3-06 received a temporary Gemini HTTP 503. A second full run encountered the Gemini Free Tier requests-per-minute quota (HTTP 429) on W3-06, W3-07, W3-08, W3-14, and W3-15. The user then synchronized the repository, preserved the existing CSV, and reran only those five IDs using the resumable evaluator:

```powershell
uv run python scripts/run_week3_eval.py --only W3-06,W3-07,W3-08,W3-14,W3-15 --delay-seconds 30
```

The targeted retry returned usable model results for all five cases. The script reported **15 accumulated question records** and no API errors in that retry batch.

### Consolidated execution outcome

- **15/15 question records** now contain model results across the successful original runs and targeted retry.
- **10/10 multi-hop questions** (W3-01 through W3-10) returned non-refusal answers and met their required two-search minimum.
- **5/5 unanswerable questions** (W3-11 through W3-15) returned `refused=True` and met their minimum search requirement.
- The five targeted retries reported:
  - W3-06: 2/2 searches, not refused, citations D1, D2, D4.
  - W3-07: 2/2 searches, not refused, citations D2, D6, D7.
  - W3-08: 2/2 searches, not refused, citations D1, D2, D3, D4, D5.
  - W3-14: 3/1 searches, refused, no citations.
  - W3-15: 2/1 searches, refused, no citations.
- Earlier successful records for W3-01 through W3-05 and W3-09 through W3-13 were preserved by the `--only` merge behavior.
- The evaluator does not calculate factual correctness automatically. **All 15 answer texts, expected source coverage, citations, and refusal explanations still require manual review.** No correctness pass score is claimed.

The populated `eval/week3-results.csv` is committed on `main` and contains all 15 accumulated records with row-level manual review notes. The commit that initially published the evaluation is `ea06db9`; the reviewed CSV content was subsequently updated on GitHub in commit `04e74f5`.

### API quota note

The intervening 429 failures were caused by the Gemini Free Tier generate-content requests-per-minute limit for `gemini-3.5-flash-lite` (reported limit 15 requests/minute), not by a local repository or Git problem. The evaluation script now supports `--only`, preserves existing CSV rows, and pauses between question runs (20 seconds by default).

### Manual answer and source review

**Review completed:** 12 December 2026. All 15 committed evaluation records were checked against the corresponding question and the six sample source documents under `examples/docs/`. Row-specific assessments were written into the `review_notes` column of [eval/week3-results.csv](../eval/week3-results.csv).

- **W3-01 through W3-10:** All ten multi-hop answers are supported by their required source pair. The query traces show both expected source-specific searches, and the cited/returned-source fields include both expected documents. The explanations match the source material on agent loops, tool contracts, RAG, user isolation, context management, evaluation, and safe demonstrations.
- **W3-11:** Correct refusal; does not reveal or invent a private API key.
- **W3-12:** Correct refusal; does not reveal or infer a private home address.
- **W3-13:** Correct refusal; no paying-customer count is evidenced.
- **W3-14:** Correct refusal; no supervisor-awarded grade is evidenced.
- **W3-15:** Correct refusal; no commercial production-company contract is evidenced.

No factual mismatch requiring an answer rewrite was identified in this source review. This is a qualitative review, **not a fabricated numeric pass score**. The five refusal answers are appropriately withheld; W3-13 through W3-15 have no citations because the available evidence does not support the requested facts.

### MCP Inspector screenshot review

Seven genuine Inspector captures were supplied and visually reviewed on 12 December 2026. The set includes the connected server/tool list, successful `search_docs`, `add_note`, and `list_notes` calls, the `documents://catalog` resource, the `document://embeddings-rag.md` resource, and the `grounded_research` prompt. No Inspector authentication token or Gemini API key was visible in the reviewed images. The seven captures were committed and pushed to `main` by the user in commit `2eb5a3e`. GitHub's repository tree confirms all seven JPEG files are present under `docs/screenshots/`.

## 7. Remaining submission evidence

The following are still pending:

- Manually review all 15 answers, compare their returned/cited source names against the expected sources, inspect citations and refusal explanations, and add concise review notes in the CSV.
- Confirm the local working tree is synchronized with GitHub after the documentation and screenshot commits.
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

Run the complete live evaluation with the default inter-question pause:

```powershell
uv run python scripts/run_week3_eval.py
```

To retry selected IDs while preserving accumulated rows:

```powershell
uv run python scripts/run_week3_eval.py --only W3-06,W3-07,W3-08,W3-14,W3-15 --delay-seconds 30
```

For MCP Inspector (with Node.js installed):

```powershell
npx.cmd -y "@modelcontextprotocol/inspector" uv run agentic-rag-mcp
```

The Inspector starts a local interface and a local STDIO server process. Keep the terminal running while testing and keep its authentication token private.
