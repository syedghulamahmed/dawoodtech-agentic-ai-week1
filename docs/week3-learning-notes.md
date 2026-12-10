# Week 3 learning notes — Agentic RAG and MCP

## Contextual Retrieval

Anthropic's Contextual Retrieval combines two techniques:

1. **Contextual embeddings:** Generate a short chunk-specific context that explains where the chunk fits in its source document, prepend that context to the chunk, and embed the enriched text.
2. **Contextual BM25:** Add the same contextual text to the lexical-search representation so keyword retrieval can use the document-level context too.

These can be combined with hybrid dense + BM25 retrieval and reranking. This repository's current vector index uses Gemini embeddings with Chroma; contextualization and BM25 are documented as next-step experiments rather than claimed as implemented.

## MCP architecture

```mermaid
flowchart LR
    H[MCP Host<br/>Claude Desktop / IDE] --> C[MCP Client]
    C <-->|JSON-RPC over stdio or Streamable HTTP| S[MCP Server]
    S --> T[Tools]
    S --> R[Resources]
    S --> P[Prompts]
    T --> D[(Chroma documents)]
    T --> N[(SQLite notes)]
    R --> D
```

- **Host:** the AI application that manages the conversation and user experience.
- **Client:** the protocol component created/managed by the host to connect to a server.
- **Server:** the process exposing capabilities through MCP.
- **Tools:** callable actions such as `search_docs`, `add_note`, and `list_notes`.
- **Resources:** readable context such as `documents://catalog` and `document://{source}`.
- **Prompts:** reusable prompt templates such as `grounded_research`.
- **stdio:** local host starts the server as a subprocess; MCP messages travel over stdin/stdout.
- **Streamable HTTP:** remote/local network server exposes an HTTP MCP endpoint, here `/mcp`.

## MCP specification release 2026-07-28 — three changes

1. **Stateless protocol core:** removes the protocol-level initialize handshake and session ID, making HTTP requests independently routable; applications may still keep state using explicit application IDs.
2. **Multi Round-Trip Requests (MRTR):** restructures server-to-client exchanges such as sampling and elicitation into explicit multi-round-trip flows, removing the need to keep a bidirectional stream open for the entire interaction.
3. **Formal extensions framework:** extensions can add capabilities outside the core; Tasks and MCP Apps are examples of extension-based functionality.

Other changes include header-based routing, cache hints for list results, authorization hardening, and a formal deprecation policy.

## Retrieval-as-a-tool and budget policy

The former Week 2 RAG flow performed one search before model generation. Week 3 moves retrieval into the model-directed tool loop:
- rewrite the user's question into a precise search phrase;
- split multi-hop questions into missing evidence steps;
- call `search_docs(query, source, k)` with optional `date_from`, `date_to`, and `section` filters, `search_wikipedia(query)`, or user-scoped `search_memory(query)`;
- inspect each observation and decide whether another search is needed;
- enforce no more than three search attempts in application code; failed external calls consume the budget and duplicate queries are suppressed;
- validate all citation IDs against results actually returned by a tool;
- refuse uncited or unsupported answers.

## Evaluation procedure

Run `uv run python scripts/run_week3_eval.py` after configuring Gemini and indexing the sample documents. Each of the ten multi-hop questions explicitly asks for two sequential searches against distinct source filters; the five unanswerable questions require a refusal. The script writes the minimum required search count, actual search count, whether the minimum was met, the query/tool trace, citations, returned sources, refusal state, and answer text to `eval/week3-results.csv`. Read each answer and fill the review-notes column yourself. The CSV is deliberately blank until real provider calls are executed; do not claim measured accuracy from the question design alone.


## Retrieval metadata filters

Each newly ingested chunk stores its source filename, page, chunk number, nearest Markdown heading (or `Unsectioned`), and UTC ingestion timestamp. The Chroma query can combine exact source and section filters with an inclusive date range. The date range is based on ingestion time, not the original file's creation date. Re-run sample ingestion after updating the code so existing Chroma records receive these fields.
