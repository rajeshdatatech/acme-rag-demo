"""Day 19 - Demo 2 eval: 5 end-to-end cases, scored.
Run from ~/demos/demo2 (needs vendors.csv + paid_invoices.csv there):
    python eval5.py
Also fixes the Day 18 note: $ in the text means currency USD.
"""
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
Missing field = null. NEVER guess. A $ sign means currency is "USD"."""

def extract(text):
    r = client.chat.completions.create(model="gpt-4o-mini",
        response_format={"type": "json_object"},
        messages=[{"role": "system", "content": SYSTEM_PROMPT},
                  {"role": "user", "content": text}])
    return json.loads(r.choices[0].message.content)

CASES = [
    ("duplicate", "Invoice INV-1042 from CloudHost Inc for $1,250.00, due Jan 5, 2027, for December server hosting.", "DUPLICATE"),
    ("over-limit", "Invoice INV-2001 from CloudHost Inc for $8,000.00, due Jan 12, 2027, for annual support renewal.", "OVER LIMIT"),
    ("unknown-vendor", "Invoice INV-3001 from NewVendor LLC for $500.00, due Jan 15, 2027, for consulting.", "UNKNOWN VENDOR"),
    ("missing-amount", "Invoice INV-4001 from OfficeSupply Co, due Jan 20, 2027, for printer paper. Amount to follow.", "MISSING AMOUNT"),
    ("clean-pass", "Invoice INV-4002 from OfficeSupply Co for $300.00, due Jan 10, 2027, for office chairs.", "PASS"),
]

score = 0
for name, text, expected in CASES:
    data = extract(text)
    flags = check_invoice(data)
    got = "PASS" if not flags else "; ".join(flags)
    ok = (expected == "PASS" and not flags) or (expected in got)
    # currency check: every case with a $ amount should extract USD
    if data.get("amount") is not None and data.get("currency") != "USD":
        ok = False
        got += f" [currency={data.get('currency')}, expected USD]"
    score += ok
    print(f"{'PASS' if ok else 'FAIL'}  {name}: expected {expected}, got {got}")
    print("   extracted:", json.dumps(data))

print(f"\nDemo 2 eval: {score}/5")
