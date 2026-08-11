import type { TransactionType } from '@/lib/types/transaction'

export type Frequency = 'daily' | 'weekly' | 'monthly' | 'yearly'

export const FREQUENCY_LABELS: Record<Frequency, string> = {
  daily: 'Günlük',
  weekly: 'Haftalık',
  monthly: 'Aylık',
  yearly: 'Yıllık',
}

export interface Recurring {
  id: number
  account_id: number
  category_id: number | null
  type: TransactionType
  amount: string
  frequency: Frequency
  next_due_date: string
  note: string | null
  merchant: string | null
  active: boolean
}

export interface RecurringCreateInput {
  account_id: number
  type: TransactionType
  amount: number
  frequency: Frequency
  next_due_date: string
  note?: string | null
  merchant?: string | null
  category_id?: number | null
}
