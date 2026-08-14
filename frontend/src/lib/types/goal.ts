export interface Goal {
  id: number
  name: string
  target_amount: string
  linked_account_id: number | null
  current_amount: string
  progress_ratio: string
  remaining_amount: string
  estimated_completion_date: string | null
}

export interface GoalCreateInput {
  name: string
  target_amount: number
  linked_account_id?: number | null
}

export interface GoalUpdateInput {
  name?: string
  target_amount?: number
  linked_account_id?: number | null
}

export interface GoalContribution {
  id: number
  goal_id: number
  amount: string
  date: string
  note: string | null
}

export interface GoalContributionCreateInput {
  amount: number
  date: string
  note?: string | null
}
