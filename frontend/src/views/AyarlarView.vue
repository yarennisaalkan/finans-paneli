<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import BaseModal from '@/components/ui/BaseModal.vue'
import { getLocale, setLocale, type AppLocale } from '@/i18n'
import { ApiError } from '@/lib/api/client'
import * as dataApi from '@/lib/api/data'
import { toggleTheme } from '@/lib/utils/theme'
import { useAccountsStore } from '@/stores/useAccountsStore'
import { useCategoriesStore } from '@/stores/useCategoriesStore'
import { useToastStore } from '@/stores/useToastStore'

const { t } = useI18n()
const accountsStore = useAccountsStore()
const categoriesStore = useCategoriesStore()
const toastStore = useToastStore()

// ── Dil ──
const locale = ref<AppLocale>(getLocale())
function onLocaleChange(next: AppLocale): void {
  locale.value = next
  setLocale(next)
}

const colorSaving = ref<number | null>(null)
async function onColorChange(categoryId: number, e: Event): Promise<void> {
  const color = (e.target as HTMLInputElement).value
  colorSaving.value = categoryId
  try {
    await categoriesStore.setColor(categoryId, color)
  } catch {
    toastStore.error(t('settings.colorSaveError'))
  } finally {
    colorSaving.value = null
  }
}

async function onResetColor(categoryId: number): Promise<void> {
  colorSaving.value = categoryId
  try {
    await categoriesStore.resetColor(categoryId)
  } catch {
    toastStore.error(t('settings.colorResetError'))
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
    toastStore.success(t('settings.exportSuccess'))
  } catch {
    toastStore.error(t('settings.exportError'))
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

const scopeLabel = computed(() =>
  deleteScope.value === 'all'
    ? t('settings.allTransactions')
    : t('settings.accountTransactions', {
        name: accountsStore.accounts.find((a) => a.id === deleteScope.value)?.name,
      }),
)

const deleteKeyword = computed(() => t('settings.deleteKeyword'))

async function confirmDelete(): Promise<void> {
  if (confirmText.value !== deleteKeyword.value) return
  deleting.value = true
  try {
    const result =
      deleteScope.value === 'all'
        ? await dataApi.resetAllTransactions()
        : await dataApi.resetAccountTransactions(deleteScope.value)
    toastStore.success(t('settings.deleteSuccess', { count: result.deleted_count }))
    confirmOpen.value = false
    await accountsStore.fetch()
  } catch (e) {
    toastStore.error(e instanceof ApiError ? e.message : t('settings.deleteError'))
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
    <h1 class="mb-6 text-xl font-semibold text-text-primary">{{ t('settings.title') }}</h1>

    <div class="max-w-lg space-y-6">
      <!-- Görünüm -->
      <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
        <h2 class="mb-4 text-sm font-medium text-text-secondary">{{ t('settings.appearance') }}</h2>
        <label class="mb-4 flex items-center justify-between">
          <span class="text-sm text-text-primary">{{ t('settings.darkMode') }}</span>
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

        <div class="flex items-center justify-between border-t border-border pt-4">
          <span class="text-sm text-text-primary">{{ t('settings.language') }}</span>
          <div class="flex gap-1 rounded-md border border-border p-0.5">
            <button
              type="button"
              class="rounded px-3 py-1 text-xs font-medium transition-colors"
              :class="locale === 'tr' ? 'bg-accent text-white' : 'text-text-secondary hover:bg-bg-hover'"
              @click="onLocaleChange('tr')"
            >
              {{ t('settings.languageTr') }}
            </button>
            <button
              type="button"
              class="rounded px-3 py-1 text-xs font-medium transition-colors"
              :class="locale === 'en' ? 'bg-accent text-white' : 'text-text-secondary hover:bg-bg-hover'"
              @click="onLocaleChange('en')"
            >
              {{ t('settings.languageEn') }}
            </button>
          </div>
        </div>
      </div>

      <!-- Veri -->
      <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
        <h2 class="mb-4 text-sm font-medium text-text-secondary">{{ t('settings.data') }}</h2>

        <div class="mb-4">
          <p class="mb-2 text-sm text-text-primary">{{ t('settings.exportTransactions') }}</p>
          <button
            :disabled="exporting"
            class="rounded-md border border-border px-4 py-2 text-sm font-medium text-text-primary transition-colors hover:bg-bg-hover disabled:opacity-50"
            @click="exportCsv"
          >
            {{ t('settings.downloadCsv') }}
          </button>
        </div>

        <div class="border-t border-border pt-4">
          <p class="mb-2 text-sm text-text-primary">{{ t('settings.deleteData') }}</p>
          <p class="mb-3 text-xs text-text-muted">
            {{ t('settings.deleteDataNote') }}
          </p>
          <div class="flex flex-wrap gap-2">
            <button
              class="rounded-md border border-expense px-3 py-1.5 text-xs font-medium text-expense transition-colors hover:bg-expense-bg"
              @click="openConfirm('all')"
            >
              {{ t('settings.deleteAllTransactions') }}
            </button>
            <button
              v-for="a in accountsStore.accounts"
              :key="a.id"
              class="rounded-md border border-border px-3 py-1.5 text-xs font-medium text-text-secondary transition-colors hover:bg-bg-hover"
              @click="openConfirm(a.id)"
            >
              {{ t('settings.resetAccount', { name: a.name }) }}
            </button>
          </div>
        </div>
      </div>

      <!-- Kategori Renkleri -->
      <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
        <h2 class="mb-1 text-sm font-medium text-text-secondary">{{ t('settings.categoryColors') }}</h2>
        <p class="mb-4 text-xs text-text-muted">
          {{ t('settings.categoryColorsNote') }}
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
              {{ t('settings.resetToDefault') }}
            </button>
          </li>
        </ul>
      </div>
    </div>

    <BaseModal v-if="confirmOpen" :title="t('settings.confirmTitle')" @close="confirmOpen = false">
      <div class="space-y-4">
        <p class="text-sm text-text-secondary">
          <i18n-t keypath="settings.confirmBody" tag="span">
            <template #scope>
              <strong class="text-expense">{{ scopeLabel }}</strong>
            </template>
          </i18n-t>
        </p>
        <div>
          <label class="mb-1 block text-sm text-text-secondary">
            {{ t('settings.typeToConfirm', { keyword: deleteKeyword }) }}
          </label>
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
            {{ t('settings.cancel') }}
          </button>
          <button
            :disabled="confirmText !== deleteKeyword || deleting"
            class="rounded-md bg-expense px-4 py-2 text-sm font-medium text-white transition-colors hover:opacity-90 disabled:opacity-50"
            @click="confirmDelete"
          >
            {{ t('settings.delete') }}
          </button>
        </div>
      </div>
    </BaseModal>
  </div>
</template>
