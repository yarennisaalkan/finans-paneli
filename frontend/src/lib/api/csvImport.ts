import { apiFetch } from '@/lib/api/client'
import type {
  ConfirmDraftInput,
  ConfirmImportResult,
  DraftTransaction,
  SniffResult,
} from '@/lib/types/csvImport'

export function sniffCsv(file: File): Promise<SniffResult> {
  const form = new FormData()
  form.append('file', file)
  return apiFetch<SniffResult>('/api/csv-import/sniff', { method: 'POST', body: form })
}

export function previewCsv(
  file: File,
  dateCol: number,
  descCol: number,
  amountCol: number,
): Promise<DraftTransaction[]> {
  const form = new FormData()
  form.append('file', file)
  form.append('date_col', String(dateCol))
  form.append('desc_col', String(descCol))
  form.append('amount_col', String(amountCol))
  return apiFetch<DraftTransaction[]>('/api/csv-import/preview', { method: 'POST', body: form })
}

export function confirmImport(
  accountId: number,
  drafts: ConfirmDraftInput[],
): Promise<ConfirmImportResult> {
  return apiFetch<ConfirmImportResult>('/api/csv-import/confirm', {
    method: 'POST',
    body: JSON.stringify({ account_id: accountId, drafts }),
  })
}
