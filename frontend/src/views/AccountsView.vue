<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import BaseModal from '@/components/ui/BaseModal.vue'
import { ApiError } from '@/lib/api/client'
import * as txApi from '@/lib/api/transactions'
import {
  ACCOUNT_TYPE_LABELS,
  type Account,
  type AccountType,
} from '@/lib/types/account'
import { formatMoney, todayISO } from '@/lib/utils/format'
import { useAccountsStore } from '@/stores/useAccountsStore'

const { t } = useI18n()
const accountsStore = useAccountsStore()

const accountTypes = Object.keys(ACCOUNT_TYPE_LABELS) as AccountType[]
const accountTypeLabels = computed<Record<AccountType, string>>(() => ({
  nakit: t('common.accountTypeNakit'),
  vadesiz: t('common.accountTypeVadesiz'),
  birikim: t('common.accountTypeBirikim'),
}))

const totalBalance = computed(() =>
  accountsStore.accounts.reduce((sum, a) => sum + Number(a.balance), 0),
)

const modalOpen = ref(false)
const editingId = ref<number | null>(null)
const formError = ref<string | null>(null)
const form = reactive<{ name: string; type: AccountType; starting_balance: number }>({
  name: '',
  type: 'vadesiz',
  starting_balance: 0,
})

function openCreate(): void {
  editingId.value = null
  form.name = ''
  form.type = 'vadesiz'
  form.starting_balance = 0
  formError.value = null
  modalOpen.value = true
}

function openEdit(account: Account): void {
  editingId.value = account.id
  form.name = account.name
  form.type = account.type
  form.starting_balance = Number(account.starting_balance)
  formError.value = null
  modalOpen.value = true
}

async function save(): Promise<void> {
  formError.value = null
  try {
    if (editingId.value == null) {
      await accountsStore.create({
        name: form.name,
        type: form.type,
        starting_balance: form.starting_balance,
      })
    } else {
      await accountsStore.update(editingId.value, {
        name: form.name,
        type: form.type,
        starting_balance: form.starting_balance,
      })
    }
    modalOpen.value = false
  } catch (e) {
    formError.value = e instanceof ApiError ? e.message : t('common.notSaved')
  }
}

async function remove(account: Account): Promise<void> {
  if (!confirm(t('accounts.confirmDelete', { name: account.name }))) {
    return
  }
  await accountsStore.remove(account.id)
}

// ── Transfer ──
const transferOpen = ref(false)
const transferError = ref<string | null>(null)
const transferForm = reactive({
  from_account_id: 0,
  to_account_id: 0,
  amount: 0,
  date: todayISO(),
  note: '',
})

function openTransfer(): void {
  const accs = accountsStore.accounts
  transferForm.from_account_id = accs[0]?.id ?? 0
  transferForm.to_account_id = accs[1]?.id ?? accs[0]?.id ?? 0
  transferForm.amount = 0
  transferForm.date = todayISO()
  transferForm.note = ''
  transferError.value = null
  transferOpen.value = true
}

async function saveTransfer(): Promise<void> {
  transferError.value = null
  if (transferForm.from_account_id === transferForm.to_account_id) {
    transferError.value = t('accounts.sameAccountError')
    return
  }
  try {
    await txApi.createTransfer({
      from_account_id: transferForm.from_account_id,
      to_account_id: transferForm.to_account_id,
      amount: transferForm.amount,
      date: transferForm.date,
      note: transferForm.note || null,
    })
    await accountsStore.fetch()
    transferOpen.value = false
  } catch (e) {
    transferError.value = e instanceof ApiError ? e.message : t('accounts.transferError')
  }
}

onMounted(accountsStore.fetch)
</script>

<template>
  <div class="p-6">
    <div class="mb-6 flex items-center justify-between">
      <div>
        <h1 class="text-xl font-semibold text-text-primary">{{ t('accounts.title') }}</h1>
        <p class="mt-1 text-sm text-text-secondary">
          {{ t('accounts.totalBalance') }}:
          <span class="font-medium text-text-primary">{{ formatMoney(totalBalance) }}</span>
        </p>
      </div>
      <div class="flex gap-2">
        <button
          class="rounded-md border border-border px-4 py-2 text-sm font-medium text-text-primary transition-colors hover:bg-bg-hover"
          @click="openTransfer"
        >
          {{ t('accounts.transfer') }}
        </button>
        <button
          class="rounded-md bg-accent px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-accent-hover"
          @click="openCreate"
        >
          {{ t('accounts.newAccount') }}
        </button>
      </div>
    </div>

    <div
      v-if="accountsStore.accounts.length === 0 && !accountsStore.loading"
      class="rounded-lg border border-dashed border-border-strong p-10 text-center text-text-secondary"
    >
      {{ t('accounts.empty') }}
    </div>

    <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
      <div
        v-for="account in accountsStore.accounts"
        :key="account.id"
        class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]"
      >
        <div class="flex items-start justify-between">
          <div>
            <h3 class="font-semibold text-text-primary">{{ account.name }}</h3>
            <span class="text-xs text-text-muted">
              {{ accountTypeLabels[account.type] }}
            </span>
          </div>
          <div class="flex gap-2 text-sm">
            <button
              class="text-text-muted transition-colors hover:text-accent"
              :title="t('common.edit')"
              @click="openEdit(account)"
            >
              ✎
            </button>
            <button
              class="text-text-muted transition-colors hover:text-expense"
              :title="t('common.delete')"
              @click="remove(account)"
            >
              🗑
            </button>
          </div>
        </div>
        <p class="mt-4 text-2xl font-semibold text-text-primary">
          {{ formatMoney(account.balance) }}
        </p>
      </div>
    </div>

    <BaseModal
      v-if="modalOpen"
      :title="editingId == null ? t('accounts.newAccountTitle') : t('accounts.editAccountTitle')"
      @close="modalOpen = false"
    >
      <form class="space-y-4" @submit.prevent="save">
        <div>
          <label class="mb-1 block text-sm text-text-secondary">{{ t('accounts.accountName') }}</label>
          <input
            v-model="form.name"
            required
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
        </div>
        <div>
          <label class="mb-1 block text-sm text-text-secondary">{{ t('accounts.type') }}</label>
          <select
            v-model="form.type"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          >
            <option v-for="at in accountTypes" :key="at" :value="at">
              {{ accountTypeLabels[at] }}
            </option>
          </select>
        </div>
        <div>
          <label class="mb-1 block text-sm text-text-secondary">{{ t('accounts.startingBalance') }}</label>
          <input
            v-model.number="form.starting_balance"
            type="number"
            step="0.01"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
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

    <!-- Transfer modalı -->
    <BaseModal
      v-if="transferOpen"
      :title="t('accounts.transferModalTitle')"
      @close="transferOpen = false"
    >
      <form class="space-y-4" @submit.prevent="saveTransfer">
        <div>
          <label class="mb-1 block text-sm text-text-secondary">{{ t('accounts.fromAccount') }}</label>
          <select
            v-model="transferForm.from_account_id"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          >
            <option v-for="a in accountsStore.accounts" :key="a.id" :value="a.id">
              {{ a.name }} ({{ formatMoney(a.balance) }})
            </option>
          </select>
        </div>
        <div>
          <label class="mb-1 block text-sm text-text-secondary">{{ t('accounts.toAccount') }}</label>
          <select
            v-model="transferForm.to_account_id"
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
              v-model.number="transferForm.amount"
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
              v-model="transferForm.date"
              type="date"
              required
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            />
          </div>
        </div>
        <div>
          <label class="mb-1 block text-sm text-text-secondary">{{ t('common.description') }}</label>
          <input
            v-model="transferForm.note"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
        </div>
        <p v-if="transferError" class="text-sm text-expense">{{ transferError }}</p>
        <div class="flex justify-end gap-2 pt-2">
          <button
            type="button"
            class="rounded-md px-4 py-2 text-sm text-text-secondary transition-colors hover:bg-bg-hover"
            @click="transferOpen = false"
          >
            {{ t('common.cancel') }}
          </button>
          <button
            type="submit"
            class="rounded-md bg-accent px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-accent-hover"
          >
            {{ t('accounts.doTransfer') }}
          </button>
        </div>
      </form>
    </BaseModal>
  </div>
</template>
