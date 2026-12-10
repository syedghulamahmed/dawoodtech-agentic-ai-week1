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
2. **Multi Round-Trip Requests (MRTR):** standardizes a way for a server tool to request missing user input/confirmation and have the client retry with responses, without holding a stateful stream open.
3. **Formal extensions framework:** extensions can add capabilities outside the core; Tasks and MCP Apps are examples of extension-based functionality.

Other changes include header-based routing, cache hints for list results, authorization hardening, and a formal deprecation policy.

## Retrieval-as-a-tool and budget policy

The former Week 2 RAG flow performed one search before model generation. Week 3 moves retrieval into the model-directed tool loop:
- rewrite the user's question into a precise search phrase;
- split multi-hop questions into missing evidence steps;
- call `search_docs(query, source, k)`, `search_wikipedia(query)`, or user-scoped `search_memory(query)`;
- inspect each observation and decide whether another search is needed;
- enforce no more than three successful search calls in application code;
- validate all citation IDs against results actually returned by a tool;
- refuse uncited or unsupported answers.

## Evaluation procedure

Run all 15 questions in `eval/week3-questions.md`. For every row, record actual search calls, returned citation IDs, refusal status, and a short review note in `eval/week3-results.csv`. The CSV is deliberately blank until real provider calls are executed; do not claim measured accuracy from the question design alone.
