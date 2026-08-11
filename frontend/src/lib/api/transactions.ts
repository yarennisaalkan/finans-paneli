import { apiFetch } from '@/lib/api/client'
import type {
  Transaction,
  TransactionCreateInput,
  TransactionFilters,
  TransferCreateInput,
} from '@/lib/types/transaction'

function buildQuery(filters: TransactionFilters): string {
  const params = new URLSearchParams()
  if (filters.account_id != null) params.set('account_id', String(filters.account_id))
  if (filters.category_id != null) params.set('category_id', String(filters.category_id))
  if (filters.type) params.set('type', filters.type)
  if (filters.search) params.set('search', filters.search)
  if (filters.date_from) params.set('date_from', filters.date_from)
  if (filters.date_to) params.set('date_to', filters.date_to)
  if (filters.exclude_transfers) params.set('exclude_transfers', 'true')
  const qs = params.toString()
  return qs ? `?${qs}` : ''
}

export function listTransactions(
  filters: TransactionFilters = {},
): Promise<Transaction[]> {
  return apiFetch<Transaction[]>(`/api/transactions${buildQuery(filters)}`)
}

export function createTransaction(
  input: TransactionCreateInput,
): Promise<Transaction> {
  return apiFetch<Transaction>('/api/transactions', {
    method: 'POST',
    body: JSON.stringify(input),
  })
}

export function updateTransaction(
  id: number,
  input: Partial<TransactionCreateInput>,
): Promise<Transaction> {
  return apiFetch<Transaction>(`/api/transactions/${id}`, {
    method: 'PUT',
    body: JSON.stringify(input),
  })
}

export function deleteTransaction(id: number): Promise<void> {
  return apiFetch<void>(`/api/transactions/${id}`, { method: 'DELETE' })
}

export function createTransfer(
  input: TransferCreateInput,
): Promise<Transaction[]> {
  return apiFetch<Transaction[]>('/api/transactions/transfer', {
    method: 'POST',
    body: JSON.stringify(input),
  })
}
