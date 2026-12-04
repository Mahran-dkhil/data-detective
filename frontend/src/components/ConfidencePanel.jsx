function verdictOf(score) {
  if (score >= 85) return { color: 'text-ok', bar: 'bg-ok', label: 'Confiance élevée', text: 'Les données peuvent être utilisées.' }
  if (score >= 50) return { color: 'text-warn', bar: 'bg-warn', label: 'Confiance moyenne', text: 'Corrigez les anomalies avant d\'utiliser les données.' }
  return { color: 'text-alert', bar: 'bg-alert', label: 'Non fiable', text: 'Les données ne doivent pas être utilisées.' }
}

export default function ConfidencePanel({ result }) {
  const { trust_score: score, error_breakdown } = result
  const v = verdictOf(score)
  const breakdown = error_breakdown.filter(b => b.count > 0)
  const max = Math.max(1, ...breakdown.map(b => b.count))
  const total = breakdown.reduce((s, b) => s + b.count, 0)

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <div className="rounded-md border border-rule p-6">
        <p className="text-sm font-medium">Indice de confiance</p>
        <p className="tabular mt-2 text-6xl font-semibold tracking-tight">
          {score}<span className="text-2xl font-medium text-muted">/100</span>
        </p>
        <div className="mt-6" role="img" aria-label={`Indice ${score} sur 100, ${v.label}`}>
          <div className="relative">
            <div className="flex h-2.5 overflow-hidden rounded-full">
              <div className="w-[50%] bg-alert/25" />
              <div className="w-[35%] bg-warn/25" />
              <div className="w-[15%] bg-ok/25" />
            </div>
            <div className={`absolute -top-1 h-[18px] w-1 rounded-full ${v.bar}`} style={{ left: `calc(${score}% - 2px)` }} />
          </div>
          <div className="relative mt-2 h-4 text-[11px] text-muted">
            <span className="absolute left-0">Non fiable</span>
            <span className="absolute left-[50%]">Moyenne</span>
            <span className="absolute right-0">Élevée</span>
          </div>
        </div>
        <p className={`mt-5 font-semibold ${v.color}`}>{v.label}</p>
        <p className="mt-1 text-sm text-muted">{v.text}</p>
      </div>

      <div className="rounded-md border border-rule p-6">
        <div className="flex items-baseline justify-between">
          <p className="text-sm font-medium">Répartition des anomalies</p>
          <p className="tabular text-sm text-muted">{total} au total</p>
        </div>
        <p className="mt-1 text-sm text-muted">Nombre de problèmes trouvés, par type.</p>
        {breakdown.length === 0 ? (
          <p className="mt-4 text-sm text-muted">Aucune anomalie détectée.</p>
        ) : (
          <ul className="mt-5 space-y-4">
            {breakdown.map(b => (
              <li key={b.type}>
                <div className="flex justify-between text-sm">
                  <span>{b.type}</span>
                  <span className="tabular font-medium">{b.count}</span>
                </div>
                <div className="mt-1.5 h-2 overflow-hidden rounded-full bg-paper" aria-hidden="true">
                  <div className="h-full rounded-full bg-alert/80" style={{ width: `${(b.count / max) * 100}%` }} />
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  )
}