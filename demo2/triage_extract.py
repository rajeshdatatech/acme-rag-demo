import os
import json
from dotenv import load_dotenv
from openai import OpenAI

# Keys live in ~/demos/.env (one folder up from demo2)
load_dotenv(os.path.expanduser("~/demos/.env"))
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SAMPLES = [
    # Sample 1: invoice with all fields
    "Hi team, attached is invoice INV-1042 from CloudHost Inc for $1,250.00, "
    "due Jan 5, 2027, for December server hosting. Please process.",

    # Sample 2: support ticket
    "From: Maria Lopez. Our VPN stopped working for the whole Dallas office "
    "this morning, 40 people cannot connect. Please help urgently.",

    # Sample 3: tricky - missing fields must become null, never guessed
    "Reminder: your payment to OfficeSupply Co is overdue. "
    "Please pay at the earliest.",
]

SYSTEM_PROMPT = """You extract structured data from an incoming invoice or support ticket.
Return ONLY a JSON object with these fields:
{
  "type": "invoice" or "ticket",
  "vendor_or_customer": string or null,
  "invoice_number": string or null,
  "amount": number or null,
  "currency": string or null,
  "due_date": string or null,
  "priority": "low" or "medium" or "high" or null,
  "category": string or null,
  "summary": one short sentence
}
Rules:
- If a field is not stated in the text, use null. NEVER guess or invent a value.
- For tickets, invoice_number, amount, currency and due_date are null.
- For invoices, priority is null unless urgency is stated.
- summary must be one short sentence based only on the text.
"""

def extract(text):
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
    )
    return json.loads(response.choices[0].message.content)

for i, sample in enumerate(SAMPLES, start=1):
    print(f"\n--- Sample {i} ---")
    print("Input:", sample)
    result = extract(sample)
    print(json.dumps(result, indent=2))
