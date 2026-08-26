export type CategoryKind = 'income' | 'expense'

export interface Category {
  id: number
  slug: string
  name: string
  kind: CategoryKind
  color: string
  default_color: string
  is_custom: boolean
}

export interface CategoryCreateInput {
  name: string
  kind: CategoryKind
  color: string
}
