# WHAT: shared data contracts. WHY: API and pipeline agree on the same shapes.
# FROM WHERE: pydantic models; Python 3.10+ union syntax.
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class Word(BaseModel):
    """One OCR word with its position on the invoice."""
    text: str
    x: float
    y: float
    w: float
    h: float
    conf: float


class KeyValue(BaseModel):
    """A detected key and its value, e.g. ('Bill No', 'INV-45')."""
    key: str
    value: str
    x: float = 0.0
    y: float = 0.0
    conf: float = 0.0
    hint: Optional[str] = None      # layout guess, e.g. header name -> supplier_name
    hint_conf: float = 0.0          # confidence of that guess (never auto-accepted)


class FieldResult(BaseModel):
    """One mapped field in the 30-column master schema."""
    canonical: Optional[str] = None
    raw_key: str
    raw_value: str
    confidence: float = 0.0
    status: str = "unmapped"        # auto_accepted | needs_review | unmapped
    method: str = ""                # fuzzy / semantic / vendor_prior


class InvoiceRecord(BaseModel):
    """A complete digitised invoice."""
    id: str
    vendor: str = "unknown"
    fields: dict = Field(default_factory=dict)
    warnings: list = Field(default_factory=list)
    raw_text: str = ""
    field_details: list = Field(default_factory=list)  # per-field confidence/status kept for History
    status: str = "extracted"       # extracted | confirmed
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
