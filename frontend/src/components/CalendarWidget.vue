<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { dayCategoryDots, gridDateRange, monthGrid, TR_WEEKDAYS_SHORT } from '@/lib/business/calendar'
import * as transactionsApi from '@/lib/api/transactions'
import type { Transaction } from '@/lib/types/transaction'
import { formatMonth } from '@/lib/utils/format'

const today = new Date()
const transactions = ref<Transaction[]>([])

const weeks = computed(() => monthGrid(today.getFullYear(), today.getMonth() + 1, transactions.value, today))
const monthLabel = formatMonth(`${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, '0')}`)

onMounted(async () => {
  const { start, end } = gridDateRange(today.getFullYear(), today.getMonth() + 1)
  transactions.value = await transactionsApi.listTransactions({ date_from: start, date_to: end })
})
</script>

<template>
  <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
    <div class="mb-3 flex items-center justify-between">
      <h2 class="text-sm font-medium text-text-secondary">Takvim — {{ monthLabel }}</h2>
      <RouterLink to="/takvim" class="text-xs text-accent hover:text-accent-hover">Tümünü Gör →</RouterLink>
    </div>

    <div class="grid grid-cols-7 gap-0.5 text-center text-[10px] text-text-muted">
      <span v-for="wd in TR_WEEKDAYS_SHORT" :key="wd">{{ wd[0] }}</span>
    </div>

    <div class="mt-1 grid grid-cols-7 gap-0.5">
      <template v-for="week in weeks" :key="week[0].date">
        <div
          v-for="day in week"
          :key="day.date"
          class="flex aspect-square flex-col items-center justify-start gap-0.5 rounded pt-0.5 text-[10px]"
          :class="!day.inCurrentMonth && 'opacity-30'"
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
        </div>
      </template>
    </div>
  </div>
</template>
