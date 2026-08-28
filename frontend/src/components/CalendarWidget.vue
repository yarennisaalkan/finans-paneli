<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { RouterLink } from 'vue-router'
import { getLocale } from '@/i18n'
import * as calendarApi from '@/lib/api/calendar'
import * as calendarNotesApi from '@/lib/api/calendarNotes'
import * as transactionsApi from '@/lib/api/transactions'
import {
  dayBadges,
  dayIntensity,
  EN_WEEKDAYS_SHORT,
  gridDateRange,
  monthGrid,
  TR_WEEKDAYS_SHORT,
  type CalendarDay,
  type DayBadgeType,
} from '@/lib/business/calendar'
import type { CalendarEvent } from '@/lib/types/calendarEvent'
import type { CalendarNote } from '@/lib/types/calendarNote'
import type { Transaction } from '@/lib/types/transaction'
import { formatMoney } from '@/lib/utils/format'

const { t } = useI18n()

const NOTE_COLORS = ['#7C3AED', '#F43F5E', '#0EA5E9', '#10B981', '#F59E0B', '#EC4899']

const now = new Date()
const viewYear = ref(now.getFullYear())
const viewMonth = ref(now.getMonth() + 1) // 1-12
const transactions = ref<Transaction[]>([])
const events = ref<CalendarEvent[]>([])
const notes = ref<CalendarNote[]>([])
const selectedDate = ref<string | null>(null)
const pickerOpen = ref(false)
const pickerYear = ref(viewYear.value)
const slideDirection = ref<'left' | 'right'>('left')
const loading = ref(false)

const newNoteTitle = ref('')
const newNoteColor = ref(NOTE_COLORS[0])
const savingNote = ref(false)

const weekdays = computed(() => (getLocale() === 'en' ? EN_WEEKDAYS_SHORT : TR_WEEKDAYS_SHORT))

const monthNames = computed(() => {
  const locale = getLocale() === 'en' ? 'en-US' : 'tr-TR'
  return Array.from({ length: 12 }, (_, i) =>
    new Intl.DateTimeFormat(locale, { month: 'long' }).format(new Date(2000, i, 1)),
  )
})

const monthLabel = computed(() => `${monthNames.value[viewMonth.value - 1]} ${viewYear.value}`)

const weeks = computed(() =>
  monthGrid(viewYear.value, viewMonth.value, transactions.value, events.value, now, notes.value),
)

const maxIntensity = computed(() =>
  Math.max(1, ...weeks.value.flat().map((d) => d.transactions.length + d.events.length + d.notes.length)),
)

const selectedDay = computed<CalendarDay | null>(() => {
  if (!selectedDate.value) return null
  for (const w of weeks.value) {
    const found = w.find((d) => d.date === selectedDate.value)
    if (found) return found
  }
  return null
})

const badgeLabels = computed<Record<DayBadgeType, string>>(() => ({
  installment: t('calendar.installment'),
  recurring: t('calendar.recurring'),
  subscription: t('calendar.subscription'),
  goal: t('calendar.goal'),
  note: t('calendar.note'),
}))

// Notu olan günde arka plan notun rengiyle boyanır (kullanıcı hangi rengi
// seçtiyse onu görsün) — not yoksa günün ilk rozetinin rengi, o da yoksa accent.
function dayBaseColor(day: CalendarDay): string {
  if (day.notes.length > 0) return day.notes[0].color
  const badges = dayBadges(day)
  if (badges.length > 0) return badges[0].color
  return 'var(--accent)'
}

function intensityBg(day: CalendarDay): string {
  const intensity = dayIntensity(day, maxIntensity.value)
  if (intensity <= 0) return 'transparent'
  const color = dayBaseColor(day)
  return `color-mix(in srgb, ${color} ${Math.round(intensity * 35)}%, transparent)`
}

async function loadMonth(): Promise<void> {
  loading.value = true
  try {
    const { start, end } = gridDateRange(viewYear.value, viewMonth.value)
    const [txs, evs, nts] = await Promise.all([
      transactionsApi.listTransactions({ date_from: start, date_to: end }),
      calendarApi.getEventsInRange(start, end),
      calendarNotesApi.getNotesInRange(start, end),
    ])
    transactions.value = txs
    events.value = evs
    notes.value = nts
  } finally {
    loading.value = false
  }
}

function goToMonth(year: number, month: number, direction: 'left' | 'right'): void {
  slideDirection.value = direction
  viewYear.value = year
  viewMonth.value = month
  selectedDate.value = null
}

function prevMonth(): void {
  const m = viewMonth.value === 1 ? 12 : viewMonth.value - 1
  const y = viewMonth.value === 1 ? viewYear.value - 1 : viewYear.value
  goToMonth(y, m, 'right')
}

function nextMonth(): void {
  const m = viewMonth.value === 12 ? 1 : viewMonth.value + 1
  const y = viewMonth.value === 12 ? viewYear.value + 1 : viewYear.value
  goToMonth(y, m, 'left')
}

function openPicker(): void {
  pickerYear.value = viewYear.value
  pickerOpen.value = true
}

function pickMonth(month: number): void {
  const direction = pickerYear.value > viewYear.value || (pickerYear.value === viewYear.value && month > viewMonth.value)
    ? 'left'
    : 'right'
  goToMonth(pickerYear.value, month, direction)
  pickerOpen.value = false
}

function toggleDay(day: CalendarDay): void {
  selectedDate.value = selectedDate.value === day.date ? null : day.date
  newNoteTitle.value = ''
}

function closePanel(): void {
  selectedDate.value = null
}

async function addNote(): Promise<void> {
  if (!selectedDate.value || !newNoteTitle.value.trim()) return
  savingNote.value = true
  try {
    const note = await calendarNotesApi.createNote({
      date: selectedDate.value,
      title: newNoteTitle.value.trim(),
      color: newNoteColor.value,
    })
    notes.value = [...notes.value, note]
    newNoteTitle.value = ''
  } finally {
    savingNote.value = false
  }
}

async function removeNote(note: CalendarNote): Promise<void> {
  if (!confirm(t('calendar.confirmDeleteNote'))) return
  await calendarNotesApi.deleteNote(note.id)
  notes.value = notes.value.filter((n) => n.id !== note.id)
}

watch([viewYear, viewMonth], loadMonth)
onMounted(loadMonth)
</script>

<template>
  <div
    class="relative flex h-full flex-col overflow-hidden rounded-xl border border-border p-5 shadow-[var(--shadow)]"
    style="background: linear-gradient(135deg, var(--bg-card) 60%, color-mix(in srgb, var(--accent-light) 40%, var(--bg-card)) 100%)"
  >
    <!-- Başlık: ay/yıl + navigasyon -->
    <div class="mb-3 flex items-center justify-between">
      <div class="flex items-center gap-1">
        <button
          type="button"
          class="rounded-md p-1 text-text-secondary transition-all hover:scale-110 hover:bg-bg-hover hover:text-accent"
          @click="prevMonth"
        >
          ‹
        </button>
        <button
          type="button"
          class="rounded-md px-2 py-0.5 text-sm font-semibold text-text-primary transition-colors hover:bg-bg-hover hover:text-accent"
          @click="openPicker"
        >
          {{ monthLabel }}
        </button>
        <button
          type="button"
          class="rounded-md p-1 text-text-secondary transition-all hover:scale-110 hover:bg-bg-hover hover:text-accent"
          @click="nextMonth"
        >
          ›
        </button>
      </div>
      <RouterLink to="/takvim" class="text-xs text-accent transition-colors hover:text-accent-hover">
        {{ t('calendar.viewAll') }}
      </RouterLink>
    </div>

    <!-- Ay/Yıl seçici -->
    <Transition name="picker">
      <div
        v-if="pickerOpen"
        class="absolute left-3 top-12 z-20 w-56 rounded-lg border border-border bg-bg-card p-3 shadow-[var(--shadow)]"
      >
        <div class="mb-2 flex items-center justify-between">
          <button type="button" class="rounded px-2 py-0.5 text-text-secondary hover:bg-bg-hover" @click="pickerYear--">‹</button>
          <span class="text-sm font-medium text-text-primary">{{ pickerYear }}</span>
          <button type="button" class="rounded px-2 py-0.5 text-text-secondary hover:bg-bg-hover" @click="pickerYear++">›</button>
        </div>
        <div class="grid grid-cols-3 gap-1">
          <button
            v-for="(mName, i) in monthNames"
            :key="mName"
            type="button"
            class="rounded-md px-1.5 py-1.5 text-xs transition-colors"
            :class="pickerYear === viewYear && i + 1 === viewMonth
              ? 'bg-accent text-white'
              : 'text-text-secondary hover:bg-bg-hover'"
            @click="pickMonth(i + 1)"
          >
            {{ mName.slice(0, 3) }}
          </button>
        </div>
      </div>
    </Transition>
    <div v-if="pickerOpen" class="fixed inset-0 z-10" @click="pickerOpen = false" />

    <!-- Hafta günleri -->
    <div class="grid grid-cols-7 gap-1 text-center text-[10px] font-medium uppercase tracking-wide text-text-muted">
      <span v-for="wd in weekdays" :key="wd">{{ wd.slice(0, 2) }}</span>
    </div>

    <!-- Gün ızgarası: hücreler aspect-square DEĞİL — mevcut yüksekliği tam doldursun -->
    <Transition :name="slideDirection === 'left' ? 'slide-left' : 'slide-right'" mode="out-in">
      <div
        :key="`${viewYear}-${viewMonth}`"
        class="mt-1 grid flex-1 gap-1"
        :style="{ gridTemplateRows: `repeat(${weeks.length}, minmax(0, 1fr))` }"
      >
        <div v-for="week in weeks" :key="week[0].date" class="grid grid-cols-7 gap-1">
          <button
            v-for="day in week"
            :key="day.date"
            type="button"
            class="group relative flex h-full w-full flex-col items-center justify-start gap-0.5 rounded-lg pt-1 text-[11px] transition-all duration-150 hover:z-10 hover:scale-110 hover:shadow-[var(--shadow)]"
            :class="[
              !day.inCurrentMonth && 'opacity-35',
              selectedDate === day.date && 'ring-2 ring-accent',
            ]"
            :style="{ backgroundColor: intensityBg(day) }"
            @click="toggleDay(day)"
          >
            <span
              class="flex h-5 w-5 items-center justify-center rounded-full transition-shadow"
              :class="day.isToday
                ? 'bg-accent font-bold text-white shadow-[0_0_0_3px_var(--accent-light),0_0_12px_var(--accent)]'
                : 'text-text-secondary group-hover:text-accent'"
            >
              {{ day.dayNumber }}
            </span>
            <div class="flex flex-wrap items-center justify-center gap-x-0.5 leading-none">
              <template v-for="b in dayBadges(day).slice(0, 3)" :key="b.type">
                <!-- Not rozeti: emoji sabit renkli olduğu için kullanıcının seçtiği rengi
                     gösteremiyor, bunun yerine notun kendi rengiyle boyanan bir nokta çizilir -->
                <span
                  v-if="b.type === 'note'"
                  class="h-1.5 w-1.5 rounded-full"
                  :style="{ backgroundColor: b.color }"
                  :title="badgeLabels[b.type]"
                />
                <span v-else class="text-[9px]" :title="badgeLabels[b.type]">{{ b.icon }}</span>
              </template>
              <span v-if="dayBadges(day).length > 3" class="text-[8px] text-text-muted">+{{ dayBadges(day).length - 3 }}</span>
            </div>
          </button>
        </div>
      </div>
    </Transition>

    <!-- Slide-in panel: seçili gün detayı -->
    <Transition name="panel">
      <div
        v-if="selectedDay"
        class="absolute inset-y-0 right-0 z-30 flex w-72 flex-col border-l border-border bg-bg-card shadow-[var(--shadow)]"
      >
        <div class="flex items-center justify-between border-b border-border p-3">
          <p class="text-sm font-semibold text-text-primary">{{ selectedDay.date }}</p>
          <button class="text-text-muted transition-colors hover:text-text-primary" @click="closePanel">✕</button>
        </div>

        <div class="flex-1 space-y-4 overflow-y-auto p-3">
          <!-- Otomatik etkinlikler -->
          <div>
            <h3 class="mb-1.5 text-[11px] font-semibold uppercase tracking-wide text-text-muted">
              {{ t('calendar.autoEvents') }}
            </h3>
            <div v-if="selectedDay.transactions.length === 0 && selectedDay.events.length === 0" class="text-xs text-text-muted">
              {{ t('calendar.noEvents') }}
            </div>
            <ul v-else class="space-y-1.5">
              <li v-for="tx in selectedDay.transactions" :key="`t${tx.id}`" class="flex items-center justify-between text-xs">
                <div class="flex min-w-0 items-center gap-1.5">
                  <span v-if="tx.installment_no !== null">💳</span>
                  <span class="h-2 w-2 shrink-0 rounded-full" :style="{ backgroundColor: tx.category?.color ?? '#94A3B8' }" />
                  <span class="truncate text-text-primary">{{ tx.category?.name ?? t('common.none') }}</span>
                </div>
                <span class="shrink-0" :class="tx.type === 'income' ? 'text-income' : 'text-expense'">
                  {{ tx.type === 'income' ? '+' : '-' }}{{ formatMoney(tx.amount) }}
                </span>
              </li>
              <li v-for="(e, i) in selectedDay.events" :key="`e${i}`" class="flex items-center justify-between text-xs">
                <div class="flex min-w-0 items-center gap-1.5">
                  <span>{{ e.type === 'recurring' ? '🔄' : e.type === 'subscription' ? '📦' : '🎯' }}</span>
                  <span class="truncate text-text-primary" :title="e.label">{{ e.label }}</span>
                </div>
                <span v-if="e.amount" class="shrink-0 text-text-secondary">{{ formatMoney(e.amount) }}</span>
              </li>
            </ul>
          </div>

          <!-- Kullanıcı notları -->
          <div>
            <h3 class="mb-1.5 text-[11px] font-semibold uppercase tracking-wide text-text-muted">
              {{ t('calendar.myNotes') }}
            </h3>
            <div v-if="selectedDay.notes.length === 0" class="mb-2 text-xs text-text-muted">
              {{ t('calendar.noNotes') }}
            </div>
            <ul v-else class="mb-2 space-y-1.5">
              <li v-for="n in selectedDay.notes" :key="n.id" class="flex items-center justify-between gap-1.5 text-xs">
                <div class="flex min-w-0 items-center gap-1.5">
                  <span class="h-2 w-2 shrink-0 rounded-full" :style="{ backgroundColor: n.color }" />
                  <span class="truncate text-text-primary">{{ n.title }}</span>
                </div>
                <button class="shrink-0 text-text-muted transition-colors hover:text-expense" @click="removeNote(n)">🗑</button>
              </li>
            </ul>

            <form class="space-y-2" @submit.prevent="addNote">
              <input
                v-model="newNoteTitle"
                :placeholder="t('calendar.notePlaceholder')"
                class="w-full rounded-md border border-border bg-bg-primary px-2.5 py-1.5 text-xs text-text-primary outline-none focus:border-accent"
              />
              <div class="flex items-center justify-between">
                <div class="flex gap-1">
                  <button
                    v-for="c in NOTE_COLORS"
                    :key="c"
                    type="button"
                    class="h-4 w-4 rounded-full transition-transform hover:scale-125"
                    :class="newNoteColor === c && 'ring-2 ring-offset-1 ring-offset-bg-card ring-accent'"
                    :style="{ backgroundColor: c }"
                    @click="newNoteColor = c"
                  />
                </div>
                <button
                  type="submit"
                  :disabled="!newNoteTitle.trim() || savingNote"
                  class="rounded-md bg-accent px-3 py-1 text-xs font-medium text-white transition-colors hover:bg-accent-hover disabled:opacity-50"
                >
                  {{ t('calendar.save') }}
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<style scoped>
.slide-left-enter-active,
.slide-left-leave-active,
.slide-right-enter-active,
.slide-right-leave-active {
  transition: transform 0.2s ease, opacity 0.2s ease;
}
.slide-left-enter-from {
  transform: translateX(16px);
  opacity: 0;
}
.slide-left-leave-to {
  transform: translateX(-16px);
  opacity: 0;
}
.slide-right-enter-from {
  transform: translateX(-16px);
  opacity: 0;
}
.slide-right-leave-to {
  transform: translateX(16px);
  opacity: 0;
}

.panel-enter-active,
.panel-leave-active {
  transition: transform 0.25s ease;
}
.panel-enter-from,
.panel-leave-to {
  transform: translateX(100%);
}

.picker-enter-active,
.picker-leave-active {
  transition: opacity 0.15s ease, transform 0.15s ease;
}
.picker-enter-from,
.picker-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}
</style>
