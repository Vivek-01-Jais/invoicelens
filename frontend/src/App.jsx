// WHY: single state owner for navigation, API calls, camera and the upload/review flow.
import React, { useEffect, useRef, useState } from 'react'          // hooks + classic JSX runtime
import Sidebar from './Sidebar'                                      // app shell navigation
import Dashboard from './pages/Dashboard'                            // landing overview
import UploadPage from './pages/UploadPage'                          // capture / drop step
import ReviewWorkspace from './pages/ReviewWorkspace'                // field review + confirm
import RegisterPage from './pages/RegisterPage'                      // 30-column spreadsheet view
import HistoryPage from './pages/HistoryPage'                        // saved invoices
import AnalyticsPage from './pages/AnalyticsPage'                    // spend insights
import Icon from './icons'                                           // inline SVG icons
import { prettyColumn } from './format'                              // label formatting for old records

const PAGE_META = {
  dashboard: { title: 'Dashboard', sub: 'Your invoice pipeline, spend and recent work at a glance' },
  upload: { title: 'Upload & review', sub: 'Turn any invoice photo into clean, structured fields' },
  register: { title: '30-column register', sub: 'Every invoice as a row; each extracted value in its canonical column' },
  history: { title: 'Invoice history', sub: 'Every saved invoice — search, reopen or remove' },
  analytics: { title: 'Spend analytics', sub: 'Vendor-wise spend and review progress from confirmed invoices' },
}

async function api(path, options = {}) {
  const res = await fetch(path, options)
  const body = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(body.detail || `request failed (${res.status})`)
  return body
}

function initialPage() {
  // Bookmarkable views (?page=history) without adding a router library.
  const requested = new URLSearchParams(window.location.search).get('page')
  return PAGE_META[requested] ? requested : 'dashboard'
}

export default function App() {
  const [page, setPage] = useState(initialPage)
  const [records, setRecords] = useState([])
  const [registerData, setRegisterData] = useState(null)
  const [analytics, setAnalytics] = useState(null)
  const [columns, setColumns] = useState([])
  const [busy, setBusy] = useState(false)
  const [toast, setToast] = useState('')
  const [error, setError] = useState('')

  // Upload / review state
  const [file, setFile] = useState(null)
  const [imageUrl, setImageUrl] = useState('')
  const [data, setData] = useState(null)
  const [edits, setEdits] = useState({})
  const [assignments, setAssignments] = useState({})
  const [cameraOn, setCameraOn] = useState(false)

  const fileRef = useRef(null)
  const videoRef = useRef(null)
  const streamRef = useRef(null)
  const toastTimer = useRef(null)

  function flash(message) {
    setToast(message)
    window.clearTimeout(toastTimer.current)
    toastTimer.current = window.setTimeout(() => setToast(''), 3200)
  }

  async function refresh() {
    try {
      const [list, stats, reg] = await Promise.all([
        api('/api/invoices?limit=100'), api('/api/analytics/spend'), api('/api/register'),
      ])
      setRecords(list)
      setAnalytics(stats)
      setRegisterData(reg)
    } catch (err) {
      setError(err.message || String(err))
    }
  }

  useEffect(() => {
    refresh()
    api('/api/register').then(setRegisterData).catch(() => {})
    api('/api/schema/columns').then(r => setColumns(r.columns || [])).catch(() => {})
  }, [])

  useEffect(() => {
    if (page === 'register') api('/api/register').then(setRegisterData).catch(() => {})
  }, [page])

  function stopCamera() {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(t => t.stop())
      streamRef.current = null
    }
    setCameraOn(false)
  }

  useEffect(() => () => stopCamera(), [])

  function clearWorkspace() {
    if (imageUrl.startsWith('blob:')) URL.revokeObjectURL(imageUrl)
    setFile(null); setImageUrl(''); setData(null)
    setEdits({}); setAssignments({}); setError('')
  }

  function navigate(next) {
    if (next !== 'upload') stopCamera()
    setPage(next)
    const url = new URL(window.location.href)
    url.searchParams.set('page', next)
    window.history.replaceState({}, '', url)
  }

  function pick(f) {
    if (!f) return
    if (imageUrl.startsWith('blob:')) URL.revokeObjectURL(imageUrl)
    setFile(f)
    setImageUrl(URL.createObjectURL(f))
    setData(null); setEdits({}); setAssignments({}); setError('')
  }

  async function startCamera() {
    setError('')
    try {
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        throw new Error('Camera API unavailable in this browser')
      }
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: 'environment', width: { ideal: 1280 }, height: { ideal: 720 } },
        audio: false,
      })
      streamRef.current = stream
      setCameraOn(true)
      window.setTimeout(() => {
        if (videoRef.current) {
          videoRef.current.srcObject = stream
          videoRef.current.play().catch(() => {})
        }
      }, 50)
    } catch (err) {
      if (err.name === 'NotAllowedError') setError('Camera permission denied — allow it in the browser, or upload a file instead')
      else if (err.name === 'NotFoundError') setError('No camera found — upload a file instead')
      else setError(err.message || 'Camera unavailable — upload a file instead')
    }
  }

  function capturePhoto() {
    const video = videoRef.current
    if (!video || !video.videoWidth) {
      setError('Camera is not ready yet — wait a second and try again')
      return
    }
    const canvas = document.createElement('canvas')
    canvas.width = video.videoWidth
    canvas.height = video.videoHeight
    canvas.getContext('2d').drawImage(video, 0, 0)
    canvas.toBlob(blob => {
      if (!blob) { setError('Capture failed'); return }
      pick(new File([blob], 'camera-invoice.png', { type: 'image/png' }))
      stopCamera()
      flash('Photo captured')
    }, 'image/png')
  }

  async function upload() {
    if (!file) return
    setBusy(true); setError('')
    const form = new FormData()
    form.append('file', file)
    try {
      const j = await api('/api/invoices/upload', { method: 'POST', body: form })
      setData(j); setEdits({}); setAssignments({})
      flash((j.field_details || []).length + ' fields extracted')
      refresh()
    } catch (err) {
      setError(err.message || String(err))
    } finally {
      setBusy(false)
    }
  }

  async function useSample(sample = 'header_name_invoice.png') {
    stopCamera()
    setBusy(true); setError('')
    try {
      const j = await api('/api/invoices/demo?sample=' + encodeURIComponent(sample), { method: 'POST' })
      if (imageUrl.startsWith('blob:')) URL.revokeObjectURL(imageUrl)
      setFile(null)
      setImageUrl('/api/samples/' + sample)
      setData(j); setEdits({}); setAssignments({})
      navigate('upload')
      flash('Sample invoice processed — ' + (j.field_details || []).length + ' fields extracted')
      refresh()
    } catch (err) {
      setError(err.message || String(err))
    } finally {
      setBusy(false)
    }
  }

  async function confirm() {
    if (!data) return
    setBusy(true); setError('')
    const details = data.field_details || []
    const payload = { ...edits }
    // Turn manual "Assign column…" choices into real column edits.
    Object.entries(assignments).forEach(([index, col]) => {
      const row = details[Number(index)]
      if (col && row && !(col in payload)) payload[col] = edits[col] ?? row.raw_value ?? ''
    })
    // Internal per-row value edits for still-unassigned rows are not saved.
    Object.keys(payload).filter(k => k.startsWith('__row_')).forEach(k => delete payload[k])
    try {
      for (const [field, value] of Object.entries(payload)) {
        await api(`/api/invoices/${data.id}/fields/${encodeURIComponent(field)}`, {
          method: 'PATCH',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ value }),
        })
      }
      const saved = await api(`/api/invoices/${data.id}/confirm`, { method: 'POST' })
      setData(prev => ({
        ...prev, ...saved,
        field_details: (prev.field_details || []).map(d =>
          d.canonical && payload[d.canonical] !== undefined
            ? { ...d, raw_value: payload[d.canonical] } : d),
      }))
      setEdits({}); setAssignments({})
      flash('Saved & confirmed — vendor template learned')
      refresh()
    } catch (err) {
      setError(err.message || String(err))
    } finally {
      setBusy(false)
    }
  }

  async function deleteRecord(id) {
    setError('')
    try {
      await api(`/api/invoices/${id}`, { method: 'DELETE' })
      if (data && data.id === id) clearWorkspace()
      flash('Invoice deleted')
      refresh()
    } catch (err) {
      setError(err.message || String(err))
    }
  }

  function openRecord(rec) {
    stopCamera()
    const details = Array.isArray(rec.field_details) && rec.field_details.length
      ? rec.field_details
      : Object.entries(rec.fields || {})
          .filter(([key]) => !key.startsWith('_'))
          .map(([canonical, value]) => ({
            canonical, raw_key: prettyColumn(canonical), raw_value: value,
            confidence: null,
            status: rec.status === 'confirmed' ? 'auto_accepted' : 'needs_review',
            method: '',
          }))
    if (imageUrl.startsWith('blob:')) URL.revokeObjectURL(imageUrl)
    setFile(null); setImageUrl('')
    setData({ ...rec, field_details: details })
    setEdits({}); setAssignments({})
    navigate('upload')
  }

  const meta = PAGE_META[page] || PAGE_META.dashboard

  return (
    <div className="app">
      <Sidebar page={page} onNavigate={navigate} analytics={analytics} />
      <div className="content">
        <header className="topbar">
          <div>
            <h1>{meta.title}</h1>
            <p className="muted">{meta.sub}</p>
          </div>
          <div className="topbar-actions">
            <span className="workspace-chip"><i className="dot ok" /> Local workspace</span>
            <button className="btn primary" onClick={() => { clearWorkspace(); navigate('upload') }}>
              <Icon name="plus" size={16} /> New invoice
            </button>
          </div>
        </header>

        {error && (
          <div className="error-banner">
            <Icon name="alert" size={17} /> <span>{error}</span>
            <button className="icon-btn" onClick={() => setError('')} aria-label="Dismiss error"><Icon name="x" size={15} /></button>
          </div>
        )}

        <main className="page">
          {page === 'dashboard' && (
            <Dashboard records={records} analytics={analytics} onNavigate={navigate}
                       onOpenRecord={openRecord} onSample={() => useSample()} />
          )}
          {page === 'upload' && (data ? (
            <ReviewWorkspace data={data} imageUrl={imageUrl} edits={edits}
                             assignments={assignments} columns={columns} busy={busy}
                             onEdit={(key, value) => setEdits({ ...edits, [key]: value })}
                             onAssign={(index, col) => setAssignments({ ...assignments, [index]: col })}
                             onConfirm={confirm}
                             onNew={() => { clearWorkspace(); navigate('upload') }} />
          ) : (
            <UploadPage file={file} imageUrl={imageUrl} busy={busy} cameraOn={cameraOn}
                        videoRef={videoRef} fileRef={fileRef} onPick={pick}
                        onUpload={upload} onSample={() => useSample()}
                        onStartCamera={startCamera} onCapture={capturePhoto}
                        onStopCamera={stopCamera} onClear={clearWorkspace} />
          ))}
          {page === 'register' && (
            <RegisterPage register={registerData} onOpenRecord={openRecord} onNavigate={navigate} />
          )}
          {page === 'history' && (
            <HistoryPage records={records} onOpenRecord={openRecord}
                         onDelete={deleteRecord} onNavigate={navigate} />
          )}
          {page === 'analytics' && (
            <AnalyticsPage analytics={analytics} onNavigate={navigate} />
          )}
        </main>
      </div>

      {toast && <div className="toast" role="status"><Icon name="check" size={16} /> {toast}</div>}
    </div>
  )
}
