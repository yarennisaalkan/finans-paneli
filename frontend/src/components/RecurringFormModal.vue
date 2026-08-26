<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import BaseModal from '@/components/ui/BaseModal.vue'
import { ApiError } from '@/lib/api/client'
import { type Frequency } from '@/lib/types/recurring'
import type { TransactionType } from '@/lib/types/transaction'
import { todayISO } from '@/lib/utils/format'
import { useAccountsStore } from '@/stores/useAccountsStore'
import { useCategoriesStore } from '@/stores/useCategoriesStore'
import { useRecurringStore } from '@/stores/useRecurringStore'

const props = defineProps<{ fixedType: TransactionType }>()
const emit = defineEmits<{ close: []; saved: [] }>()

const { t } = useI18n()
const accountsStore = useAccountsStore()
const categoriesStore = useCategoriesStore()
const recurringStore = useRecurringStore()

const frequencies: Frequency[] = ['daily', 'weekly', 'monthly', 'yearly']
const frequencyLabels = computed<Record<Frequency, string>>(() => ({
  daily: t('common.frequencyDaily'),
  weekly: t('common.frequencyWeekly'),
  monthly: t('common.frequencyMonthly'),
  yearly: t('common.frequencyYearly'),
}))
const categories = computed(() =>
  props.fixedType === 'expense'
    ? categoriesStore.expenseCategories
    : categoriesStore.incomeCategories,
)

const error = ref<string | null>(null)
const form = reactive({
  account_id: accountsStore.accounts[0]?.id ?? 0,
  amount: 0,
  frequency: 'monthly' as Frequency,
  next_due_date: todayISO(),
  note: '',
  category_id: '' as number | '',
})

async function save(): Promise<void> {
  error.value = null
  try {
    await recurringStore.create({
      account_id: form.account_id,
      type: props.fixedType,
      amount: form.amount,
      frequency: form.frequency,
      next_due_date: form.next_due_date,
      note: form.note || null,
      category_id: form.category_id === '' ? null : form.category_id,
    })
    emit('saved')
  } catch (e) {
    error.value = e instanceof ApiError ? e.message : t('common.notSaved')
  }
}
</script>

<template>
  <BaseModal
    :title="fixedType === 'income' ? t('recurringModal.titleIncome') : t('recurringModal.titleExpense')"
    @close="emit('close')"
  >
    <form class="space-y-4" @submit.prevent="save">
      <div class="grid grid-cols-2 gap-3">
        <div>
          <label class="mb-1 block text-sm text-text-secondary">{{ t('common.account') }}</label>
          <select
            v-model="form.account_id"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          >
            <option v-for="a in accountsStore.accounts" :key="a.id" :value="a.id">
              {{ a.name }}
            </option>
          </select>
        </div>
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
      </div>
      <div class="grid grid-cols-2 gap-3">
        <div>
          <label class="mb-1 block text-sm text-text-secondary">{{ t('recurringModal.frequency') }}</label>
          <select
            v-model="form.frequency"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          >
            <option v-for="f in frequencies" :key="f" :value="f">
              {{ frequencyLabels[f] }}
            </option>
          </select>
        </div>
        <div>
          <label class="mb-1 block text-sm text-text-secondary">{{ t('recurringModal.firstDate') }}</label>
          <input
            v-model="form.next_due_date"
            type="date"
            required
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
        </div>
      </div>
      <div>
        <label class="mb-1 block text-sm text-text-secondary">{{ t('common.category') }}</label>
        <select
          v-model="form.category_id"
          class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
        >
          <option value="">{{ t('recurringModal.notSelected') }}</option>
          <option v-for="c in categories" :key="c.id" :value="c.id">
            {{ c.name }}
          </option>
        </select>
      </div>
      <div>
        <label class="mb-1 block text-sm text-text-secondary">{{ t('common.description') }}</label>
        <input
          v-model="form.note"
          class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
        />
      </div>
      <p v-if="error" class="text-sm text-expense">{{ error }}</p>
      <div class="flex justify-end gap-2 pt-2">
        <button
          type="button"
          class="rounded-md px-4 py-2 text-sm text-text-secondary transition-colors hover:bg-bg-hover"
          @click="emit('close')"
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
</template>
