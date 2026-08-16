<script setup lang="ts">
import { useRouter } from 'vue-router'
import BaseModal from '@/components/ui/BaseModal.vue'
import type { MonthClosingSummary } from '@/lib/types/dashboard'
import { formatMoney, formatMonth } from '@/lib/utils/format'

const props = defineProps<{ summary: MonthClosingSummary }>()
const emit = defineEmits<{ close: [] }>()

const router = useRouter()

const savingsRate = () => {
  const income = Number(props.summary.income)
  if (income <= 0) return 0
  return ((income - Number(props.summary.expense)) / income) * 100
}

function goToBudget(): void {
  emit('close')
  router.push('/butce')
}
</script>

<template>
  <BaseModal :title="`${formatMonth(`${summary.year}-${String(summary.month).padStart(2, '0')}`)} Kapanışı`" @close="emit('close')">
    <div class="space-y-4">
      <p class="text-sm text-text-secondary">
        Geçen ay <strong class="text-expense">{{ formatMoney(summary.expense) }}</strong> harcadın,
        gelirinin <strong>%{{ savingsRate() >= 0 ? (100 - savingsRate()).toFixed(0) : '100+' }}</strong>'i.
      </p>

      <div v-if="summary.exceeded_budgets.length > 0">
        <p class="mb-2 text-sm font-medium text-text-primary">
          {{ summary.exceeded_budgets.length }} kategoride bütçe limiti aşıldı:
        </p>
        <ul class="space-y-1">
          <li
            v-for="b in summary.exceeded_budgets"
            :key="b.category_name"
            class="flex justify-between rounded-md bg-expense-bg px-3 py-2 text-sm"
          >
            <span class="text-text-primary">{{ b.category_name }}</span>
            <span class="text-expense">{{ formatMoney(b.spent) }} / {{ formatMoney(b.limit) }}</span>
          </li>
        </ul>
      </div>
      <p v-else class="text-sm text-income">Hiçbir bütçe aşılmadı — tebrikler!</p>

      <div class="flex justify-end gap-2 pt-2">
        <button
          class="rounded-md px-4 py-2 text-sm text-text-secondary transition-colors hover:bg-bg-hover"
          @click="emit('close')"
        >
          Kapat
        </button>
        <button
          class="rounded-md bg-accent px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-accent-hover"
          @click="goToBudget"
        >
          Bütçeleri Güncelle
        </button>
      </div>
    </div>
  </BaseModal>
</template>
