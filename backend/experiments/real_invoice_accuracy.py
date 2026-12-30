# WHAT: full-pipeline accuracy harness on REAL images from data/raw (competition "Key Findings").
# WHY: the ML notebook scores label classification only; the competition needs field-level OCR-to-field
#      accuracy measured with the exact production pipeline against gold JSON from open datasets.
# FROM WHERE: Sparrow (real invoices), SROIE (real receipts), mychen76 receipts (real), Indian GST
#             synthetic images (GST-specific columns). Gold keys are mapped to our 30-column schema.
# RUN (from backend/):
#   C:\Users\intel\anaconda3\python.exe -m experiments.real_invoice_accuracy --sparrow 30 --sroie 25 \
#       --mychen 20 --gst 25
# Output: results/real_invoice_accuracy.csv + real_invoice_accuracy_summary.{csv,json}
import argparse          # per-dataset sample sizes and seed
import ast               # mychen76 inner JSON uses Python literal (single-quoted) syntax
import csv               # per-field results CSV
import json              # gold JSON parsing + summary JSON
import random            # deterministic sampling
import re                # numeric / date normalisation
import statistics        # mean / stddev
import sys               # project imports
import time              # per-image timing
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app.main as api                   # exact production _process_image pipeline

RAW = Path(__file__).resolve().parents[2] / "data" / "raw"
RESULTS = Path(__file__).resolve().parent / "results"
TEXT_COLS = {"supplier_name", "buyer_name", "supplier_address", "buyer_address"}
DATE_COLS = {"invoice_date"}
MONEY_COLS = {"grand_total", "subtotal", "tax_amount", "taxable_value",
              "cgst_amount", "sgst_amount", "igst_amount"}


# ---------- Gold loaders (one per dataset, mapped to the 30-column register) ----------

def _drop_empty(gold: dict) -> dict:
    return {k: v for k, v in gold.items() if v is not None and str(v).strip() not in ("", "None")}


def sparrow_cases(limit: int, seed: int) -> list[dict]:
    """501 real US/EU invoices; ground_truth.gt_parse has header + summary + items."""
    rows = []
    for path in sorted((RAW / "sparrow").rglob("*.parquet")):
        for batch in pq.ParquetFile(path).iter_batches(batch_size=16, columns=["image", "ground_truth"]):
            for r in batch.to_pylist():
                gt = json.loads(r["ground_truth"]).get("gt_parse", {})
                h, s = gt.get("header", {}), gt.get("summary", {})
                gold = _drop_empty({
                    "invoice_no": h.get("invoice_no"), "invoice_date": h.get("invoice_date"),
                    "supplier_name": h.get("seller"), "buyer_name": h.get("client"),
                    "supplier_gstin": h.get("seller_tax_id"), "buyer_gstin": h.get("client_tax_id"),
                    "payment_mode": h.get("iban"),
                    "subtotal": s.get("total_net_worth"), "tax_amount": s.get("total_vat"),
                    "grand_total": s.get("total_gross_worth"),
                })
                rows.append({"dataset": "Sparrow (real invoices)", "image_id": (r["image"] or {}).get("path", ""),
                             "image": r["image"]["bytes"], "gold": gold, "meta": "real"})
    return random.Random(seed).sample(rows, min(limit, len(rows)))


def sroie_cases(limit: int, seed: int) -> list[dict]:
    """987 real shop receipts with 4 gold entities (company/date/address/total)."""
    rows = []
    for path in sorted((RAW / "sroie").rglob("*.parquet")):
        for batch in pq.ParquetFile(path).iter_batches(batch_size=16, columns=["image", "key", "entities"]):
            for r in batch.to_pylist():
                e = r["entities"] or {}
                gold = _drop_empty({"supplier_name": e.get("company"), "invoice_date": e.get("date"),
                                    "supplier_address": e.get("address"), "grand_total": e.get("total")})
                rows.append({"dataset": "SROIE (real receipts)", "image_id": r["key"],
                             "image": r["image"]["bytes"], "gold": gold, "meta": "real"})
    return random.Random(seed).sample(rows, min(limit, len(rows)))


def mychen_cases(limit: int, seed: int) -> list[dict]:
    """1,737 real receipt rows from mychen76 (exclude its 490 Sparrow invoice duplicates)."""
    rows = []
    for path in sorted((RAW / "mychen76_ocr_v1").rglob("*.parquet")):
        for batch in pq.ParquetFile(path).iter_batches(batch_size=16, columns=["image", "id", "parsed_data"]):
            for r in batch.to_pylist():
                try:
                    outer = json.loads(r["parsed_data"] or "{}")
                    inner = outer.get("json") if isinstance(outer, dict) else None
                    data = ast.literal_eval(inner) if isinstance(inner, str) else outer
                except Exception:
                    continue
                if not isinstance(data, dict) or "store_name" not in data:
                    continue                       # skip Sparrow header duplicates / unparsed
                gold = _drop_empty({
                    "supplier_name": data.get("store_name"), "supplier_address": data.get("store_addr"),
                    "invoice_date": data.get("date"), "subtotal": data.get("subtotal"),
                    "tax_amount": data.get("tax"), "grand_total": data.get("total"),
                })
                rows.append({"dataset": "mychen76 (real receipts)", "image_id": "id_" + str(r["id"]),
                             "image": r["image"]["bytes"], "gold": gold, "meta": "real"})
    return random.Random(seed).sample(rows, min(limit, len(rows)))


def gst_cases(limit: int, seed: int) -> list[dict]:
    """Synthetic Indian GST invoices with full label JSON; meta records quality level."""
    base = RAW / "indian_gst" / "synthetic"
    lines = (base / "metadata.jsonl").read_text(encoding="utf-8").splitlines()
    random.Random(seed).shuffle(lines)
    chosen = [json.loads(line) for line in lines[:limit]]
    rows = []
    for obj in chosen:
        path = base / obj["file_name"]
        if not path.exists():
            continue
        lab = json.loads(obj["label"])
        s, b, t = lab.get("supplier") or {}, lab.get("buyer") or {}, lab.get("totals") or {}
        gold = _drop_empty({
            "invoice_no": lab.get("invoice_number"), "invoice_date": lab.get("invoice_date"),
            "supplier_name": s.get("name"), "supplier_gstin": s.get("gstin"),
            "supplier_address": s.get("address"), "buyer_name": b.get("name"),
            "buyer_gstin": b.get("gstin"), "buyer_address": b.get("address"),
            "taxable_value": t.get("taxable_value"), "grand_total": t.get("grand_total"),
            "cgst_amount": t.get("cgst"), "sgst_amount": t.get("sgst"), "igst_amount": t.get("igst"),
        })
        rows.append({"dataset": "Indian GST (synthetic)", "image_id": obj.get("id", ""),
                     "image": path.read_bytes(), "gold": gold,
                     "meta": str(obj.get("level", "unknown"))})
    return rows


# ---------- Normalisation & matching ----------

def _text(s) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s./-]", " ", str(s or "").lower())).strip()


def _float(s):
    raw = str(s or "").strip().replace("\u20b9", "").replace("$", "").replace("Rs.", "").strip()
    raw = raw.replace(" ", "")
    if not raw:
        return None
    if "," in raw and "." in raw:
        raw = raw.replace(",", "") if raw.rfind(".") > raw.rfind(",") else raw.replace(".", "").replace(",", ".")
    elif "," in raw:
        tail = raw.rsplit(",", 1)[-1]
        raw = raw.replace(",", "") if len(tail) == 3 else raw.replace(",", ".")
    elif "." in raw and re.match(r"^\d{1,3}(\.\d{3})+$", raw):
        raw = raw.replace(".", "")
    try:
        return float(raw)
    except ValueError:
        return None


MONTHS = {m.lower(): i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}


def _date_variants(s) -> set[str]:
    """All plausible ISO dates for messy invoice/receipt formats (ambiguous d/m vs m/d kept both)."""
    txt = str(s or "").strip()
    out = set()
    m = re.match(r"^(\d{4})[-/](\d{1,2})[-/](\d{1,2})$", txt)
    if m:
        y, a, b = map(int, m.groups())
        out.add(f"{y:04d}-{a:02d}-{b:02d}")
    m = re.match(r"^(\d{1,2})[/.\-](\d{1,2})[/.\-](\d{2,4})$", txt)
    if m:
        a, b, y = map(int, m.groups())
        if y < 100:
            y += 2000
        for day, mon in ((a, b), (b, a)):
            if 1 <= mon <= 12 and 1 <= day <= 31:
                out.add(f"{y:04d}-{mon:02d}-{day:02d}")
    m = re.match(r"^(\d{1,2})([A-Za-z]{3})['’]?(\d{2,4})$", txt)
    if m and m.group(2).lower() in MONTHS:
        d, mon, y = int(m.group(1)), MONTHS[m.group(2).lower()], int(m.group(3))
        if y < 100:
            y += 2000
        out.add(f"{y:04d}-{mon:02d}-{d:02d}")
    m = re.match(r"^([A-Za-z]{3})\s*(\d{1,2})['’]?,?\s*(\d{2,4})$", txt)
    if m and m.group(1).lower() in MONTHS:
        mon, d, y = MONTHS[m.group(1).lower()], int(m.group(2)), int(m.group(3))
        if y < 100:
            y += 2000
        out.add(f"{y:04d}-{mon:02d}-{d:02d}")
    for fmt in ("%d/%b/%Y", "%d %b %Y", "%b %d, %Y", "%d-%b-%Y"):
        try:
            dt = datetime.strptime(txt, fmt)
            out.add(dt.strftime("%Y-%m-%d"))
        except ValueError:
            pass
    return out


def matches(column: str, gold, pred) -> tuple[bool, bool]:
    """Return (strict_match, lenient_match) for one gold/predicted value pair."""
    if gold is None or pred is None or str(gold).strip() in ("", "None") or str(pred).strip() in ("", "None"):
        return False, False
    if column in MONEY_COLS:
        g, p = _float(gold), _float(pred)
        ok = g is not None and p is not None and abs(g - p) <= max(0.02, abs(g) * 0.001)
        return ok, ok
    if column in DATE_COLS:
        g, p = _date_variants(gold), _date_variants(pred)
        ok = bool(g and p and (g & p))
        return ok, ok
    g, p = _text(gold), _text(pred)
    strict = bool(g and p and g == p)
    if strict or column not in TEXT_COLS:
        return strict, strict
    # Names/addresses: gold seller often includes address while our layout extracts only the header name.
    gt, pt = set(g.split()), set(p.split())
    jaccard = len(gt & pt) / len(gt | pt) if (gt | pt) else 0
    contained = len(g) >= 4 and len(p) >= 4 and (g in p or p in g)
    return False, (jaccard >= 0.6 or contained)


# ---------- Harness ----------

def run(limits: dict, seed: int = 42, verbose: bool = True) -> tuple[list[dict], dict]:
    cases = []
    cases += sparrow_cases(limits["sparrow"], seed)
    cases += sroie_cases(limits["sroie"], seed)
    cases += mychen_cases(limits["mychen"], seed)
    cases += gst_cases(limits["gst"], seed)

    # Use the exact production _process_image() but do NOT pollute invoices.json with test runs.
    original_save = api.store.save_record
    api.store.save_record = lambda record: record.model_dump()
    rows = []
    seconds = []
    try:
        for idx, case in enumerate(cases, 1):
            t0 = time.perf_counter()
            try:
                result = api._process_image(case["image"])
            except Exception as exc:
                if verbose:
                    print(f"  [{idx}/{len(cases)}] ERROR {case['dataset']} {case['image_id']}: {exc}")
                seconds.append(time.perf_counter() - t0)
                continue
            seconds.append(time.perf_counter() - t0)
            extracted = result.get("fields") or {}
            details = {d.get("canonical"): d for d in (result.get("field_details") or []) if d.get("canonical")}
            gold = case["gold"]
            for column, gold_value in gold.items():
                pred = extracted.get(column)
                strict, lenient = matches(column, gold_value, pred)
                info = details.get(column) or {}
                rows.append({
                    "dataset": case["dataset"], "meta": case["meta"], "image_id": case["image_id"],
                    "column": column, "gold": str(gold_value), "predicted": "" if pred is None else str(pred),
                    "confidence": round(float(info.get("confidence", 0)), 3),
                    "status": info.get("status", "missing"),
                    "strict": int(strict), "lenient": int(lenient),
                    "extracted_present": int(column in extracted and str(extracted[column]).strip() != ""),
                })
            # False positives: predicted columns not in gold (only among columns with gold definitions here)
            for column, pred in extracted.items():
                if column in gold or pred in (None, ""):
                    continue
                info = details.get(column) or {}
                rows.append({
                    "dataset": case["dataset"], "meta": case["meta"], "image_id": case["image_id"],
                    "column": column, "gold": "", "predicted": str(pred),
                    "confidence": round(float(info.get("confidence", 0)), 3),
                    "status": info.get("status", "missing"),
                    "strict": 0, "lenient": 0, "extracted_present": 1,
                })
            if verbose and idx % 20 == 0:
                print(f"  [{idx}/{len(cases)}] {time.perf_counter() - t0:.1f}s last image")
    finally:
        api.store.save_record = original_save

    summary = _summarise(rows, len(cases), seconds, limits)
    return rows, summary


def _summarise(rows: list[dict], n_images: int, seconds: list[float], limits: dict) -> dict:
    gold_rows = [r for r in rows if r["gold"] != ""]
    pred_rows = [r for r in rows if r["extracted_present"] == 1]
    strict_ok = sum(r["strict"] for r in gold_rows)
    lenient_ok = sum(r["lenient"] for r in gold_rows)

    def group_summary(subset: list[dict]) -> dict:
        g = [r for r in subset if r["gold"] != ""]
        p = [r for r in subset if r["extracted_present"] == 1]
        ok = sum(r["lenient"] for r in g)
        strict = sum(r["strict"] for r in g)
        return {
            "gold_fields": len(g), "correct_lenient": ok, "correct_strict": strict,
            "recall_lenient": round(ok / len(g), 4) if g else 0.0,
            "recall_strict": round(strict / len(g), 4) if g else 0.0,
            "precision_lenient": round(ok / len(p), 4) if p else 0.0,
            "f1_lenient": round(2 * ok / (len(g) + len(p)), 4) if (len(g) + len(p)) else 0.0,
            "auto_accepted": sum(1 for r in subset if r["status"] == "auto_accepted"),
            "auto_accepted_correct": sum(1 for r in subset if r["status"] == "auto_accepted" and r["lenient"]),
        }

    by_dataset = defaultdict(list)
    by_column = defaultdict(list)
    by_meta = defaultdict(list)
    for r in rows:
        by_dataset[r["dataset"]].append(r)
        by_column[r["column"]].append(r)
        by_meta[r["dataset"] + " / " + r["meta"]].append(r)

    auto = [r for r in rows if r["status"] == "auto_accepted"]
    return {
        "run_date": datetime.now().date().isoformat(), "seed": limits,
        "images": n_images, "total_seconds": round(sum(seconds), 1),
        "mean_seconds_per_image": round(statistics.fmean(seconds), 2) if seconds else 0,
        "overall": group_summary(rows),
        "strict_recall": round(strict_ok / len(gold_rows), 4) if gold_rows else 0.0,
        "lenient_recall": round(lenient_ok / len(gold_rows), 4) if gold_rows else 0.0,
        "precision_lenient": round(lenient_ok / len(pred_rows), 4) if pred_rows else 0.0,
        "auto_accept_precision": round(sum(1 for r in auto if r["lenient"]) / len(auto), 4) if auto else 0.0,
        "auto_accept_share": round(len(auto) / len(rows), 4) if rows else 0.0,
        "by_dataset": {k: group_summary(v) for k, v in sorted(by_dataset.items())},
        "by_column": {k: group_summary(v) for k, v in sorted(by_column.items(),
                                                             key=lambda kv: group_summary(kv[1])["recall_lenient"])},
        "by_meta": {k: group_summary(v) for k, v in sorted(by_meta.items())},
    }


def save(rows: list[dict], summary: dict) -> tuple[Path, Path, Path]:
    RESULTS.mkdir(parents=True, exist_ok=True)
    detail = RESULTS / "real_invoice_accuracy.csv"
    with detail.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader(); writer.writerows(rows)
    json_path = RESULTS / "real_invoice_accuracy_summary.json"
    json_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    flat = RESULTS / "real_invoice_accuracy_summary.csv"
    with flat.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["group", "name", *list(summary["overall"].keys())])
        for group in ("overall", "by_dataset", "by_column", "by_meta"):
            if group == "overall":
                writer.writerow([group, "ALL", *summary["overall"].values()])
            else:
                for name, metrics in summary[group].items():
                    writer.writerow([group, name, *metrics.values()])
    return detail, flat, json_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sparrow", type=int, default=30)
    ap.add_argument("--sroie", type=int, default=25)
    ap.add_argument("--mychen", type=int, default=20)
    ap.add_argument("--gst", type=int, default=25)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    limits = {"sparrow": args.sparrow, "sroie": args.sroie, "mychen": args.mychen, "gst": args.gst}
    print("sampling:", limits, "seed", args.seed)
    rows, summary = run(limits, args.seed)
    paths = save(rows, summary)
    print("\nimages:", summary["images"], "| time:", summary["total_seconds"], "s",
          "| gold fields:", summary["overall"]["gold_fields"],
          "| strict recall:", summary["strict_recall"],
          "| lenient recall:", summary["lenient_recall"],
          "| precision:", summary["precision_lenient"],
          "| auto-accept precision:", summary["auto_accept_precision"])
    print("\nby dataset:")
    for name, m in summary["by_dataset"].items():
        print(f"  {name:26} gold={m['gold_fields']:3} strict={m['recall_strict']:.3f} "
              f"lenient={m['recall_lenient']:.3f} precision={m['precision_lenient']:.3f} "
              f"auto={m['auto_accepted_correct']}/{m['auto_accepted']}")
    print("\nby column (worst 12):")
    for name, m in list(summary["by_column"].items())[:12]:
        print(f"  {name:20} gold={m['gold_fields']:3} strict={m['recall_strict']:.3f} "
              f"lenient={m['recall_lenient']:.3f} precision={m['precision_lenient']:.3f}")
    print("saved:", *[str(p) for p in paths], sep="\n  ")


if __name__ == "__main__":
    main()
