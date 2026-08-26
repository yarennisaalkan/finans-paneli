<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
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

function deltaLabel(pct: string | null): string | null {
  if (pct === null) return null
  const n = Number(pct)
  const sign = n >= 0 ? '+' : ''
  return `${sign}${n.toFixed(0)}% ${t('dashboard.vsLastMonth')}`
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
    <h1 class="mb-6 text-xl font-semibold text-text-primary">{{ t('dashboard.title') }}</h1>

    <div v-if="dashboardStore.summary" class="space-y-6">
      <!-- Satır 1: [Bakiye+Gelir] [Gider+Tasarruf] [Takvim — geniş, uzun] -->
      <div class="grid grid-cols-1 gap-6 lg:grid-cols-[1fr_1fr_2fr] lg:items-stretch">
        <div class="flex flex-col justify-between gap-6">
          <div class="flex-1 rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
            <p class="text-sm text-text-secondary">{{ t('dashboard.totalBalance') }}</p>
            <p class="mt-1 text-2xl font-semibold text-text-primary">
              {{ formatMoney(dashboardStore.summary.total_balance) }}
            </p>
          </div>
          <div class="flex-1 rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
            <p class="text-sm text-text-secondary">{{ t('dashboard.monthIncome') }}</p>
            <p class="mt-1 text-2xl font-semibold text-income">
              {{ formatMoney(dashboardStore.summary.month_income) }}
            </p>
            <p v-if="deltaLabel(dashboardStore.summary.income_delta_pct)" class="mt-1 text-xs text-text-muted">
              {{ deltaLabel(dashboardStore.summary.income_delta_pct) }}
            </p>
          </div>
        </div>

        <div class="flex flex-col justify-between gap-6">
          <div class="flex-1 rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
            <p class="text-sm text-text-secondary">{{ t('dashboard.monthExpense') }}</p>
            <p class="mt-1 text-2xl font-semibold text-expense">
              {{ formatMoney(dashboardStore.summary.month_expense) }}
            </p>
            <p v-if="deltaLabel(dashboardStore.summary.expense_delta_pct)" class="mt-1 text-xs text-text-muted">
              {{ deltaLabel(dashboardStore.summary.expense_delta_pct) }}
            </p>
          </div>
          <div class="flex-1 rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
            <p class="text-sm text-text-secondary">{{ t('dashboard.savingsRate') }}</p>
            <p class="mt-1 text-2xl font-semibold text-text-primary">
              %{{ Number(dashboardStore.summary.savings_rate).toFixed(0) }}
            </p>
          </div>
        </div>

        <CalendarWidget class="h-full" />
      </div>

      <!-- Satır 2: [Finansal Sağlık Skoru — geniş] [Gelir-Gider grafiği] -->
      <div class="grid grid-cols-1 gap-6 lg:grid-cols-[1fr_1fr_2fr]">
        <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)] lg:col-span-2">
          <h2 class="mb-3 text-sm font-medium text-text-secondary">{{ t('dashboard.healthScore') }}</h2>
          <p class="text-4xl font-bold" :class="healthColor">{{ dashboardStore.summary.health_score }}<span class="text-lg text-text-muted">/100</span></p>
          <div class="mt-4 grid grid-cols-1 gap-x-6 gap-y-2 sm:grid-cols-2">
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

        <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
          <h2 class="mb-3 text-sm font-medium text-text-secondary">{{ t('dashboard.incomeExpenseChart') }}</h2>
          <IncomeExpenseBarChart
            :categories="monthlyCategories"
            :income="monthlyIncome"
            :expense="monthlyExpense"
          />
        </div>
      </div>

      <!-- Satır 3: [Gider Dağılımı — geniş] [Yaklaşan Ödemeler] -->
      <div class="grid grid-cols-1 gap-6 lg:grid-cols-[1fr_1fr_2fr]">
        <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)] lg:col-span-2">
          <h2 class="mb-3 text-sm font-medium text-text-secondary">{{ t('dashboard.expenseDistribution') }}</h2>
          <PieChart :data="categoryPie" />
        </div>

        <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
          <h2 class="mb-3 text-sm font-medium text-text-secondary">{{ t('dashboard.upcomingPayments') }}</h2>
          <div v-if="dashboardStore.summary.upcoming_payments.length === 0" class="py-6 text-center text-sm text-text-secondary">
            {{ t('dashboard.noUpcomingPayments') }}
          </div>
          <ul v-else class="divide-y divide-border">
            <li
              v-for="(p, i) in dashboardStore.summary.upcoming_payments"
              :key="i"
              class="flex items-center justify-between py-2.5"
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
    </div>

    <div v-else class="space-y-6">
      <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div v-for="i in 4" :key="i" class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
          <SkeletonBlock height="0.875rem" />
          <div class="mt-2"><SkeletonBlock height="1.75rem" /></div>
        </div>
      </div>
      <div class="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)] lg:col-span-1">
          <SkeletonBlock height="12rem" />
        </div>
        <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)] lg:col-span-2">
          <SkeletonBlock height="12rem" />
        </div>
      </div>
    </div>

    <MonthClosingModal v-if="closingSummary" :summary="closingSummary" @close="closeMonthClosing" />
  </div>
</template>
