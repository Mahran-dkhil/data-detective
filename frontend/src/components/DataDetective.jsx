import { useState } from 'react'
import { PlayCircle, AlertTriangle } from 'lucide-react'
import { getDemo, analyzeFile, DEMOS } from '../api'
import { btn } from '../lib/ui'
import Section from './Section'
import UploadZone from './UploadZone'
import ConfidencePanel from './ConfidencePanel'

function TopBar({ selected, loading, onSelect, onTry }) {
  return (
    <header className="sticky top-0 z-20 border-b border-rule bg-card/95 backdrop-blur">
      <div className="mx-auto flex h-14 max-w-6xl items-center gap-4 px-6">
        <div className="flex items-center gap-2.5">
          <span className="grid h-7 w-7 place-items-center rounded-md bg-accent text-xs font-semibold text-white" aria-hidden="true">DD</span>
          <span className="hidden font-semibold sm:inline">Data Detective</span>
        </div>

        <nav aria-label="Jeux de démonstration" className="flex items-center gap-1 rounded-md border border-rule bg-paper p-1">
          {DEMOS.map(d => (
            <button
              key={d.id}
              onClick={() => onSelect(d.id)}
              disabled={loading}
              aria-pressed={selected === d.id}
              title={d.file}
              className={`rounded px-3 py-1 text-sm disabled:opacity-50 ${selected === d.id ? 'bg-card font-medium text-ink shadow-sm' : 'text-muted hover:text-ink'}`}
            >
              {d.label}
            </button>
          ))}
        </nav>

        <button onClick={onTry} disabled={loading} className={`ml-auto ${btn.primary}`}>
          <PlayCircle aria-hidden="true" className="h-4 w-4" /> Essayer la démo
        </button>
      </div>
    </header>
  )
}

export default function DataDetective() {
  const [result, setResult] = useState(null)
  const [selected, setSelected] = useState('ecommerce')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [announce, setAnnounce] = useState('')

  async function run(promise, label) {
    setLoading(true)
    setError('')
    setAnnounce(`Analyse de ${label} en cours.`)
    try {
      const data = await promise
      setResult(data)
      setAnnounce(`Analyse terminée : indice de confiance ${data.trust_score} sur 100.`)
      requestAnimationFrame(() => document.getElementById('s-constat')?.scrollIntoView({ behavior: 'smooth', block: 'start' }))
    } catch (e) {
      setError(e.message)
      setAnnounce(e.message)
    } finally {
      setLoading(false)
    }
  }

  function tryDemo() {
    const demo = DEMOS.find(d => d.id === selected)
    run(getDemo(demo.id), demo.file)
  }

  return (
    <div className="min-h-screen">
      <TopBar selected={selected} loading={loading} onSelect={setSelected} onTry={tryDemo} />
      <p className="sr-only" aria-live="polite">{announce}</p>

      <main className="mx-auto max-w-6xl space-y-6 px-6 py-8">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">Audit de fiabilité</h1>
          <p className="mt-1 text-sm text-muted">Vérifiez si un fichier de données est fiable avant de l'utiliser.</p>
        </div>

        {error && (
          <div role="alert" className="flex items-start gap-3 rounded-md border border-alert/25 bg-alert/5 px-4 py-3 text-sm text-alert">
            <AlertTriangle aria-hidden="true" className="mt-0.5 h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <Section id="s-dossier" title="Import des données" description="Importez votre fichier, ou choisissez une démo en haut puis cliquez sur « Essayer la démo ».">
          <UploadZone loading={loading} onFile={file => run(analyzeFile(file), file.name)} />
        </Section>

        {loading && <p role="status" className="text-sm text-muted">Analyse en cours…</p>}

        {result && !loading && (
          <Section id="s-constat" title="Indice de confiance" description="Plus l'indice est proche de 100, plus les données sont fiables.">
            <ConfidencePanel result={result} />
          </Section>
        )}

        <footer className="pt-4 text-center text-xs text-muted">Nuit de l'Info 2026 · Défi Data Detective</footer>
      </main>
    </div>
  )
}