import { apiFetch } from '@/lib/api/client'
import type { CategoryTotal, MonthlyPoint } from '@/lib/types/reports'

export function getMonthlySeries(months: number, real = false): Promise<MonthlyPoint[]> {
  return apiFetch<MonthlyPoint[]>(`/api/reports/monthly?months=${months}&real=${real}`)
}

export function getCategoryBreakdown(
  kind: 'income' | 'expense' = 'expense',
): Promise<CategoryTotal[]> {
  return apiFetch<CategoryTotal[]>(`/api/reports/category-breakdown?kind=${kind}`)
}
