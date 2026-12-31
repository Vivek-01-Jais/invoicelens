// WHY: app navigation and engine-status stay in one fixed shell component.
import React from 'react'
import Icon from './icons'

const NAV = [
  { key: 'dashboard', label: 'Dashboard', icon: 'dashboard' },
  { key: 'upload', label: 'Upload', icon: 'upload' },
  { key: 'register', label: 'Register', icon: 'layers' },
  { key: 'history', label: 'History', icon: 'history' },
  { key: 'analytics', label: 'Analytics', icon: 'chart' },
]

export default function Sidebar({ page, onNavigate, analytics }) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-mark"><Icon name="scan" size={22} /></div>
        <div>
          <div className="brand-name">InvoiceLens</div>
          <div className="brand-sub">Invoice digitisation</div>
        </div>
      </div>

      <div className="nav-label">WORKSPACE</div>
      <nav className="nav" aria-label="Main navigation">
        {NAV.map(item => (
          <button key={item.key}
                  className={'nav-item' + (page === item.key ? ' active' : '')}
                  onClick={() => onNavigate(item.key)}
                  aria-current={page === item.key ? 'page' : undefined}>
            <Icon name={item.icon} size={18} />
            <span>{item.label}</span>
            {item.key === 'history' && analytics && analytics.invoices > 0 && (
              <span className="nav-count">{analytics.invoices}</span>
            )}
          </button>
        ))}
      </nav>

      <div className="sidebar-foot">
        <div className="engine-card">
          <div className="engine-title"><Icon name="layers" size={15} /> Pipeline status</div>
          <div className="engine-row"><i className="dot ok" /> OCR <span>eng + hin</span></div>
          <div className="engine-row"><i className="dot ok" /> Classifier <span>30 columns</span></div>
          <div className="engine-row"><i className="dot ok" /> Storage <span>local JSON</span></div>
          <div className="engine-row"><i className="dot ok" /> Templates <span>{analytics?.vendor_templates ?? 0}</span></div>
        </div>
        <div className="version">InvoiceLens v1.0 · English UI</div>
      </div>
    </aside>
  )
}
