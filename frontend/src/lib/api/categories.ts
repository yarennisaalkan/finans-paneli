import { apiFetch } from '@/lib/api/client'
import type { Category, CategoryCreateInput } from '@/lib/types/category'

export function listCategories(): Promise<Category[]> {
  return apiFetch<Category[]>('/api/categories')
}

export function createCategory(input: CategoryCreateInput): Promise<Category> {
  return apiFetch<Category>('/api/categories', {
    method: 'POST',
    body: JSON.stringify(input),
  })
}

export function deleteCategory(id: number): Promise<void> {
  return apiFetch<void>(`/api/categories/${id}`, { method: 'DELETE' })
}

export function setCategoryColor(id: number, color: string): Promise<Category> {
  return apiFetch<Category>(`/api/categories/${id}/color`, {
    method: 'PUT',
    body: JSON.stringify({ color }),
  })
}

export function resetCategoryColor(id: number): Promise<Category> {
  return apiFetch<Category>(`/api/categories/${id}/color`, { method: 'DELETE' })
}
