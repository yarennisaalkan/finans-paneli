export type AccountType = 'nakit' | 'vadesiz' | 'birikim'

export const ACCOUNT_TYPE_LABELS: Record<AccountType, string> = {
  nakit: 'Nakit',
  vadesiz: 'Vadesiz',
  birikim: 'Birikim',
}

export interface Account {
  id: number
  name: string
  type: AccountType
  // Para değerleri backend'den Decimal → string olarak gelir ("1000.00")
  starting_balance: string
  currency: string
  balance: string
}

export interface AccountCreateInput {
  name: string
  type: AccountType
  starting_balance?: number
}

export interface AccountUpdateInput {
  name?: string
  type?: AccountType
  starting_balance?: number
}
