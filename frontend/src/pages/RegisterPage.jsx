// WHY: the 30-column spreadsheet register - one invoice per row, each value in its canonical column.
import React, { useState } from 'react'
import Icon from '../icons'
import { prettyColumn, shortDate, statusLabel } from '../format'

const TABS = [
  { key: 'all', label: 'All' },
  { key: 'confirmed', label: 'Confirmed' },
  { key: 'extracted', label: 'In review' },
]

export default function RegisterPage({ register, onOpenRecord, onNavigate }) {
  const [query, setQuery] = useState('')
  const [tab, setTab] = useState('all')
  const columns = register?.columns || []
  const rows = register?.rows || []
  const q = query.trim().toLowerCase()
  const counts = {
    all: rows.length,
    confirmed: rows.filter(r => r.status === 'confirmed').length,
    extracted: rows.filter(r => r.status !== 'confirmed').length,
  }
  const visible = rows.filter(r => {
    if (tab !== 'all' && r.status !== tab) return false
    if (!q) return true
    return [r.vendor, r.cells?.invoice_no, r.cells?.invoice_date, r.cells?.grand_total]
      .some(v => String(v || '').toLowerCase().includes(q))
  })

  function exportCsv() {
    const head = ['Invoice ID', 'Vendor', 'Status', 'Created', ...columns]
    const lines = [head, ...visible.map(r => [
      r.id, r.vendor, r.status, r.created_at,
      ...columns.map(c => r.cells?.[c] || ''),
    ])]
    const csv = lines.map(row => row.map(v =>
      '"' + String(v ?? '').replaceAll('"', '""') + '"').join(','))
      .join('\r\n')
    const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }))
    const link = document.createElement('a')
    link.href = url
    link.download = `invoicelens_register_${new Date().toISOString().slice(0, 10)}.csv`
    link.click()
    URL.revokeObjectURL(url)
  }

  return (
    <section className="card register-card">
      <div className="card-head">
        <div>
          <h3>30-column register <span className="count-pill">{rows.length}</span></h3>
          <p className="muted">Every invoice is a row; each extracted value sits in its matching register column.
            Auto-accepted fields land automatically; In review rows need your confirmation.</p>
        </div>
        <div className="btn-row">
          <button className="btn light" onClick={exportCsv} disabled={visible.length === 0}>
            <Icon name="folder" size={15} /> Export CSV
          </button>
        </div>
      </div>

      {rows.length > 0 && (
        <div className="toolbar">
          <div className="search-box">
            <Icon name="search" size={16} />
            <input value={query} onChange={e => setQuery(e.target.value)}
                   placeholder="Search vendor, bill no, date or total…" aria-label="Search register" />
            {query && <button className="icon-btn" onClick={() => setQuery('')} aria-label="Clear search"><Icon name="x" size={14} /></button>}
          </div>
          <div className="segmented">
            {TABS.map(t => (
              <button key={t.key} className={tab === t.key ? 'active' : ''} onClick={() => setTab(t.key)}>
                {t.label} <span>{counts[t.key]}</span>
              </button>
            ))}
          </div>
        </div>
      )}

      {rows.length === 0 ? (
        <div className="empty-state">
          <div className="empty-icon"><Icon name="layers" size={30} /></div>
          <strong>No rows in the register yet</strong>
          <p className="muted">Upload and confirm an invoice to populate its columns.</p>
          <button className="btn primary" onClick={() => onNavigate('upload')}><Icon name="upload" size={16} /> Upload invoice</button>
        </div>
      ) : visible.length === 0 ? (
        <div className="empty-state">
          <div className="empty-icon"><Icon name="search" size={28} /></div>
          <strong>No matching rows</strong>
          <p className="muted">Try a different search term or status filter.</p>
        </div>
      ) : (
        <div className="register-scroll" role="region" aria-label="30-column invoice register" tabIndex={0}>
          <table className="register-table">
            <thead><tr>
              <th className="sticky-col col-vendor">Vendor</th>
              <th className="sticky-col col-bill">Bill no</th>
              <th className="sticky-col col-status">Status</th>
              {columns.map(c => <th key={c} title={c}>{prettyColumn(c)}</th>)}
              <th className="col-action">Open</th>
            </tr></thead>
            <tbody>
              {visible.map(r => {
                const st = statusLabel(r.status)
                return (
                  <tr key={r.id}>
                    <td className="sticky-col col-vendor"><strong>{r.vendor || 'unknown'}</strong><small className="muted">{shortDate(r.created_at)}</small></td>
                    <td className="sticky-col col-bill">{r.cells?.invoice_no || '—'}</td>
                    <td className="sticky-col col-status"><span className={'pill ' + st.cls}><Icon name={st.icon} size={11} /> {st.text}</span></td>
                    {columns.map(c => (
                      <td key={c} className={r.cells?.[c] ? 'filled' : 'blank'} title={r.cells?.[c] || ''}>
                        {r.cells?.[c] || '·'}
                      </td>
                    ))}
                    <td className="col-action"><button className="btn tiny light" onClick={() => onOpenRecord({ id: r.id, vendor: r.vendor, status: r.status, created_at: r.created_at, fields: Object.fromEntries(columns.map(c => [c, r.cells[c]]).filter(([, v]) => v)) })}>Open</button></td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}
    </section>
  )
}
