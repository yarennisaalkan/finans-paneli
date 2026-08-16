export interface MonthlyPoint {
  year: number
  month: number
  income: string
  expense: string
}

export interface CategoryTotal {
  category_id: number | null
  name: string
  color: string
  total: string
}
