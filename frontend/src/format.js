// WHY: one place for label, money, date and status formatting so every page reads identically.

const SPECIAL_WORDS = {
  no: 'No.', gstin: 'GSTIN', cgst: 'CGST', sgst: 'SGST', igst: 'IGST', hsn: 'HSN',
  sac: 'SAC', gst: 'GST', vat: 'VAT', iban: 'IBAN', uom: 'UOM',
}

export function prettyColumn(key) {
  if (!key) return '—'
  return key.split('_').map(word =>
    SPECIAL_WORDS[word] || word.charAt(0).toUpperCase() + word.slice(1)
  ).join(' ')
}

export function money(value, fallback = '—') {
  if (value === null || value === undefined || value === '') return fallback
  const raw = String(value).replace(/[₹,\s]/g, '')
  const num = Number(raw)
  if (!raw || Number.isNaN(num)) return String(value)
  return new Intl.NumberFormat('en-IN', {
    style: 'currency', currency: 'INR', maximumFractionDigits: 2,
  }).format(num)
}

export function statusLabel(status) {
  return {
    auto_accepted: { text: 'Accepted', icon: 'check', cls: 'accepted' },
    needs_review: { text: 'Needs review', icon: 'alert', cls: 'review' },
    unmapped: { text: 'Unmapped', icon: 'x', cls: 'unmapped' },
    confirmed: { text: 'Confirmed', icon: 'check', cls: 'accepted' },
    extracted: { text: 'In review', icon: 'clock', cls: 'review' },
  }[status] || { text: status || '—', icon: 'file', cls: 'review' }
}

// Short, human-readable chips for the matcher's method string (e.g. "fuzzy+semantic+prior+trained_ml").
export function methodTags(method) {
  if (!method) return []
  const names = {
    fuzzy: 'Fuzzy', semantic: 'RAG', prior: 'Prior', trained_ml: 'ML',
    layout_hint: 'Layout', '(duplicate)': 'Dup',
  }
  return [...new Set(String(method).split('+').map(part => names[part] || part)
    .filter(Boolean))].slice(0, 3)
}

export function shortDate(iso) {
  if (!iso) return '—'
  return String(iso).slice(0, 10)
}

export function monthLabel(ym) {
  if (!ym || ym === 'unknown') return 'Unknown'
  const [year, month] = String(ym).split('-').map(Number)
  if (!year || !month) return String(ym)
  return new Date(year, month - 1, 1).toLocaleString('en', { month: 'short', year: '2-digit' })
}

export function fileSize(bytes) {
  if (!bytes && bytes !== 0) return ''
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return Math.round(bytes / 1024) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}
