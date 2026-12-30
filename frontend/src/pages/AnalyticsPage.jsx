// WHY: spend insights from confirmed invoices — KPIs, vendor bars, monthly trend and top bills.
import React from 'react'
import Icon from '../icons'
import { money, monthLabel, shortDate } from '../format'

export default function AnalyticsPage({ analytics, onNavigate }) {
  const a = analytics || {}
  const totals = Object.entries(a.vendor_totals || {}).sort((x, y) => y[1] - x[1])
  const spend = a.total_spend || 0
  const maxVendor = Math.max(1, ...totals.map(([, v]) => v))
  const monthly = Object.entries(a.monthly || {})
  const maxMonth = Math.max(1, ...monthly.map(([, v]) => v))
  const total = a.invoices || 0
  const confirmed = a.confirmed || 0
  const pct = total ? Math.round(confirmed / total * 100) : 0
  const top = a.top_invoices || []

  if (total === 0) {
    return (
      <section className="card">
        <div className="empty-state">
          <div className="empty-icon"><Icon name="chart" size={30} /></div>
          <strong>No spend data yet</strong>
          <p className="muted">Upload and confirm an invoice to build your vendor spend analytics.</p>
          <button className="btn primary" onClick={() => onNavigate('upload')}><Icon name="upload" size={16} /> Upload invoice</button>
        </div>
      </section>
    )
  }

  return (
    <div className="analytics">
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-top"><span className="stat-icon green"><Icon name="chart" size={19} /></span></div>
          <span className="stat-label">Confirmed spend</span>
          <strong>{money(spend)}</strong>
          <small>confirmed invoices only</small>
        </div>
        <div className="stat-card">
          <div className="stat-top"><span className="stat-icon amber"><Icon name="layers" size={19} /></span></div>
          <span className="stat-label">Average invoice</span>
          <strong>{money(a.avg_invoice || 0)}</strong>
          <small>per confirmed invoice</small>
        </div>
        <div className="stat-card">
          <div className="stat-top"><span className="stat-icon indigo"><Icon name="check" size={19} /></span><span className="stat-trend">{pct}% done</span></div>
          <span className="stat-label">Confirmed invoices</span>
          <strong>{confirmed} <small className="inline-of">/ {total}</small></strong>
          <small>{total - confirmed} still in review</small>
        </div>
        <div className="stat-card">
          <div className="stat-top"><span className="stat-icon violet"><Icon name="folder" size={19} /></span></div>
          <span className="stat-label">Active vendors</span>
          <strong>{totals.length}</strong>
          <small>{a.vendor_templates ?? 0} learned templates</small>
        </div>
      </div>

      <div className="analytics-grid">
        <section className="card">
          <div className="card-head"><div><h3>Spend by vendor</h3><p className="muted">Share of confirmed spend</p></div></div>
          {totals.length === 0 ? (
            <div className="mini-empty">No confirmed invoice has a numeric total yet.</div>
          ) : (
            <div className="bars">
              {totals.map(([name, value]) => (
                <div className="bar-row" key={name}>
                  <div className="bar-meta">
                    <span title={name}>{name}</span>
                    <span className="bar-nums"><strong>{money(value)}</strong><small>{spend ? Math.round(value / spend * 100) : 0}%</small></span>
                  </div>
                  <div className="bar-track"><i style={{ width: (value / maxVendor * 100) + '%' }} /></div>
                </div>
              ))}
            </div>
          )}
        </section>

        <section className="card">
          <div className="card-head"><div><h3>Review progress</h3><p className="muted">Confirmed vs in review</p></div></div>
          <div className="donut-wrap">
            <div className="donut" style={{ '--pct': pct }}>
              <div className="donut-inner"><strong>{pct}%</strong><small>confirmed</small></div>
            </div>
            <div className="donut-legend">
              <div><i className="dot indigo" /> Confirmed <strong>{confirmed}</strong></div>
              <div><i className="dot slate" /> In review <strong>{total - confirmed}</strong></div>
            </div>
          </div>
        </section>

        <section className="card">
          <div className="card-head"><div><h3>Monthly spend</h3><p className="muted">Confirmed totals by month</p></div></div>
          {monthly.length === 0 ? (
            <div className="mini-empty">Nothing to chart yet.</div>
          ) : (
            <div className="month-chart">
              {monthly.map(([ym, value]) => (
                <div className="month-col" key={ym} title={monthLabel(ym) + ': ' + money(value)}>
                  <span className="month-val">{money(value, '')}</span>
                  <div className="month-track"><i style={{ height: Math.max(6, value / maxMonth * 100) + '%' }} /></div>
                  <span className="month-label">{monthLabel(ym)}</span>
                </div>
              ))}
            </div>
          )}
        </section>

        <section className="card">
          <div className="card-head"><div><h3>Largest confirmed invoices</h3><p className="muted">Top 5 by total</p></div></div>
          {top.length === 0 ? (
            <div className="mini-empty">Confirm an invoice with a numeric total to see it here.</div>
          ) : (
            <div className="top-list">
              {top.map((r, i) => (
                <div className="top-row" key={r.id || i}>
                  <span className="rank">{i + 1}</span>
                  <div className="top-main"><strong>{r.vendor}</strong><small>{r.invoice_no || 'No bill no'} · {shortDate(r.invoice_date)}</small></div>
                  <strong>{money(r.grand_total)}</strong>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  )
}
