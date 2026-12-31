# TEMP: sync all deliverables to final post-receipt-path harness numbers.
from pathlib import Path
import nbformat
from nbclient import NotebookClient
from pptx import Presentation
from docx import Document

ROOT = Path(r"D:\DataScience-Project")
NB_DIR = ROOT / "notebooks"
NB = NB_DIR / "real_invoice_accuracy.ipynb"
PPT = ROOT / "InvoiceLens_Presentation.pptx"
DOC = ROOT / "docs" / "InvoiceLens_Report.docx"

# ---- Notebook ----
nb = nbformat.read(NB, as_version=4)
REPL = {
    "**17.5% strict / 18.5% lenient**": "**18.0% strict / 19.3% lenient**",
    "**17.5% strict / 18.5% lenient\nrecall, 0.3444 precision**":
        "**18.0% strict / 19.3% lenient\nrecall, 0.3363 precision**",
    "**26.8% recall but\n52.8% precision**": "**26.8% recall but\n52.8% precision**",
    "**28 of 30 auto-accepted fields were right (93%)**": "**28 of 30 auto-accepted fields were right (93%)**",
    "Unlabelled receipts (~5–8%)": "Unlabelled receipts (~5–14% after first receipt entity path)",
    "`clean` (24.5%) and `scan` (21.8%) beat `photo` (10.9%)":
        "`clean` (24.5%) and `scan` (21.8%) beat `photo` (10.9%)",
}
n = 0
for c in nb.cells:
    if c.cell_type == "markdown":
        for a, b in REPL.items():
            if a in c.source:
                c.source = c.source.replace(a, b); n += 1
NotebookClient(nb, timeout=900, kernel_name="python3",
               resources={"metadata": {"path": str(NB_DIR)}}).execute()
nbformat.write(nb, NB)
print("notebook replacements:", n, "charts:",
      sum(1 for c in nb.cells for o in c.get("outputs", []) if "image/png" in o.get("data", {})),
      "errors:", sum(1 for c in nb.cells for o in c.get("outputs", []) if o.get("output_type") == "error"))

# ---- PPTX ----
prs = Presentation(PPT)
repl_ppt = {
    "Strict recall 0.1747 | Lenient recall 0.1849 | Precision 0.3444":
        "Strict recall 0.1798 | Lenient recall 0.1926 | Precision 0.3363",
    "8.0%": "14.0%",
    "9.5%": "14.0%",
    "0.080": "0.140",
    "0.095": "0.140",
    "Unlabelled receipts (~5-8%)": "Unlabelled receipts (~5-14% after receipt path)",
    "targets SROIE/mychen76 from 5-8% toward 60%+":
        "first receipt entity path shipped (SROIE recall 8%->14%); full model still needed",
    "full-pipeline recall 18.5%": "full-pipeline recall 19.3%",
}
cnt = 0
for slide in prs.slides:
    for sh in slide.shapes:
        if sh.has_text_frame:
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    for a, b in repl_ppt.items():
                        if a in r.text:
                            r.text = r.text.replace(a, b); cnt += 1
        if sh.has_table:
            for row in sh.table.rows:
                for cell in row.cells:
                    for p in cell.text_frame.paragraphs:
                        for r in p.runs:
                            for a, b in repl_ppt.items():
                                if a in r.text:
                                    r.text = r.text.replace(a, b); cnt += 1
prs.save(PPT)
print("pptx replacements:", cnt)

# ---- DOCX ----
doc = Document(DOC)
repl_doc = {
    "0.1747": "0.1798", "0.1849": "0.1926", "0.3444": "0.3363",
    "0.030": "0.070", "0.095": "0.140", "0.046": "0.046",
    "0.080": "0.140", "0.105": "0.080",
    "0.1849 recall": "0.1926 recall",
    "full-pipeline recall 18.5%": "full-pipeline recall 19.3%",
}
d = 0
for p in doc.paragraphs:
    for r in p.runs:
        for a, b in repl_doc.items():
            if a in r.text:
                r.text = r.text.replace(a, b); d += 1
for t in doc.tables:
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                for r in p.runs:
                    for a, b in repl_doc.items():
                        if a in r.text:
                            r.text = r.text.replace(a, b); d += 1
# Update section 4 item 1 wording
for t in doc.tables:
    for row in t.rows:
        for cell in row.cells:
            if "Receipt/template-free entity path" in cell.text:
                for p in cell.paragraphs:
                    for r in p.runs:
                        if "Receipt/template-free" in r.text:
                            r.text = "Receipt entity path (v1 shipped) + full template-free model (top line = store, date regex, last total, column-aligned items)"
            if "Lifts unlabelled receipts" in cell.text:
                for p in cell.paragraphs:
                    for r in p.runs:
                        if "Lifts unlabelled" in r.text:
                            r.text = "SROIE recall 8.0% -> 14.0% from first receipt path; full model targets ~60%+"
doc.save(DOC)
print("docx replacements:", d)
