export type BudgetState = 'normal' | 'warning' | 'danger'

export interface Budget {
  id: number
  category_id: number
  category_name: string
  category_color: string
  monthly_limit: string
  rollover_enabled: boolean
  spent: string
  rollover_amount: string
  effective_limit: string
  progress_ratio: string
  state: BudgetState
}

export interface BudgetCreateInput {
  category_id: number
  monthly_limit: number
  rollover_enabled: boolean
}

export interface BudgetUpdateInput {
  monthly_limit?: number
  rollover_enabled?: boolean
}
