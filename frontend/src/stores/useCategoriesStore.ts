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

  async function setColor(id: number, color: string): Promise<void> {
    const updated = await categoriesApi.setCategoryColor(id, color)
    const idx = categories.value.findIndex((c) => c.id === id)
    if (idx !== -1) categories.value[idx] = updated
  }

  async function resetColor(id: number): Promise<void> {
    const updated = await categoriesApi.resetCategoryColor(id)
    const idx = categories.value.findIndex((c) => c.id === id)
    if (idx !== -1) categories.value[idx] = updated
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
    setColor,
    resetColor,
  }
})
