import { apiFetch } from '@/lib/api/client'
import type {
  Investment,
  InvestmentCreateInput,
  InvestmentTransaction,
  InvestmentTransactionCreateInput,
  PriceInfo,
} from '@/lib/types/investment'

export function listCurrentPrices(): Promise<PriceInfo[]> {
  return apiFetch<PriceInfo[]>('/api/investments/prices')
}

export function listInvestments(): Promise<Investment[]> {
  return apiFetch<Investment[]>('/api/investments')
}

export function createInvestment(input: InvestmentCreateInput): Promise<Investment> {
  return apiFetch<Investment>('/api/investments', {
    method: 'POST',
    body: JSON.stringify(input),
  })
}

export function deleteInvestment(id: number): Promise<void> {
  return apiFetch<void>(`/api/investments/${id}`, { method: 'DELETE' })
}

export function createInvestmentTransaction(
  investmentId: number,
  input: InvestmentTransactionCreateInput,
): Promise<Investment> {
  return apiFetch<Investment>(`/api/investments/${investmentId}/transactions`, {
    method: 'POST',
    body: JSON.stringify(input),
  })
}

export function listInvestmentTransactions(
  investmentId: number,
): Promise<InvestmentTransaction[]> {
  return apiFetch<InvestmentTransaction[]>(`/api/investments/${investmentId}/transactions`)
}
