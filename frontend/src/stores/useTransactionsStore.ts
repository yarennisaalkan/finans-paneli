import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as txApi from '@/lib/api/transactions'
import type {
  Transaction,
  TransactionCreateInput,
  TransactionFilters,
  TransferCreateInput,
} from '@/lib/types/transaction'

export const useTransactionsStore = defineStore('transactions', () => {
  const transactions = ref<Transaction[]>([])
  const loading = ref(false)
  const filters = ref<TransactionFilters>({})

  async function fetch(): Promise<void> {
    loading.value = true
    try {
      transactions.value = await txApi.listTransactions(filters.value)
    } finally {
      loading.value = false
    }
  }

  function setFilters(next: TransactionFilters): void {
    filters.value = next
  }

  async function create(input: TransactionCreateInput): Promise<void> {
    await txApi.createTransaction(input)
    await fetch()
  }

  async function update(
    id: number,
    input: Partial<TransactionCreateInput>,
  ): Promise<void> {
    await txApi.updateTransaction(id, input)
    await fetch()
  }

  async function remove(id: number): Promise<void> {
    await txApi.deleteTransaction(id)
    await fetch()
  }

  async function transfer(input: TransferCreateInput): Promise<void> {
    await txApi.createTransfer(input)
    await fetch()
  }

  return {
    transactions,
    loading,
    filters,
    fetch,
    setFilters,
    create,
    update,
    remove,
    transfer,
  }
})
