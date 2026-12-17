import os, json
from dotenv import load_dotenv
from openai import OpenAI
from triage_check import check_invoice

load_dotenv(os.path.expanduser("~/demos/.env"))
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT = """Extract structured data from an invoice or support ticket.
Return ONLY JSON: {"type":"invoice" or "ticket","vendor_or_customer":string or null,
"invoice_number":string or null,"amount":number or null,"currency":string or null,
"due_date":string or null,"priority":"low"/"medium"/"high" or null,
"category":string or null,"summary":one short sentence}
Missing field = null. NEVER guess."""

def extract(text):
    r = client.chat.completions.create(model="gpt-4o-mini",
        response_format={"type":"json_object"},
        messages=[{"role":"system","content":SYSTEM_PROMPT},
                  {"role":"user","content":text}])
    return json.loads(r.choices[0].message.content)

def draft_reply(data, flags):
    status = "FLAGGED: " + "; ".join(flags) if flags else "All checks passed"
    prompt = f"""Draft a short professional reply (3-4 lines) for this item.
Data: {json.dumps(data)}
Check result: {status}
If flagged, say we are reviewing and will update. Do NOT promise payment.
If passed, say received and under final approval. Do NOT say paid."""
    r = client.chat.completions.create(model="gpt-4o-mini",
        messages=[{"role":"user","content":prompt}])
    return r.choices[0].message.content.strip()

SAMPLES = [
    "Hi team, attached is invoice INV-1042 from CloudHost Inc for $1,250.00, due Jan 5, 2027, for December server hosting. Please process.",
    "Invoice INV-4002 from OfficeSupply Co for $300.00, due Jan 10, 2027, for office chairs.",
    "From: Maria Lopez. Our VPN stopped working for the whole Dallas office this morning, 40 people cannot connect. Please help urgently.",
]

for i, text in enumerate(SAMPLES, 1):
    print(f"\n=== Item {i} ===")
    print("Input:", text)
    data = extract(text)
    print("Extracted:", json.dumps(data, indent=2))
    flags = check_invoice(data) if data.get("type") == "invoice" else []
    print("Check:", flags if flags else "PASS")
    reply = draft_reply(data, flags)
    print("\nDraft reply:\n", reply)
    answer = input("\nHuman approval - send this reply? (yes/no): ").strip().lower()
    print("APPROVED - would send" if answer == "yes" else "NOT SENT - human rejected/held")
