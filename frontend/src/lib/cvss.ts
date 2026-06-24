// CVSS v3.1 Base Score Calculator

export interface CVSSMetrics {
  AV: string; // Attack Vector
  AC: string; // Attack Complexity
  PR: string; // Privileges Required
  UI: string; // User Interaction
  S: string;  // Scope
  C: string;  // Confidentiality
  I: string;  // Integrity
  A: string;  // Availability
}

export const CVSS_METRICS = {
  AV: {
    label: 'Attack Vector',
    options: [
      { value: 'N', label: 'Network', weight: 0.85 },
      { value: 'A', label: 'Adjacent', weight: 0.62 },
      { value: 'L', label: 'Local', weight: 0.55 },
      { value: 'P', label: 'Physical', weight: 0.2 },
    ],
  },
  AC: {
    label: 'Attack Complexity',
    options: [
      { value: 'L', label: 'Low', weight: 0.77 },
      { value: 'H', label: 'High', weight: 0.44 },
    ],
  },
  PR: {
    label: 'Privileges Required',
    options: [
      { value: 'N', label: 'None', weight: 0.85 },
      { value: 'L', label: 'Low', weight: 0.62 },
      { value: 'H', label: 'High', weight: 0.27 },
    ],
  },
  UI: {
    label: 'User Interaction',
    options: [
      { value: 'N', label: 'None', weight: 0.85 },
      { value: 'R', label: 'Required', weight: 0.62 },
    ],
  },
  S: {
    label: 'Scope',
    options: [
      { value: 'U', label: 'Unchanged', weight: 0 },
      { value: 'C', label: 'Changed', weight: 1 },
    ],
  },
  C: {
    label: 'Confidentiality',
    options: [
      { value: 'N', label: 'None', weight: 0 },
      { value: 'L', label: 'Low', weight: 0.22 },
      { value: 'H', label: 'High', weight: 0.56 },
    ],
  },
  I: {
    label: 'Integrity',
    options: [
      { value: 'N', label: 'None', weight: 0 },
      { value: 'L', label: 'Low', weight: 0.22 },
      { value: 'H', label: 'High', weight: 0.56 },
    ],
  },
  A: {
    label: 'Availability',
    options: [
      { value: 'N', label: 'None', weight: 0 },
      { value: 'L', label: 'Low', weight: 0.22 },
      { value: 'H', label: 'High', weight: 0.56 },
    ],
  },
} as const

export type CVSSMetricKey = keyof typeof CVSS_METRICS

function getWeight(metric: CVSSMetricKey, value: string): number {
  const opt = CVSS_METRICS[metric].options.find((o) => o.value === value)
  return opt ? opt.weight : 0
}

function getPRWeight(PR: string, S: string): number {
  if (S === 'C') {
    if (PR === 'N') return 0.85
    if (PR === 'L') return 0.68
    if (PR === 'H') return 0.5
  }
  return getWeight('PR', PR)
}

export function calculateCVSS(metrics: CVSSMetrics): { score: number; severity: string; vector: string } {
  const av = getWeight('AV', metrics.AV)
  const ac = getWeight('AC', metrics.AC)
  const pr = getPRWeight(metrics.PR, metrics.S)
  const ui = getWeight('UI', metrics.UI)
  const scopeChanged = metrics.S === 'C'
  const c = getWeight('C', metrics.C)
  const i = getWeight('I', metrics.I)
  const a = getWeight('A', metrics.A)

  // Exploitability
  const exploitability = 8.22 * av * ac * pr * ui

  // Impact sub-score
  const iscBase = 1 - (1 - c) * (1 - i) * (1 - a)
  let impact: number
  if (scopeChanged) {
    impact = 7.52 * (iscBase - 0.029) - 3.25 * Math.pow(iscBase - 0.02, 15)
  } else {
    impact = 6.42 * iscBase
  }

  if (impact <= 0) {
    return { score: 0.0, severity: 'None', vector: buildVector(metrics) }
  }

  let score: number
  if (scopeChanged) {
    score = Math.min(1.08 * (impact + exploitability), 10)
  } else {
    score = Math.min(impact + exploitability, 10)
  }

  // Round up to 1 decimal
  const rounded = Math.ceil(score * 10) / 10

  return {
    score: rounded,
    severity: getSeverity(rounded),
    vector: buildVector(metrics),
  }
}

function buildVector(metrics: CVSSMetrics): string {
  return `CVSS:3.1/AV:${metrics.AV}/AC:${metrics.AC}/PR:${metrics.PR}/UI:${metrics.UI}/S:${metrics.S}/C:${metrics.C}/I:${metrics.I}/A:${metrics.A}`
}

export function getSeverity(score: number): string {
  if (score === 0) return 'None'
  if (score < 4) return 'low'
  if (score < 7) return 'medium'
  if (score < 9) return 'high'
  return 'critical'
}

export function parseVector(vector: string): Partial<CVSSMetrics> {
  const metrics: Partial<CVSSMetrics> = {}
  const parts = vector.replace('CVSS:3.1/', '').split('/')
  for (const part of parts) {
    const [key, val] = part.split(':')
    if (key && val) {
      (metrics as Record<string, string>)[key] = val
    }
  }
  return metrics
}
