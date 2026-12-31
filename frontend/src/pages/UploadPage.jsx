// WHY: the capture/drop step before extraction — file, webcam, or one-click sample.
import React, { useEffect, useState } from 'react'
import Icon from '../icons'
import { fileSize } from '../format'
import { analyseSource } from '../quality'

const HOW = [
  { icon: 'scan', title: 'Read the invoice', text: 'Bilingual OCR (English + Hindi) reads words and their positions.' },
  { icon: 'brain', title: 'Map to 30 columns', text: 'Fuzzy aliases, a trained classifier and learned vendor priors agree on each field.' },
  { icon: 'check', title: 'You stay in control', text: 'Only high-confidence fields are auto-accepted; everything else waits for your check.' },
]

export default function UploadPage({
  file, imageUrl, busy, cameraOn, videoRef, fileRef,
  onPick, onUpload, onSample, onStartCamera, onCapture, onStopCamera, onClear,
}) {
  const [dragOver, setDragOver] = useState(false)
  const [quality, setQuality] = useState(null)

  // Check a selected file's brightness & sharpness before it reaches OCR.
  useEffect(() => {
    if (!imageUrl) { setQuality(null); return }
    const img = new Image()
    img.onload = () => setQuality(analyseSource(img))
    img.src = imageUrl
  }, [imageUrl])

  // Live camera preview quality check (every 900 ms while the camera is on).
  useEffect(() => {
    if (!cameraOn) return
    const timer = window.setInterval(() => {
      if (videoRef.current && videoRef.current.videoWidth) {
        setQuality(analyseSource(videoRef.current))
      }
    }, 900)
    return () => window.clearInterval(timer)
  }, [cameraOn, videoRef])

  function onDrop(e) {
    e.preventDefault()
    setDragOver(false)
    const chosen = e.dataTransfer.files && e.dataTransfer.files[0]
    if (chosen) onPick(chosen)
  }

  return (
    <div className="upload-layout">
      <section className="card upload-card">
        <div className="card-head">
          <div><h3>Digitise an invoice</h3><p className="muted">Drop a photo, pick a file, or use your camera</p></div>
          <span className="chip soft"><Icon name="sparkles" size={13} /> OCR + ML + RAG</span>
        </div>

        <div className={'dropzone' + (dragOver ? ' drag-over' : '')}
             onDragOver={e => { e.preventDefault(); setDragOver(true) }}
             onDragLeave={() => setDragOver(false)} onDrop={onDrop}
             onClick={() => fileRef.current && fileRef.current.click()}
             role="button" tabIndex={0}
             onKeyDown={e => { if (e.key === 'Enter' || e.key === ' ') fileRef.current.click() }}>
          <div className="drop-icon"><Icon name="upload" size={30} /></div>
          <strong>Drop your invoice here</strong>
          <span className="muted">or click to browse · PNG / JPG · printed English or Hindi</span>
        </div>
        <input ref={fileRef} type="file" accept="image/*" hidden
               onChange={e => onPick(e.target.files && e.target.files[0])} />

        {file && (
          <div className="selected-file">
            {imageUrl ? <img src={imageUrl} alt="selected invoice" /> : <Icon name="file" size={22} />}
            <div className="selected-meta">
              <strong>{file.name}</strong>
              <small>{fileSize(file.size)} · ready to process</small>
            </div>
            <button className="icon-btn" onClick={onClear} title="Remove file" aria-label="Remove file"><Icon name="x" size={16} /></button>
          </div>
        )}

        {quality && (
          <div className={'quality-strip ' + quality.tone} role="status">
            <Icon name={quality.ok ? 'check' : 'alert'} size={15} />
            <strong>Photo quality: {quality.label}</strong>
            <span className="muted">{quality.hint}</span>
          </div>
        )}

        <div className="btn-row">
          <button className="btn light" onClick={() => fileRef.current && fileRef.current.click()}>
            <Icon name="folder" size={16} /> Choose file
          </button>
          <button className={'btn light' + (cameraOn ? ' active-toggle' : '')} onClick={cameraOn ? onStopCamera : onStartCamera}>
            <Icon name="camera" size={16} /> {cameraOn ? 'Stop camera' : 'Open camera'}
          </button>
          <button className="btn light" onClick={onSample}>
            <Icon name="sparkles" size={16} /> Try sample
          </button>
        </div>

        {cameraOn && (
          <div className="camera-preview">
            <video ref={videoRef} autoPlay playsInline />
            <div className="camera-controls">
              <button className="btn white" onClick={onCapture}><Icon name="camera" size={16} /> Capture photo</button>
              <button className="btn danger-ghost" onClick={onStopCamera}><Icon name="x" size={16} /> Stop</button>
            </div>
          </div>
        )}

        <div className="upload-footer">
          <span className="muted">Your photo is processed locally; no account needed.</span>
          <button className="btn primary" onClick={onUpload} disabled={!file || busy}>
            {busy ? <span className="spinner" /> : <Icon name="scan" size={17} />}
            {busy ? 'Extracting fields…' : 'Extract fields'} {!busy && <Icon name="arrow" size={16} />}
          </button>
        </div>
      </section>

      <aside className="card how-card">
        <h3>How it works</h3>
        <div className="how-list">
          {HOW.map((item, i) => (
            <div className="how-item" key={item.title}>
              <div className="how-icon"><Icon name={item.icon} size={19} /></div>
              <div><span className="how-step">STEP {i + 1}</span><strong>{item.title}</strong><p className="muted">{item.text}</p></div>
            </div>
          ))}
        </div>
        <div className="how-note"><Icon name="alert" size={16} /><span>Handwritten invoices are not supported in v1. Printed English or Hindi works best.</span></div>
      </aside>
    </div>
  )
}
