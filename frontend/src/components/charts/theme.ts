// echarts canvas CSS değişkeni çözemez — computed değeri okuyup gerçek renk verir.

export function cssVar(name: string, fallback = '#000000'): string {
  if (typeof window === 'undefined') return fallback
  const value = getComputedStyle(document.documentElement)
    .getPropertyValue(name)
    .trim()
  return value || fallback
}

export interface ChartTheme {
  text: string
  axis: string
  split: string
  border: string
  accent: string
  expense: string
  income: string
  warning: string
}

export function chartTheme(): ChartTheme {
  return {
    text: cssVar('--text-secondary', '#64748B'),
    axis: cssVar('--border-strong', '#CBD5E1'),
    split: cssVar('--border', '#E2E8F0'),
    border: cssVar('--border', '#E2E8F0'),
    accent: cssVar('--accent', '#7C3AED'),
    expense: cssVar('--expense', '#EF4444'),
    income: cssVar('--income', '#10B981'),
    warning: cssVar('--warning', '#F59E0B'),
  }
}
