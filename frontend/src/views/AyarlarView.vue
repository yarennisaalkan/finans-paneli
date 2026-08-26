<script setup lang="ts">
import { onMounted, ref } from 'vue'
import BaseModal from '@/components/ui/BaseModal.vue'
import { ApiError } from '@/lib/api/client'
import * as dataApi from '@/lib/api/data'
import { toggleTheme } from '@/lib/utils/theme'
import { useAccountsStore } from '@/stores/useAccountsStore'
import { useCategoriesStore } from '@/stores/useCategoriesStore'
import { useToastStore } from '@/stores/useToastStore'

const accountsStore = useAccountsStore()
const categoriesStore = useCategoriesStore()
const toastStore = useToastStore()

const colorSaving = ref<number | null>(null)
async function onColorChange(categoryId: number, e: Event): Promise<void> {
  const color = (e.target as HTMLInputElement).value
  colorSaving.value = categoryId
  try {
    await categoriesStore.setColor(categoryId, color)
  } catch {
    toastStore.error('Renk kaydedilemedi.')
  } finally {
    colorSaving.value = null
  }
}

async function onResetColor(categoryId: number): Promise<void> {
  colorSaving.value = categoryId
  try {
    await categoriesStore.resetColor(categoryId)
  } catch {
    toastStore.error('Sıfırlanamadı.')
  } finally {
    colorSaving.value = null
  }
}

const isDark = ref(document.documentElement.getAttribute('data-theme') === 'dark')
function onToggleTheme(): void {
  isDark.value = toggleTheme() === 'dark'
}

const exporting = ref(false)
async function exportCsv(): Promise<void> {
  exporting.value = true
  try {
    const blob = await dataApi.exportTransactionsCsv()
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'islemler.csv'
    a.click()
    URL.revokeObjectURL(url)
    toastStore.success('İşlemler dışa aktarıldı.')
  } catch {
    toastStore.error('Dışa aktarılamadı.')
  } finally {
    exporting.value = false
  }
}

// ── Veri silme ──
type DeleteScope = 'all' | number
const confirmOpen = ref(false)
const deleteScope = ref<DeleteScope>('all')
const confirmText = ref('')
const deleting = ref(false)

function openConfirm(scope: DeleteScope): void {
  deleteScope.value = scope
  confirmText.value = ''
  confirmOpen.value = true
}

const scopeLabel = () =>
  deleteScope.value === 'all'
    ? 'TÜM işlemler'
    : `"${accountsStore.accounts.find((a) => a.id === deleteScope.value)?.name}" hesabının işlemleri`

async function confirmDelete(): Promise<void> {
  if (confirmText.value !== 'SİL') return
  deleting.value = true
  try {
    const result =
      deleteScope.value === 'all'
        ? await dataApi.resetAllTransactions()
        : await dataApi.resetAccountTransactions(deleteScope.value)
    toastStore.success(`${result.deleted_count} işlem silindi.`)
    confirmOpen.value = false
    await accountsStore.fetch()
  } catch (e) {
    toastStore.error(e instanceof ApiError ? e.message : 'Silinemedi.')
  } finally {
    deleting.value = false
  }
}

onMounted(async () => {
  await Promise.all([accountsStore.fetch(), categoriesStore.fetch()])
})
</script>

<template>
  <div class="p-6">
    <h1 class="mb-6 text-xl font-semibold text-text-primary">Ayarlar</h1>

    <div class="max-w-lg space-y-6">
      <!-- Görünüm -->
      <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
        <h2 class="mb-4 text-sm font-medium text-text-secondary">Görünüm</h2>
        <label class="flex items-center justify-between">
          <span class="text-sm text-text-primary">Karanlık Mod</span>
          <button
            type="button"
            class="relative h-6 w-11 shrink-0 rounded-full border-0 p-0 transition-colors"
            :class="isDark ? 'bg-accent' : 'bg-border-strong'"
            @click="onToggleTheme"
          >
            <span
              class="absolute left-0.5 top-0.5 h-5 w-5 rounded-full bg-white transition-transform"
              :class="isDark ? 'translate-x-5' : 'translate-x-0'"
            />
          </button>
        </label>
      </div>

      <!-- Veri -->
      <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
        <h2 class="mb-4 text-sm font-medium text-text-secondary">Veri</h2>

        <div class="mb-4">
          <p class="mb-2 text-sm text-text-primary">İşlemleri Dışa Aktar</p>
          <button
            :disabled="exporting"
            class="rounded-md border border-border px-4 py-2 text-sm font-medium text-text-primary transition-colors hover:bg-bg-hover disabled:opacity-50"
            @click="exportCsv"
          >
            CSV Olarak İndir
          </button>
        </div>

        <div class="border-t border-border pt-4">
          <p class="mb-2 text-sm text-text-primary">Veri Silme</p>
          <p class="mb-3 text-xs text-text-muted">
            Bu işlemler geri alınamaz. Hesaplar/kartlar/kategoriler kalır, sadece işlem geçmişi silinir.
          </p>
          <div class="flex flex-wrap gap-2">
            <button
              class="rounded-md border border-expense px-3 py-1.5 text-xs font-medium text-expense transition-colors hover:bg-expense-bg"
              @click="openConfirm('all')"
            >
              Tüm İşlemleri Sil
            </button>
            <button
              v-for="a in accountsStore.accounts"
              :key="a.id"
              class="rounded-md border border-border px-3 py-1.5 text-xs font-medium text-text-secondary transition-colors hover:bg-bg-hover"
              @click="openConfirm(a.id)"
            >
              "{{ a.name }}" Hesabını Sıfırla
            </button>
          </div>
        </div>
      </div>

      <!-- Kategori Renkleri -->
      <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
        <h2 class="mb-1 text-sm font-medium text-text-secondary">Kategori Renkleri</h2>
        <p class="mb-4 text-xs text-text-muted">
          Her kategorinin rengini kişiselleştir — uygulamanın her yerinde (dashboard, takvim,
          raporlar, işlem listeleri) tutarlı şekilde kullanılır.
        </p>
        <ul class="space-y-2">
          <li
            v-for="c in categoriesStore.categories"
            :key="c.id"
            class="flex items-center justify-between gap-2 rounded-md px-1 py-1.5 hover:bg-bg-hover"
          >
            <div class="flex min-w-0 items-center gap-2">
              <input
                type="color"
                :value="c.color"
                class="h-6 w-6 shrink-0 cursor-pointer rounded border border-border bg-transparent p-0"
                :disabled="colorSaving === c.id"
                @change="onColorChange(c.id, $event)"
              />
              <span class="truncate text-sm text-text-primary">{{ c.name }}</span>
            </div>
            <button
              v-if="c.color.toLowerCase() !== c.default_color.toLowerCase()"
              class="shrink-0 text-xs text-accent hover:text-accent-hover"
              :disabled="colorSaving === c.id"
              @click="onResetColor(c.id)"
            >
              Varsayılana Sıfırla
            </button>
          </li>
        </ul>
      </div>
    </div>

    <BaseModal v-if="confirmOpen" title="Emin misin?" @close="confirmOpen = false">
      <div class="space-y-4">
        <p class="text-sm text-text-secondary">
          <strong class="text-expense">{{ scopeLabel() }}</strong> kalıcı olarak silinecek. Bu işlem
          geri alınamaz.
        </p>
        <div>
          <label class="mb-1 block text-sm text-text-secondary">Onaylamak için "SİL" yaz</label>
          <input
            v-model="confirmText"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-expense"
          />
        </div>
        <div class="flex justify-end gap-2 pt-2">
          <button
            class="rounded-md px-4 py-2 text-sm text-text-secondary transition-colors hover:bg-bg-hover"
            @click="confirmOpen = false"
          >
            Vazgeç
          </button>
          <button
            :disabled="confirmText !== 'SİL' || deleting"
            class="rounded-md bg-expense px-4 py-2 text-sm font-medium text-white transition-colors hover:opacity-90 disabled:opacity-50"
            @click="confirmDelete"
          >
            Sil
          </button>
        </div>
      </div>
    </BaseModal>
  </div>
</template>
