const BASE = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/$/, '')

export const DEMOS = [
  { id: 'ecommerce', label: 'E-commerce', file: 'ecommerce_dirty.csv' },
  { id: 'rh', label: 'RH', file: 'rh_medium.csv' },
  { id: 'finance', label: 'Finance', file: 'finance_clean.csv' },
]

async function request(path, options) {
  let res
  try {
    res = await fetch(`${BASE}${path}`, options)
  } catch {
    throw new Error(`Le serveur d'analyse est injoignable (${BASE}). Vérifiez que le backend est démarré.`)
  }
  if (!res.ok) {
    let detail = `Erreur ${res.status}`
    try {
      const body = await res.json()
      if (body.detail) detail = body.detail
    } catch { }
    throw new Error(detail)
  }
  return res.json()
}

export function getDemo(id) {
  return request(`/demo/${id}`)
}

export function analyzeFile(file) {
  const form = new FormData()
  form.append('file', file)
  return request('/analyze', { method: 'POST', body: form })
}