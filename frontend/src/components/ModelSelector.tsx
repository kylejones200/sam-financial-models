import type { ModelId } from '../types'

const MODELS: { id: ModelId; label: string; group: string }[] = [
  { id: 'single-owner', label: 'Single Owner', group: 'Front of meter' },
  { id: 'community-solar', label: 'Community Solar', group: 'Front of meter' },
  { id: 'merchant', label: 'Merchant', group: 'Front of meter' },
  { id: 'leveraged-flip', label: 'Leveraged Flip', group: 'Front of meter' },
  { id: 'all-equity-flip', label: 'All Equity Flip', group: 'Front of meter' },
  { id: 'sale-leaseback', label: 'Sale Leaseback', group: 'Front of meter' },
  { id: 'residential', label: 'Residential', group: 'Behind the meter' },
  { id: 'commercial', label: 'Commercial', group: 'Behind the meter' },
  { id: 'third-party', label: 'Third-Party Owned', group: 'Behind the meter' },
]

const GROUPS = ['Front of meter', 'Behind the meter']

interface Props {
  value: ModelId
  onChange: (id: ModelId) => void
}

export function ModelSelector({ value, onChange }: Props) {
  return (
    <div className="mb-8 flex flex-col gap-3">
      {GROUPS.map((group) => (
        <div key={group}>
          <div className="text-muted text-xs uppercase tracking-wider mb-1.5">{group}</div>
          <div
            className="flex flex-wrap gap-1 p-1 rounded-lg bg-surface-elevated border border-border shadow-card"
            role="tablist"
          >
            {MODELS.filter((m) => m.group === group).map((m) => (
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
        </div>
      ))}
    </div>
  )
}
