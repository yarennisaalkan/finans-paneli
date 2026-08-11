import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as recurringApi from '@/lib/api/recurring'
import type { Recurring, RecurringCreateInput } from '@/lib/types/recurring'

export const useRecurringStore = defineStore('recurring', () => {
  const items = ref<Recurring[]>([])
  const loading = ref(false)

  async function fetch(): Promise<void> {
    loading.value = true
    try {
      items.value = await recurringApi.listRecurring()
    } finally {
      loading.value = false
    }
  }

  async function create(input: RecurringCreateInput): Promise<void> {
    await recurringApi.createRecurring(input)
    await fetch()
  }

  async function remove(id: number): Promise<void> {
    await recurringApi.deleteRecurring(id)
    await fetch()
  }

  return { items, loading, fetch, create, remove }
})
