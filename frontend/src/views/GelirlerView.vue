<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import BarChart from '@/components/charts/BarChart.vue'
import PieChart from '@/components/charts/PieChart.vue'
import RecurringFormModal from '@/components/RecurringFormModal.vue'
import TransactionFormModal from '@/components/TransactionFormModal.vue'
import { useBulkSelection } from '@/composables/useBulkSelection'
import * as txApi from '@/lib/api/transactions'
import {
  availableMonths,
  categoryDistribution,
  filterByMonth,
  monthlyTotals,
  sumByType,
} from '@/lib/business/summary'
import type { Transaction } from '@/lib/types/transaction'
import { type Frequency } from '@/lib/types/recurring'
import { formatDate, formatMoney, formatMonth } from '@/lib/utils/format'
import { useAccountsStore } from '@/stores/useAccountsStore'
import { useCategoriesStore } from '@/stores/useCategoriesStore'
import { useRecurringStore } from '@/stores/useRecurringStore'

const { t } = useI18n()
const accountsStore = useAccountsStore()
const categoriesStore = useCategoriesStore()
const recurringStore = useRecurringStore()
const frequencyLabels = computed<Record<Frequency, string>>(() => ({
  daily: t('common.frequencyDaily'),
  weekly: t('common.frequencyWeekly'),
  monthly: t('common.frequencyMonthly'),
  yearly: t('common.frequencyYearly'),
}))

const incomes = ref<Transaction[]>([])
const loading = ref(false)
const search = ref('')

// '' = tüm zamanlar, aksi halde "YYYY-MM"
const selectedMonth = ref('')
const months = computed(() => availableMonths(incomes.value))
const filtered = computed(() =>
  selectedMonth.value ? filterByMonth(incomes.value, selectedMonth.value) : incomes.value,
)

const monthly = computed(() => monthlyTotals(incomes.value, 'income', 6))
const distribution = computed(() => categoryDistribution(filtered.value, 'income'))
const total = computed(() => sumByType(filtered.value, 'income'))
const recurringIncomes = computed(() =>
  recurringStore.items.filter((r) => r.type === 'income'),
)

const formOpen = ref(false)
const recurringOpen = ref(false)
const editing = ref<Transaction | null>(null)

function accountName(id: number | null): string {
  return accountsStore.accounts.find((a) => a.id === id)?.name ?? '—'
}

async function loadIncomes(): Promise<void> {
  loading.value = true
  try {
    incomes.value = await txApi.listTransactions({
      type: 'income',
      exclude_transfers: true,
      search: search.value || undefined,
    })
  } finally {
    loading.value = false
  }
}

let searchTimer: ReturnType<typeof setTimeout> | undefined
watch(search, () => {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(loadIncomes, 300)
})

// ── Toplu seçim ──
const { selected, allSelected, toggleAll, toggleOne, clear } = useBulkSelection(filtered)
async function bulkDelete(): Promise<void> {
  if (selected.value.size === 0) return
  if (!confirm(t('incomes.confirmDeleteBulk', { count: selected.value.size }))) return
  await Promise.all([...selected.value].map((id) => txApi.deleteTransaction(id)))
  clear()
  await Promise.all([loadIncomes(), accountsStore.fetch()])
}

// ── Satır içi düzenleme ──
const editingId = ref<number | null>(null)
const editForm = reactive({ amount: 0, date: '', note: '', category_id: '' as number | '' })

function startEdit(tx: Transaction): void {
  editingId.value = tx.id
  editForm.amount = Number(tx.amount)
  editForm.date = tx.date
  editForm.note = tx.note ?? ''
  editForm.category_id = tx.category_id ?? ''
}
function cancelEdit(): void {
  editingId.value = null
}
async function saveEdit(id: number): Promise<void> {
  await txApi.updateTransaction(id, {
    amount: editForm.amount,
    date: editForm.date,
    note: editForm.note || null,
    category_id: editForm.category_id === '' ? null : editForm.category_id,
  })
  editingId.value = null
  await Promise.all([loadIncomes(), accountsStore.fetch()])
}

function openCreate(): void {
  editing.value = null
  formOpen.value = true
}
async function onSaved(): Promise<void> {
  formOpen.value = false
  await loadIncomes()
}
async function onRecurringSaved(): Promise<void> {
  recurringOpen.value = false
}
async function remove(tx: Transaction): Promise<void> {
  if (!confirm(t('incomes.confirmDelete'))) return
  await txApi.deleteTransaction(tx.id)
  await Promise.all([loadIncomes(), accountsStore.fetch()])
}
async function removeRecurring(id: number): Promise<void> {
  if (!confirm(t('incomes.confirmDeleteRecurring'))) return
  await recurringStore.remove(id)
}

onMounted(async () => {
  await Promise.all([
    accountsStore.fetch(),
    categoriesStore.fetch(),
    recurringStore.fetch(),
    loadIncomes(),
  ])
})
</script>

<template>
  <div class="p-6">
    <div class="mb-6 flex flex-wrap items-center justify-between gap-3">
      <div>
        <h1 class="text-xl font-semibold text-text-primary">{{ t('incomes.title') }}</h1>
        <p class="mt-1 text-sm text-text-secondary">
          {{ t('incomes.total') }}{{ selectedMonth ? ` (${formatMonth(selectedMonth)})` : '' }}:
          <span class="font-medium text-income">{{ formatMoney(total) }}</span>
        </p>
      </div>
      <div class="flex items-center gap-2">
        <select
          v-model="selectedMonth"
          class="rounded-md border border-border bg-bg-card px-3 py-2 text-sm text-text-primary outline-none focus:border-accent"
        >
          <option value="">{{ t('incomes.allTime') }}</option>
          <option v-for="m in months" :key="m" :value="m">{{ formatMonth(m) }}</option>
        </select>
        <button
          class="rounded-md bg-accent px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-accent-hover"
          @click="openCreate"
        >
          {{ t('incomes.newIncome') }}
        </button>
      </div>
    </div>

    <!-- Grafikler -->
    <div class="mb-6 grid grid-cols-1 gap-4 lg:grid-cols-2">
      <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
        <h2 class="mb-3 text-sm font-medium text-text-secondary">{{ t('incomes.monthlyChart') }}</h2>
        <BarChart
          :categories="monthly.map((m) => m.label)"
          :values="monthly.map((m) => m.total)"
          color="var(--income)"
        />
      </div>
      <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
        <h2 class="mb-3 text-sm font-medium text-text-secondary">
          {{ t('incomes.categoryDistribution') }}{{ selectedMonth ? ` — ${formatMonth(selectedMonth)}` : '' }}
        </h2>
        <PieChart :data="distribution" />
      </div>
    </div>

    <!-- Tekrarlayan gelirler -->
    <div class="mb-6 rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
      <div class="mb-3 flex items-center justify-between">
        <h2 class="text-sm font-medium text-text-secondary">{{ t('incomes.recurringIncomes') }}</h2>
        <button
          class="rounded-md border border-border px-3 py-1.5 text-xs font-medium text-text-primary transition-colors hover:bg-bg-hover"
          @click="recurringOpen = true"
        >
          {{ t('common.add') }}
        </button>
      </div>
      <div
        v-if="recurringIncomes.length === 0"
        class="py-4 text-center text-sm text-text-muted"
      >
        {{ t('incomes.noRecurring') }}
      </div>
      <ul v-else class="divide-y divide-border">
        <li
          v-for="r in recurringIncomes"
          :key="r.id"
          class="flex items-center justify-between py-2.5 text-sm"
        >
          <div>
            <span class="text-text-primary">{{ r.note || t('incomes.recurringIncomeDefault') }}</span>
            <span class="ml-2 text-xs text-text-muted">
              {{ frequencyLabels[r.frequency] }} · {{ t('incomes.next') }} {{ formatDate(r.next_due_date) }}
            </span>
          </div>
          <div class="flex items-center gap-3">
            <span class="font-medium text-income">{{ formatMoney(r.amount) }}</span>
            <button
              class="text-text-muted transition-colors hover:text-expense"
              @click="removeRecurring(r.id)"
            >
              🗑
            </button>
          </div>
        </li>
      </ul>
    </div>

    <!-- Araç çubuğu: arama + toplu sil -->
    <div class="mb-3 flex items-center justify-between gap-3">
      <input
        v-model="search"
        :placeholder="t('incomes.searchPlaceholder')"
        class="w-64 rounded-md border border-border bg-bg-card px-3 py-2 text-sm text-text-primary outline-none focus:border-accent"
      />
      <button
        v-if="selected.size > 0"
        class="rounded-md bg-expense px-3 py-2 text-sm font-medium text-white transition-colors hover:opacity-90"
        @click="bulkDelete"
      >
        {{ t('incomes.selectedDelete', { count: selected.size }) }}
      </button>
    </div>

    <!-- Gelir listesi -->
    <div class="overflow-x-auto rounded-lg border border-border bg-bg-card">
      <table class="w-full text-sm">
        <thead>
          <tr class="border-b border-border text-left text-text-muted">
            <th class="px-4 py-3">
              <input type="checkbox" :checked="allSelected" @change="toggleAll" />
            </th>
            <th class="px-4 py-3 font-medium">{{ t('common.date') }}</th>
            <th class="px-4 py-3 font-medium">{{ t('common.account') }}</th>
            <th class="px-4 py-3 font-medium">{{ t('common.category') }}</th>
            <th class="px-4 py-3 font-medium">{{ t('common.description') }}</th>
            <th class="px-4 py-3 text-right font-medium">{{ t('common.amount') }}</th>
            <th class="px-4 py-3"></th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="tx in filtered"
            :key="tx.id"
            class="border-b border-border last:border-0 hover:bg-bg-hover"
          >
            <td class="px-4 py-3">
              <input
                type="checkbox"
                :checked="selected.has(tx.id)"
                @change="toggleOne(tx.id)"
              />
            </td>

            <!-- Satır içi düzenleme modu -->
            <template v-if="editingId === tx.id">
              <td class="px-4 py-2">
                <input
                  v-model="editForm.date"
                  type="date"
                  class="w-full rounded border border-border bg-bg-primary px-2 py-1 text-text-primary outline-none focus:border-accent"
                />
              </td>
              <td class="px-4 py-3 text-text-primary">{{ accountName(tx.account_id) }}</td>
              <td class="px-4 py-2">
                <select
                  v-model="editForm.category_id"
                  class="w-full rounded border border-border bg-bg-primary px-2 py-1 text-text-primary outline-none focus:border-accent"
                >
                  <option value="">—</option>
                  <option v-for="c in categoriesStore.incomeCategories" :key="c.id" :value="c.id">
                    {{ c.name }}
                  </option>
                </select>
              </td>
              <td class="px-4 py-2">
                <input
                  v-model="editForm.note"
                  class="w-full rounded border border-border bg-bg-primary px-2 py-1 text-text-primary outline-none focus:border-accent"
                />
              </td>
              <td class="px-4 py-2">
                <input
                  v-model.number="editForm.amount"
                  type="number"
                  step="0.01"
                  class="w-full rounded border border-border bg-bg-primary px-2 py-1 text-right text-text-primary outline-none focus:border-accent"
                />
              </td>
              <td class="px-4 py-3 text-right">
                <span class="flex justify-end gap-2">
                  <button class="text-income transition-colors hover:opacity-80" @click="saveEdit(tx.id)">✓</button>
                  <button class="text-text-muted transition-colors hover:text-expense" @click="cancelEdit">✗</button>
                </span>
              </td>
            </template>

            <!-- Normal görünüm -->
            <template v-else>
              <td class="px-4 py-3 text-text-secondary">{{ formatDate(tx.date) }}</td>
              <td class="px-4 py-3 text-text-primary">{{ accountName(tx.account_id) }}</td>
              <td class="px-4 py-3">
                <span
                  v-if="tx.category"
                  class="inline-flex items-center gap-1.5 text-text-primary"
                >
                  <span class="h-2.5 w-2.5 rounded-full" :style="{ backgroundColor: tx.category.color }" />
                  {{ tx.category.name }}
                </span>
                <span v-else class="text-text-muted">—</span>
              </td>
              <td class="px-4 py-3 text-text-secondary">{{ tx.note || tx.merchant || '—' }}</td>
              <td class="px-4 py-3 text-right font-medium text-income">
                ▲ {{ formatMoney(tx.amount) }}
              </td>
              <td class="px-4 py-3 text-right">
                <span class="flex justify-end gap-2">
                  <button class="text-text-muted transition-colors hover:text-accent" :title="t('common.inlineEdit')" @click="startEdit(tx)">✎</button>
                  <button class="text-text-muted transition-colors hover:text-expense" @click="remove(tx)">🗑</button>
                </span>
              </td>
            </template>
          </tr>
          <tr v-if="filtered.length === 0 && !loading">
            <td colspan="7" class="px-4 py-10 text-center text-text-secondary">
              {{ selectedMonth ? t('incomes.noRecordsMonth') : t('incomes.noRecordsAll') }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <TransactionFormModal
      v-if="formOpen"
      fixed-type="income"
      :editing="editing"
      @close="formOpen = false"
      @saved="onSaved"
    />
    <RecurringFormModal
      v-if="recurringOpen"
      fixed-type="income"
      @close="recurringOpen = false"
      @saved="onRecurringSaved"
    />
  </div>
</template>
