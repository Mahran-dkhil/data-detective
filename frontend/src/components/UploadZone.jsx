import { useState } from 'react'
import { UploadCloud } from 'lucide-react'
import { btn } from '../lib/ui'

export default function UploadZone({ loading, onFile }) {
  const [file, setFile] = useState(null)
  const [preview, setPreview] = useState([])
  const [error, setError] = useState('')
  const [dragging, setDragging] = useState(false)

  async function pick(f) {
    setError('')
    if (!f) return
    if (!/\.(csv|json)$/i.test(f.name)) {
      setError('Format non accepté : choisissez un fichier .csv ou .json.')
      return
    }
    setFile(f)
    const text = await f.text()
    if (f.name.toLowerCase().endsWith('.json')) {
      try {
        const json = JSON.parse(text)
        const list = Array.isArray(json) ? json : [json]
        setPreview(list.slice(0, 5).map(o => JSON.stringify(o)))
      } catch {
        setError('Le fichier JSON est illisible.')
      }
    } else {
      setPreview(text.split(/\r?\n/).filter(Boolean).slice(0, 6))
    }
  }

  return (
    <div>
      <label
        htmlFor="file-input"
        onDragOver={e => { e.preventDefault(); setDragging(true) }}
        onDragLeave={() => setDragging(false)}
        onDrop={e => { e.preventDefault(); setDragging(false); pick(e.dataTransfer.files[0]) }}
        className={`flex cursor-pointer flex-col items-center gap-2 rounded-lg border-2 border-dashed px-6 py-8 text-center transition-colors ${dragging ? 'border-accent bg-accent/5' : 'border-rule hover:border-accent/50'}`}
      >
        <UploadCloud aria-hidden="true" className="h-8 w-8 text-muted" />
        <span className="text-sm"><span className="font-medium text-accent">Choisir un fichier</span> ou le glisser ici</span>
        <span className="text-xs text-muted">CSV (séparateur virgule ou point-virgule) ou JSON</span>
        <input id="file-input" type="file" accept=".csv,.json" className="sr-only"
          onChange={e => pick(e.target.files[0])} />
      </label>

      {error && <p role="alert" className="mt-2 text-sm text-alert">{error}</p>}

      {file && preview.length > 0 && (
        <div className="mt-4">
          <p className="text-sm font-medium">Aperçu · {file.name}</p>
          <pre className="mt-2 overflow-x-auto rounded-md bg-ink p-4 font-mono text-xs leading-relaxed text-white/90">{preview.join('\n')}</pre>
          <button disabled={loading} onClick={() => onFile(file)} className={`mt-3 ${btn.primary}`}>
            Lancer l'analyse
          </button>
        </div>
      )}
    </div>
  )
}