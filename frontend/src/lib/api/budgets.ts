import { apiFetch } from '@/lib/api/client'
import type {
  Budget,
  BudgetCreateInput,
  BudgetUpdateInput,
} from '@/lib/types/budget'

export function listBudgets(): Promise<Budget[]> {
  return apiFetch<Budget[]>('/api/budgets')
}

export function createBudget(input: BudgetCreateInput): Promise<Budget> {
  return apiFetch<Budget>('/api/budgets', {
    method: 'POST',
    body: JSON.stringify(input),
  })
}

export function updateBudget(id: number, input: BudgetUpdateInput): Promise<Budget> {
  return apiFetch<Budget>(`/api/budgets/${id}`, {
    method: 'PUT',
    body: JSON.stringify(input),
  })
}

export function deleteBudget(id: number): Promise<void> {
  return apiFetch<void>(`/api/budgets/${id}`, { method: 'DELETE' })
}
