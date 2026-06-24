import { useState, useEffect } from 'react'
import { CVSS_METRICS, CVSSMetrics, CVSSMetricKey, calculateCVSS, parseVector } from '@/lib/cvss'
import { Select } from '@/components/ui/Select'
import { Button } from '@/components/ui/Button'
import { SeverityBadge } from '@/components/findings/SeverityBadge'
import { Severity } from '@/types/finding'
import { cn } from '@/lib/utils'

interface CVSSCalculatorProps {
  initialVector?: string | null
  onApply: (vector: string, score: number, severity: string) => void
}

const DEFAULT_METRICS: CVSSMetrics = {
  AV: 'N',
  AC: 'L',
  PR: 'N',
  UI: 'N',
  S: 'U',
  C: 'N',
  I: 'N',
  A: 'N',
}

const METRIC_GROUPS = [
  { keys: ['AV', 'AC', 'PR', 'UI'], label: 'Exploitability' },
  { keys: ['S'], label: 'Scope' },
  { keys: ['C', 'I', 'A'], label: 'Impact' },
]

function getScoreColor(score: number): string {
  if (score === 0) return 'text-gray-500'
  if (score < 4) return 'text-green-600'
  if (score < 7) return 'text-yellow-600'
  if (score < 9) return 'text-orange-600'
  return 'text-red-600'
}

export function CVSSCalculator({ initialVector, onApply }: CVSSCalculatorProps) {
  const [metrics, setMetrics] = useState<CVSSMetrics>(() => {
    if (initialVector) {
      const parsed = parseVector(initialVector)
      return { ...DEFAULT_METRICS, ...parsed }
    }
    return DEFAULT_METRICS
  })

  const result = calculateCVSS(metrics)

  useEffect(() => {
    if (initialVector) {
      const parsed = parseVector(initialVector)
      setMetrics({ ...DEFAULT_METRICS, ...parsed })
    }
  }, [initialVector])

  const update = (key: CVSSMetricKey, value: string) => {
    setMetrics((prev) => ({ ...prev, [key]: value }))
  }

  return (
    <div className="bg-gray-50 rounded-xl border border-gray-200 p-5 space-y-5">
      {/* Score display */}
      <div className="flex items-center justify-between">
        <div>
          <p className="text-xs text-gray-500 uppercase tracking-wide font-medium mb-1">CVSS v3.1 Base Score</p>
          <div className="flex items-center gap-3">
            <span className={cn('text-4xl font-bold', getScoreColor(result.score))}>
              {result.score.toFixed(1)}
            </span>
            <SeverityBadge severity={result.severity as Severity} />
          </div>
          <p className="text-xs font-mono text-gray-400 mt-1 break-all">{result.vector}</p>
        </div>
        <Button
          type="button"
          onClick={() => onApply(result.vector, result.score, result.severity)}
          disabled={result.score === 0}
        >
          Apply
        </Button>
      </div>

      {/* Metric selectors grouped */}
      {METRIC_GROUPS.map((group) => (
        <div key={group.label}>
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">{group.label}</p>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            {group.keys.map((key) => {
              const metric = CVSS_METRICS[key as CVSSMetricKey]
              return (
                <Select
                  key={key}
                  label={`${key} — ${metric.label}`}
                  value={metrics[key as CVSSMetricKey]}
                  onChange={(e) => update(key as CVSSMetricKey, e.target.value)}
                  options={metric.options.map((o) => ({ value: o.value, label: o.label }))}
                />
              )
            })}
          </div>
        </div>
      ))}
    </div>
  )
}
