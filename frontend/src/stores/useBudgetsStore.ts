import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as budgetsApi from '@/lib/api/budgets'
import type { Budget, BudgetCreateInput, BudgetUpdateInput } from '@/lib/types/budget'

export const useBudgetsStore = defineStore('budgets', () => {
  const budgets = ref<Budget[]>([])
  const loading = ref(false)

  async function fetch(): Promise<void> {
    loading.value = true
    try {
      budgets.value = await budgetsApi.listBudgets()
    } finally {
      loading.value = false
    }
  }

  async function create(input: BudgetCreateInput): Promise<void> {
    await budgetsApi.createBudget(input)
    await fetch()
  }

  async function update(id: number, input: BudgetUpdateInput): Promise<void> {
    await budgetsApi.updateBudget(id, input)
    await fetch()
  }

  async function remove(id: number): Promise<void> {
    await budgetsApi.deleteBudget(id)
    await fetch()
  }

  return { budgets, loading, fetch, create, update, remove }
})
