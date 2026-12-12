# MCP Inspector evidence screenshots

Save screenshots captured from your own local MCP Inspector session in this directory. Do not create mock screenshots or crop away error messages needed to interpret a result.

Required evidence:

1. `inspector-tools.png` — connected DawoodTech Agentic RAG server and the three discovered tools.
2. `inspector-search-docs.png` — successful `search_docs` execution with the returned structured output expanded.
3. `inspector-add-note.png` — successful `add_note` call and its result.
4. `inspector-list-notes.png` — successful `list_notes` call showing the test note.
5. `inspector-resources.png` — successful `documents://catalog` and `document://embeddings-rag.md` resource reads.
6. `inspector-prompt.png` — successful `grounded_research` prompt retrieval.

## Before committing

- Confirm the server name and successful status are visible.
- Do not expose the Inspector authentication token or full tokenized browser URL.
- Do not show the contents of `.env`, API keys, personal notes, or private data.
- Keep enough of the interface visible to identify the selected tool/resource/prompt and successful result.
- Commit the screenshots only after they have actually been captured.

The checklist above documents required artifacts; this folder does not yet contain screenshots unless the image files are added separately.
