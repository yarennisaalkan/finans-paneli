import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as goalsApi from '@/lib/api/goals'
import type {
  Goal,
  GoalContributionCreateInput,
  GoalCreateInput,
  GoalUpdateInput,
} from '@/lib/types/goal'

export const useGoalsStore = defineStore('goals', () => {
  const goals = ref<Goal[]>([])
  const loading = ref(false)

  async function fetch(): Promise<void> {
    loading.value = true
    try {
      goals.value = await goalsApi.listGoals()
    } finally {
      loading.value = false
    }
  }

  async function create(input: GoalCreateInput): Promise<void> {
    await goalsApi.createGoal(input)
    await fetch()
  }

  async function update(id: number, input: GoalUpdateInput): Promise<void> {
    await goalsApi.updateGoal(id, input)
    await fetch()
  }

  async function remove(id: number): Promise<void> {
    await goalsApi.deleteGoal(id)
    await fetch()
  }

  async function contribute(id: number, input: GoalContributionCreateInput): Promise<void> {
    await goalsApi.addContribution(id, input)
    await fetch()
  }

  return { goals, loading, fetch, create, update, remove, contribute }
})
