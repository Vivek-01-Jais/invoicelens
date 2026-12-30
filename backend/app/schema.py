# WHAT: 30-column master schema with aliases (DRAFT from public invoice formats).
# WHY: invoices say "Bill No", "Inv No", "Invoice Number" - all mean the same column.
# FROM WHERE: docs/SCHEMA.md section A (F20/F21 sources: Wikipedia Invoice + GST India).
# Owner accepted this DRAFT on 2026-12-12; refine aliases anytime in docs first.
SCHEMA = {
    "invoice_no":       {"aliases": ["bill no", "inv no", "invoice number", "invoice no", "voucher no", "tax invoice no"], "type": "str"},
    "invoice_date":     {"aliases": ["date", "bill date", "dated", "invoice dt", "invoice date"], "type": "date"},
    "supplier_name":    {"aliases": ["party name", "vendor", "seller", "from", "company name", "supplier name", "sold by", "firm name", "vendor name"], "type": "str"},
    "supplier_gstin":   {"aliases": ["gst no", "gstin", "supplier gstin", "gst number", "vat number", "tax registration number"], "type": "gstin"},
    "supplier_address": {"aliases": ["address", "party address", "seller address", "seller contact information"], "type": "str"},
    "buyer_name":       {"aliases": ["billing name", "customer", "buyer", "bill to", "billed to", "buyer name"], "type": "str"},
    "buyer_gstin":      {"aliases": ["customer gstin", "buyer gst", "gst no buyer"], "type": "gstin"},
    "buyer_address":    {"aliases": ["ship to", "delivery address", "buyer address"], "type": "str"},
    "hsn_code":         {"aliases": ["hsn", "hsn code", "sac code"], "type": "str"},
    "item_description": {"aliases": ["description", "particulars", "item", "product", "goods", "goods/services", "product description"], "type": "str"},
    "quantity":         {"aliases": ["qty", "quantity", "pcs", "units"], "type": "float"},
    "unit":             {"aliases": ["unit", "uom", "per"], "type": "str"},
    "rate":             {"aliases": ["rate", "price", "unit price", "rate per", "price per unit"], "type": "money"},
    "amount":           {"aliases": ["amount", "value", "line total", "amount owed", "total price"], "type": "money"},
    "discount":         {"aliases": ["discount", "disc", "discount amt"], "type": "money"},
    "taxable_value":    {"aliases": ["taxable value", "taxable amount", "base amount"], "type": "money"},
    "cgst_rate":        {"aliases": ["cgst rate", "cgst percent", "cgst %"], "type": "float"},
    "cgst_amount":      {"aliases": ["cgst amt", "cgst"], "type": "money"},
    "sgst_rate":        {"aliases": ["sgst rate", "sgst percent", "sgst %"], "type": "float"},
    "sgst_amount":      {"aliases": ["sgst amt", "sgst"], "type": "money"},
    "igst_rate":        {"aliases": ["igst rate", "igst percent", "igst %"], "type": "float"},
    "igst_amount":      {"aliases": ["igst amt", "igst"], "type": "money"},
    "cess_amount":      {"aliases": ["cess", "cess amt"], "type": "money"},
    "tax_amount":       {"aliases": ["total tax", "tax amount", "gst total", "tax amounts", "vat"], "type": "money"},
    "subtotal":         {"aliases": ["sub total", "subtotal", "net amount"], "type": "money"},
    "grand_total":      {"aliases": ["grand total", "total payable", "amount payable", "invoice total", "total", "total amount due"], "type": "money"},
    "total_quantity":   {"aliases": ["total qty", "total pieces"], "type": "float"},
    "payment_terms":    {"aliases": ["payment terms", "terms", "credit days", "payment due date", "credit terms", "due date"], "type": "str"},
    "payment_mode":     {"aliases": ["payment mode", "paid by", "mode of payment", "payment details", "bank account"], "type": "str"},
    "remarks":          {"aliases": ["remarks", "note", "narration", "vehicle no", "lr no", "shipping information"], "type": "str"},
}

assert len(SCHEMA) == 30


def all_aliases() -> list[str]:
    out = []
    for canonical, meta in SCHEMA.items():
        out.extend([canonical.replace("_", " ")] + meta["aliases"])
    return out
