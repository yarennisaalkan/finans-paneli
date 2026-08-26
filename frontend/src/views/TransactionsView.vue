<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useBulkSelection } from '@/composables/useBulkSelection'
import * as txApi from '@/lib/api/transactions'
import type { Transaction } from '@/lib/types/transaction'
import { formatDate, formatMoney, todayISO } from '@/lib/utils/format'
import { useAccountsStore } from '@/stores/useAccountsStore'
import { useCategoriesStore } from '@/stores/useCategoriesStore'

const { t } = useI18n()
const accountsStore = useAccountsStore()
const categoriesStore = useCategoriesStore()

const transactions = ref<Transaction[]>([])
const loading = ref(false)

// type: '' | income | expense | transfer
const filters = reactive({
  search: '',
  account_id: '' as number | '',
  type: '' as '' | 'income' | 'expense' | 'transfer',
  category_id: '' as number | '',
  date_from: '',
  date_to: '',
  include_future: false,
})

function isFuture(tx: Transaction): boolean {
  return tx.date > todayISO()
}

function sourceName(tx: Transaction): string {
  if (tx.account_id != null) {
    return accountsStore.accounts.find((a) => a.id === tx.account_id)?.name ?? '—'
  }
  if (tx.card_id != null) return t('common.card')
  return '—'
}

// Satır içi düzenleme/toplu silme sadece normal gelir-gider satırlarında güvenli;
// transfer bacakları (eşleşmesi bozulur) ve taksit parent satırları (görüntüleme amaçlı) hariç
function isEditable(tx: Transaction): boolean {
  return tx.transfer_group_id === null && tx.installment_count === null
}

// Taksit parent satırları görüntüleme amaçlı — listede/toplamlarda hiç gösterilmez
function withoutInstallmentParents(txs: Transaction[]): Transaction[] {
  return txs.filter((t) => t.installment_count === null)
}

async function load(): Promise<void> {
  loading.value = true
  try {
    // Kullanıcı elle bir bitiş tarihi girmediyse ve "gelecek işlemleri göster"
    // işaretli değilse, henüz gerçekleşmemiş taksit vb. satırlar (bugünden ileri
    // tarihli) varsayılan listeyi kirletmesin diye örtük olarak bugünde kesilir.
    const effectiveDateTo =
      filters.date_to || (filters.include_future ? undefined : todayISO())
    const base = {
      search: filters.search || undefined,
      account_id: filters.account_id === '' ? undefined : filters.account_id,
      category_id: filters.category_id === '' ? undefined : filters.category_id,
      date_from: filters.date_from || undefined,
      date_to: effectiveDateTo,
    }
    if (filters.type === 'transfer') {
      // Transfer bacakları: tüm hareketlerden transfer_group_id dolu olanlar
      const all = await txApi.listTransactions(base)
      transactions.value = all.filter((t) => t.transfer_group_id !== null)
    } else if (filters.type === 'income' || filters.type === 'expense') {
      const result = await txApi.listTransactions({
        ...base,
        type: filters.type,
        exclude_transfers: true,
      })
      transactions.value = withoutInstallmentParents(result)
    } else {
      const result = await txApi.listTransactions(base)
      transactions.value = withoutInstallmentParents(result)
    }
  } finally {
    loading.value = false
  }
}

// Native @change bazı tarayıcılarda date input için (özellikle takvimden
// "bugün" seçilince) tetiklenmeyebiliyor — bunun yerine tüm filtreleri
// reaktif olarak izleyip debounce ile yüklüyoruz, hangi DOM event'inin
// fiilen ateşlendiğinden bağımsız çalışır.
let filterTimer: ReturnType<typeof setTimeout> | undefined
watch(
  filters,
  () => {
    clearTimeout(filterTimer)
    filterTimer = setTimeout(load, 300)
  },
  { deep: true },
)

const allCategories = computed(() => categoriesStore.categories)

// ── Toplu seçim (sadece düzenlenebilir satırlar seçilebilir) ──
const editableTransactions = computed(() => transactions.value.filter(isEditable))
const { selected, allSelected, toggleAll, toggleOne, clear } = useBulkSelection(editableTransactions)
async function bulkDelete(): Promise<void> {
  if (selected.value.size === 0) return
  if (!confirm(t('transactions.confirmDeleteBulk', { count: selected.value.size }))) return
  await Promise.all([...selected.value].map((id) => txApi.deleteTransaction(id)))
  clear()
  await Promise.all([load(), accountsStore.fetch()])
}

// ── Satır içi düzenleme ──
const editingId = ref<number | null>(null)
const editForm = reactive({ amount: 0, date: '', note: '', category_id: '' as number | '' })

function categoryOptionsFor(tx: Transaction) {
  return tx.type === 'income' ? categoriesStore.incomeCategories : categoriesStore.expenseCategories
}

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
  await Promise.all([load(), accountsStore.fetch()])
}

async function remove(tx: Transaction): Promise<void> {
  if (!confirm(t('transactions.confirmDelete'))) return
  await txApi.deleteTransaction(tx.id)
  await Promise.all([load(), accountsStore.fetch()])
}

onMounted(async () => {
  await Promise.all([accountsStore.fetch(), categoriesStore.fetch(), load()])
})
</script>

<template>
  <div class="p-6">
    <div class="mb-6">
      <h1 class="text-xl font-semibold text-text-primary">{{ t('transactions.title') }}</h1>
      <p class="mt-1 text-sm text-text-secondary">
        {{ t('transactions.subtitle') }}
      </p>
    </div>

    <!-- Filtreler -->
    <div class="mb-4 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-6">
      <div>
        <label class="mb-1 block text-xs text-text-muted">{{ t('common.search') }}</label>
        <input
          v-model="filters.search"
          :placeholder="t('common.search')"
          class="w-full rounded-md border border-border bg-bg-card px-3 py-2 text-sm text-text-primary outline-none focus:border-accent"
        />
      </div>
      <div>
        <label class="mb-1 block text-xs text-text-muted">{{ t('accounts.type') }}</label>
        <select
          v-model="filters.type"
          class="w-full rounded-md border border-border bg-bg-card px-3 py-2 text-sm text-text-primary outline-none focus:border-accent"
        >
          <option value="">{{ t('common.allTypes') }}</option>
          <option value="income">{{ t('common.income') }}</option>
          <option value="expense">{{ t('common.expense') }}</option>
          <option value="transfer">{{ t('common.transfer') }}</option>
        </select>
      </div>
      <div>
        <label class="mb-1 block text-xs text-text-muted">{{ t('common.account') }}</label>
        <select
          v-model="filters.account_id"
          class="w-full rounded-md border border-border bg-bg-card px-3 py-2 text-sm text-text-primary outline-none focus:border-accent"
        >
          <option value="">{{ t('transactions.allAccounts') }}</option>
          <option v-for="a in accountsStore.accounts" :key="a.id" :value="a.id">
            {{ a.name }}
          </option>
        </select>
      </div>
      <div>
        <label class="mb-1 block text-xs text-text-muted">{{ t('common.category') }}</label>
        <select
          v-model="filters.category_id"
          class="w-full rounded-md border border-border bg-bg-card px-3 py-2 text-sm text-text-primary outline-none focus:border-accent"
        >
          <option value="">{{ t('transactions.allCategories') }}</option>
          <option v-for="c in allCategories" :key="c.id" :value="c.id">
            {{ c.name }}
          </option>
        </select>
      </div>
      <div>
        <label class="mb-1 block text-xs text-text-muted">{{ t('transactions.dateFrom') }}</label>
        <input
          v-model="filters.date_from"
          type="date"
          class="w-full rounded-md border border-border bg-bg-card px-3 py-2 text-sm text-text-primary outline-none focus:border-accent"
        />
      </div>
      <div>
        <label class="mb-1 block text-xs text-text-muted">{{ t('transactions.dateTo') }}</label>
        <input
          v-model="filters.date_to"
          type="date"
          class="w-full rounded-md border border-border bg-bg-card px-3 py-2 text-sm text-text-primary outline-none focus:border-accent"
        />
      </div>
    </div>

    <label class="mb-4 flex items-center gap-2 text-sm text-text-secondary">
      <input v-model="filters.include_future" type="checkbox" />
      {{ t('transactions.showFuture') }}
    </label>

    <div v-if="selected.size > 0" class="mb-3 flex justify-end">
      <button
        class="rounded-md bg-expense px-3 py-2 text-sm font-medium text-white transition-colors hover:opacity-90"
        @click="bulkDelete"
      >
        {{ t('transactions.selectedDelete', { count: selected.size }) }}
      </button>
    </div>

    <!-- Liste -->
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
            v-for="tx in transactions"
            :key="tx.id"
            class="border-b border-border last:border-0 hover:bg-bg-hover"
          >
            <td class="px-4 py-3">
              <input
                v-if="isEditable(tx)"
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
              <td class="px-4 py-3 text-text-primary">{{ sourceName(tx) }}</td>
              <td class="px-4 py-2">
                <select
                  v-model="editForm.category_id"
                  class="w-full rounded border border-border bg-bg-primary px-2 py-1 text-text-primary outline-none focus:border-accent"
                >
                  <option value="">—</option>
                  <option v-for="c in categoryOptionsFor(tx)" :key="c.id" :value="c.id">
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
              <td class="px-4 py-3 text-text-secondary">
                {{ formatDate(tx.date) }}
                <span
                  v-if="isFuture(tx)"
                  class="ml-1.5 rounded-full bg-accent-light px-2 py-0.5 text-xs font-medium text-accent"
                >
                  {{ t('transactions.planned') }}
                </span>
              </td>
              <td class="px-4 py-3 text-text-primary">{{ sourceName(tx) }}</td>
              <td class="px-4 py-3">
                <span
                  v-if="tx.category"
                  class="inline-flex items-center gap-1.5 text-text-primary"
                >
                  <span class="h-2.5 w-2.5 rounded-full" :style="{ backgroundColor: tx.category.color }" />
                  {{ tx.category.name }}
                </span>
                <span v-else-if="tx.transfer_group_id" class="text-text-muted">{{ t('common.transfer') }}</span>
                <span v-else class="text-text-muted">—</span>
              </td>
              <td class="px-4 py-3 text-text-secondary">{{ tx.note || tx.merchant || '—' }}</td>
              <td
                class="px-4 py-3 text-right font-medium"
                :class="tx.type === 'income' ? 'text-income' : 'text-expense'"
              >
                {{ tx.type === 'income' ? '▲' : '▼' }} {{ formatMoney(tx.amount) }}
              </td>
              <td class="px-4 py-3 text-right">
                <span class="flex justify-end gap-2">
                  <button
                    v-if="isEditable(tx)"
                    class="text-text-muted transition-colors hover:text-accent"
                    :title="t('common.inlineEdit')"
                    @click="startEdit(tx)"
                  >
                    ✎
                  </button>
                  <button class="text-text-muted transition-colors hover:text-expense" :title="t('common.delete')" @click="remove(tx)">
                    🗑
                  </button>
                </span>
              </td>
            </template>
          </tr>
          <tr v-if="transactions.length === 0 && !loading">
            <td colspan="7" class="px-4 py-10 text-center text-text-secondary">
              {{ t('transactions.noRecords') }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
