import { apiFetch } from '@/lib/api/client'
import type { DashboardSummary, MonthClosingSummary } from '@/lib/types/dashboard'

export function getDashboardSummary(): Promise<DashboardSummary> {
  return apiFetch<DashboardSummary>('/api/dashboard/summary')
}

export function getMonthClosingSummary(year: number, month: number): Promise<MonthClosingSummary> {
  return apiFetch<MonthClosingSummary>(`/api/dashboard/month-closing?year=${year}&month=${month}`)
}
