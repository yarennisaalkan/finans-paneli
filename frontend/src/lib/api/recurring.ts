import { apiFetch } from '@/lib/api/client'
import type { Recurring, RecurringCreateInput } from '@/lib/types/recurring'

export function listRecurring(): Promise<Recurring[]> {
  return apiFetch<Recurring[]>('/api/recurring')
}

export function createRecurring(
  input: RecurringCreateInput,
): Promise<Recurring> {
  return apiFetch<Recurring>('/api/recurring', {
    method: 'POST',
    body: JSON.stringify(input),
  })
}

export function deleteRecurring(id: number): Promise<void> {
  return apiFetch<void>(`/api/recurring/${id}`, { method: 'DELETE' })
}
