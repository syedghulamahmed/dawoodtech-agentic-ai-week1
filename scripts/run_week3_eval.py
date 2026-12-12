"""Run the 15-question Week 3 evaluation against the configured live model.

The script records actual search counts, sources, citations, refusal states, and answers.
It does not assign an automatic correctness score; inspect every row before submission.

Use --only to rerun selected question IDs without discarding existing results. New
rows are merged into eval/week3-results.csv in the original question order.
A pause between questions helps keep multi-call agent runs below provider RPM limits.
"""
from __future__ import annotations

import argparse
import csv
import time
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


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--only",
        help="Comma-separated question IDs to run (for example: W3-06,W3-07). "
        "Existing results for other IDs are preserved.",
    )
    parser.add_argument(
        "--delay-seconds",
        type=float,
        default=20.0,
        help="Pause between question runs to reduce provider rate-limit errors (default: 20).",
    )
    args = parser.parse_args()
    if args.delay_seconds < 0:
        parser.error("--delay-seconds must be zero or greater.")
    return args


def main() -> None:
    args = parse_args()
    settings = load_settings()
    if settings.provider != "gemini":
        raise SystemExit("Week 3 evaluation currently requires LLM_PROVIDER=gemini.")

    with QUESTIONS.open("r", encoding="utf-8", newline="") as handle:
        questions = list(csv.DictReader(handle))
    known_ids = {item["id"] for item in questions}
    selected_ids = (
        {value.strip() for value in args.only.split(",") if value.strip()}
        if args.only
        else known_ids
    )
    unknown_ids = selected_ids - known_ids
    if unknown_ids:
        raise SystemExit(f"Unknown question IDs: {', '.join(sorted(unknown_ids))}")
    selected_questions = [item for item in questions if item["id"] in selected_ids]
    if not selected_questions:
        raise SystemExit("No questions selected.")

    existing_rows: dict[str, dict[str, str]] = {}
    if RESULTS.exists():
        with RESULTS.open("r", encoding="utf-8", newline="") as handle:
            existing_rows = {
                row["id"]: row
                for row in csv.DictReader(handle)
                if row.get("id")
            }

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

    rows_by_id = dict(existing_rows)
    try:
        for position, item in enumerate(selected_questions):
            if position and args.delay_seconds:
                print(f"Waiting {args.delay_seconds:g}s before the next question...")
                time.sleep(args.delay_seconds)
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
                rows_by_id[item["id"]] = {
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
                }
                print(
                    f'{item["id"]}: searches={result.search_count}/{minimum} minimum, '
                    f'minimum_met={result.search_count >= minimum}, '
                    f'refused={result.answer.refused}, citations={result.answer.citations}'
                )
            except Exception as exc:
                rows_by_id[item["id"]] = {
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
                }
                print(f'{item["id"]}: ERROR {type(exc).__name__}: {exc}')
    finally:
        assistant.close()

    ordered_rows = [
        rows_by_id[item["id"]]
        for item in questions
        if item["id"] in rows_by_id
    ]
    with RESULTS.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(ordered_rows)

    print(
        f"\nWrote {len(ordered_rows)} accumulated question records to "
        f"{RESULTS.relative_to(ROOT)}."
    )
    print("Review each answer and source manually; no pass score is fabricated.")


if __name__ == "__main__":
    main()
