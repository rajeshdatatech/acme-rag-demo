# Demo 3 — Lead Triage Automation (n8n + LLM)

A no-code/low-code business automation that triages incoming customer leads with an LLM and routes them automatically.

## Flow

```
Form submission (Name / Email / Company / Message)
  → OpenAI gpt-4o-mini: summary + priority (High/Medium/Low) + category (Support/Sales/Billing/Other)
  → JavaScript Code node: parse LLM JSON, build clean record
  → Google Sheets: append row (CRM stand-in)
  → IF Priority = High → Gmail alert to the team
```

## What it proves

- **LLM for judgement, code for reliability** — the LLM summarises and classifies; deterministic code parses, validates and routes.
- **Real integrations** — Google Sheets and Gmail via OAuth (Google Cloud project with Sheets, Drive and Gmail APIs enabled).
- **Conditional routing** — only High-priority leads trigger an immediate email alert; everything is logged.

## Tested

- **High test:** "Checkout is down for 40 stores, need urgent help today" → Priority High, Category Support → sheet row added + alert email received. ✅
- **Low test:** "Just checking your pricing when you have time, no rush" → Priority Low → sheet row added, no email (IF false). ✅

## Screenshots

- `workflow.png` — full n8n workflow canvas
- `sheet.png` — Google Sheet with triaged leads
- `email.png` — High-priority alert email

## Run locally

```bash
N8N_SECURE_COOKIE=false n8n start
# open http://localhost:5678
```

Secrets (OpenAI key, Google OAuth) live only in n8n credentials / Google Cloud — never in this repo.

## Production version

Same pattern with a real CRM (Salesforce/HubSpot) instead of Sheets, Slack/Teams alerts instead of Gmail, hosted n8n or a cloud workflow service, and an audit log of every triage decision.

## Author

Rajesh Gottipati — Senior ML / AI Solutions Engineer. 15+ years total experience, 8 years in the US. Production ML on AWS (S3, EC2, SageMaker) at Shell Energy and Verizon; now building LLM/agentic AI solutions.
