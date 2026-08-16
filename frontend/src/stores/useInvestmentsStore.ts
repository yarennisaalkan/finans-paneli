import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import * as investmentsApi from '@/lib/api/investments'
import type {
  Investment,
  InvestmentCreateInput,
  InvestmentTransaction,
  InvestmentTransactionCreateInput,
  PriceInfo,
} from '@/lib/types/investment'

export const useInvestmentsStore = defineStore('investments', () => {
  const investments = ref<Investment[]>([])
  const currentPrices = ref<PriceInfo[]>([])
  const transactionsByInvestment = ref<Record<number, InvestmentTransaction[]>>({})
  const loading = ref(false)

  const totalMarketValue = computed(() =>
    investments.value.reduce((sum, i) => sum + Number(i.market_value), 0),
  )
  const totalUnrealizedPnl = computed(() =>
    investments.value.reduce((sum, i) => sum + Number(i.unrealized_pnl), 0),
  )
  const totalRealizedPnl = computed(() =>
    investments.value.reduce((sum, i) => sum + Number(i.realized_pnl), 0),
  )

  async function fetch(): Promise<void> {
    loading.value = true
    try {
      investments.value = await investmentsApi.listInvestments()
    } finally {
      loading.value = false
    }
  }

  async function fetchCurrentPrices(): Promise<void> {
    currentPrices.value = await investmentsApi.listCurrentPrices()
  }

  async function create(input: InvestmentCreateInput): Promise<void> {
    await investmentsApi.createInvestment(input)
    await fetch()
  }

  async function remove(id: number): Promise<void> {
    await investmentsApi.deleteInvestment(id)
    await fetch()
  }

  async function addTransaction(
    investmentId: number,
    input: InvestmentTransactionCreateInput,
  ): Promise<void> {
    await investmentsApi.createInvestmentTransaction(investmentId, input)
    await fetch()
    await fetchTransactions(investmentId)
  }

  async function fetchTransactions(investmentId: number): Promise<void> {
    transactionsByInvestment.value[investmentId] =
      await investmentsApi.listInvestmentTransactions(investmentId)
  }

  return {
    investments,
    currentPrices,
    transactionsByInvestment,
    loading,
    totalMarketValue,
    totalUnrealizedPnl,
    totalRealizedPnl,
    fetch,
    fetchCurrentPrices,
    fetchTransactions,
    create,
    remove,
    addTransaction,
  }
})
