import type { ModelId } from '../types'

const MODELS: { id: ModelId; label: string }[] = [
  { id: 'single-owner', label: 'Single Owner' },
  { id: 'community-solar', label: 'Community Solar' },
  { id: 'merchant', label: 'Merchant' },
  { id: 'leveraged-flip', label: 'Leveraged Flip' },
  { id: 'all-equity-flip', label: 'All Equity Flip' },
  { id: 'sale-leaseback', label: 'Sale Leaseback' },
]

interface Props {
  value: ModelId
  onChange: (id: ModelId) => void
}

export function ModelSelector({ value, onChange }: Props) {
  return (
    <div
      className="flex flex-wrap gap-1 p-1 rounded-lg bg-surface-elevated border border-border mb-8 shadow-card"
      role="tablist"
    >
      {MODELS.map((m) => (
        <button
          key={m.id}
          type="button"
          role="tab"
          aria-selected={value === m.id}
          className={
            'py-2.5 px-4 rounded-lg font-medium text-sm transition-all duration-150 ' +
            (value === m.id
              ? 'bg-accent text-bg shadow-sm'
              : 'text-muted hover:text-text hover:bg-white/5')
          }
          onClick={() => onChange(m.id)}
        >
          {m.label}
        </button>
      ))}
    </div>
  )
}
