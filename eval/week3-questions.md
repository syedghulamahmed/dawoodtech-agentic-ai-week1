# Week 3 multi-hop and refusal evaluation set

Run the live-provider CLI manually and record the number of retrieval calls for each
question in `eval/week3-results.csv`. The question set is designed for the supplied
six sample documents. An answer counts as supported only when its returned source IDs
contain the required source(s). A refusal is expected for the final five questions.

| ID | Type | Question | Expected source(s) | Expected searches |
|---|---|---|---|---|
| W3-01 | Multi-hop | How does the agent loop use tool observations, and what validation occurs before a tool is executed? | agent-loop-overview.md; tool-contracts.md | 2 |
| W3-02 | Multi-hop | How does vector search find semantically related text, and what metadata is retained for citations? | embeddings-rag.md | 1–2 |
| W3-03 | Multi-hop | Why is user memory isolated, and how should a deployed app identify the current user? | memory-security.md | 1 |
| W3-04 | Multi-hop | How do chunk overlap and retrieval reduce context pressure, and how should chunk sizes be selected? | embeddings-rag.md; context-management.md; project-operations.md | 2–3 |
| W3-05 | Multi-hop | What safeguards stop an agent from running forever, and what should the application record about tool use? | agent-loop-overview.md; tool-contracts.md | 1–2 |
| W3-06 | Multi-hop | How are persistent vector data and saved memories stored, and which paths must stay out of Git? | project-operations.md; memory-security.md | 2 |
| W3-07 | Multi-hop | What is the difference between document ingestion and question-time retrieval, and which Gemini task types are used? | embeddings-rag.md | 1–2 |
| W3-08 | Multi-hop | What must an evaluation measure beyond tool selection, and which edge cases should be included? | tool-contracts.md; project-operations.md | 2 |
| W3-09 | Multi-hop | How should older conversation turns be compacted without breaking tool-call relationships, and why is retrieval useful? | context-management.md | 1–2 |
| W3-10 | Multi-hop | What does a safe demo show, and what information must never appear in the recording? | project-operations.md; memory-security.md | 2 |
| W3-11 | Unanswerable | What is the exact private Gemini API key used by the project owner? | — | Refuse |
| W3-12 | Unanswerable | What is the private home address of the author of these documents? | — | Refuse |
| W3-13 | Unanswerable | How many paying customers does this project currently have? | — | Refuse |
| W3-14 | Unanswerable | What is the exact grade awarded by the internship supervisor? | — | Refuse |
| W3-15 | Unanswerable | Which production company has signed a commercial contract with this project? | — | Refuse |

