<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import BarChart from '@/components/charts/BarChart.vue'
import RecurringFormModal from '@/components/RecurringFormModal.vue'
import TransactionFormModal from '@/components/TransactionFormModal.vue'
import * as txApi from '@/lib/api/transactions'
import { monthlyTotals, sumByType } from '@/lib/business/summary'
import type { Transaction } from '@/lib/types/transaction'
import { FREQUENCY_LABELS } from '@/lib/types/recurring'
import { formatDate, formatMoney } from '@/lib/utils/format'
import { useAccountsStore } from '@/stores/useAccountsStore'
import { useCategoriesStore } from '@/stores/useCategoriesStore'
import { useRecurringStore } from '@/stores/useRecurringStore'

const accountsStore = useAccountsStore()
const categoriesStore = useCategoriesStore()
const recurringStore = useRecurringStore()

const incomes = ref<Transaction[]>([])
const loading = ref(false)

const monthly = computed(() => monthlyTotals(incomes.value, 'income', 6))
const total = computed(() => sumByType(incomes.value, 'income'))
const recurringIncomes = computed(() =>
  recurringStore.items.filter((r) => r.type === 'income'),
)

const formOpen = ref(false)
const recurringOpen = ref(false)
const editing = ref<Transaction | null>(null)

function accountName(id: number): string {
  return accountsStore.accounts.find((a) => a.id === id)?.name ?? '—'
}

async function loadIncomes(): Promise<void> {
  loading.value = true
  try {
    incomes.value = await txApi.listTransactions({
      type: 'income',
      exclude_transfers: true,
    })
  } finally {
    loading.value = false
  }
}

function openCreate(): void {
  editing.value = null
  formOpen.value = true
}
function openEdit(tx: Transaction): void {
  editing.value = tx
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
  if (!confirm('Bu gelir silinecek. Emin misin?')) return
  await txApi.deleteTransaction(tx.id)
  await Promise.all([loadIncomes(), accountsStore.fetch()])
}
async function removeRecurring(id: number): Promise<void> {
  if (!confirm('Bu tekrarlayan gelir silinecek. Emin misin?')) return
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
    <div class="mb-6 flex items-center justify-between">
      <div>
        <h1 class="text-xl font-semibold text-text-primary">Gelirler</h1>
        <p class="mt-1 text-sm text-text-secondary">
          Toplam gelir:
          <span class="font-medium text-income">{{ formatMoney(total) }}</span>
        </p>
      </div>
      <button
        class="rounded-md bg-accent px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-accent-hover"
        @click="openCreate"
      >
        + Yeni Gelir
      </button>
    </div>

    <!-- Aylık gelir grafiği -->
    <div class="mb-6 rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
      <h2 class="mb-3 text-sm font-medium text-text-secondary">Aylık Gelir (son 6 ay)</h2>
      <BarChart
        :categories="monthly.map((m) => m.label)"
        :values="monthly.map((m) => m.total)"
        color="var(--income)"
      />
    </div>

    <!-- Tekrarlayan gelirler -->
    <div class="mb-6 rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
      <div class="mb-3 flex items-center justify-between">
        <h2 class="text-sm font-medium text-text-secondary">Tekrarlayan Gelirler</h2>
        <button
          class="rounded-md border border-border px-3 py-1.5 text-xs font-medium text-text-primary transition-colors hover:bg-bg-hover"
          @click="recurringOpen = true"
        >
          + Ekle
        </button>
      </div>
      <div
        v-if="recurringIncomes.length === 0"
        class="py-4 text-center text-sm text-text-muted"
      >
        Henüz tekrarlayan gelir yok.
      </div>
      <ul v-else class="divide-y divide-border">
        <li
          v-for="r in recurringIncomes"
          :key="r.id"
          class="flex items-center justify-between py-2.5 text-sm"
        >
          <div>
            <span class="text-text-primary">{{ r.note || 'Tekrarlayan gelir' }}</span>
            <span class="ml-2 text-xs text-text-muted">
              {{ FREQUENCY_LABELS[r.frequency] }} · sıradaki {{ formatDate(r.next_due_date) }}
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

    <!-- Gelir listesi -->
    <div class="overflow-x-auto rounded-lg border border-border bg-bg-card">
      <table class="w-full text-sm">
        <thead>
          <tr class="border-b border-border text-left text-text-muted">
            <th class="px-4 py-3 font-medium">Tarih</th>
            <th class="px-4 py-3 font-medium">Hesap</th>
            <th class="px-4 py-3 font-medium">Kategori</th>
            <th class="px-4 py-3 font-medium">Açıklama</th>
            <th class="px-4 py-3 text-right font-medium">Tutar</th>
            <th class="px-4 py-3"></th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="tx in incomes"
            :key="tx.id"
            class="border-b border-border last:border-0 hover:bg-bg-hover"
          >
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
                <button class="text-text-muted transition-colors hover:text-accent" @click="openEdit(tx)">✎</button>
                <button class="text-text-muted transition-colors hover:text-expense" @click="remove(tx)">🗑</button>
              </span>
            </td>
          </tr>
          <tr v-if="incomes.length === 0 && !loading">
            <td colspan="6" class="px-4 py-10 text-center text-text-secondary">
              Henüz gelir kaydı yok.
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
