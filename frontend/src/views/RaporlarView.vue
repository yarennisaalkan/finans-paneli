<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import IncomeExpenseBarChart from '@/components/charts/IncomeExpenseBarChart.vue'
import PieChart from '@/components/charts/PieChart.vue'
import TrendLineChart from '@/components/charts/TrendLineChart.vue'
import { useReportsStore } from '@/stores/useReportsStore'

const reportsStore = useReportsStore()
const pieKind = ref<'expense' | 'income'>('expense')

const TR_MONTHS = [
  'Oca', 'Şub', 'Mar', 'Nis', 'May', 'Haz',
  'Tem', 'Ağu', 'Eyl', 'Eki', 'Kas', 'Ara',
]

const comparisonCategories = computed(() =>
  reportsStore.monthlyComparison.map((p) => `${TR_MONTHS[p.month - 1]} ${p.year}`),
)
const comparisonIncome = computed(() => reportsStore.monthlyComparison.map((p) => Number(p.income)))
const comparisonExpense = computed(() => reportsStore.monthlyComparison.map((p) => Number(p.expense)))

const trendCategories = computed(() =>
  reportsStore.trend.map((p) => `${TR_MONTHS[p.month - 1]} ${p.year}`),
)
const trendIncome = computed(() => reportsStore.trend.map((p) => Number(p.income)))
const trendExpense = computed(() => reportsStore.trend.map((p) => Number(p.expense)))
const trendNet = computed(() => reportsStore.trend.map((p) => Number(p.income) - Number(p.expense)))

const pieData = computed(() => {
  const list = pieKind.value === 'expense' ? reportsStore.expenseByCategory : reportsStore.incomeByCategory
  return list.map((c) => ({ name: c.name, value: Number(c.total), color: c.color }))
})

onMounted(reportsStore.fetch)
</script>

<template>
  <div class="p-6">
    <div class="mb-6 flex items-center justify-between">
      <h1 class="text-xl font-semibold text-text-primary">Raporlar</h1>
      <div class="flex items-center gap-2">
        <span class="text-xs text-text-muted" title="Reel: geçmiş tutarlar TÜFE ile bugünün TL değerine çevrilir">
          Nominal / Reel
        </span>
        <div class="flex gap-1 rounded-md border border-border p-0.5">
          <button
            class="rounded px-3 py-1 text-xs font-medium transition-colors"
            :class="!reportsStore.real ? 'bg-accent text-white' : 'text-text-secondary hover:bg-bg-hover'"
            @click="reportsStore.setReal(false)"
          >
            Nominal
          </button>
          <button
            class="rounded px-3 py-1 text-xs font-medium transition-colors"
            :class="reportsStore.real ? 'bg-accent text-white' : 'text-text-secondary hover:bg-bg-hover'"
            @click="reportsStore.setReal(true)"
          >
            Reel
          </button>
        </div>
      </div>
    </div>

    <div class="space-y-6">
      <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
        <h2 class="mb-3 text-sm font-medium text-text-secondary">
          Aylık Karşılaştırma (son 6 ay{{ reportsStore.real ? ', reel' : '' }})
        </h2>
        <IncomeExpenseBarChart
          :categories="comparisonCategories"
          :income="comparisonIncome"
          :expense="comparisonExpense"
        />
      </div>

      <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
        <h2 class="mb-3 text-sm font-medium text-text-secondary">12 Aylık Trend</h2>
        <TrendLineChart
          :categories="trendCategories"
          :income="trendIncome"
          :expense="trendExpense"
          :net="trendNet"
        />
      </div>

      <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
        <div class="mb-3 flex items-center justify-between">
          <h2 class="text-sm font-medium text-text-secondary">Bu Ay Kategori Dağılımı</h2>
          <div class="flex gap-1 rounded-md border border-border p-0.5">
            <button
              class="rounded px-3 py-1 text-xs font-medium transition-colors"
              :class="pieKind === 'expense' ? 'bg-accent text-white' : 'text-text-secondary hover:bg-bg-hover'"
              @click="pieKind = 'expense'"
            >
              Gider
            </button>
            <button
              class="rounded px-3 py-1 text-xs font-medium transition-colors"
              :class="pieKind === 'income' ? 'bg-accent text-white' : 'text-text-secondary hover:bg-bg-hover'"
              @click="pieKind = 'income'"
            >
              Gelir
            </button>
          </div>
        </div>
        <PieChart :data="pieData" />
      </div>
    </div>
  </div>
</template>
