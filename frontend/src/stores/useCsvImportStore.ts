import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as csvImportApi from '@/lib/api/csvImport'
import type { ConfirmDraftInput, DraftTransaction, SniffResult } from '@/lib/types/csvImport'

export const useCsvImportStore = defineStore('csvImport', () => {
  const sniffResult = ref<SniffResult | null>(null)
  const drafts = ref<DraftTransaction[]>([])
  const loading = ref(false)

  async function sniff(file: File): Promise<void> {
    loading.value = true
    try {
      sniffResult.value = await csvImportApi.sniffCsv(file)
      drafts.value = []
    } finally {
      loading.value = false
    }
  }

  async function preview(file: File, dateCol: number, descCol: number, amountCol: number): Promise<void> {
    loading.value = true
    try {
      drafts.value = await csvImportApi.previewCsv(file, dateCol, descCol, amountCol)
    } finally {
      loading.value = false
    }
  }

  async function confirm(accountId: number, input: ConfirmDraftInput[]): Promise<number> {
    const result = await csvImportApi.confirmImport(accountId, input)
    return result.imported_count
  }

  function reset(): void {
    sniffResult.value = null
    drafts.value = []
  }

  return { sniffResult, drafts, loading, sniff, preview, confirm, reset }
})
