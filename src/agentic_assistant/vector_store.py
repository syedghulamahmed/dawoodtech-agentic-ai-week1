"""Persistent Chroma index with Gemini embeddings and metadata filters."""
from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any, Sequence

from .documents import DocumentChunk


def _utc_timestamp(value: str, *, end_exclusive: bool = False) -> int:
    """Convert an ISO date to a UTC Unix timestamp for numeric Chroma filters."""
    try:
        day = date.fromisoformat(value.strip())
    except (TypeError, ValueError) as exc:
        raise ValueError("Date filters must use YYYY-MM-DD format.") from exc
    if end_exclusive:
        day += timedelta(days=1)
    return int(datetime.combine(day, time.min, tzinfo=timezone.utc).timestamp())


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
        date_from: str | None = None,
        date_to: str | None = None,
        section: str | None = None,
    ) -> list[dict[str, Any]]:
        """Search by semantic similarity and optional source, ingestion-date, and section filters."""
        query = query.strip()
        if not query:
            raise ValueError("Search query cannot be empty.")
        if top_k < 1:
            raise ValueError("top_k must be positive.")

        filters: list[dict[str, Any]] = []
        if source is not None:
            clean_source = source.strip()
            if not clean_source:
                raise ValueError("Source filter cannot be blank.")
            filters.append({"source": clean_source})
        if section is not None:
            clean_section = section.strip()
            if not clean_section:
                raise ValueError("Section filter cannot be blank.")
            filters.append({"section": clean_section})
        if date_from is not None:
            filters.append({"ingested_at": {"$gte": _utc_timestamp(date_from)}})
        if date_to is not None:
            filters.append({"ingested_at": {"$lt": _utc_timestamp(date_to, end_exclusive=True)}})
        if date_from is not None and date_to is not None:
            if date_from > date_to:
                raise ValueError("date_from cannot be later than date_to.")

        count = self.collection.count()
        if count == 0:
            return []
        vector = self.embedder.embed([query], task_type="RETRIEVAL_QUERY")[0]
        kwargs: dict[str, Any] = {
            "query_embeddings": [vector],
            "n_results": min(top_k, count),
            "include": ["documents", "metadatas", "distances"],
        }
        if len(filters) == 1:
            kwargs["where"] = filters[0]
        elif filters:
            kwargs["where"] = {"$and": filters}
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
