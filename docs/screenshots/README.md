# MCP Inspector evidence screenshots

Save genuine screenshots captured from your own local MCP Inspector session in this directory. The supplied screenshot bundle uses JPEG files.

## Supplied screenshots

1. `inspector-tools.jpg` — connected DawoodTech Agentic RAG server and the three discovered tools.
2. `inspector-search-docs.jpg` — successful `search_docs` execution with retrieved document output.
3. `inspector-add-note.jpg` — successful `add_note` call and returned note.
4. `inspector-list-notes.jpg` — successful `list_notes` call showing saved notes.
5. `inspector-resources.jpg` — successful `documents://catalog` resource read; the `read_document` resource template is visible.
6. `inspector-prompt.jpg` — successful `grounded_research` prompt retrieval and generated message.

## One additional resource capture is still required

The supplied resources screenshot does not visibly show the document-template read result. Capture the following separately and save it as:

`inspector-document-resource.jpg`

In MCP Inspector, open Resources, select the `read_document` template, provide `source=embeddings-rag.md`, and read `document://embeddings-rag.md`. The screenshot should show the resulting document text and a successful read.

## Before committing

- Confirm the server name and successful status are visible.
- Do not expose the Inspector authentication token or full tokenized browser URL.
- Do not show the contents of `.env`, API keys, personal notes, or private data.
- Keep enough of the interface visible to identify the selected tool/resource/prompt and successful result.
- Commit screenshots only after they have actually been captured.

