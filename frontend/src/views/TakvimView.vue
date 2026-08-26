<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { dayCategoryDots, gridDateRange, monthGrid, TR_WEEKDAYS_SHORT, type CalendarDay } from '@/lib/business/calendar'
import * as calendarApi from '@/lib/api/calendar'
import * as transactionsApi from '@/lib/api/transactions'
import type { CalendarEvent } from '@/lib/types/calendarEvent'
import type { Transaction } from '@/lib/types/transaction'
import { formatMoney, formatMonth } from '@/lib/utils/format'
import { useCategoriesStore } from '@/stores/useCategoriesStore'

const categoriesStore = useCategoriesStore()

const today = new Date()
const year = ref(today.getFullYear())
const month = ref(today.getMonth() + 1) // 1-12

const transactions = ref<Transaction[]>([])
const events = ref<CalendarEvent[]>([])
const loading = ref(false)
const selectedDate = ref<string | null>(null)

const eventTypeLabels: Record<CalendarEvent['type'], string> = {
  subscription: 'Abonelik',
  recurring: 'Tekrarlayan İşlem',
  goal_estimate: 'Hedef Tahmini',
}

const weeks = computed(() => monthGrid(year.value, month.value, transactions.value, events.value, today))
const selectedDay = computed<CalendarDay | null>(() => {
  if (!selectedDate.value) return null
  for (const w of weeks.value) {
    const found = w.find((d) => d.date === selectedDate.value)
    if (found) return found
  }
  return null
})

const legend = computed(() => {
  const seen = new Map<string, { color: string; name: string }>()
  for (const c of categoriesStore.categories) {
    seen.set(c.id.toString(), { color: c.color, name: c.name })
  }
  return [...seen.values()].sort((a, b) => a.name.localeCompare(b.name, 'tr'))
})

async function load(): Promise<void> {
  loading.value = true
  try {
    const { start, end } = gridDateRange(year.value, month.value)
    const [txs, evs] = await Promise.all([
      transactionsApi.listTransactions({ date_from: start, date_to: end }),
      calendarApi.getEventsInRange(start, end),
    ])
    transactions.value = txs
    events.value = evs
  } finally {
    loading.value = false
  }
}

function prevMonth(): void {
  if (month.value === 1) {
    month.value = 12
    year.value -= 1
  } else {
    month.value -= 1
  }
}

function nextMonth(): void {
  if (month.value === 12) {
    month.value = 1
    year.value += 1
  } else {
    month.value += 1
  }
}

function selectDay(day: CalendarDay): void {
  selectedDate.value = selectedDate.value === day.date ? null : day.date
}

watch([year, month], load)

onMounted(async () => {
  await Promise.all([load(), categoriesStore.fetch()])
})
</script>

<template>
  <div class="p-6">
    <div class="mb-6 flex items-center justify-between">
      <h1 class="text-xl font-semibold text-text-primary">Takvim</h1>
      <div class="flex items-center gap-3">
        <button
          class="rounded-md border border-border px-3 py-1.5 text-sm text-text-secondary transition-colors hover:bg-bg-hover"
          @click="prevMonth"
        >
          ← Önceki
        </button>
        <span class="min-w-[9rem] text-center text-sm font-medium text-text-primary">
          {{ formatMonth(`${year}-${String(month).padStart(2, '0')}`) }}
        </span>
        <button
          class="rounded-md border border-border px-3 py-1.5 text-sm text-text-secondary transition-colors hover:bg-bg-hover"
          @click="nextMonth"
        >
          Sonraki →
        </button>
      </div>
    </div>

    <!-- Takvim ızgarası -->
    <div class="overflow-hidden rounded-lg border border-border bg-bg-card shadow-[var(--shadow)]">
      <div class="grid grid-cols-7 border-b border-border bg-bg-primary">
        <div
          v-for="wd in TR_WEEKDAYS_SHORT"
          :key="wd"
          class="px-2 py-2 text-center text-xs font-medium text-text-muted"
        >
          {{ wd }}
        </div>
      </div>
      <div v-for="(week, wi) in weeks" :key="wi" class="grid grid-cols-7 border-b border-border last:border-0">
        <button
          v-for="day in week"
          :key="day.date"
          type="button"
          class="flex min-h-[5.5rem] flex-col items-start gap-1 border-r border-border p-2 text-left transition-colors last:border-r-0 hover:bg-bg-hover"
          :class="[
            !day.inCurrentMonth && 'bg-bg-primary text-text-muted',
            selectedDate === day.date && 'bg-accent-light',
          ]"
          @click="selectDay(day)"
        >
          <span
            class="flex h-6 w-6 items-center justify-center rounded-full text-xs"
            :class="day.isToday ? 'bg-accent font-semibold text-white' : 'text-text-secondary'"
          >
            {{ day.dayNumber }}
          </span>
          <div class="flex flex-wrap gap-1">
            <span
              v-for="dot in dayCategoryDots(day)"
              :key="dot.name"
              class="h-2 w-2 rounded-full"
              :style="{ backgroundColor: dot.color }"
              :title="dot.name"
            />
          </div>
          <span v-if="day.totalExpense > 0" class="mt-auto text-[11px] text-expense">
            -{{ formatMoney(day.totalExpense) }}
          </span>
          <span v-if="day.totalIncome > 0" class="text-[11px] text-income">
            +{{ formatMoney(day.totalIncome) }}
          </span>
        </button>
      </div>
    </div>

    <!-- Kategori lejantı -->
    <div class="mt-4 flex flex-wrap gap-x-4 gap-y-2 rounded-lg border border-border bg-bg-card p-4 shadow-[var(--shadow)]">
      <div v-for="c in legend" :key="c.name" class="flex items-center gap-1.5 text-xs text-text-secondary">
        <span class="h-2.5 w-2.5 rounded-full" :style="{ backgroundColor: c.color }" />
        {{ c.name }}
      </div>
    </div>

    <!-- Seçili gün detayı -->
    <div v-if="selectedDay" class="mt-4 rounded-lg border border-border bg-bg-card p-4 shadow-[var(--shadow)]">
      <h2 class="mb-3 text-sm font-medium text-text-secondary">{{ selectedDay.date }}</h2>
      <div
        v-if="selectedDay.transactions.length === 0 && selectedDay.events.length === 0"
        class="text-sm text-text-muted"
      >
        Bu gün için kayıt yok.
      </div>
      <ul v-else class="space-y-2">
        <li
          v-for="t in selectedDay.transactions"
          :key="`t${t.id}`"
          class="flex items-center justify-between text-sm"
        >
          <div class="flex items-center gap-2">
            <span
              class="h-2.5 w-2.5 shrink-0 rounded-full"
              :style="{ backgroundColor: t.category?.color ?? '#94A3B8' }"
            />
            <span class="text-text-primary">{{ t.category?.name ?? 'Kategorisiz' }}</span>
            <span class="text-text-muted">{{ t.note || t.merchant || '' }}</span>
          </div>
          <span :class="t.type === 'income' ? 'text-income' : 'text-expense'">
            {{ t.type === 'income' ? '+' : '-' }}{{ formatMoney(t.amount) }}
          </span>
        </li>
        <li
          v-for="(e, i) in selectedDay.events"
          :key="`e${i}`"
          class="flex items-center justify-between text-sm"
        >
          <div class="flex items-center gap-2">
            <span
              class="h-2.5 w-2.5 shrink-0 rounded-full"
              :style="{ backgroundColor: e.category_color ?? '#94A3B8' }"
            />
            <span class="text-text-primary">{{ eventTypeLabels[e.type] }}</span>
            <span class="text-text-muted">{{ e.label }}</span>
          </div>
          <span v-if="e.amount" class="text-text-secondary">{{ formatMoney(e.amount) }}</span>
        </li>
      </ul>
    </div>
  </div>
</template>
