import csv

def load_vendors():
    vendors = {}
    with open("vendors.csv", newline="") as f:
        for row in csv.DictReader(f):
            vendors[row["vendor"]] = float(row["approved_limit"])
    return vendors

def load_paid_invoice_numbers():
    paid = set()
    with open("paid_invoices.csv", newline="") as f:
        for row in csv.DictReader(f):
            paid.add(row["invoice_number"])
    return paid

def check_invoice(data):
    """data = extracted dict from triage_extract.py. Returns list of flags."""
    flags = []
    vendors = load_vendors()
    paid = load_paid_invoice_numbers()

    vendor = data.get("vendor_or_customer")
    amount = data.get("amount")
    invoice_number = data.get("invoice_number")

    if vendor not in vendors:
        flags.append(f"UNKNOWN VENDOR: {vendor} not in approved list")
    elif amount is not None and amount > vendors[vendor]:
        flags.append(f"OVER LIMIT: {amount} > approved limit {vendors[vendor]} for {vendor}")

    if invoice_number in paid:
        flags.append(f"DUPLICATE: invoice {invoice_number} already paid")

    if amount is None:
        flags.append("MISSING AMOUNT: flag for human to validate")

    return flags

if __name__ == "__main__":
    tests = [
        {"vendor_or_customer": "CloudHost Inc", "invoice_number": "INV-1042", "amount": 1250.00},
        {"vendor_or_customer": "CloudHost Inc", "invoice_number": "INV-2001", "amount": 8000.00},
        {"vendor_or_customer": "NewVendor LLC", "invoice_number": "INV-3001", "amount": 500.00},
        {"vendor_or_customer": "OfficeSupply Co", "invoice_number": "INV-4001", "amount": None},
        {"vendor_or_customer": "OfficeSupply Co", "invoice_number": "INV-4002", "amount": 300.00},
    ]
    for t in tests:
        flags = check_invoice(t)
        print(t["invoice_number"], "->", flags if flags else "PASS - ok for human approval")
