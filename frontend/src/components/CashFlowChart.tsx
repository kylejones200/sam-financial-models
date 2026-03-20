import { useMemo } from 'react'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  Title,
  Tooltip,
  Legend,
  Filler,
} from 'chart.js'
import { Bar } from 'react-chartjs-2'

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  Title,
  Tooltip,
  Legend,
  Filler,
)

export interface CashFlowSeries {
  label: string
  data: number[]
  color?: string
}

interface CashFlowChartProps {
  /** Year labels (0, 1, 2, ...) */
  labels: number[]
  /** One or more cash flow series */
  series: CashFlowSeries[]
  /** Max years to show on chart (keeps chart readable) */
  maxYears?: number
}

const DEFAULT_COLORS = [
  'rgb(88, 166, 255)',   // --accent
  'rgb(63, 185, 80)',    // --success
  'rgb(248, 81, 73)',    // --error
  'rgb(255, 180, 0)',
  'rgb(160, 120, 255)',
]

export function CashFlowChart({ labels, series, maxYears = 25 }: CashFlowChartProps) {
  const capped = useMemo(() => {
    const n = Math.min(labels.length, maxYears)
    return {
      labels: labels.slice(0, n).map(String),
      series: series.map((s) => ({ ...s, data: s.data.slice(0, n) })),
    }
  }, [labels, series, maxYears])

  const toRgba = (rgb: string, alpha: number) => {
    if (rgb.startsWith('rgba')) return rgb
    const m = rgb.match(/rgb\((\d+),\s*(\d+),\s*(\d+)\)/)
    return m ? `rgba(${m[1]},${m[2]},${m[3]},${alpha})` : rgb
  }

  const chartData = useMemo(() => ({
    labels: capped.labels,
    datasets: capped.series.map((s, i) => {
      const c = s.color ?? DEFAULT_COLORS[i % DEFAULT_COLORS.length]
      return {
        label: s.label,
        data: s.data,
        backgroundColor: toRgba(c, 0.7),
        borderColor: c,
        borderWidth: 1,
        yAxisID: 'y',
      }
    }),
  }), [capped])

  const options = useMemo(() => ({
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { position: 'top' as const },
      tooltip: {
        callbacks: {
          label: (ctx: { raw: unknown }) => {
            const v = Number(ctx.raw)
            if (Number.isNaN(v)) return ''
            if (v >= 1e6) return `$${(v / 1e6).toFixed(2)}M`
            if (v >= 1e3) return `$${(v / 1e3).toFixed(1)}k`
            return `$${v.toFixed(0)}`
          },
        },
      },
    },
    scales: {
      x: {
        title: { display: true, text: 'Year' },
        grid: { color: 'rgba(45, 58, 77, 0.5)' },
        ticks: { color: 'rgb(139, 148, 158)' },
      },
      y: {
        type: 'linear' as const,
        position: 'left' as const,
        title: { display: true, text: 'Cash flow ($)' },
        grid: { color: 'rgba(45, 58, 77, 0.5)' },
        ticks: {
          color: 'rgb(139, 148, 158)',
          callback: (v: number | string) => {
            const n = typeof v === 'number' ? v : Number(v)
            if (Number.isNaN(n)) return v
            if (n >= 1e6) return (n / 1e6) + 'M'
            if (n >= 1e3) return (n / 1e3) + 'k'
            return n
          },
        },
      },
    },
  }), [])

  return (
    <div className="h-[280px] mb-6 relative rounded-lg overflow-hidden bg-surface-elevated/50 border border-border">
      <Bar data={chartData} options={options} />
    </div>
  )
}
