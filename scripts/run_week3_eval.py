"""Run the 15-question Week 3 evaluation against the configured live model.

The script records actual search counts, sources, citations, refusal states, and answers.
It does not assign an automatic correctness score; inspect every row before submission.
"""
from __future__ import annotations

import csv
from pathlib import Path

from agentic_assistant.agent import build_client
from agentic_assistant.agentic_rag import AgenticRAGAssistant
from agentic_assistant.config import load_settings
from agentic_assistant.embeddings import GeminiEmbeddings
from agentic_assistant.memory import UserMemoryStore
from agentic_assistant.vector_store import ChromaIndex

ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = ROOT / "eval" / "week3-questions.csv"
RESULTS = ROOT / "eval" / "week3-results.csv"
FIELDS = [
    "id",
    "type",
    "minimum_searches",
    "search_count",
    "meets_search_minimum",
    "search_trace",
    "expected_sources",
    "returned_sources",
    "citations",
    "refused",
    "answer",
    "review_notes",
]


def main() -> None:
    settings = load_settings()
    if settings.provider != "gemini":
        raise SystemExit("Week 3 evaluation currently requires LLM_PROVIDER=gemini.")

    embedder = GeminiEmbeddings(settings.api_key)
    index = ChromaIndex(ROOT / ".data" / "chroma", embedder)
    if index.count() == 0:
        raise SystemExit("No indexed documents. Run: uv run python scripts/ingest_samples.py")

    memory = UserMemoryStore(ROOT / ".data" / "user-memory.db")
    assistant = AgenticRAGAssistant(
        build_client(settings),
        settings.model,
        index,
        memory,
        provider=settings.provider,
        temperature=settings.temperature,
        max_tokens=settings.max_tokens,
        max_searches=3,
    )

    with QUESTIONS.open("r", encoding="utf-8", newline="") as handle:
        questions = list(csv.DictReader(handle))

    rows = []
    try:
        for item in questions:
            try:
                result = assistant.ask(item["question"], user_id="week3-evaluation")
                returned = []
                for source in result.sources:
                    label = source.get("source") or source.get("title") or source.get("kind")
                    if label and label not in returned:
                        returned.append(str(label))
                minimum = int(item.get("minimum_searches") or 1)
                search_trace = " | ".join(
                    f'{entry["tool"]}: {entry["query"]}'
                    + (f' [source={entry["source"]}]' if entry.get("source") else "")
                    + f' [results={entry["results"]}]'
                    for entry in result.searches
                )
                rows.append({
                    "id": item["id"],
                    "type": item["type"],
                    "minimum_searches": minimum,
                    "search_count": result.search_count,
                    "meets_search_minimum": str(result.search_count >= minimum).lower(),
                    "search_trace": search_trace,
                    "expected_sources": item["expected_sources"],
                    "returned_sources": ";".join(returned),
                    "citations": ";".join(result.answer.citations),
                    "refused": str(result.answer.refused).lower(),
                    "answer": result.answer.answer.replace("\n", " ").strip(),
                    "review_notes": "MANUAL REVIEW REQUIRED",
                })
                print(
                    f'{item["id"]}: searches={result.search_count}/{minimum} minimum, '
                    f'minimum_met={result.search_count >= minimum}, '
                    f'refused={result.answer.refused}, citations={result.answer.citations}'
                )
            except Exception as exc:
                rows.append({
                    "id": item["id"],
                    "type": item["type"],
                    "minimum_searches": item.get("minimum_searches", ""),
                    "search_count": "",
                    "meets_search_minimum": "",
                    "search_trace": "",
                    "expected_sources": item["expected_sources"],
                    "returned_sources": "",
                    "citations": "",
                    "refused": "",
                    "answer": "",
                    "review_notes": f"ERROR: {type(exc).__name__}: {exc}",
                })
                print(f'{item["id"]}: ERROR {type(exc).__name__}: {exc}')
    finally:
        assistant.close()

    with RESULTS.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nWrote {len(rows)} actual runs to {RESULTS.relative_to(ROOT)}.")
    print("Review each answer and source manually; no pass score is fabricated.")


if __name__ == "__main__":
    main()
