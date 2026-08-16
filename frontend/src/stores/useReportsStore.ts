import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as reportsApi from '@/lib/api/reports'
import type { CategoryTotal, MonthlyPoint } from '@/lib/types/reports'

export const useReportsStore = defineStore('reports', () => {
  const monthlyComparison = ref<MonthlyPoint[]>([])
  const trend = ref<MonthlyPoint[]>([])
  const expenseByCategory = ref<CategoryTotal[]>([])
  const incomeByCategory = ref<CategoryTotal[]>([])
  const real = ref(false)
  const loading = ref(false)

  async function fetch(): Promise<void> {
    loading.value = true
    try {
      const [monthly6, monthly12, expenseCats, incomeCats] = await Promise.all([
        reportsApi.getMonthlySeries(6, real.value),
        reportsApi.getMonthlySeries(12, real.value),
        reportsApi.getCategoryBreakdown('expense'),
        reportsApi.getCategoryBreakdown('income'),
      ])
      monthlyComparison.value = monthly6
      trend.value = monthly12
      expenseByCategory.value = expenseCats
      incomeByCategory.value = incomeCats
    } finally {
      loading.value = false
    }
  }

  async function setReal(value: boolean): Promise<void> {
    real.value = value
    await fetch()
  }

  return { monthlyComparison, trend, expenseByCategory, incomeByCategory, real, loading, fetch, setReal }
})
