// WHY: warn about dark/blurry invoices BEFORE OCR, at capture time (calibrated on real photos, F85).

export function analyseSource(source) {
  const w = 160, h = 90
  const canvas = document.createElement('canvas')
  canvas.width = w; canvas.height = h
  const ctx = canvas.getContext('2d', { willReadFrequently: true })
  try {
    ctx.drawImage(source, 0, 0, w, h)
  } catch {
    return { ok: true, tone: 'good', label: 'Checking…', hint: '' }
  }
  const data = ctx.getImageData(0, 0, w, h).data
  const gray = new Float64Array(w * h)
  let sum = 0
  for (let i = 0; i < w * h; i++) {
    const g = 0.299 * data[i * 4] + 0.587 * data[i * 4 + 1] + 0.114 * data[i * 4 + 2]
    gray[i] = g; sum += g
  }
  const brightness = sum / (w * h)
  // Discrete Laplacian variance = sharpness/focus measure (same metric as OpenCV cv2.Laplacian().var()).
  let lapSum = 0, lapSq = 0, count = 0
  for (let y = 1; y < h - 1; y++) {
    for (let x = 1; x < w - 1; x++) {
      const i = y * w + x
      const lap = 4 * gray[i] - gray[i - 1] - gray[i + 1] - gray[i - w] - gray[i + w]
      lapSum += lap; lapSq += lap * lap; count++
    }
  }
  const sharpness = lapSq / count - (lapSum / count) ** 2

  // Calibrated: bad low-light bill brightness ~70 / sharpness ~525; clean invoices ~250 / ~7000+.
  if (brightness < 120) {
    return { ok: false, tone: 'warn', label: 'Too dark',
             hint: 'Move to bright, even light so the text has contrast.' }
  }
  if (sharpness < 2000) {
    return { ok: false, tone: 'warn', label: 'Blurry or out of focus',
             hint: 'Hold the phone steady and tap to focus on the bill.' }
  }
  return { ok: true, tone: 'good', label: 'Bright & sharp', hint: 'Looks good for OCR.' }
}
