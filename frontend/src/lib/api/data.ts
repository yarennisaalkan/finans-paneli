import { apiFetch } from '@/lib/api/client'
import { getAccessToken } from '@/lib/api/tokens'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

/** CSV export blob döner (apiFetch JSON varsayar, dosya indirme için ayrı) */
export async function exportTransactionsCsv(): Promise<Blob> {
  const token = getAccessToken()
  const response = await fetch(`${API_BASE_URL}/api/data/export/transactions`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  })
  if (!response.ok) throw new Error('Dışa aktarılamadı')
  return response.blob()
}

export interface DeleteResult {
  deleted_count: number
}

export function resetAllTransactions(): Promise<DeleteResult> {
  return apiFetch<DeleteResult>('/api/data/transactions', { method: 'DELETE' })
}

export function resetAccountTransactions(accountId: number): Promise<DeleteResult> {
  return apiFetch<DeleteResult>(`/api/data/accounts/${accountId}/transactions`, { method: 'DELETE' })
}
