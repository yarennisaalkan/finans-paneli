export interface Card {
  id: number
  name: string
  credit_limit: string
  statement_day: number
  due_day: number
  current_debt: string
  available_limit: string
}

export interface CardCreateInput {
  name: string
  credit_limit: number
  statement_day: number
  due_day: number
}

export interface CardUpdateInput {
  name?: string
  credit_limit?: number
  statement_day?: number
  due_day?: number
}

export interface CardTransactionCreateInput {
  amount: number
  date: string
  installment_count?: number | null
  note?: string | null
  merchant?: string | null
  category_id?: number | null
}

export interface CardPayment {
  id: number
  card_id: number
  account_id: number
  amount: string
  date: string
}

export interface CardPaymentCreateInput {
  account_id: number
  amount: number
  date: string
}
