"""Persistent Chroma index with Gemini embeddings and metadata filters."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Sequence

from .documents import DocumentChunk


class ChromaIndex:
    def __init__(self, persist_directory: str | Path, embedder: Any,
                 collection_name: str = "project_documents", client: Any | None = None):
        try:
            import chromadb
        except ImportError as exc:
            raise RuntimeError("ChromaDB missing. Run 'uv sync'.") from exc
        self.embedder = embedder
        Path(persist_directory).mkdir(parents=True, exist_ok=True)
        self.client = client or chromadb.PersistentClient(path=str(persist_directory))
        self.collection = self.client.get_or_create_collection(
            name=collection_name, metadata={"hnsw:space": "cosine"}
        )

    def upsert_chunks(self, chunks: Sequence[DocumentChunk], batch_size: int = 32) -> int:
        if batch_size < 1:
            raise ValueError("batch_size must be positive.")
        for start in range(0, len(chunks), batch_size):
            batch = chunks[start:start + batch_size]
            vectors = self.embedder.embed(
                [item.text for item in batch], task_type="RETRIEVAL_DOCUMENT"
            )
            self.collection.upsert(
                ids=[item.chunk_id for item in batch],
                documents=[item.text for item in batch],
                metadatas=[item.metadata for item in batch],
                embeddings=vectors,
            )
        return len(chunks)

    def search(
        self,
        query: str,
        top_k: int = 5,
        source: str | None = None,
    ) -> list[dict[str, Any]]:
        query = query.strip()
        if not query:
            raise ValueError("Search query cannot be empty.")
        if top_k < 1:
            raise ValueError("top_k must be positive.")
        if source is not None and not source.strip():
            raise ValueError("Source filter cannot be blank.")
        count = self.collection.count()
        if count == 0:
            return []
        vector = self.embedder.embed([query], task_type="RETRIEVAL_QUERY")[0]
        filters = {"source": source.strip()} if source else None
        kwargs: dict[str, Any] = {
            "query_embeddings": [vector],
            "n_results": min(top_k, count),
            "include": ["documents", "metadatas", "distances"],
        }
        if filters:
            kwargs["where"] = filters
        result = self.collection.query(**kwargs)
        ids = (result.get("ids") or [[]])[0]
        documents = (result.get("documents") or [[]])[0]
        metadatas = (result.get("metadatas") or [[]])[0]
        distances = (result.get("distances") or [[]])[0]
        return [{
            "id": chunk_id,
            "document": documents[i] if i < len(documents) else "",
            "metadata": metadatas[i] if i < len(metadatas) else {},
            "distance": float(distances[i]) if i < len(distances) else 1.0,
            "similarity": 1.0 - float(distances[i]) if i < len(distances) else 0.0,
        } for i, chunk_id in enumerate(ids)]

    def list_sources(self) -> list[dict[str, Any]]:
        """Return source names with chunk counts for the MCP catalog resource."""
        if self.collection.count() == 0:
            return []
        result = self.collection.get(include=["metadatas"])
        counts: dict[str, int] = {}
        for metadata in result.get("metadatas") or []:
            if not metadata:
                continue
            source = str(metadata.get("source", "unknown"))
            counts[source] = counts.get(source, 0) + 1
        return [{"source": name, "chunks": count} for name, count in sorted(counts.items())]

    def get_by_source(self, source: str, limit: int = 50) -> list[dict[str, Any]]:
        """Return indexed chunks from one exact source filename."""
        clean_source = source.strip()
        if not clean_source:
            raise ValueError("Source cannot be blank.")
        bounded = max(1, min(int(limit), 100))
        result = self.collection.get(
            where={"source": clean_source},
            limit=bounded,
            include=["documents", "metadatas"],
        )
        ids = result.get("ids") or []
        documents = result.get("documents") or []
        metadatas = result.get("metadatas") or []
        return [{
            "id": chunk_id,
            "document": documents[i] if i < len(documents) else "",
            "metadata": metadatas[i] if i < len(metadatas) else {},
        } for i, chunk_id in enumerate(ids)]

    def count(self) -> int:
        return int(self.collection.count())
