export interface HealthMetric {
  key: string
  label: string
  score: string
  max_score: string
  detail: string
}

export type UpcomingPaymentSource = 'recurring' | 'subscription' | 'installment'

export interface UpcomingPayment {
  source: UpcomingPaymentSource
  label: string
  amount: string
  date: string
  days_until: number
}

export interface ExceededBudget {
  category_name: string
  spent: string
  limit: string
}

export interface MonthClosingSummary {
  year: number
  month: number
  income: string
  expense: string
  exceeded_budgets: ExceededBudget[]
}

export interface DashboardSummary {
  total_balance: string
  month_income: string
  month_expense: string
  savings_rate: string
  income_delta_pct: string | null
  expense_delta_pct: string | null
  health_score: number
  health_breakdown: HealthMetric[]
  upcoming_payments: UpcomingPayment[]
}
