export default function Section({ id, title, description, children }) {
  return (
    <section aria-labelledby={id} className="scroll-mt-20 rounded-lg border border-rule bg-card shadow-sm">
      <div className="border-b border-rule px-6 py-4">
        <h2 id={id} tabIndex={-1} className="scroll-mt-20 text-lg font-semibold">{title}</h2>
        {description && <p className="mt-1 text-sm text-muted">{description}</p>}
      </div>
      <div className="p-6">{children}</div>
    </section>
  )
}