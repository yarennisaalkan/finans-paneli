<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import * as calendarApi from '@/lib/api/calendar'
import { dayCategoryDots, gridDateRange, monthGrid, TR_WEEKDAYS_SHORT, type CalendarDay } from '@/lib/business/calendar'
import * as transactionsApi from '@/lib/api/transactions'
import type { CalendarEvent } from '@/lib/types/calendarEvent'
import type { Transaction } from '@/lib/types/transaction'
import { formatMoney, formatMonth } from '@/lib/utils/format'

const today = new Date()
const transactions = ref<Transaction[]>([])
const events = ref<CalendarEvent[]>([])
const selectedDate = ref<string | null>(null)

const weeks = computed(() =>
  monthGrid(today.getFullYear(), today.getMonth() + 1, transactions.value, events.value, today),
)
const monthLabel = formatMonth(`${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, '0')}`)

const selectedDay = computed<CalendarDay | null>(() => {
  if (!selectedDate.value) return null
  for (const w of weeks.value) {
    const found = w.find((d) => d.date === selectedDate.value)
    if (found) return found
  }
  return null
})

const eventTypeLabels: Record<CalendarEvent['type'], string> = {
  subscription: 'Abonelik',
  recurring: 'Tekrarlayan İşlem',
  goal_estimate: 'Hedef Tahmini',
}

function toggleDay(day: CalendarDay): void {
  selectedDate.value = selectedDate.value === day.date ? null : day.date
}

onMounted(async () => {
  const { start, end } = gridDateRange(today.getFullYear(), today.getMonth() + 1)
  const [txs, evs] = await Promise.all([
    transactionsApi.listTransactions({ date_from: start, date_to: end }),
    calendarApi.getEventsInRange(start, end),
  ])
  transactions.value = txs
  events.value = evs
})
</script>

<template>
  <div class="relative rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
    <div class="mb-3 flex items-center justify-between">
      <h2 class="text-sm font-medium text-text-secondary">Takvim — {{ monthLabel }}</h2>
      <RouterLink to="/takvim" class="text-xs text-accent hover:text-accent-hover">Tümünü Gör →</RouterLink>
    </div>

    <div class="grid grid-cols-7 gap-0.5 text-center text-[10px] text-text-muted">
      <span v-for="wd in TR_WEEKDAYS_SHORT" :key="wd">{{ wd[0] }}</span>
    </div>

    <div class="mt-1 grid grid-cols-7 gap-0.5">
      <template v-for="week in weeks" :key="week[0].date">
        <button
          v-for="day in week"
          :key="day.date"
          type="button"
          class="flex aspect-square flex-col items-center justify-start gap-0.5 rounded pt-0.5 text-[10px] transition-colors hover:bg-bg-hover"
          :class="[!day.inCurrentMonth && 'opacity-30', selectedDate === day.date && 'bg-accent-light']"
          @click="toggleDay(day)"
        >
          <span
            class="flex h-4 w-4 items-center justify-center rounded-full"
            :class="day.isToday ? 'bg-accent font-semibold text-white' : 'text-text-secondary'"
          >
            {{ day.dayNumber }}
          </span>
          <div class="flex gap-0.5">
            <span
              v-for="dot in dayCategoryDots(day).slice(0, 3)"
              :key="dot.name"
              class="h-1 w-1 rounded-full"
              :style="{ backgroundColor: dot.color }"
            />
          </div>
        </button>
      </template>
    </div>

    <!-- Mini popup: seçili günün detayı -->
    <div
      v-if="selectedDay"
      class="absolute right-3 top-12 z-10 w-64 rounded-lg border border-border bg-bg-card p-3 shadow-[var(--shadow)]"
    >
      <div class="mb-2 flex items-center justify-between">
        <p class="text-xs font-medium text-text-primary">{{ selectedDay.date }}</p>
        <button class="text-text-muted hover:text-text-primary" @click="selectedDate = null">✕</button>
      </div>

      <div v-if="selectedDay.transactions.length === 0 && selectedDay.events.length === 0" class="text-xs text-text-muted">
        Bu gün için kayıt yok.
      </div>

      <ul v-else class="space-y-1.5">
        <li v-for="t in selectedDay.transactions" :key="`t${t.id}`" class="flex items-center justify-between text-xs">
          <div class="flex min-w-0 items-center gap-1.5">
            <span class="h-2 w-2 shrink-0 rounded-full" :style="{ backgroundColor: t.category?.color ?? '#94A3B8' }" />
            <span class="truncate text-text-primary">{{ t.category?.name ?? 'Kategorisiz' }}</span>
          </div>
          <span class="shrink-0" :class="t.type === 'income' ? 'text-income' : 'text-expense'">
            {{ t.type === 'income' ? '+' : '-' }}{{ formatMoney(t.amount) }}
          </span>
        </li>
        <li v-for="(e, i) in selectedDay.events" :key="`e${i}`" class="flex items-center justify-between text-xs">
          <div class="flex min-w-0 items-center gap-1.5">
            <span
              class="h-2 w-2 shrink-0 rounded-full"
              :style="{ backgroundColor: e.category_color ?? '#94A3B8' }"
            />
            <span class="truncate text-text-primary" :title="e.label">{{ eventTypeLabels[e.type] }}: {{ e.label }}</span>
          </div>
          <span v-if="e.amount" class="shrink-0 text-text-secondary">{{ formatMoney(e.amount) }}</span>
        </li>
      </ul>
    </div>
  </div>
</template>
