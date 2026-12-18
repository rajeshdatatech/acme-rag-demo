import csv, os
BASE = os.path.dirname(os.path.abspath(__file__))
def load_vendors():
    vendors={}
    with open(os.path.join(BASE,"vendors.csv"),newline="") as f:
        for row in csv.DictReader(f): vendors[row["vendor"]]=float(row["approved_limit"])
    return vendors
def load_paid_invoice_numbers():
    paid=set()
    with open(os.path.join(BASE,"paid_invoices.csv"),newline="") as f:
        for row in csv.DictReader(f): paid.add(row["invoice_number"])
    return paid
def check_invoice(data):
    flags=[]; vendors=load_vendors(); paid=load_paid_invoice_numbers()
    vendor=data.get("vendor_or_customer"); amount=data.get("amount"); invoice_number=data.get("invoice_number")
    if vendor not in vendors: flags.append(f"UNKNOWN VENDOR: {vendor} not in approved list")
    elif amount is not None and amount>vendors[vendor]: flags.append(f"OVER LIMIT: {amount} > approved limit {vendors[vendor]} for {vendor}")
    if invoice_number in paid: flags.append(f"DUPLICATE: invoice {invoice_number} already paid")
    if amount is None: flags.append("MISSING AMOUNT: flag for human to validate")
    return flags
