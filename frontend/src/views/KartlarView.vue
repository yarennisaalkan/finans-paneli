<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import BaseModal from '@/components/ui/BaseModal.vue'
import { ApiError } from '@/lib/api/client'
import type { Card } from '@/lib/types/card'
import { formatMoney } from '@/lib/utils/format'
import { useCardsStore } from '@/stores/useCardsStore'

const { t } = useI18n()
const cardsStore = useCardsStore()
const router = useRouter()

const modalOpen = ref(false)
const editingId = ref<number | null>(null)
const formError = ref<string | null>(null)
const form = reactive({
  name: '',
  credit_limit: 0,
  statement_day: 1,
  due_day: 15,
})

function openCreate(): void {
  editingId.value = null
  form.name = ''
  form.credit_limit = 0
  form.statement_day = 1
  form.due_day = 15
  formError.value = null
  modalOpen.value = true
}

function openEdit(card: Card): void {
  editingId.value = card.id
  form.name = card.name
  form.credit_limit = Number(card.credit_limit)
  form.statement_day = card.statement_day
  form.due_day = card.due_day
  formError.value = null
  modalOpen.value = true
}

async function save(): Promise<void> {
  formError.value = null
  try {
    if (editingId.value == null) {
      await cardsStore.create(form)
    } else {
      await cardsStore.update(editingId.value, form)
    }
    modalOpen.value = false
  } catch (e) {
    formError.value = e instanceof ApiError ? e.message : t('common.notSaved')
  }
}

async function remove(card: Card, event: Event): Promise<void> {
  event.stopPropagation()
  if (!confirm(t('cards.confirmDelete', { name: card.name }))) return
  await cardsStore.remove(card.id)
}

function usageRatio(card: Card): number {
  const limit = Number(card.credit_limit)
  if (limit <= 0) return 0
  return Math.min(Number(card.current_debt) / limit, 1.5)
}

function usageColor(ratio: number): string {
  if (ratio >= 0.9) return 'var(--expense)'
  if (ratio >= 0.7) return 'var(--warning)'
  return 'var(--accent)'
}

function openDetail(card: Card): void {
  router.push(`/kartlar/${card.id}`)
}

onMounted(cardsStore.fetch)
</script>

<template>
  <div class="p-6">
    <div class="mb-6 flex items-center justify-between">
      <h1 class="text-xl font-semibold text-text-primary">{{ t('cards.title') }}</h1>
      <button
        class="rounded-md bg-accent px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-accent-hover"
        @click="openCreate"
      >
        {{ t('cards.newCard') }}
      </button>
    </div>

    <div
      v-if="cardsStore.cards.length === 0 && !cardsStore.loading"
      class="rounded-lg border border-dashed border-border-strong p-10 text-center text-text-secondary"
    >
      {{ t('cards.empty') }}
    </div>

    <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
      <div
        v-for="card in cardsStore.cards"
        :key="card.id"
        class="cursor-pointer rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)] transition-colors hover:border-accent"
        @click="openDetail(card)"
      >
        <div class="flex items-start justify-between">
          <div>
            <h3 class="font-semibold text-text-primary">{{ card.name }}</h3>
            <span class="text-xs text-text-muted">
              {{ t('cards.statementDue', { statement: card.statement_day, due: card.due_day }) }}
            </span>
          </div>
          <div class="flex gap-2 text-sm">
            <button
              class="text-text-muted transition-colors hover:text-accent"
              :title="t('common.edit')"
              @click.stop="openEdit(card)"
            >
              ✎
            </button>
            <button
              class="text-text-muted transition-colors hover:text-expense"
              :title="t('common.delete')"
              @click="remove(card, $event)"
            >
              🗑
            </button>
          </div>
        </div>

        <div class="mt-4">
          <div class="flex items-baseline justify-between text-sm">
            <span class="text-text-secondary">{{ t('cards.debt') }}</span>
            <span class="font-medium text-text-primary">{{ formatMoney(card.current_debt) }}</span>
          </div>
          <div class="mt-1.5 h-2 w-full overflow-hidden rounded-full bg-bg-hover">
            <div
              class="h-full rounded-full transition-all"
              :style="{
                width: `${Math.min(usageRatio(card) * 100, 100)}%`,
                backgroundColor: usageColor(usageRatio(card)),
              }"
            />
          </div>
          <div class="mt-1.5 flex items-baseline justify-between text-xs">
            <span class="text-text-muted">{{ t('cards.limit', { amount: formatMoney(card.credit_limit) }) }}</span>
            <span
              class="font-medium"
              :class="Number(card.available_limit) < 0 ? 'text-expense' : 'text-text-secondary'"
            >
              {{ t('cards.available', { amount: formatMoney(card.available_limit) }) }}
            </span>
          </div>
        </div>
      </div>
    </div>

    <BaseModal
      v-if="modalOpen"
      :title="editingId == null ? t('cards.newCardTitle') : t('cards.editCardTitle')"
      @close="modalOpen = false"
    >
      <form class="space-y-4" @submit.prevent="save">
        <div>
          <label class="mb-1 block text-sm text-text-secondary">{{ t('cards.cardName') }}</label>
          <input
            v-model="form.name"
            required
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
        </div>
        <div>
          <label class="mb-1 block text-sm text-text-secondary">{{ t('cards.limitTl') }}</label>
          <input
            v-model.number="form.credit_limit"
            type="number"
            step="0.01"
            min="0.01"
            required
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
        </div>
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="mb-1 block text-sm text-text-secondary">{{ t('cards.statementDay') }}</label>
            <input
              v-model.number="form.statement_day"
              type="number"
              min="1"
              max="28"
              required
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            />
          </div>
          <div>
            <label class="mb-1 block text-sm text-text-secondary">{{ t('cards.dueDay') }}</label>
            <input
              v-model.number="form.due_day"
              type="number"
              min="1"
              max="28"
              required
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            />
          </div>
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
