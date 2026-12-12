# MCP Inspector evidence screenshots

Seven genuine screenshots were supplied from the local MCP Inspector session. They are prepared as JPEG files under this directory.

## Evidence files

1. `inspector-tools.jpg` — connected DawoodTech Agentic RAG server and the three discovered tools (`add_note`, `list_notes`, and `search_docs`).
2. `inspector-search-docs.jpg` — successful `search_docs` execution with retrieved document chunks.
3. `inspector-add-note.jpg` — successful `add_note` call and structured note result.
4. `inspector-list-notes.jpg` — successful `list_notes` call showing saved notes.
5. `inspector-resources.jpg` — successful `documents://catalog` resource read.
6. `inspector-document-resource.jpg` — successful `document://embeddings-rag.md` resource read showing document text.
7. `inspector-prompt.jpg` — successful `grounded_research` prompt retrieval and generated message.

## Capture review

- The supplied captures show the Inspector connected status and successful operation indicators.
- The screenshots show tool calls, resource reads, and prompt retrieval.
- No Inspector authentication token or Gemini API key is visible in the reviewed images.

## Commit

Extract the supplied screenshot package in the repository root, then run:

```powershell
git add docs/screenshots/*.jpg
git status --short
git commit -m "docs: add MCP Inspector evidence screenshots"
git push origin main
```

Keep API keys in the local `.env` file and never include credentials or tokenized Inspector URLs in screenshots.
