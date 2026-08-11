import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import * as categoriesApi from '@/lib/api/categories'
import type { Category, CategoryCreateInput } from '@/lib/types/category'

export const useCategoriesStore = defineStore('categories', () => {
  const categories = ref<Category[]>([])
  const loading = ref(false)

  const incomeCategories = computed(() =>
    categories.value.filter((c) => c.kind === 'income'),
  )
  const expenseCategories = computed(() =>
    categories.value.filter((c) => c.kind === 'expense'),
  )

  function byId(id: number | null): Category | undefined {
    if (id == null) return undefined
    return categories.value.find((c) => c.id === id)
  }

  async function fetch(): Promise<void> {
    loading.value = true
    try {
      categories.value = await categoriesApi.listCategories()
    } finally {
      loading.value = false
    }
  }

  async function create(input: CategoryCreateInput): Promise<void> {
    await categoriesApi.createCategory(input)
    await fetch()
  }

  async function remove(id: number): Promise<void> {
    await categoriesApi.deleteCategory(id)
    await fetch()
  }

  return {
    categories,
    loading,
    incomeCategories,
    expenseCategories,
    byId,
    fetch,
    create,
    remove,
  }
})
