import { apiFetch } from '@/lib/api/client'
import type {
  Card,
  CardCreateInput,
  CardPayment,
  CardPaymentCreateInput,
  CardTransactionCreateInput,
  CardUpdateInput,
} from '@/lib/types/card'
import type { Transaction } from '@/lib/types/transaction'

export function listCards(): Promise<Card[]> {
  return apiFetch<Card[]>('/api/cards')
}

export function createCard(input: CardCreateInput): Promise<Card> {
  return apiFetch<Card>('/api/cards', {
    method: 'POST',
    body: JSON.stringify(input),
  })
}

export function updateCard(id: number, input: CardUpdateInput): Promise<Card> {
  return apiFetch<Card>(`/api/cards/${id}`, {
    method: 'PUT',
    body: JSON.stringify(input),
  })
}

export function deleteCard(id: number): Promise<void> {
  return apiFetch<void>(`/api/cards/${id}`, { method: 'DELETE' })
}

export function listCardTransactions(
  cardId: number,
  includeParents = false,
): Promise<Transaction[]> {
  const qs = includeParents ? '?include_parents=true' : ''
  return apiFetch<Transaction[]>(`/api/cards/${cardId}/transactions${qs}`)
}

export function createCardTransaction(
  cardId: number,
  input: CardTransactionCreateInput,
): Promise<Transaction[]> {
  return apiFetch<Transaction[]>(`/api/cards/${cardId}/transactions`, {
    method: 'POST',
    body: JSON.stringify(input),
  })
}

export function createCardPayment(
  cardId: number,
  input: CardPaymentCreateInput,
): Promise<CardPayment> {
  return apiFetch<CardPayment>(`/api/cards/${cardId}/payments`, {
    method: 'POST',
    body: JSON.stringify(input),
  })
}
