# Invoice / Ticket Triage Agent

**Live demo:** https://acme-triage-agent.streamlit.app

An AI agent that triages incoming invoices and support tickets in four steps.
The design principle: **LLM extracts and drafts, deterministic code checks, human approves.**
Nothing is auto-paid and nothing is auto-sent.

## How it works

1. **Extract (LLM)** — Reads messy invoice/ticket text and returns structured JSON:
   type, vendor/customer, invoice number, amount, currency, due date, priority,
   category, summary. A missing field is `null` — the model is instructed never to guess.
2. **Check (deterministic Python, not the LLM)** — Four exact rules against reference data:
   - Unknown vendor (not in `vendors.csv`)
   - Amount over the vendor's approved limit
   - Duplicate invoice (already in `paid_invoices.csv`)
   - Missing amount

   Money decisions must be exact, repeatable, and auditable. An LLM can hallucinate;
   a rule check cannot.
3. **Draft (LLM)** — Writes a short professional reply. If flagged, it says the item is
   being reviewed and never promises payment. If passed, it says "under final approval"
   and never says paid.
4. **Human approval** — A person clicks **Approve** or **Reject / hold**. On approve,
   the reply is emailed to the recipient address entered in the app and an email
   receipt (to, subject, time, status, check result, body) is shown on screen.
   On reject, nothing is sent.

## Try it

Open the live demo, keep the default **OpenAI** model (fastest; Gemini free tier is
slower), enter your email, then run each example:

| Example | Expected result |
|---|---|
| Duplicate invoice (INV-1042, CloudHost Inc, $1,250) | Flagged: DUPLICATE — already paid |
| Clean invoice (INV-4002, OfficeSupply Co, $300) | PASS — ok for human approval |
| VPN ticket (Maria Lopez, Dallas office) | Extracted as high-priority ticket, draft reply |

Click **Approve — send** and the reply arrives in your inbox (check spam the first time).
You can also paste your own sample invoice or ticket text.

Three models are selectable in the app — Gemini, OpenAI, and Claude — so the same
input can be compared across providers.

## Evaluation

`eval5.py` runs five fixed cases end to end (extract → check):

| Case | Expected |
|---|---|
| INV-1042 duplicate | Flagged |
| INV-2001 over vendor limit | Flagged |
| INV-3001 unknown vendor | Flagged |
| INV-4001 missing amount | Flagged |
| INV-4002 clean invoice | PASS |

**Result: 5/5** (measured on OpenAI `gpt-4o-mini`).

## Files

- `demo2_app.py` — Streamlit web app (extract → check → draft → approve → email + receipt)
- `triage_extract.py` — Structured extraction from raw text
- `triage_check.py` — Deterministic vendor / limit / duplicate / missing-amount checks
- `triage_agent.py` — Command-line end-to-end agent with human yes/no approval
- `eval5.py` — 5-case evaluation
- `vendors.csv` — Approved vendors and limits (stand-in for an ERP/vendor master)
- `paid_invoices.csv` — Already-paid invoices (stand-in for payment history)

## Run locally

```bash
source ~/demos/venv/bin/activate   # or your own virtual environment
cd demo2
streamlit run demo2_app.py
```

API keys are read from environment variables / Streamlit Secrets
(`OPENAI_API_KEY`, `GEMINI_API_KEY`, `ANTHROPIC_API_KEY`, and for email
`SENDER_EMAIL` / `SENDER_APP_PASSWORD`). No secrets are stored in this repo.

## Production version

The CSVs become an ERP/database vendor master and payment history, the input
becomes an Outlook/Gmail inbox, approval happens in Slack/Teams, and every
decision is written to an audit log. The four-step shape stays the same.

---

Built by Rajesh Gottipati — 15+ years in data/ML (8 years in the US), building
production ML systems and LLM/agentic AI demos. Demo 2 of 3; Demo 1 is a RAG
HR/IT helpdesk chatbot with citations, refusal guardrails, and a 19/20 eval.
