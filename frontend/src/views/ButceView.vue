<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import BaseModal from '@/components/ui/BaseModal.vue'
import BudgetComparisonChart from '@/components/charts/BudgetComparisonChart.vue'
import { ApiError } from '@/lib/api/client'
import type { Budget } from '@/lib/types/budget'
import { formatMoney } from '@/lib/utils/format'
import { useBudgetsStore } from '@/stores/useBudgetsStore'
import { useCategoriesStore } from '@/stores/useCategoriesStore'

const { t } = useI18n()
const budgetsStore = useBudgetsStore()
const categoriesStore = useCategoriesStore()

// Henüz bütçesi olmayan gider kategorileri (yeni bütçe eklerken seçilebilir)
const availableCategories = computed(() => {
  const used = new Set(budgetsStore.budgets.map((b) => b.category_id))
  return categoriesStore.expenseCategories.filter((c) => !used.has(c.id))
})

const modalOpen = ref(false)
const editingId = ref<number | null>(null)
const formError = ref<string | null>(null)
const form = reactive({
  category_id: 0,
  monthly_limit: 0,
  rollover_enabled: false,
})

function openCreate(): void {
  editingId.value = null
  form.category_id = availableCategories.value[0]?.id ?? 0
  form.monthly_limit = 0
  form.rollover_enabled = false
  formError.value = null
  modalOpen.value = true
}

function openEdit(b: Budget): void {
  editingId.value = b.id
  form.monthly_limit = Number(b.monthly_limit)
  form.rollover_enabled = b.rollover_enabled
  formError.value = null
  modalOpen.value = true
}

async function save(): Promise<void> {
  formError.value = null
  try {
    if (editingId.value == null) {
      await budgetsStore.create({
        category_id: form.category_id,
        monthly_limit: form.monthly_limit,
        rollover_enabled: form.rollover_enabled,
      })
    } else {
      await budgetsStore.update(editingId.value, {
        monthly_limit: form.monthly_limit,
        rollover_enabled: form.rollover_enabled,
      })
    }
    modalOpen.value = false
  } catch (e) {
    formError.value = e instanceof ApiError ? e.message : t('common.notSaved')
  }
}

async function remove(b: Budget): Promise<void> {
  if (!confirm(t('budget.confirmDelete', { name: b.category_name }))) return
  await budgetsStore.remove(b.id)
}

function stateLabel(state: string): string {
  if (state === 'danger') return t('budget.stateExceeded')
  if (state === 'warning') return t('budget.stateApproaching')
  return t('budget.stateNormal')
}
function stateColor(state: string): string {
  if (state === 'danger') return 'var(--expense)'
  if (state === 'warning') return 'var(--warning)'
  return 'var(--income)'
}

onMounted(async () => {
  await Promise.all([categoriesStore.fetch(), budgetsStore.fetch()])
})
</script>

<template>
  <div class="p-6">
    <div class="mb-6 flex items-center justify-between">
      <h1 class="text-xl font-semibold text-text-primary">{{ t('budget.title') }}</h1>
      <button
        :disabled="availableCategories.length === 0"
        class="rounded-md bg-accent px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-accent-hover disabled:cursor-not-allowed disabled:opacity-50"
        @click="openCreate"
      >
        {{ t('budget.newBudget') }}
      </button>
    </div>

    <div
      v-if="budgetsStore.budgets.length === 0 && !budgetsStore.loading"
      class="rounded-lg border border-dashed border-border-strong p-10 text-center text-text-secondary"
    >
      {{ t('budget.empty') }}
    </div>

    <!-- Bütçe vs gerçek karşılaştırma grafiği -->
    <div
      v-if="budgetsStore.budgets.length > 0"
      class="mb-6 rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]"
    >
      <h2 class="mb-3 text-sm font-medium text-text-secondary">{{ t('budget.comparisonChart') }}</h2>
      <BudgetComparisonChart
        :categories="budgetsStore.budgets.map((b) => b.category_name)"
        :limits="budgetsStore.budgets.map((b) => Number(b.effective_limit))"
        :spent="budgetsStore.budgets.map((b) => Number(b.spent))"
      />
    </div>

    <!-- Bütçe kartları -->
    <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
      <div
        v-for="b in budgetsStore.budgets"
        :key="b.id"
        class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]"
      >
        <div class="flex items-start justify-between">
          <div class="flex items-center gap-2">
            <span class="h-2.5 w-2.5 rounded-full" :style="{ backgroundColor: b.category_color }" />
            <h3 class="font-semibold text-text-primary">{{ b.category_name }}</h3>
          </div>
          <div class="flex gap-2 text-sm">
            <button class="text-text-muted transition-colors hover:text-accent" :title="t('common.edit')" @click="openEdit(b)">✎</button>
            <button class="text-text-muted transition-colors hover:text-expense" :title="t('common.delete')" @click="remove(b)">🗑</button>
          </div>
        </div>

        <div class="mt-4">
          <div class="flex items-baseline justify-between text-sm">
            <span class="text-text-secondary">{{ formatMoney(b.spent) }} / {{ formatMoney(b.effective_limit) }}</span>
            <span class="text-xs font-medium" :style="{ color: stateColor(b.state) }">
              {{ stateLabel(b.state) }}
            </span>
          </div>
          <div class="mt-1.5 h-2 w-full overflow-hidden rounded-full bg-bg-hover">
            <div
              class="h-full rounded-full transition-all"
              :style="{
                width: `${Math.min(Number(b.progress_ratio) * 100, 100)}%`,
                backgroundColor: stateColor(b.state),
              }"
            />
          </div>
          <p v-if="b.rollover_enabled" class="mt-1.5 text-xs text-text-muted">
            {{ t('budget.rollover', { amount: formatMoney(b.rollover_amount), limit: formatMoney(b.monthly_limit) }) }}
          </p>
        </div>
      </div>
    </div>

    <BaseModal
      v-if="modalOpen"
      :title="editingId == null ? t('budget.newBudgetTitle') : t('budget.editBudgetTitle')"
      @close="modalOpen = false"
    >
      <form class="space-y-4" @submit.prevent="save">
        <div v-if="editingId == null">
          <label class="mb-1 block text-sm text-text-secondary">{{ t('common.category') }}</label>
          <select
            v-model="form.category_id"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          >
            <option v-for="c in availableCategories" :key="c.id" :value="c.id">
              {{ c.name }}
            </option>
          </select>
        </div>
        <div>
          <label class="mb-1 block text-sm text-text-secondary">{{ t('budget.monthlyLimitTl') }}</label>
          <input
            v-model.number="form.monthly_limit"
            type="number"
            step="0.01"
            min="0.01"
            required
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
        </div>
        <div class="flex items-center gap-2">
          <input id="rollover" v-model="form.rollover_enabled" type="checkbox" class="h-4 w-4" />
          <label class="text-sm text-text-secondary" for="rollover">
            {{ t('budget.rolloverLabel') }}
          </label>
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
