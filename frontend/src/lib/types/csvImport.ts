export interface SniffResult {
  headers: string[]
  row_count: number
  suggested_date_col: number | null
  suggested_desc_col: number | null
  suggested_amount_col: number | null
  sample_rows: string[][]
}

export interface DraftTransaction {
  row_index: number
  date: string | null
  description: string
  amount: string | null
  type: 'income' | 'expense'
  category_id: number | null
  category_name: string | null
  error: string | null
  is_duplicate: boolean
}

export interface ConfirmDraftInput {
  date: string
  description: string
  amount: number
  type: 'income' | 'expense'
  category_id: number | null
}

export interface ConfirmImportResult {
  imported_count: number
}
