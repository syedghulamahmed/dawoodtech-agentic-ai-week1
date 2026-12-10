"""Interactive terminal client for the Week 3 agentic RAG assistant."""
from __future__ import annotations

from .agent import build_client
from .agentic_rag import AgenticRAGAssistant
from .config import load_settings
from .embeddings import GeminiEmbeddings
from .memory import UserMemoryStore
from .vector_store import ChromaIndex


def main() -> None:
    settings = load_settings()
    if settings.provider != "gemini":
        raise SystemExit("Week 3 RAG embeddings currently use Gemini; set LLM_PROVIDER=gemini.")
    embedder = GeminiEmbeddings(settings.api_key)
    index = ChromaIndex(".data/chroma", embedder)
    memories = UserMemoryStore(".data/user-memory.db")
    assistant = AgenticRAGAssistant(
        build_client(settings),
        settings.model,
        index,
        memories,
        provider=settings.provider,
        temperature=settings.temperature,
        max_tokens=settings.max_tokens,
        min_similarity=float(__import__("os").getenv("RAG_MIN_SIMILARITY", "0.35")),
    )
    print("Week 3 Agentic RAG — type 'exit' to quit.")
    print(f"Indexed chunks: {index.count()}")
    try:
        while True:
            question = input("\nYou: ").strip()
            if question.lower() in {"exit", "quit"}:
                break
            if not question:
                continue
            result = assistant.ask(question)
            print("\nAssistant:", result.answer.answer)
            print(f"Searches: {result.search_count} | Tools: {', '.join(result.tools_used) or 'none'}")
            for source in result.sources:
                if source["kind"] == "document":
                    print(
                        f"  [{source['id']}] {source['source']} p.{source['page']} "
                        f"chunk {source['chunk_index']} sim={source['similarity']}"
                    )
                else:
                    print(f"  [{source['id']}] {source.get('title')} {source.get('url', '')}")
    finally:
        assistant.close()


if __name__ == "__main__":
    main()
