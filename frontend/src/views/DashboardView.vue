<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { Percent, TrendingDown, TrendingUp, Wallet } from 'lucide-vue-next'
import { getLocale } from '@/i18n'
import CalendarWidget from '@/components/CalendarWidget.vue'
import IncomeExpenseBarChart from '@/components/charts/IncomeExpenseBarChart.vue'
import MonthClosingModal from '@/components/MonthClosingModal.vue'
import PieChart from '@/components/charts/PieChart.vue'
import SkeletonBlock from '@/components/ui/SkeletonBlock.vue'
import * as dashboardApi from '@/lib/api/dashboard'
import type { MonthClosingSummary, UpcomingPayment } from '@/lib/types/dashboard'
import { formatDate, formatMoney } from '@/lib/utils/format'
import { useDashboardStore } from '@/stores/useDashboardStore'
import { useReportsStore } from '@/stores/useReportsStore'

const { t } = useI18n()
const dashboardStore = useDashboardStore()
const reportsStore = useReportsStore()

const MONTH_CLOSING_KEY = 'monthClosingShown'
const closingSummary = ref<MonthClosingSummary | null>(null)

async function maybeShowMonthClosing(): Promise<void> {
  const now = new Date()
  const prev = new Date(now.getFullYear(), now.getMonth() - 1, 1)
  const key = `${prev.getFullYear()}-${String(prev.getMonth() + 1).padStart(2, '0')}`
  if (localStorage.getItem(MONTH_CLOSING_KEY) === key) return

  const summary = await dashboardApi.getMonthClosingSummary(prev.getFullYear(), prev.getMonth() + 1)
  if (Number(summary.income) === 0 && Number(summary.expense) === 0) {
    localStorage.setItem(MONTH_CLOSING_KEY, key)
    return
  }
  closingSummary.value = summary
}

function closeMonthClosing(): void {
  if (closingSummary.value) {
    const key = `${closingSummary.value.year}-${String(closingSummary.value.month).padStart(2, '0')}`
    localStorage.setItem(MONTH_CLOSING_KEY, key)
  }
  closingSummary.value = null
}

const TR_MONTHS = [
  'Oca', 'Şub', 'Mar', 'Nis', 'May', 'Haz',
  'Tem', 'Ağu', 'Eyl', 'Eki', 'Kas', 'Ara',
]
const EN_MONTHS = [
  'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
  'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec',
]

const monthlyCategories = computed(() => {
  const months = getLocale() === 'en' ? EN_MONTHS : TR_MONTHS
  return reportsStore.monthlyComparison.map((p) => `${months[p.month - 1]} ${p.year}`)
})
const monthlyIncome = computed(() => reportsStore.monthlyComparison.map((p) => Number(p.income)))
const monthlyExpense = computed(() => reportsStore.monthlyComparison.map((p) => Number(p.expense)))

const categoryPie = computed(() =>
  reportsStore.expenseByCategory.map((c) => ({ name: c.name, value: Number(c.total), color: c.color })),
)

const healthColor = computed(() => {
  const s = dashboardStore.summary?.health_score ?? 0
  if (s >= 70) return 'text-income'
  if (s >= 40) return 'text-warning'
  return 'text-expense'
})

function deltaCompact(pct: string | null): string | null {
  if (pct === null) return null
  const n = Number(pct)
  const sign = n >= 0 ? '+' : ''
  return `${sign}${n.toFixed(0)}%`
}

const sourceLabels = computed<Record<UpcomingPayment['source'], string>>(() => ({
  recurring: t('dashboard.source.recurring'),
  subscription: t('dashboard.source.subscription'),
  installment: t('dashboard.source.installment'),
}))

onMounted(async () => {
  await Promise.all([dashboardStore.fetch(), reportsStore.fetch()])
  await maybeShowMonthClosing()
})
</script>

<template>
  <div class="p-6">
    <h1 class="mb-4 text-xl font-semibold text-text-primary">{{ t('dashboard.title') }}</h1>

    <div
      v-if="dashboardStore.summary"
      class="grid grid-cols-1 gap-5 lg:grid-cols-2 lg:grid-rows-[1fr_1fr_1fr] lg:h-[calc(100vh-8rem)] lg:items-stretch"
    >
      <!-- Satır 1 sol: 4 KPI satırı, tek kart içinde -->
      <div class="flex h-full min-h-0 flex-col divide-y divide-border overflow-hidden rounded-lg border border-border bg-bg-card shadow-[var(--shadow)]">
        <div class="flex flex-1 items-center justify-between gap-2 border-l-4 border-accent px-3.5">
          <div class="flex items-center gap-2 text-text-secondary">
            <Wallet class="h-3.5 w-3.5 shrink-0" />
            <span class="text-xs">{{ t('dashboard.totalBalance') }}</span>
          </div>
          <span class="text-sm font-semibold text-text-primary">
            {{ formatMoney(dashboardStore.summary.total_balance) }}
          </span>
        </div>

        <div class="flex flex-1 items-center justify-between gap-2 px-3.5">
          <div class="flex items-center gap-2 text-text-secondary">
            <TrendingUp class="h-3.5 w-3.5 shrink-0" />
            <span class="text-xs">{{ t('dashboard.monthIncome') }}</span>
          </div>
          <div class="text-right">
            <p class="text-sm font-semibold text-income">{{ formatMoney(dashboardStore.summary.month_income) }}</p>
            <p v-if="deltaCompact(dashboardStore.summary.income_delta_pct)" class="text-[10px] text-text-muted">
              {{ deltaCompact(dashboardStore.summary.income_delta_pct) }} {{ t('dashboard.vsLastMonth') }}
            </p>
          </div>
        </div>

        <div class="flex flex-1 items-center justify-between gap-2 px-3.5">
          <div class="flex items-center gap-2 text-text-secondary">
            <TrendingDown class="h-3.5 w-3.5 shrink-0" />
            <span class="text-xs">{{ t('dashboard.monthExpense') }}</span>
          </div>
          <div class="text-right">
            <p class="text-sm font-semibold text-expense">{{ formatMoney(dashboardStore.summary.month_expense) }}</p>
            <p v-if="deltaCompact(dashboardStore.summary.expense_delta_pct)" class="text-[10px] text-text-muted">
              {{ deltaCompact(dashboardStore.summary.expense_delta_pct) }} {{ t('dashboard.vsLastMonth') }}
            </p>
          </div>
        </div>

        <div class="flex flex-1 items-center justify-between gap-2 px-3.5">
          <div class="flex items-center gap-2 text-text-secondary">
            <Percent class="h-3.5 w-3.5 shrink-0" />
            <span class="text-xs">{{ t('dashboard.savingsRate') }}</span>
          </div>
          <span class="text-sm font-semibold text-text-primary">
            %{{ Number(dashboardStore.summary.savings_rate).toFixed(0) }}
          </span>
        </div>
      </div>

      <!-- Satır 1 sağ: Takvim -->
      <CalendarWidget class="h-full min-h-0" />

      <!-- Satır 2 sol: Finansal Sağlık Skoru -->
      <div class="h-full min-h-0 overflow-y-auto rounded-lg border border-border bg-bg-card p-4 shadow-[var(--shadow)]">
        <h2 class="mb-2 text-xs font-medium text-text-secondary">{{ t('dashboard.healthScore') }}</h2>
        <p class="text-3xl font-bold" :class="healthColor">{{ dashboardStore.summary.health_score }}<span class="text-base text-text-muted">/100</span></p>
        <div class="mt-3 grid grid-cols-1 gap-x-4 gap-y-1.5 sm:grid-cols-2">
          <div v-for="m in dashboardStore.summary.health_breakdown" :key="m.key">
            <div class="flex justify-between text-xs text-text-secondary">
              <span>{{ m.label }}</span>
              <span>{{ Number(m.score).toFixed(0) }}/{{ Number(m.max_score).toFixed(0) }}</span>
            </div>
            <div class="mt-0.5 h-1.5 rounded-full bg-bg-primary">
              <div
                class="h-1.5 rounded-full bg-accent"
                :style="{ width: `${Math.min(100, (Number(m.score) / Number(m.max_score)) * 100)}%` }"
              />
            </div>
            <p class="mt-0.5 text-[11px] text-text-muted">{{ m.detail }}</p>
          </div>
        </div>
      </div>

      <!-- Satır 2 sağ: Gelir-Gider grafiği -->
      <div class="h-full min-h-0 overflow-y-auto rounded-lg border border-border bg-bg-card p-4 shadow-[var(--shadow)]">
        <h2 class="mb-2 text-xs font-medium text-text-secondary">{{ t('dashboard.incomeExpenseChart') }}</h2>
        <IncomeExpenseBarChart
          :categories="monthlyCategories"
          :income="monthlyIncome"
          :expense="monthlyExpense"
        />
      </div>

      <!-- Satır 3 sol: Gider Dağılımı -->
      <div class="h-full min-h-0 overflow-y-auto rounded-lg border border-border bg-bg-card p-4 shadow-[var(--shadow)]">
        <h2 class="mb-2 text-xs font-medium text-text-secondary">{{ t('dashboard.expenseDistribution') }}</h2>
        <PieChart :data="categoryPie" />
      </div>

      <!-- Satır 3 sağ: Yaklaşan Ödemeler -->
      <div class="h-full min-h-0 overflow-y-auto rounded-lg border border-border bg-bg-card p-4 shadow-[var(--shadow)]">
        <h2 class="mb-2 text-xs font-medium text-text-secondary">{{ t('dashboard.upcomingPayments') }}</h2>
        <div v-if="dashboardStore.summary.upcoming_payments.length === 0" class="py-6 text-center text-sm text-text-secondary">
          {{ t('dashboard.noUpcomingPayments') }}
        </div>
        <ul v-else class="divide-y divide-border">
          <li
            v-for="(p, i) in dashboardStore.summary.upcoming_payments"
            :key="i"
            class="flex items-center justify-between py-2"
          >
            <div>
              <p class="text-sm text-text-primary">{{ p.label }}</p>
              <p class="text-xs text-text-muted">
                {{ sourceLabels[p.source] }} · {{ formatDate(p.date) }} · {{ p.days_until }} {{ t('dashboard.daysLater') }}
              </p>
            </div>
            <span class="font-medium text-expense">{{ formatMoney(p.amount) }}</span>
          </li>
        </ul>
      </div>
    </div>

    <div v-else class="grid grid-cols-1 gap-4 lg:grid-cols-2">
      <div class="rounded-lg border border-border bg-bg-card p-4 shadow-[var(--shadow)]">
        <SkeletonBlock height="0.875rem" />
        <div class="mt-2"><SkeletonBlock height="1.75rem" /></div>
      </div>
      <div class="rounded-lg border border-border bg-bg-card p-4 shadow-[var(--shadow)]">
        <SkeletonBlock height="12rem" />
      </div>
      <div class="rounded-lg border border-border bg-bg-card p-4 shadow-[var(--shadow)]">
        <SkeletonBlock height="8rem" />
      </div>
      <div class="rounded-lg border border-border bg-bg-card p-4 shadow-[var(--shadow)]">
        <SkeletonBlock height="8rem" />
      </div>
    </div>

    <MonthClosingModal v-if="closingSummary" :summary="closingSummary" @close="closeMonthClosing" />
  </div>
</template>
