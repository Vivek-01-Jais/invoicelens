// WHY: landing overview that shows pipeline health, spend and recent work in one screen.
import React from 'react'
import Icon from '../icons'
import { money, shortDate, statusLabel } from '../format'

const STEPS = [
  { icon: 'scan', title: 'Capture', text: 'Drop a photo, use the camera, or try a sample invoice.' },
  { icon: 'brain', title: 'Understand', text: 'OCR + layout + trained ML map any label to 30 columns.' },
  { icon: 'check', title: 'Confirm & learn', text: 'Fix low-confidence fields; confirmed invoices teach a vendor template.' },
]

export default function Dashboard({ records, analytics, onNavigate, onOpenRecord, onSample }) {
  const a = analytics || {}
  const total = a.invoices ?? records.length
  const confirmed = a.confirmed ?? 0
  const spend = a.total_spend ?? 0
  const avg = a.avg_invoice ?? 0
  const templates = a.vendor_templates ?? 0
  const vendorTotals = Object.entries(a.vendor_totals || {}).sort((x, y) => y[1] - x[1])
  const maxVendor = Math.max(1, ...vendorTotals.map(([, v]) => v))
  const topVendors = vendorTotals.slice(0, 4)
  const recent = records.slice(0, 5)
  const pctConfirmed = total ? Math.round(confirmed / total * 100) : 0

  return (
    <div className="dashboard">
      {total === 0 ? (
        <section className="onboarding">
          <div className="onboarding-art"><Icon name="scan" size={44} /></div>
          <span className="eyebrow">GET STARTED</span>
          <h2>Turn any invoice photo into clean, structured data</h2>
          <p className="muted">No fixed template, no manual typing. InvoiceLens reads any vendor's
            layout in English or Hindi, maps fields to a standard 30-column register, and asks you
            only about the uncertain ones.</p>
          <div className="onboarding-steps">
            {STEPS.map((s, i) => (
              <div className="step" key={s.title}>
                <div className="step-num">{i + 1}</div>
                <div className="step-icon"><Icon name={s.icon} size={20} /></div>
                <strong>{s.title}</strong>
                <span className="muted">{s.text}</span>
              </div>
            ))}
          </div>
          <div className="hero-actions">
            <button className="btn primary" onClick={() => onNavigate('upload')}>
              <Icon name="upload" size={17} /> Upload an invoice <Icon name="arrow" size={16} />
            </button>
            <button className="btn light" onClick={onSample}>
              <Icon name="sparkles" size={17} /> Try a sample invoice
            </button>
          </div>
        </section>
      ) : (
        <>
          <section className="hero">
            <div className="hero-copy">
              <span className="eyebrow">OVERVIEW</span>
              <h2>Your invoices, structured and under control</h2>
              <p>Every confirmed invoice improves the next one. Spend figures below count
                confirmed invoices only.</p>
              <div className="hero-actions">
                <button className="btn white" onClick={() => onNavigate('upload')}>
                  <Icon name="upload" size={17} /> New invoice <Icon name="arrow" size={16} />
                </button>
                <button className="btn glass" onClick={onSample}>
                  <Icon name="sparkles" size={17} /> Try sample
                </button>
              </div>
            </div>
            <div className="hero-metric">
              <span>Contracted spend</span>
              <strong>{money(spend)}</strong>
              <small>{confirmed} confirmed · {templates} vendor template{templates === 1 ? '' : 's'}</small>
            </div>
          </section>

          <section className="stats-grid">
            <div className="stat-card">
              <div className="stat-top"><span className="stat-icon indigo"><Icon name="file" size={19} /></span><span className="stat-trend">{pctConfirmed}% confirmed</span></div>
              <span className="stat-label">Invoices processed</span>
              <strong>{total}</strong>
              <small>{confirmed} confirmed · {total - confirmed} in review</small>
            </div>
            <div className="stat-card">
              <div className="stat-top"><span className="stat-icon green"><Icon name="chart" size={19} /></span></div>
              <span className="stat-label">Confirmed spend</span>
              <strong>{money(spend)}</strong>
              <small>from {confirmed} confirmed invoice{confirmed === 1 ? '' : 's'}</small>
            </div>
            <div className="stat-card">
              <div className="stat-top"><span className="stat-icon amber"><Icon name="layers" size={19} /></span></div>
              <span className="stat-label">Average invoice</span>
              <strong>{money(avg)}</strong>
              <small>confirmed invoices with a total</small>
            </div>
            <div className="stat-card">
              <div className="stat-top"><span className="stat-icon violet"><Icon name="brain" size={19} /></span></div>
              <span className="stat-label">Vendor templates</span>
              <strong>{templates}</strong>
              <small>learned from your confirmations</small>
            </div>
          </section>

          <div className="dash-grid">
            <section className="card">
              <div className="card-head">
                <div><h3>Recent invoices</h3><p className="muted">Click a row to reopen the review screen</p></div>
                <button className="link-btn" onClick={() => onNavigate('history')}>View all <Icon name="arrow" size={14} /></button>
              </div>
              <div className="recent-list">
                {recent.map(r => {
                  const st = statusLabel(r.status)
                  return (
                    <button className="recent-row" key={r.id} onClick={() => onOpenRecord(r)}>
                      <span className="avatar">{String(r.vendor || '?').charAt(0).toUpperCase()}</span>
                      <span className="recent-main">
                        <strong>{r.vendor || 'unknown'}</strong>
                        <small>{r.fields?.invoice_no || 'No bill no'} · {shortDate(r.created_at)}</small>
                      </span>
                      <span className="recent-amount">{money(r.fields?.grand_total, '—')}</span>
                      <span className={'pill ' + st.cls}><Icon name={st.icon} size={12} /> {st.text}</span>
                    </button>
                  )
                })}
              </div>
            </section>

            <div className="dash-side">
              <section className="card">
                <div className="card-head"><div><h3>Spend by vendor</h3><p className="muted">Top confirmed vendors</p></div></div>
                {topVendors.length === 0 ? (
                  <div className="mini-empty">Confirm an invoice with a total to see spend here.</div>
                ) : (
                  <div className="bars">
                    {topVendors.map(([name, value]) => (
                      <div className="bar-row" key={name}>
                        <div className="bar-meta"><span title={name}>{name}</span><strong>{money(value)}</strong></div>
                        <div className="bar-track"><i style={{ width: (value / maxVendor * 100) + '%' }} /></div>
                      </div>
                    ))}
                  </div>
                )}
              </section>

              <section className="card">
                <div className="card-head"><div><h3>Review progress</h3><p className="muted">Confirmation status</p></div></div>
                <div className="donut-wrap">
                  <div className="donut" style={{ '--pct': pctConfirmed }}>
                    <div className="donut-inner"><strong>{pctConfirmed}%</strong><small>confirmed</small></div>
                  </div>
                  <div className="donut-legend">
                    <div><i className="dot indigo" /> Confirmed <strong>{confirmed}</strong></div>
                    <div><i className="dot slate" /> In review <strong>{total - confirmed}</strong></div>
                  </div>
                </div>
              </section>
            </div>
          </div>

          <section className="pipeline-strip">
            {[
              { icon: 'scan', name: 'OCR', text: 'Tesseract 5.4 LSTM · eng+hin' },
              { icon: 'layers', name: 'Layout', text: 'Key–value pairs + position hints' },
              { icon: 'brain', name: 'Matcher', text: 'Fuzzy + trained ML + RAG prior' },
              { icon: 'check', name: 'Review', text: 'Human check → vendor template' },
            ].map((s, i) => (
              <div className="pipeline-step" key={s.name}>
                <span className="step-icon"><Icon name={s.icon} size={18} /></span>
                <div><strong>{s.name}</strong><small>{s.text}</small></div>
                {i < 3 && <Icon name="arrow" size={15} className="step-arrow" />}
              </div>
            ))}
          </section>
        </>
      )}
    </div>
  )
}
