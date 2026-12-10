"""Tests for the real agent-controlled retrieval loop and MCP tools."""
from __future__ import annotations

import json
from types import SimpleNamespace

from agentic_assistant.agentic_rag import AgenticRAGAssistant
from agentic_assistant.mcp_notes import MCPNotesStore
from agentic_assistant.mcp_server import create_mcp_server
from agentic_assistant.memory import UserMemoryStore
from mcp import Client


class FakeIndex:
    def __init__(self):
        self.queries = []

    def search(self, query, top_k=5, source=None):
        self.queries.append((query, top_k, source))
        if "unknown" in query.lower():
            return []
        item = {
            "id": f"chunk-{len(self.queries)}",
            "document": f"Evidence for query: {query}",
            "metadata": {"source": "agent-loop-overview.md", "page": 1, "chunk_index": 0},
            "similarity": 0.91,
        }
        return [item]


def tool_call(call_id, name, arguments):
    return SimpleNamespace(
        id=call_id,
        function=SimpleNamespace(name=name, arguments=json.dumps(arguments)),
    )


class ScriptedCompletions:
    def __init__(self, messages):
        self.messages = list(messages)
        self.requests = []

    def create(self, **kwargs):
        self.requests.append(kwargs)
        return SimpleNamespace(choices=[SimpleNamespace(message=self.messages.pop(0))])


def assistant(tmp_path, messages):
    index = FakeIndex()
    store = UserMemoryStore(tmp_path / "memory.db")
    completions = ScriptedCompletions(messages)
    client = SimpleNamespace(chat=SimpleNamespace(completions=completions))
    agent = AgenticRAGAssistant(
        client, "test-model", index, store, provider="ollama",
        min_similarity=0.3, http_client=object(),
    )
    return agent, index, completions, store


def test_agent_rewrites_multi_hop_question_and_cites_both_results(tmp_path):
    first = SimpleNamespace(
        content=None,
        tool_calls=[tool_call("c1", "search_docs", {"query": "agent loop tool call observation", "k": 3})],
    )
    second = SimpleNamespace(
        content=None,
        tool_calls=[tool_call("c2", "search_docs", {"query": "tool schemas input validation", "source": "tool-contracts.md", "k": 3})],
    )
    final = SimpleNamespace(
        content='{"answer":"A tool call is validated before execution; the result returns to the model for its next decision.","citations":["D1","D2"],"refused":false}',
        tool_calls=[],
    )
    agent, index, completions, _ = assistant(tmp_path, [first, second, final])

    result = agent.ask("How do agent tool calls work, and why validate tool arguments?")
    assert result.search_count == 2
    assert index.queries == [
        ("agent loop tool call observation", 3, None),
        ("tool schemas input validation", 3, "tool-contracts.md"),
    ]
    assert result.answer.refused is False
    assert set(result.answer.citations) == {"D1", "D2"}
    assert len(result.sources) == 2
    assert len(completions.requests) == 3


def test_agent_refuses_unknown_citation(tmp_path):
    final = SimpleNamespace(
        content='{"answer":"Unsupported claim.","citations":["D999"],"refused":false}',
        tool_calls=[],
    )
    agent, _, _, _ = assistant(tmp_path, [final])
    result = agent.ask("Tell me a fact.")
    assert result.answer.refused is True
    assert result.answer.citations == []


def test_agent_refuses_uncited_claim(tmp_path):
    final = SimpleNamespace(
        content='{"answer":"There are 500 customers.","citations":[],"refused":false}',
        tool_calls=[],
    )
    agent, _, _, _ = assistant(tmp_path, [final])
    result = agent.ask("How many customers exist?")
    assert result.answer.refused is True


def test_agent_enforces_three_searches(tmp_path):
    messages = [
        SimpleNamespace(content=None, tool_calls=[
            tool_call(f"c{i}", "search_docs", {"query": f"topic {i}"})
        ])
        for i in range(1, 5)
    ]
    messages.append(SimpleNamespace(
        content='{"answer":"Evidence is insufficient.","citations":[],"refused":true}',
        tool_calls=[],
    ))
    agent, index, _, _ = assistant(tmp_path, messages)
    result = agent.ask("Compare four separate topics.")
    assert result.search_count == 3
    assert len(index.queries) == 3


def test_notes_store_validates_and_persists(tmp_path):
    store = MCPNotesStore(tmp_path / "notes.db")
    saved = store.add("Demo", "MCP notes persist in SQLite.")
    assert saved["id"] > 0
    assert store.list()[0]["title"] == "Demo"


def test_mcp_server_exposes_required_tools_and_executes_notes(tmp_path):
    class Index:
        def search(self, query, top_k=5, source=None):
            return [{
                "id": "chunk-a",
                "document": "MCP retrieval evidence.",
                "metadata": {"source": "guide.md", "page": 1, "chunk_index": 0},
                "similarity": 0.9,
            }]

        def list_sources(self):
            return [{"source": "guide.md", "chunks": 1}]

        def get_by_source(self, source, limit=50):
            return [{"id": "chunk-a", "document": "MCP retrieval evidence.", "metadata": {"page": 1}}]

    server = create_mcp_server(Index(), MCPNotesStore(tmp_path / "mcp.db"))

    async def run_client():
        async with Client(server) as client:
            listed = await client.list_tools()
            names = {item.name for item in listed.tools}
            assert {"search_docs", "add_note", "list_notes"} <= names
            found = await client.call_tool("search_docs", {"query": "MCP", "k": 2})
            assert not found.is_error
            assert "guide.md" in found.content[0].text
            await client.call_tool("add_note", {"title": "Run", "content": "Inspector test"})
            notes = await client.call_tool("list_notes", {"limit": 5})
            assert "Inspector test" in notes.content[0].text

    import asyncio
    asyncio.run(run_client())


def test_agent_suppresses_duplicate_search_calls(tmp_path):
    first = SimpleNamespace(content=None, tool_calls=[
        tool_call("c1", "search_docs", {"query": "same evidence query"}),
    ])
    duplicate = SimpleNamespace(content=None, tool_calls=[
        tool_call("c2", "search_docs", {"query": "same evidence query"}),
    ])
    final = SimpleNamespace(
        content='{"answer":"Evidence supports this answer.","citations":["D1"],"refused":false}',
        tool_calls=[],
    )
    agent, index, _, _ = assistant(tmp_path, [first, duplicate, final])
    result = agent.ask("Find the same evidence twice.")
    assert result.search_count == 1
    assert len(index.queries) == 1
