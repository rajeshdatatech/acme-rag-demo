# ACME HR/IT Helpdesk Bot — RAG Knowledge Assistant

A retrieval-augmented generation (RAG) chatbot that answers employee
HR and IT policy questions **only from company documents**, with a
source citation and similarity score under every answer. If the
documents don't cover a topic, it says "I don't know" instead of
hallucinating.

**Eval result: 19/20** on a 20-question test (16 answer, 4 refuse).

## What it does

- Answers questions over 12 policy documents (6 HR + 6 IT):
  sick leave, vacation, remote work, expenses, password/MFA,
  benefits, parental leave, VPN, laptop, software install,
  IT helpdesk, data security.
- Shows the source document and retrieval score for every answer,
  so users can verify it.
- Handles synonyms: "sick leaves" and "sick holidays" are
  understood as sick days; "annual leave" as vacation days.
- Refuses out-of-scope questions (gym policy, parking, CEO salary)
  instead of inventing an answer.

## How it works

Question -> strip leading numbering -> synonym expansion (narrow
map, no LLM cost) -> Chroma vector search over 86 chunks (chunked
by section) -> score zones (>=0.3 answer, 0.2-0.3 answer with
"Did you mean?", <0.2 refuse with no LLM call) -> top-3 chunks
sent to gpt-4o-mini -> answer generated only from those chunks,
with source + score.

Key design decisions:
- **Chunking by numbered section**, not fixed size, so each chunk
  is one complete policy topic (86 chunks from 12 docs).
- **Top-3 chunks to the LLM**, not top-1: retrieval can find the
  right document while the single best chunk (e.g. an Overview
  section) doesn't contain the actual steps.
- **Two-layer guardrail**: a similarity-score cutoff skips the LLM
  entirely for off-topic questions, and the system prompt makes
  the LLM refuse when the retrieved text doesn't cover the topic.
- **Narrow synonyms only**: mapping "holidays" to "vacation days"
  caused paid-holidays questions to answer with vacation days.
  Broad synonyms are dangerous; narrow ones are safe.

## Run it

    python3 -m venv venv
    source venv/bin/activate
    pip install chromadb openai python-dotenv streamlit
    # put OPENAI_API_KEY in a .env file
    python3 index_docs.py     # build the Chroma index (86 chunks)
    streamlit run app.py      # web portal at localhost:8501
    python3 eval20.py         # 20-question eval, prints score /20
    python3 chat_demo.py      # terminal chat version

## Eval

`eval20.py` checks 3 things per question: answer-vs-refuse,
correct source document, and the key fact in the answer.
Latest run: **19/20**. The one "fail" answered correctly from
the IT helpdesk guide instead of the password policy — both
documents cover password resets, so the test was stricter than
reality. All 4 refuse questions were correctly refused.

## Tech stack

Python · Chroma (vector DB, cosine similarity) · OpenAI
gpt-4o-mini · Streamlit · python-dotenv

## Author

Rajesh Gottipati — 15+ years enterprise IT/data experience
(8 years in the US), building applied AI solutions:
RAG systems, agents, and business automation.
