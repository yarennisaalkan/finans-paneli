export type BillingCycle = 'monthly' | 'yearly'

export const BILLING_CYCLE_LABELS: Record<BillingCycle, string> = {
  monthly: 'Aylık',
  yearly: 'Yıllık',
}

export interface Subscription {
  id: number
  name: string
  amount: string
  billing_cycle: BillingCycle
  next_billing_date: string
  trial_end_date: string | null
  account_id: number | null
  card_id: number | null
  category_id: number | null
  is_active: boolean
  annual_cost: string
  trial_days_remaining: number | null
}

export interface SubscriptionCreateInput {
  name: string
  amount: number
  billing_cycle: BillingCycle
  next_billing_date: string
  trial_end_date?: string | null
  account_id?: number | null
  card_id?: number | null
  category_id?: number | null
}

export interface SubscriptionUpdateInput {
  name?: string
  amount?: number
  billing_cycle?: BillingCycle
  next_billing_date?: string
  trial_end_date?: string | null
  category_id?: number | null
  is_active?: boolean
}
