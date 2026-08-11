<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import BaseModal from '@/components/ui/BaseModal.vue'
import { ApiError } from '@/lib/api/client'
import type { Transaction, TransactionType } from '@/lib/types/transaction'
import { todayISO } from '@/lib/utils/format'
import { useAccountsStore } from '@/stores/useAccountsStore'
import { useCategoriesStore } from '@/stores/useCategoriesStore'
import { useTransactionsStore } from '@/stores/useTransactionsStore'

const props = defineProps<{
  fixedType: TransactionType
  editing?: Transaction | null
}>()
const emit = defineEmits<{ close: []; saved: [] }>()

const accountsStore = useAccountsStore()
const categoriesStore = useCategoriesStore()
const txStore = useTransactionsStore()

const isExpense = computed(() => props.fixedType === 'expense')
const title = computed(() => {
  const noun = isExpense.value ? 'Gider' : 'Gelir'
  return props.editing ? `${noun} Düzenle` : `Yeni ${noun}`
})

const categories = computed(() =>
  isExpense.value
    ? categoriesStore.expenseCategories
    : categoriesStore.incomeCategories,
)

const error = ref<string | null>(null)
const form = reactive({
  account_id: props.editing?.account_id ?? accountsStore.accounts[0]?.id ?? 0,
  amount: props.editing ? Number(props.editing.amount) : 0,
  date: props.editing?.date ?? todayISO(),
  merchant: props.editing?.merchant ?? '',
  note: props.editing?.note ?? '',
  category_id: (props.editing?.category_id ?? '') as number | '',
})

async function save(): Promise<void> {
  error.value = null
  const payload = {
    account_id: form.account_id,
    type: props.fixedType,
    amount: form.amount,
    date: form.date,
    merchant: form.merchant || null,
    note: form.note || null,
    category_id: form.category_id === '' ? null : form.category_id,
  }
  try {
    if (props.editing) {
      await txStore.update(props.editing.id, payload)
    } else {
      await txStore.create(payload)
    }
    await accountsStore.fetch()
    emit('saved')
  } catch (e) {
    error.value = e instanceof ApiError ? e.message : 'Kaydedilemedi'
  }
}
</script>

<template>
  <BaseModal :title="title" @close="emit('close')">
    <form class="space-y-4" @submit.prevent="save">
      <div class="grid grid-cols-2 gap-3">
        <div>
          <label class="mb-1 block text-sm text-text-secondary">Hesap</label>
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
          <label class="mb-1 block text-sm text-text-secondary">Tutar (₺)</label>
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
          <label class="mb-1 block text-sm text-text-secondary">Tarih</label>
          <input
            v-model="form.date"
            type="date"
            required
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
        </div>
        <div>
          <label class="mb-1 block text-sm text-text-secondary">
            Kategori <span class="text-text-muted">(boş = otomatik)</span>
          </label>
          <select
            v-model="form.category_id"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          >
            <option value="">Otomatik</option>
            <option v-for="c in categories" :key="c.id" :value="c.id">
              {{ c.name }}
            </option>
          </select>
        </div>
      </div>
      <div>
        <label class="mb-1 block text-sm text-text-secondary">
          {{ isExpense ? 'Merchant (örn. MIGROS)' : 'Kaynak (örn. Şirket adı)' }}
        </label>
        <input
          v-model="form.merchant"
          class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
        />
      </div>
      <div>
        <label class="mb-1 block text-sm text-text-secondary">Açıklama</label>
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
          İptal
        </button>
        <button
          type="submit"
          class="rounded-md bg-accent px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-accent-hover"
        >
          Kaydet
        </button>
      </div>
    </form>
  </BaseModal>
</template>
