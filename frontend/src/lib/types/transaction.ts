import type { Category } from '@/lib/types/category'

export type TransactionType = 'income' | 'expense'

export interface Transaction {
  id: number
  account_id: number | null
  card_id: number | null
  category_id: number | null
  category: Category | null
  type: TransactionType
  amount: string
  date: string // YYYY-MM-DD
  note: string | null
  merchant: string | null
  transfer_group_id: string | null
  installment_parent_id: number | null
  installment_no: number | null
  installment_count: number | null
  card_payment_id: number | null
}

export interface TransactionCreateInput {
  account_id: number
  type: TransactionType
  amount: number
  date: string
  note?: string | null
  merchant?: string | null
  category_id?: number | null
}

export interface TransferCreateInput {
  from_account_id: number
  to_account_id: number
  amount: number
  date: string
  note?: string | null
}

export interface TransactionFilters {
  account_id?: number
  category_id?: number
  type?: TransactionType
  search?: string
  date_from?: string
  date_to?: string
  exclude_transfers?: boolean
}
