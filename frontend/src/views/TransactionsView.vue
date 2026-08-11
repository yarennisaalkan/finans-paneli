<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import * as txApi from '@/lib/api/transactions'
import type { Transaction } from '@/lib/types/transaction'
import { formatDate, formatMoney } from '@/lib/utils/format'
import { useAccountsStore } from '@/stores/useAccountsStore'
import { useCategoriesStore } from '@/stores/useCategoriesStore'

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
})

function accountName(id: number): string {
  return accountsStore.accounts.find((a) => a.id === id)?.name ?? '—'
}

async function load(): Promise<void> {
  loading.value = true
  try {
    const base = {
      search: filters.search || undefined,
      account_id: filters.account_id === '' ? undefined : filters.account_id,
      category_id: filters.category_id === '' ? undefined : filters.category_id,
      date_from: filters.date_from || undefined,
      date_to: filters.date_to || undefined,
    }
    if (filters.type === 'transfer') {
      // Transfer bacakları: tüm hareketlerden transfer_group_id dolu olanlar
      const all = await txApi.listTransactions(base)
      transactions.value = all.filter((t) => t.transfer_group_id !== null)
    } else if (filters.type === 'income' || filters.type === 'expense') {
      transactions.value = await txApi.listTransactions({
        ...base,
        type: filters.type,
        exclude_transfers: true,
      })
    } else {
      transactions.value = await txApi.listTransactions(base)
    }
  } finally {
    loading.value = false
  }
}

let searchTimer: ReturnType<typeof setTimeout> | undefined
watch(
  () => filters.search,
  () => {
    clearTimeout(searchTimer)
    searchTimer = setTimeout(load, 300)
  },
)

const allCategories = computed(() => categoriesStore.categories)

async function remove(tx: Transaction): Promise<void> {
  if (!confirm('Bu işlem silinecek. Emin misin?')) return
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
      <h1 class="text-xl font-semibold text-text-primary">İşlemler</h1>
      <p class="mt-1 text-sm text-text-secondary">
        Tüm hareketler — gelir, gider ve transferler. Yeni kayıt için Gelirler/Giderler,
        transfer için Hesaplar sayfasını kullan.
      </p>
    </div>

    <!-- Filtreler -->
    <div class="mb-4 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-6">
      <input
        v-model="filters.search"
        placeholder="Ara"
        class="rounded-md border border-border bg-bg-card px-3 py-2 text-sm text-text-primary outline-none focus:border-accent"
      />
      <select
        v-model="filters.type"
        class="rounded-md border border-border bg-bg-card px-3 py-2 text-sm text-text-primary outline-none focus:border-accent"
        @change="load"
      >
        <option value="">Tüm türler</option>
        <option value="income">Gelir</option>
        <option value="expense">Gider</option>
        <option value="transfer">Transfer</option>
      </select>
      <select
        v-model="filters.account_id"
        class="rounded-md border border-border bg-bg-card px-3 py-2 text-sm text-text-primary outline-none focus:border-accent"
        @change="load"
      >
        <option value="">Tüm hesaplar</option>
        <option v-for="a in accountsStore.accounts" :key="a.id" :value="a.id">
          {{ a.name }}
        </option>
      </select>
      <select
        v-model="filters.category_id"
        class="rounded-md border border-border bg-bg-card px-3 py-2 text-sm text-text-primary outline-none focus:border-accent"
        @change="load"
      >
        <option value="">Tüm kategoriler</option>
        <option v-for="c in allCategories" :key="c.id" :value="c.id">
          {{ c.name }}
        </option>
      </select>
      <input
        v-model="filters.date_from"
        type="date"
        class="rounded-md border border-border bg-bg-card px-3 py-2 text-sm text-text-primary outline-none focus:border-accent"
        @change="load"
      />
      <input
        v-model="filters.date_to"
        type="date"
        class="rounded-md border border-border bg-bg-card px-3 py-2 text-sm text-text-primary outline-none focus:border-accent"
        @change="load"
      />
    </div>

    <!-- Liste -->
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
            v-for="tx in transactions"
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
              <span v-else-if="tx.transfer_group_id" class="text-text-muted">Transfer</span>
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
              <button
                class="text-text-muted transition-colors hover:text-expense"
                title="Sil"
                @click="remove(tx)"
              >
                🗑
              </button>
            </td>
          </tr>
          <tr v-if="transactions.length === 0 && !loading">
            <td colspan="6" class="px-4 py-10 text-center text-text-secondary">
              İşlem bulunamadı.
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
