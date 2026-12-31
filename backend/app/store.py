# WHAT: persist invoices in Supabase when configured, local JSON otherwise.
# WHY: local fallback means the app runs (and can be demoed) with zero accounts.
# FROM WHERE: Supabase PostgREST (REST) via requests; local JSON in app/data.
import json
import uuid
from datetime import datetime
from .config import DATA_DIR, SUPABASE_URL, SUPABASE_KEY
from .schema import SCHEMA
from .schemas import InvoiceRecord

LOCAL_FILE = DATA_DIR / "invoices.json"


def _headers() -> dict:
    return {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}",
            "Content-Type": "application/json", "Prefer": "return=representation"}


def _local_records() -> list[dict]:
    if not LOCAL_FILE.exists():
        return []
    return json.loads(LOCAL_FILE.read_text(encoding="utf-8"))


def save_record(record: InvoiceRecord) -> dict:
    payload = record.model_dump()
    if SUPABASE_URL and SUPABASE_KEY:
        import requests
        r = requests.post(f"{SUPABASE_URL}/rest/v1/invoices", headers=_headers(),
                          json=payload, timeout=20)
        r.raise_for_status()
        return payload
    records = _local_records()
    records.append(payload)
    LOCAL_FILE.write_text(json.dumps(records, indent=2), encoding="utf-8")
    return payload


def get_record(record_id: str) -> dict | None:
    if SUPABASE_URL and SUPABASE_KEY:
        import requests
        r = requests.get(f"{SUPABASE_URL}/rest/v1/invoices", headers=_headers(),
                         params={"id": f"eq.{record_id}"}, timeout=20)
        r.raise_for_status()
        return r.json()[0] if r.json() else None
    return next((r for r in _local_records() if r["id"] == record_id), None)


def list_records(limit: int = 100) -> list[dict]:
    if SUPABASE_URL and SUPABASE_KEY:
        import requests
        r = requests.get(f"{SUPABASE_URL}/rest/v1/invoices", headers=_headers(),
                         params={"select": "*", "limit": limit, "order": "created_at.desc"}, timeout=20)
        r.raise_for_status()
        return r.json()
    return list(reversed(_local_records()))[:limit]


def update_field(record_id: str, field: str, value, reviewed: bool = True) -> dict | None:
    record = get_record(record_id)
    if record is None:
        return None
    # "_" is only a "mark reviewed" flag from the old confirm endpoint - never store it as a field.
    if field and field != "_":
        record.setdefault("fields", {})[field] = value
        for detail in record.get("field_details") or []:
            if detail.get("canonical") == field:
                detail["raw_value"] = value
    record["status"] = "confirmed" if reviewed else record.get("status", "extracted")
    if SUPABASE_URL and SUPABASE_KEY:
        import requests
        r = requests.patch(f"{SUPABASE_URL}/rest/v1/invoices", headers=_headers(),
                           params={"id": f"eq.{record_id}"},
                           json={"fields": record["fields"], "status": record["status"],
                                 "field_details": record.get("field_details", [])}, timeout=20)
        r.raise_for_status()
    else:
        records = _local_records()
        for i, item in enumerate(records):
            if item["id"] == record_id:
                records[i] = record
        LOCAL_FILE.write_text(json.dumps(records, indent=2), encoding="utf-8")
    return record


def delete_record(record_id: str) -> bool:
    """Delete one invoice from local JSON (or Supabase when configured)."""
    if SUPABASE_URL and SUPABASE_KEY:
        import requests
        r = requests.delete(f"{SUPABASE_URL}/rest/v1/invoices", headers=_headers(),
                            params={"id": f"eq.{record_id}"}, timeout=20)
        r.raise_for_status()
        return True
    records = _local_records()
    kept = [item for item in records if item["id"] != record_id]
    if len(kept) == len(records):
        return False
    LOCAL_FILE.write_text(json.dumps(kept, indent=2), encoding="utf-8")
    return True


def register_rows(limit: int = 1000) -> dict:
    """Pivot saved invoices into a 30-column register: one row per invoice, one cell per column.

    Auto-accepted fields land in their canonical column immediately; fields waiting for human
    review appear in the register too but the record status tells you it is not yet confirmed.
    """
    columns = list(SCHEMA.keys())
    rows = []
    for rec in list_records(limit):
        saved = {k: v for k, v in (rec.get("fields") or {}).items() if not str(k).startswith("_")}
        rows.append({
            "id": rec.get("id"),
            "vendor": rec.get("vendor", "unknown"),
            "status": rec.get("status", "extracted"),
            "created_at": rec.get("created_at", ""),
            "cells": {col: ("" if saved.get(col) in (None, "") else str(saved[col])) for col in columns},
        })
    return {"columns": columns, "rows": rows}


def _to_float(value) -> float | None:
    """Parse '1,250.00' / 2500 / None into a float, else None (never crash analytics)."""
    try:
        return float(str(value).replace(",", "").replace("\u20b9", "").strip())
    except (TypeError, ValueError):
        return None


def spend_summary() -> dict:
    """Analytics for the dashboard/analytics pages.

    Spend totals, monthly trend and top invoices use CONFIRMED invoices only (honest numbers);
    'invoices' and 'extracted' still count every saved record so the dashboard can show progress.
    """
    records = list_records(limit=1000)
    confirmed_records = [r for r in records if r.get("status") == "confirmed"]
    vendor_totals: dict[str, float] = {}
    vendor_counts: dict[str, int] = {}
    monthly: dict[str, float] = {}
    total_spend = 0.0
    for rec in confirmed_records:
        fields = rec.get("fields") or {}
        vendor = rec.get("vendor") or fields.get("supplier_name") or "unknown"
        vendor_counts[vendor] = vendor_counts.get(vendor, 0) + 1
        total = _to_float(fields.get("grand_total"))
        if total is None:
            continue
        vendor_totals[vendor] = round(vendor_totals.get(vendor, 0.0) + total, 2)
        total_spend += total
        month = str(rec.get("created_at") or "")[:7] or "unknown"
        monthly[month] = round(monthly.get(month, 0.0) + total, 2)
    top_invoices = sorted(
        (
            {"id": rec.get("id"), "vendor": rec.get("vendor") or "unknown",
             "invoice_no": (rec.get("fields") or {}).get("invoice_no"),
             "invoice_date": (rec.get("fields") or {}).get("invoice_date"),
             "grand_total": _to_float((rec.get("fields") or {}).get("grand_total")) or 0.0}
            for rec in confirmed_records
        ),
        key=lambda item: item["grand_total"], reverse=True,
    )[:5]
    confirmed = len(confirmed_records)
    return {
        "vendor_totals": vendor_totals,
        "vendor_counts": vendor_counts,
        "invoices": len(records),
        "confirmed": confirmed,
        "extracted": len(records) - confirmed,
        "total_spend": round(total_spend, 2),
        "avg_invoice": round(total_spend / confirmed, 2) if confirmed else 0.0,
        "monthly": dict(sorted(monthly.items())),
        "top_invoices": top_invoices,
    }
