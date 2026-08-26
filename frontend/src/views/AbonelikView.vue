<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import BaseModal from '@/components/ui/BaseModal.vue'
import { ApiError } from '@/lib/api/client'
import { BILLING_CYCLE_LABELS, type BillingCycle, type Subscription } from '@/lib/types/subscription'
import { formatDate, formatMoney, todayISO } from '@/lib/utils/format'
import { useAccountsStore } from '@/stores/useAccountsStore'
import { useCardsStore } from '@/stores/useCardsStore'
import { useCategoriesStore } from '@/stores/useCategoriesStore'
import { useSubscriptionsStore } from '@/stores/useSubscriptionsStore'

const { t } = useI18n()
const subscriptionsStore = useSubscriptionsStore()
const accountsStore = useAccountsStore()
const cardsStore = useCardsStore()
const categoriesStore = useCategoriesStore()

const billingCycles = Object.keys(BILLING_CYCLE_LABELS) as BillingCycle[]
const billingCycleLabels = computed<Record<BillingCycle, string>>(() => ({
  monthly: t('subscriptions.billingMonthly'),
  yearly: t('subscriptions.billingYearly'),
}))

const activeSubscriptions = computed(() => subscriptionsStore.subscriptions.filter((s) => s.is_active))
const inactiveSubscriptions = computed(() => subscriptionsStore.subscriptions.filter((s) => !s.is_active))

function sourceName(s: Subscription): string {
  if (s.account_id != null) {
    return accountsStore.accounts.find((a) => a.id === s.account_id)?.name ?? '—'
  }
  if (s.card_id != null) {
    return cardsStore.cards.find((c) => c.id === s.card_id)?.name ?? '—'
  }
  return '—'
}

function trialLabel(s: Subscription): string | null {
  if (s.trial_days_remaining == null) return null
  if (s.trial_days_remaining === 0) return t('subscriptions.trialEndsToday')
  return t('subscriptions.trialDaysLeft', { days: s.trial_days_remaining })
}

// ── Form ──
const modalOpen = ref(false)
const editingId = ref<number | null>(null)
const formError = ref<string | null>(null)
const form = reactive({
  name: '',
  amount: 0,
  billing_cycle: 'monthly' as BillingCycle,
  next_billing_date: todayISO(),
  has_trial: false,
  trial_end_date: todayISO(),
  source_type: 'account' as 'account' | 'card',
  account_id: 0,
  card_id: 0,
  category_id: '' as number | '',
})

function openCreate(): void {
  editingId.value = null
  form.name = ''
  form.amount = 0
  form.billing_cycle = 'monthly'
  form.next_billing_date = todayISO()
  form.has_trial = false
  form.trial_end_date = todayISO()
  form.source_type = 'account'
  form.account_id = accountsStore.accounts[0]?.id ?? 0
  form.card_id = cardsStore.cards[0]?.id ?? 0
  form.category_id = ''
  formError.value = null
  modalOpen.value = true
}

function openEdit(s: Subscription): void {
  editingId.value = s.id
  form.name = s.name
  form.amount = Number(s.amount)
  form.billing_cycle = s.billing_cycle
  form.next_billing_date = s.next_billing_date
  form.has_trial = s.trial_end_date !== null
  form.trial_end_date = s.trial_end_date ?? todayISO()
  form.category_id = s.category_id ?? ''
  formError.value = null
  modalOpen.value = true
}

async function save(): Promise<void> {
  formError.value = null
  try {
    if (editingId.value == null) {
      await subscriptionsStore.create({
        name: form.name,
        amount: form.amount,
        billing_cycle: form.billing_cycle,
        next_billing_date: form.next_billing_date,
        trial_end_date: form.has_trial ? form.trial_end_date : null,
        account_id: form.source_type === 'account' ? form.account_id : null,
        card_id: form.source_type === 'card' ? form.card_id : null,
        category_id: form.category_id === '' ? null : form.category_id,
      })
    } else {
      await subscriptionsStore.update(editingId.value, {
        name: form.name,
        amount: form.amount,
        billing_cycle: form.billing_cycle,
        next_billing_date: form.next_billing_date,
        trial_end_date: form.has_trial ? form.trial_end_date : null,
        category_id: form.category_id === '' ? null : form.category_id,
      })
    }
    modalOpen.value = false
  } catch (e) {
    formError.value = e instanceof ApiError ? e.message : t('common.notSaved')
  }
}

async function toggleActive(s: Subscription): Promise<void> {
  await subscriptionsStore.update(s.id, { is_active: !s.is_active })
}

async function remove(s: Subscription): Promise<void> {
  if (!confirm(t('subscriptions.confirmDelete', { name: s.name }))) return
  await subscriptionsStore.remove(s.id)
}

onMounted(async () => {
  await Promise.all([
    accountsStore.fetch(),
    cardsStore.fetch(),
    categoriesStore.fetch(),
    subscriptionsStore.fetch(),
  ])
})
</script>

<template>
  <div class="p-6">
    <div class="mb-6 flex items-center justify-between">
      <div>
        <h1 class="text-xl font-semibold text-text-primary">{{ t('subscriptions.title') }}</h1>
        <p class="mt-1 text-sm text-text-secondary">
          {{ t('subscriptions.annualTotal') }}:
          <span class="font-medium text-expense">{{ formatMoney(subscriptionsStore.totalAnnualCost) }}</span>
        </p>
      </div>
      <button
        class="rounded-md bg-accent px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-accent-hover"
        @click="openCreate"
      >
        {{ t('subscriptions.newSubscription') }}
      </button>
    </div>

    <div
      v-if="subscriptionsStore.subscriptions.length === 0 && !subscriptionsStore.loading"
      class="rounded-lg border border-dashed border-border-strong p-10 text-center text-text-secondary"
    >
      {{ t('subscriptions.empty') }}
    </div>

    <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
      <div
        v-for="s in activeSubscriptions"
        :key="s.id"
        class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]"
      >
        <div class="flex items-start justify-between">
          <div>
            <h3 class="font-semibold text-text-primary">{{ s.name }}</h3>
            <span class="text-xs text-text-muted">{{ sourceName(s) }}</span>
          </div>
          <div class="flex gap-2 text-sm">
            <button class="text-text-muted transition-colors hover:text-accent" :title="t('common.edit')" @click="openEdit(s)">✎</button>
            <button class="text-text-muted transition-colors hover:text-expense" :title="t('common.delete')" @click="remove(s)">🗑</button>
          </div>
        </div>

        <p class="mt-3 text-2xl font-semibold text-text-primary">
          {{ formatMoney(s.amount) }}
          <span class="text-sm font-normal text-text-muted">/ {{ s.billing_cycle === 'monthly' ? t('subscriptions.perMonth') : t('subscriptions.perYear') }}</span>
        </p>
        <p class="mt-1 text-xs text-text-muted">{{ t('subscriptions.nextBilling', { date: formatDate(s.next_billing_date) }) }}</p>

        <p
          v-if="trialLabel(s)"
          class="mt-2 inline-block rounded-full px-2.5 py-1 text-xs font-medium"
          :class="s.trial_days_remaining! <= 14 ? 'bg-warning-bg text-warning' : 'bg-bg-hover text-text-secondary'"
        >
          {{ trialLabel(s) }}
        </p>

        <button
          class="mt-4 w-full rounded-md border border-border py-2 text-sm font-medium text-text-secondary transition-colors hover:bg-bg-hover"
          @click="toggleActive(s)"
        >
          {{ t('subscriptions.makeInactive') }}
        </button>
      </div>
    </div>

    <!-- Pasif abonelikler -->
    <div v-if="inactiveSubscriptions.length > 0" class="mt-8">
      <h2 class="mb-3 text-sm font-medium text-text-secondary">{{ t('subscriptions.inactiveTitle') }}</h2>
      <div class="overflow-x-auto rounded-lg border border-border bg-bg-card">
        <table class="w-full text-sm">
          <tbody>
            <tr
              v-for="s in inactiveSubscriptions"
              :key="s.id"
              class="border-b border-border text-text-muted last:border-0"
            >
              <td class="px-4 py-3">{{ s.name }}</td>
              <td class="px-4 py-3">{{ formatMoney(s.amount) }}</td>
              <td class="px-4 py-3 text-right">
                <button class="text-accent hover:underline" @click="toggleActive(s)">{{ t('subscriptions.reactivate') }}</button>
              </td>
              <td class="px-4 py-3 text-right">
                <button class="text-text-muted transition-colors hover:text-expense" @click="remove(s)">🗑</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <BaseModal
      v-if="modalOpen"
      :title="editingId == null ? t('subscriptions.newSubscriptionTitle') : t('subscriptions.editSubscriptionTitle')"
      @close="modalOpen = false"
    >
      <form class="space-y-4" @submit.prevent="save">
        <div>
          <label class="mb-1 block text-sm text-text-secondary">{{ t('subscriptions.serviceName') }}</label>
          <input
            v-model="form.name"
            required
            :placeholder="t('subscriptions.serviceNamePlaceholder')"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
        </div>
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="mb-1 block text-sm text-text-secondary">{{ t('accounts.amountTl') }}</label>
            <input
              v-model.number="form.amount"
              type="number"
              step="0.01"
              min="0.01"
              required
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            />
          </div>
          <div>
            <label class="mb-1 block text-sm text-text-secondary">{{ t('subscriptions.cycle') }}</label>
            <select
              v-model="form.billing_cycle"
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            >
              <option v-for="c in billingCycles" :key="c" :value="c">{{ billingCycleLabels[c] }}</option>
            </select>
          </div>
        </div>
        <div>
          <label class="mb-1 block text-sm text-text-secondary">{{ t('subscriptions.firstBillingDate') }}</label>
          <input
            v-model="form.next_billing_date"
            type="date"
            required
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
        </div>

        <div v-if="editingId == null">
          <label class="mb-1 block text-sm text-text-secondary">{{ t('subscriptions.paymentSource') }}</label>
          <div class="mb-2 flex gap-2">
            <button
              type="button"
              class="flex-1 rounded-md border py-2 text-sm font-medium transition-colors"
              :class="form.source_type === 'account' ? 'border-accent bg-accent-light text-accent' : 'border-border text-text-secondary hover:bg-bg-hover'"
              @click="form.source_type = 'account'"
            >
              {{ t('subscriptions.sourceAccount') }}
            </button>
            <button
              type="button"
              class="flex-1 rounded-md border py-2 text-sm font-medium transition-colors"
              :class="form.source_type === 'card' ? 'border-accent bg-accent-light text-accent' : 'border-border text-text-secondary hover:bg-bg-hover'"
              @click="form.source_type = 'card'"
            >
              {{ t('subscriptions.sourceCard') }}
            </button>
          </div>
          <select
            v-if="form.source_type === 'account'"
            v-model="form.account_id"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          >
            <option v-for="a in accountsStore.accounts" :key="a.id" :value="a.id">{{ a.name }}</option>
          </select>
          <select
            v-else
            v-model="form.card_id"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          >
            <option v-for="c in cardsStore.cards" :key="c.id" :value="c.id">{{ c.name }}</option>
          </select>
        </div>

        <div class="flex items-center gap-2">
          <input id="has_trial" v-model="form.has_trial" type="checkbox" class="h-4 w-4" />
          <label class="text-sm text-text-secondary" for="has_trial">{{ t('subscriptions.hasTrial') }}</label>
        </div>
        <div v-if="form.has_trial">
          <label class="mb-1 block text-sm text-text-secondary">{{ t('subscriptions.trialEndDate') }}</label>
          <input
            v-model="form.trial_end_date"
            type="date"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
        </div>

        <div>
          <label class="mb-1 block text-sm text-text-secondary">
            {{ t('common.category') }} <span class="text-text-muted">{{ t('subscriptions.categoryHint') }}</span>
          </label>
          <select
            v-model="form.category_id"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          >
            <option value="">{{ t('subscriptions.categoryDefault') }}</option>
            <option v-for="c in categoriesStore.expenseCategories" :key="c.id" :value="c.id">
              {{ c.name }}
            </option>
          </select>
        </div>

        <p v-if="formError" class="text-sm text-expense">{{ formError }}</p>
        <div class="flex justify-end gap-2 pt-2">
          <button
            type="button"
            class="rounded-md px-4 py-2 text-sm text-text-secondary transition-colors hover:bg-bg-hover"
            @click="modalOpen = false"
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
  </div>
</template>
