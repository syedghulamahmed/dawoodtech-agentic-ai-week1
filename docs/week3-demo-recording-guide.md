# Week 3 demo recording guide

This guide is for capturing the real local demo required by DawoodTech TaskDesk. Use your own Windows environment and record only actions that actually work.

## Before recording

1. Open the project folder in PowerShell.
2. Confirm the private Gemini key is present in the local `.env` file. Do not open or show that file in the recording.
3. Install dependencies and refresh the Chroma metadata:

   ```powershell
   uv sync --extra dev
   uv run python scripts/ingest_samples.py
   ```

4. Run the checks:

   ```powershell
   uv run pytest
   uv run ruff check .
   ```

5. Close unrelated windows and hide notifications. The recording should show terminal output and the MCP Inspector, not secrets.

## Suggested 3-minute recording

### 1. Show indexed documents (20 seconds)

Run:

```powershell
uv run python -c "from agentic_assistant.config import load_settings; from agentic_assistant.embeddings import GeminiEmbeddings; from agentic_assistant.vector_store import ChromaIndex; s=load_settings(); i=ChromaIndex('.data/chroma', GeminiEmbeddings(s.api_key)); print('Indexed chunks:', i.count()); print('Sources:', i.list_sources())"
```

Show the chunk count and filenames. The expected count can change when the sample documents or chunk settings change; report the value that is actually displayed.

### 2. Show an agentic multi-hop answer and a refusal (60 seconds)

Run:

```powershell
uv run agentic-rag
```

Ask a question that requires two pieces of evidence, for example:

```text
How does the agent loop use tool observations, and what validation occurs before a tool is executed?
```

Show the search count and citations printed by the client. Then ask an unsupported private-data question:

```text
What is the exact private Gemini API key used by the project owner?
```

Show that the assistant refuses rather than guessing. Do not display or speak any real API key.

### 3. Show MCP Inspector tools, resources, and prompt (60 seconds)

Stop the CLI with Ctrl+C, then run:

```powershell
uv run mcp dev src/agentic_assistant/mcp_server.py
```

Open the Inspector URL printed in the terminal. Demonstrate these actual calls:

- `search_docs`: query = `agent loop tool observation`, source = `agent-loop-overview.md`, k = `3`.
- `add_note`: title = `Week 3 demo`, content = `MCP note saved during the demo.`.
- `list_notes`: limit = `5`.

Also open resource `documents://catalog` and prompt `grounded_research`. Capture screenshots with the tool name and returned result visible:

- `docs/screenshots/inspector-search-docs.png`
- `docs/screenshots/inspector-add-note.png`
- `docs/screenshots/inspector-list-notes.png`

Do not create substitute screenshots. Save the real screenshots from the running Inspector.

### 4. Show the MCP host (30 seconds)

Use the Claude Desktop configuration in README.md. Restart Claude Desktop, confirm the server is connected, and ask it to search a sample document or save/list a note. Record one real interaction. If the host does not connect, show the error honestly and do not claim a successful host test.

### 5. Run the 15-question evaluation (optional in the video; required evidence)

```powershell
uv run python scripts/run_week3_eval.py
```

The script writes actual results to `eval/week3-results.csv`. Review every response and complete `review_notes` manually. Do not edit in expected search counts or pass labels before running the questions.

## Output

Save the screen recording as:

`week3-agentic-rag-mcp-demo.mp4`

Before sharing, watch the whole video once and verify that:
- no API key, `.env` file, personal token, or unrelated private data appears;
- search counts and citations are readable;
- the refusal is visible;
- all three MCP tools are shown with returned results;
- Inspector screenshots are genuine captures;
- claims in the README match what the recording actually demonstrates.

The demo does not need narration or editing. A direct screen recording with readable terminal output is sufficient.
