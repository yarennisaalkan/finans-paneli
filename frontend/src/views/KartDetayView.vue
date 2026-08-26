<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import BaseModal from '@/components/ui/BaseModal.vue'
import PieChart from '@/components/charts/PieChart.vue'
import * as cardsApi from '@/lib/api/cards'
import { ApiError } from '@/lib/api/client'
import { activeInstallmentGroups, installmentCalendar } from '@/lib/business/installment'
import { categoryDistribution } from '@/lib/business/summary'
import type { Transaction } from '@/lib/types/transaction'
import { formatDate, formatMoney, todayISO } from '@/lib/utils/format'
import { useAccountsStore } from '@/stores/useAccountsStore'
import { useCardsStore } from '@/stores/useCardsStore'
import { useCategoriesStore } from '@/stores/useCategoriesStore'

const { t } = useI18n()
const route = useRoute()
const router = useRouter()
const cardsStore = useCardsStore()
const accountsStore = useAccountsStore()
const categoriesStore = useCategoriesStore()

const cardId = computed(() => Number(route.params.id))
const card = computed(() => cardsStore.cards.find((c) => c.id === cardId.value))

const transactions = ref<Transaction[]>([])
const loading = ref(false)

const calendar = computed(() => installmentCalendar(transactions.value, 12))
const activeInstallments = computed(() => activeInstallmentGroups(transactions.value))
const distribution = computed(() => categoryDistribution(transactions.value, 'expense'))

async function loadTransactions(): Promise<void> {
  loading.value = true
  try {
    transactions.value = await cardsApi.listCardTransactions(cardId.value)
  } finally {
    loading.value = false
  }
}

// ── Yeni harcama ──
const expenseOpen = ref(false)
const expenseError = ref<string | null>(null)
const expenseForm = reactive({
  amount: 0,
  date: todayISO(),
  installment: false,
  installment_count: 2,
  note: '',
  merchant: '',
  category_id: '' as number | '',
})

function openExpense(): void {
  expenseForm.amount = 0
  expenseForm.date = todayISO()
  expenseForm.installment = false
  expenseForm.installment_count = 2
  expenseForm.note = ''
  expenseForm.merchant = ''
  expenseForm.category_id = ''
  expenseError.value = null
  expenseOpen.value = true
}

async function saveExpense(): Promise<void> {
  expenseError.value = null
  try {
    await cardsApi.createCardTransaction(cardId.value, {
      amount: expenseForm.amount,
      date: expenseForm.date,
      installment_count: expenseForm.installment ? expenseForm.installment_count : null,
      note: expenseForm.note || null,
      merchant: expenseForm.merchant || null,
      category_id: expenseForm.category_id === '' ? null : expenseForm.category_id,
    })
    await Promise.all([loadTransactions(), cardsStore.fetch()])
    expenseOpen.value = false
  } catch (e) {
    expenseError.value = e instanceof ApiError ? e.message : t('common.notSaved')
  }
}

// ── Ödeme ──
const paymentOpen = ref(false)
const paymentError = ref<string | null>(null)
const paymentForm = reactive({
  account_id: 0,
  amount: 0,
  date: todayISO(),
})

function openPayment(): void {
  paymentForm.account_id = accountsStore.accounts[0]?.id ?? 0
  paymentForm.amount = card.value ? Number(card.value.current_debt) : 0
  paymentForm.date = todayISO()
  paymentError.value = null
  paymentOpen.value = true
}

async function savePayment(): Promise<void> {
  paymentError.value = null
  try {
    await cardsApi.createCardPayment(cardId.value, {
      account_id: paymentForm.account_id,
      amount: paymentForm.amount,
      date: paymentForm.date,
    })
    await Promise.all([loadTransactions(), cardsStore.fetch(), accountsStore.fetch()])
    paymentOpen.value = false
  } catch (e) {
    paymentError.value = e instanceof ApiError ? e.message : t('cardDetail.paymentError')
  }
}

onMounted(async () => {
  await Promise.all([
    cardsStore.fetch(),
    accountsStore.fetch(),
    categoriesStore.fetch(),
    loadTransactions(),
  ])
})
</script>

<template>
  <div class="p-6">
    <button
      class="mb-4 text-sm text-text-secondary transition-colors hover:text-accent"
      @click="router.push('/kartlar')"
    >
      {{ t('cardDetail.back') }}
    </button>

    <div v-if="card" class="mb-6 flex flex-wrap items-center justify-between gap-3">
      <div>
        <h1 class="text-xl font-semibold text-text-primary">{{ card.name }}</h1>
        <p class="mt-1 text-sm text-text-secondary">
          {{ t('cardDetail.debt') }}: <span class="font-medium text-expense">{{ formatMoney(card.current_debt) }}</span>
          · {{ t('cardDetail.available') }}:
          <span class="font-medium text-text-primary">{{ formatMoney(card.available_limit) }}</span>
        </p>
      </div>
      <div class="flex gap-2">
        <button
          class="rounded-md border border-border px-4 py-2 text-sm font-medium text-text-primary transition-colors hover:bg-bg-hover"
          @click="openPayment"
        >
          {{ t('cardDetail.makePayment') }}
        </button>
        <button
          class="rounded-md bg-accent px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-accent-hover"
          @click="openExpense"
        >
          {{ t('cardDetail.newExpense') }}
        </button>
      </div>
    </div>

    <!-- Aktif taksitler -->
    <div
      v-if="activeInstallments.length > 0"
      class="mb-6 rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]"
    >
      <h2 class="mb-3 text-sm font-medium text-text-secondary">{{ t('cardDetail.ongoingInstallments') }}</h2>
      <ul class="divide-y divide-border">
        <li
          v-for="g in activeInstallments"
          :key="g.parentId"
          class="flex items-center justify-between py-2.5 text-sm"
        >
          <div>
            <span class="text-text-primary">{{ g.label }}</span>
            <span class="ml-2 text-xs text-text-muted">
              {{ t('cardDetail.installmentsPassed', { paid: g.paidCount, count: g.installmentCount }) }}
            </span>
          </div>
          <span class="text-text-secondary">{{ formatMoney(g.monthlyAmount) }} {{ t('cardDetail.perMonth') }}</span>
        </li>
      </ul>
    </div>

    <!-- Taksit takvimi + kategori dağılımı -->
    <div class="mb-6 grid grid-cols-1 gap-4 lg:grid-cols-2">
      <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
        <h2 class="mb-3 text-sm font-medium text-text-secondary">{{ t('cardDetail.installmentCalendar') }}</h2>
        <ul class="max-h-64 space-y-1.5 overflow-y-auto text-sm">
          <li
            v-for="m in calendar"
            :key="m.month"
            class="flex items-center justify-between border-b border-border py-1.5 last:border-0"
          >
            <span class="text-text-secondary">{{ m.label }}</span>
            <span :class="m.total > 0 ? 'font-medium text-text-primary' : 'text-text-muted'">
              {{ formatMoney(m.total) }}
            </span>
          </li>
        </ul>
      </div>
      <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
        <h2 class="mb-3 text-sm font-medium text-text-secondary">{{ t('cardDetail.categoryDistribution') }}</h2>
        <PieChart :data="distribution" />
      </div>
    </div>

    <!-- Harcama listesi -->
    <div class="overflow-x-auto rounded-lg border border-border bg-bg-card">
      <table class="w-full text-sm">
        <thead>
          <tr class="border-b border-border text-left text-text-muted">
            <th class="px-4 py-3 font-medium">{{ t('common.date') }}</th>
            <th class="px-4 py-3 font-medium">{{ t('common.category') }}</th>
            <th class="px-4 py-3 font-medium">{{ t('common.description') }}</th>
            <th class="px-4 py-3 text-right font-medium">{{ t('common.amount') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="tx in transactions"
            :key="tx.id"
            class="border-b border-border last:border-0 hover:bg-bg-hover"
          >
            <td class="px-4 py-3 text-text-secondary">{{ formatDate(tx.date) }}</td>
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
            <td class="px-4 py-3 text-right font-medium text-expense">
              ▼ {{ formatMoney(tx.amount) }}
            </td>
          </tr>
          <tr v-if="transactions.length === 0 && !loading">
            <td colspan="4" class="px-4 py-10 text-center text-text-secondary">
              {{ t('cardDetail.noExpenses') }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Yeni harcama modalı -->
    <BaseModal v-if="expenseOpen" :title="t('cardDetail.newExpenseTitle')" @close="expenseOpen = false">
      <form class="space-y-4" @submit.prevent="saveExpense">
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="mb-1 block text-sm text-text-secondary">{{ t('accounts.amountTl') }}</label>
            <input
              v-model.number="expenseForm.amount"
              type="number"
              step="0.01"
              min="0.01"
              required
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            />
          </div>
          <div>
            <label class="mb-1 block text-sm text-text-secondary">{{ t('common.date') }}</label>
            <input
              v-model="expenseForm.date"
              type="date"
              required
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            />
          </div>
        </div>

        <div class="flex items-center gap-2">
          <input id="installment" v-model="expenseForm.installment" type="checkbox" class="h-4 w-4" />
          <label class="text-sm text-text-secondary" for="installment">{{ t('cardDetail.installmentToggle') }}</label>
        </div>
        <div v-if="expenseForm.installment">
          <label class="mb-1 block text-sm text-text-secondary">{{ t('cardDetail.installmentCount') }}</label>
          <input
            v-model.number="expenseForm.installment_count"
            type="number"
            min="2"
            max="36"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
        </div>

        <div>
          <label class="mb-1 block text-sm text-text-secondary">
            {{ t('common.category') }} <span class="text-text-muted">{{ t('transactionModal.categoryHint') }}</span>
          </label>
          <select
            v-model="expenseForm.category_id"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          >
            <option value="">{{ t('transactionModal.auto') }}</option>
            <option v-for="c in categoriesStore.expenseCategories" :key="c.id" :value="c.id">
              {{ c.name }}
            </option>
          </select>
        </div>
        <div>
          <label class="mb-1 block text-sm text-text-secondary">{{ t('cardDetail.merchant') }}</label>
          <input
            v-model="expenseForm.merchant"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
        </div>
        <div>
          <label class="mb-1 block text-sm text-text-secondary">{{ t('common.description') }}</label>
          <input
            v-model="expenseForm.note"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
        </div>
        <p v-if="expenseError" class="text-sm text-expense">{{ expenseError }}</p>
        <div class="flex justify-end gap-2 pt-2">
          <button
            type="button"
            class="rounded-md px-4 py-2 text-sm text-text-secondary transition-colors hover:bg-bg-hover"
            @click="expenseOpen = false"
          >
            {{ t('common.cancel') }}
          </button>
          <button
            type="submit"
            class="rounded-md bg-accent px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-accent-hover"
          >
            {{ t('common.save') }}
          </button>
        </div>
      </form>
    </BaseModal>

    <!-- Ödeme modalı -->
    <BaseModal v-if="paymentOpen" :title="t('cardDetail.paymentTitle')" @close="paymentOpen = false">
      <form class="space-y-4" @submit.prevent="savePayment">
        <div>
          <label class="mb-1 block text-sm text-text-secondary">{{ t('cardDetail.payAccount') }}</label>
          <select
            v-model="paymentForm.account_id"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          >
            <option v-for="a in accountsStore.accounts" :key="a.id" :value="a.id">
              {{ a.name }} ({{ formatMoney(a.balance) }})
            </option>
          </select>
        </div>
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="mb-1 block text-sm text-text-secondary">{{ t('accounts.amountTl') }}</label>
            <input
              v-model.number="paymentForm.amount"
              type="number"
              step="0.01"
              min="0.01"
              required
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            />
          </div>
          <div>
            <label class="mb-1 block text-sm text-text-secondary">{{ t('common.date') }}</label>
            <input
              v-model="paymentForm.date"
              type="date"
              required
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            />
          </div>
        </div>
        <p v-if="paymentError" class="text-sm text-expense">{{ paymentError }}</p>
        <div class="flex justify-end gap-2 pt-2">
          <button
            type="button"
            class="rounded-md px-4 py-2 text-sm text-text-secondary transition-colors hover:bg-bg-hover"
            @click="paymentOpen = false"
          >
            {{ t('common.cancel') }}
          </button>
          <button
            type="submit"
            class="rounded-md bg-accent px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-accent-hover"
          >
            {{ t('cardDetail.pay') }}
          </button>
        </div>
      </form>
    </BaseModal>
  </div>
</template>
