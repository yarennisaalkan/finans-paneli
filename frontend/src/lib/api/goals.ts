import { apiFetch } from '@/lib/api/client'
import type {
  Goal,
  GoalContribution,
  GoalContributionCreateInput,
  GoalCreateInput,
  GoalUpdateInput,
} from '@/lib/types/goal'

export function listGoals(): Promise<Goal[]> {
  return apiFetch<Goal[]>('/api/goals')
}

export function createGoal(input: GoalCreateInput): Promise<Goal> {
  return apiFetch<Goal>('/api/goals', {
    method: 'POST',
    body: JSON.stringify(input),
  })
}

export function updateGoal(id: number, input: GoalUpdateInput): Promise<Goal> {
  return apiFetch<Goal>(`/api/goals/${id}`, {
    method: 'PUT',
    body: JSON.stringify(input),
  })
}

export function deleteGoal(id: number): Promise<void> {
  return apiFetch<void>(`/api/goals/${id}`, { method: 'DELETE' })
}

export function addContribution(
  goalId: number,
  input: GoalContributionCreateInput,
): Promise<Goal> {
  return apiFetch<Goal>(`/api/goals/${goalId}/contributions`, {
    method: 'POST',
    body: JSON.stringify(input),
  })
}

export function listContributions(goalId: number): Promise<GoalContribution[]> {
  return apiFetch<GoalContribution[]>(`/api/goals/${goalId}/contributions`)
}
