// WHY: the core review screen — image beside editable, confidence-scored field mapping.
import React, { useState } from 'react'
import Icon from '../icons'
import { methodTags, prettyColumn, shortDate, statusLabel } from '../format'

const FILTERS = [
  { key: 'all', label: 'All' },
  { key: 'needs_review', label: 'Needs review' },
  { key: 'auto_accepted', label: 'Accepted' },
  { key: 'unmapped', label: 'Unmapped' },
]

export default function ReviewWorkspace({
  data, imageUrl, edits, assignments, columns, busy,
  onEdit, onAssign, onConfirm, onNew,
}) {
  const [filter, setFilter] = useState('all')
  const details = data.field_details || []
  const counts = {
    all: details.length,
    needs_review: details.filter(d => d.status === 'needs_review').length,
    auto_accepted: details.filter(d => d.status === 'auto_accepted').length,
    unmapped: details.filter(d => d.status === 'unmapped').length,
  }
  const visible = details.filter(d => filter === 'all' || d.status === filter)
  const editCount = Object.keys(edits).length
  const needsCheck = counts.needs_review + counts.unmapped
  const isConfirmed = data.status === 'confirmed'

  return (
    <div className="workspace">
      <div className="workspace-left">
        <section className="card image-card">
          <div className="card-head">
            <div><h3>Invoice preview</h3><p className="muted">{data.vendor || 'unknown vendor'} · {shortDate(data.created_at)}</p></div>
            {imageUrl && <a className="icon-link" href={imageUrl} target="_blank" rel="noreferrer" title="Open full size"><Icon name="external" size={16} /></a>}
          </div>
          {imageUrl ? (
            <div className="image-frame"><img src={imageUrl} alt="uploaded invoice" /></div>
          ) : (
            <div className="no-image">
              <Icon name="file" size={34} />
              <strong>Original image not stored</strong>
              <span className="muted">This record was reopened from history — the OCR text is available below.</span>
            </div>
          )}
          {data.warnings && data.warnings.length > 0 && (
            <div className="warnings">
              <div className="warn-title"><Icon name="alert" size={15} /> Checks</div>
              <ul>{data.warnings.map((w, i) => <li key={i}>{w}</li>)}</ul>
            </div>
          )}
          {needsCheck > details.length / 2 && details.length > 0 && (
            <div className="warnings danger">
              <div className="warn-title"><Icon name="alert" size={15} /> Low confidence detected</div>
              <p className="muted">This may not be a clear invoice photo. Try a sharper image with even lighting.</p>
            </div>
          )}
          {data.raw_text && (
            <details className="raw-text">
              <summary><Icon name="chevron" size={14} /> View raw OCR text</summary>
              <pre>{data.raw_text}</pre>
            </details>
          )}
        </section>
      </div>

      <section className="card fields-card">
        <div className="card-head">
          <div><h3>Detected fields <span className="count-pill">{details.length}</span></h3><p className="muted">Edit any value, or assign a column to an unmapped label</p></div>
          <span className={'pill ' + statusLabel(data.status).cls}>
            <Icon name={statusLabel(data.status).icon} size={12} /> {statusLabel(data.status).text}
          </span>
        </div>

        <div className="filter-row">
          {FILTERS.map(f => (
            <button key={f.key} className={'filter-chip' + (filter === f.key ? ' active' : '')}
                    onClick={() => setFilter(f.key)}>
              {f.label} <span>{counts[f.key]}</span>
            </button>
          ))}
        </div>

        <div className="table-wrap">
          <table className="fields-table">
            <thead><tr>
              <th>Register column</th><th>Found as</th><th>Value</th><th>Confidence</th><th>Status</th>
            </tr></thead>
            <tbody>
              {visible.length === 0 ? (
                <tr><td colSpan="5" className="empty-cell">No fields in this view.</td></tr>
              ) : visible.map((d) => {
                const rowIndex = details.indexOf(d)
                const assigned = assignments[rowIndex] || ''
                const valueKey = d.canonical || assigned || `__row_${rowIndex}`
                const st = statusLabel(d.status)
                const conf = d.confidence === null || d.confidence === undefined ? null : Math.round(d.confidence * 100)
                return (
                  <tr key={rowIndex} className={'field-row ' + st.cls}>
                    <td className="col-field">
                      {d.canonical ? (
                        <>
                          <div className="field-label">{prettyColumn(d.canonical)}</div>
                          <div className="field-key">{d.canonical}</div>
                        </>
                      ) : (
                        <select className="assign-select" value={assigned}
                                onChange={e => onAssign(rowIndex, e.target.value)}
                                aria-label={'assign column for ' + d.raw_key}>
                          <option value="">Assign column…</option>
                          {columns.map(col => (
                            <option key={col.key} value={col.key}>{prettyColumn(col.key)}</option>
                          ))}
                        </select>
                      )}
                    </td>
                    <td className="col-raw">
                      <div className="raw-key">{d.raw_key}</div>
                      {methodTags(d.method).length > 0 && (
                        <div className="method-tags">{methodTags(d.method).map(t => <span key={t}>{t}</span>)}</div>
                      )}
                    </td>
                    <td className="col-value">
                      <input value={edits[valueKey] ?? d.raw_value ?? ''}
                             onChange={e => onEdit(valueKey, e.target.value)}
                             placeholder="—"
                             aria-label={'value for ' + (d.canonical || d.raw_key)} />
                    </td>
                    <td className="col-conf">
                      {conf === null ? (
                        <span className="muted">—</span>
                      ) : (
                        <div className={'conf ' + st.cls}>
                          <span>{conf}%</span>
                          <div className="bar"><i style={{ width: conf + '%' }} /></div>
                        </div>
                      )}
                    </td>
                    <td><span className={'pill ' + st.cls}><Icon name={st.icon} size={12} /> {st.text}</span></td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>

        {isConfirmed && (
          <div className="success-strip"><Icon name="check" size={17} />
            <span>Saved &amp; confirmed — this vendor's template has been updated for next time.</span>
          </div>
        )}

        <div className="confirm-bar">
          <div className="confirm-copy">
            <strong>{isConfirmed ? 'All set' : needsCheck + ' field(s) need your check'}</strong>
            <span className="muted">{editCount > 0 ? editCount + ' unsaved edit(s) · ' : ''}Spend analytics use confirmed invoices only</span>
          </div>
          <div className="btn-row">
            <button className="btn light" onClick={onNew}><Icon name="plus" size={16} /> New invoice</button>
            <button className="btn primary" onClick={onConfirm}
                    disabled={busy || isConfirmed || details.length === 0}>
              {busy ? <span className="spinner" /> : <Icon name="check" size={17} />}
              {details.length === 0 ? 'Nothing to confirm' : isConfirmed ? 'Confirmed ✓' : busy ? 'Saving…' : 'Confirm & save'}
            </button>
          </div>
        </div>
      </section>
    </div>
  )
}
