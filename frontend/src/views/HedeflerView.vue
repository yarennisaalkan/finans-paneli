<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import BaseModal from '@/components/ui/BaseModal.vue'
import { ApiError } from '@/lib/api/client'
import type { Goal } from '@/lib/types/goal'
import { formatMonth, formatMoney, todayISO } from '@/lib/utils/format'
import { useAccountsStore } from '@/stores/useAccountsStore'
import { useGoalsStore } from '@/stores/useGoalsStore'

const goalsStore = useGoalsStore()
const accountsStore = useAccountsStore()

const formOpen = ref(false)
const editingId = ref<number | null>(null)
const formError = ref<string | null>(null)
const form = reactive({
  name: '',
  target_amount: 0,
  linked_account_id: '' as number | '',
})

function openCreate(): void {
  editingId.value = null
  form.name = ''
  form.target_amount = 0
  form.linked_account_id = ''
  formError.value = null
  formOpen.value = true
}

function openEdit(g: Goal): void {
  editingId.value = g.id
  form.name = g.name
  form.target_amount = Number(g.target_amount)
  form.linked_account_id = g.linked_account_id ?? ''
  formError.value = null
  formOpen.value = true
}

async function save(): Promise<void> {
  formError.value = null
  const payload = {
    name: form.name,
    target_amount: form.target_amount,
    linked_account_id: form.linked_account_id === '' ? null : form.linked_account_id,
  }
  try {
    if (editingId.value == null) {
      await goalsStore.create(payload)
    } else {
      await goalsStore.update(editingId.value, payload)
    }
    formOpen.value = false
  } catch (e) {
    formError.value = e instanceof ApiError ? e.message : 'Kaydedilemedi'
  }
}

async function remove(g: Goal): Promise<void> {
  if (!confirm(`"${g.name}" hedefi silinecek. Emin misin?`)) return
  await goalsStore.remove(g.id)
}

// ── Para ekle/çıkar ──
const contribOpen = ref(false)
const contribGoal = ref<Goal | null>(null)
const contribError = ref<string | null>(null)
const contribForm = reactive({ direction: 'add' as 'add' | 'remove', amount: 0, date: todayISO(), note: '' })

function openContribute(g: Goal): void {
  contribGoal.value = g
  contribForm.direction = 'add'
  contribForm.amount = 0
  contribForm.date = todayISO()
  contribForm.note = ''
  contribError.value = null
  contribOpen.value = true
}

async function saveContribution(): Promise<void> {
  if (!contribGoal.value) return
  contribError.value = null
  const signedAmount = contribForm.direction === 'add' ? contribForm.amount : -contribForm.amount
  try {
    await goalsStore.contribute(contribGoal.value.id, {
      amount: signedAmount,
      date: contribForm.date,
      note: contribForm.note || null,
    })
    contribOpen.value = false
  } catch (e) {
    contribError.value = e instanceof ApiError ? e.message : 'İşlem yapılamadı'
  }
}

function accountName(id: number | null): string | null {
  if (id == null) return null
  return accountsStore.accounts.find((a) => a.id === id)?.name ?? null
}

function estimatedLabel(g: Goal): string {
  if (Number(g.remaining_amount) <= 0) return 'Tamamlandı 🎉'
  if (!g.estimated_completion_date) return 'Tahmin için birikim geçmişi gerekli'
  return `Tahmini bitiş: ${formatMonth(g.estimated_completion_date.slice(0, 7))}`
}

onMounted(async () => {
  await Promise.all([accountsStore.fetch(), goalsStore.fetch()])
})
</script>

<template>
  <div class="p-6">
    <div class="mb-6 flex items-center justify-between">
      <h1 class="text-xl font-semibold text-text-primary">Hedefler</h1>
      <button
        class="rounded-md bg-accent px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-accent-hover"
        @click="openCreate"
      >
        + Yeni Hedef
      </button>
    </div>

    <div
      v-if="goalsStore.goals.length === 0 && !goalsStore.loading"
      class="rounded-lg border border-dashed border-border-strong p-10 text-center text-text-secondary"
    >
      Henüz hedef yok. "Tatil fonu" gibi bir hedef ekleyerek başla.
    </div>

    <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
      <div
        v-for="g in goalsStore.goals"
        :key="g.id"
        class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]"
      >
        <div class="flex items-start justify-between">
          <div>
            <h3 class="font-semibold text-text-primary">{{ g.name }}</h3>
            <span v-if="accountName(g.linked_account_id)" class="text-xs text-text-muted">
              {{ accountName(g.linked_account_id) }} ile ilişkili
            </span>
          </div>
          <div class="flex gap-2 text-sm">
            <button class="text-text-muted transition-colors hover:text-accent" title="Düzenle" @click="openEdit(g)">✎</button>
            <button class="text-text-muted transition-colors hover:text-expense" title="Sil" @click="remove(g)">🗑</button>
          </div>
        </div>

        <div class="mt-4">
          <div class="flex items-baseline justify-between text-sm">
            <span class="font-medium text-text-primary">{{ formatMoney(g.current_amount) }}</span>
            <span class="text-text-muted">/ {{ formatMoney(g.target_amount) }}</span>
          </div>
          <div class="mt-1.5 h-2 w-full overflow-hidden rounded-full bg-bg-hover">
            <div
              class="h-full rounded-full bg-accent transition-all"
              :style="{ width: `${Math.min(Number(g.progress_ratio) * 100, 100)}%` }"
            />
          </div>
          <p class="mt-1.5 text-xs text-text-muted">{{ estimatedLabel(g) }}</p>
        </div>

        <button
          class="mt-4 w-full rounded-md border border-border py-2 text-sm font-medium text-text-primary transition-colors hover:bg-bg-hover"
          @click="openContribute(g)"
        >
          Para Ekle / Çıkar
        </button>
      </div>
    </div>

    <!-- Hedef oluştur/düzenle -->
    <BaseModal
      v-if="formOpen"
      :title="editingId == null ? 'Yeni Hedef' : 'Hedefi Düzenle'"
      @close="formOpen = false"
    >
      <form class="space-y-4" @submit.prevent="save">
        <div>
          <label class="mb-1 block text-sm text-text-secondary">Hedef Adı</label>
          <input
            v-model="form.name"
            required
            placeholder="Örn. Tatil fonu"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
        </div>
        <div>
          <label class="mb-1 block text-sm text-text-secondary">Hedef Tutar (₺)</label>
          <input
            v-model.number="form.target_amount"
            type="number"
            step="0.01"
            min="0.01"
            required
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
        </div>
        <div>
          <label class="mb-1 block text-sm text-text-secondary">
            İlişkili Hesap <span class="text-text-muted">(opsiyonel, sadece not amaçlı)</span>
          </label>
          <select
            v-model="form.linked_account_id"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          >
            <option value="">Yok</option>
            <option v-for="a in accountsStore.accounts" :key="a.id" :value="a.id">
              {{ a.name }}
            </option>
          </select>
        </div>
        <p v-if="formError" class="text-sm text-expense">{{ formError }}</p>
        <div class="flex justify-end gap-2 pt-2">
          <button
            type="button"
            class="rounded-md px-4 py-2 text-sm text-text-secondary transition-colors hover:bg-bg-hover"
            @click="formOpen = false"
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

    <!-- Para ekle/çıkar -->
    <BaseModal
      v-if="contribOpen && contribGoal"
      :title="`${contribGoal.name} — Para Ekle/Çıkar`"
      @close="contribOpen = false"
    >
      <form class="space-y-4" @submit.prevent="saveContribution">
        <div class="flex gap-2">
          <button
            type="button"
            class="flex-1 rounded-md border py-2 text-sm font-medium transition-colors"
            :class="contribForm.direction === 'add'
              ? 'border-income bg-income-bg text-income'
              : 'border-border text-text-secondary hover:bg-bg-hover'"
            @click="contribForm.direction = 'add'"
          >
            + Ekle
          </button>
          <button
            type="button"
            class="flex-1 rounded-md border py-2 text-sm font-medium transition-colors"
            :class="contribForm.direction === 'remove'
              ? 'border-expense bg-expense-bg text-expense'
              : 'border-border text-text-secondary hover:bg-bg-hover'"
            @click="contribForm.direction = 'remove'"
          >
            − Çıkar
          </button>
        </div>
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="mb-1 block text-sm text-text-secondary">Tutar (₺)</label>
            <input
              v-model.number="contribForm.amount"
              type="number"
              step="0.01"
              min="0.01"
              required
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            />
          </div>
          <div>
            <label class="mb-1 block text-sm text-text-secondary">Tarih</label>
            <input
              v-model="contribForm.date"
              type="date"
              required
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            />
          </div>
        </div>
        <div>
          <label class="mb-1 block text-sm text-text-secondary">Not</label>
          <input
            v-model="contribForm.note"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
        </div>
        <p v-if="contribError" class="text-sm text-expense">{{ contribError }}</p>
        <div class="flex justify-end gap-2 pt-2">
          <button
            type="button"
            class="rounded-md px-4 py-2 text-sm text-text-secondary transition-colors hover:bg-bg-hover"
            @click="contribOpen = false"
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
  </div>
</template>
