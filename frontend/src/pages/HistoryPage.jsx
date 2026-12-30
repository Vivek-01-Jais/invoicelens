// WHY: searchable, filterable list of saved invoices with open/delete actions.
import React, { useState } from 'react'
import Icon from '../icons'
import { money, shortDate, statusLabel } from '../format'

const TABS = [
  { key: 'all', label: 'All' },
  { key: 'confirmed', label: 'Confirmed' },
  { key: 'extracted', label: 'In review' },
]

export default function HistoryPage({ records, onOpenRecord, onDelete, onNavigate }) {
  const [query, setQuery] = useState('')
  const [tab, setTab] = useState('all')
  const q = query.trim().toLowerCase()
  const counts = {
    all: records.length,
    confirmed: records.filter(r => r.status === 'confirmed').length,
    extracted: records.filter(r => r.status !== 'confirmed').length,
  }
  const rows = records.filter(r => {
    if (tab !== 'all' && r.status !== tab) return false
    if (!q) return true
    const f = r.fields || {}
    return [r.vendor, f.invoice_no, f.invoice_date, f.grand_total, f.supplier_name]
      .some(v => String(v || '').toLowerCase().includes(q))
  })

  return (
    <section className="card">
      <div className="card-head">
        <div><h3>Invoice history <span className="count-pill">{records.length}</span></h3>
          <p className="muted">Click any invoice to reopen its extracted fields</p></div>
        {records.length > 0 && <span className="chip soft"><Icon name="check" size={13} /> {counts.confirmed} confirmed</span>}
      </div>

      {records.length > 0 && (
        <div className="toolbar">
          <div className="search-box">
            <Icon name="search" size={16} />
            <input value={query} onChange={e => setQuery(e.target.value)}
                   placeholder="Search vendor, bill no, date or total…" aria-label="Search invoices" />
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

      {records.length === 0 ? (
        <div className="empty-state">
          <div className="empty-icon"><Icon name="file" size={30} /></div>
          <strong>No invoices yet</strong>
          <p className="muted">Upload a photo or try a sample invoice to see it here.</p>
          <button className="btn primary" onClick={() => onNavigate('upload')}><Icon name="upload" size={16} /> Upload invoice</button>
        </div>
      ) : rows.length === 0 ? (
        <div className="empty-state">
          <div className="empty-icon"><Icon name="search" size={28} /></div>
          <strong>No matching invoices</strong>
          <p className="muted">Try a different search term or status filter.</p>
        </div>
      ) : (
        <div className="table-wrap">
          <table className="history-table">
            <thead><tr><th>Vendor</th><th>Bill no</th><th>Date</th><th className="num">Total</th><th>Status</th><th>Saved</th><th className="num">Actions</th></tr></thead>
            <tbody>
              {rows.map(r => {
                const st = statusLabel(r.status)
                return (
                  <tr key={r.id} className="click-row" onClick={() => onOpenRecord(r)}>
                    <td><div className="vendor-cell"><span className="avatar small">{String(r.vendor || '?').charAt(0).toUpperCase()}</span><strong>{r.vendor || 'unknown'}</strong></div></td>
                    <td>{r.fields?.invoice_no || '—'}</td>
                    <td>{r.fields?.invoice_date || '—'}</td>
                    <td className="num strong-num">{money(r.fields?.grand_total, '—')}</td>
                    <td><span className={'pill ' + st.cls}><Icon name={st.icon} size={12} /> {st.text}</span></td>
                    <td className="muted">{shortDate(r.created_at)}</td>
                    <td className="num">
                      <div className="row-actions">
                        <button className="btn tiny light" onClick={e => { e.stopPropagation(); onOpenRecord(r) }} title="Open review"><Icon name="eye" size={14} /> Open</button>
                        <button className="icon-btn danger" title="Delete invoice" aria-label={'Delete invoice ' + (r.fields?.invoice_no || r.id)}
                                onClick={e => {
                                  e.stopPropagation()
                                  if (window.confirm('Delete this invoice? This cannot be undone.')) onDelete(r.id)
                                }}><Icon name="trash" size={15} /></button>
                      </div>
                    </td>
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
