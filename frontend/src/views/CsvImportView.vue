<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ApiError } from '@/lib/api/client'
import type { ConfirmDraftInput } from '@/lib/types/csvImport'
import { formatDate, formatMoney } from '@/lib/utils/format'
import { useAccountsStore } from '@/stores/useAccountsStore'
import { useCategoriesStore } from '@/stores/useCategoriesStore'
import { useCsvImportStore } from '@/stores/useCsvImportStore'

const accountsStore = useAccountsStore()
const categoriesStore = useCategoriesStore()
const csvImportStore = useCsvImportStore()

const selectedFile = ref<File | null>(null)
const accountId = ref<number | ''>('')
const mapping = reactive({ dateCol: 0, descCol: 0, amountCol: 0 })
const excluded = ref<Set<number>>(new Set())
const rowOverrides = reactive<Record<number, { category_id: number | null }>>({})
const error = ref<string | null>(null)
const successMessage = ref<string | null>(null)
const importing = ref(false)

async function onFileChange(e: Event): Promise<void> {
  const file = (e.target as HTMLInputElement).files?.[0]
  if (!file) return
  selectedFile.value = file
  csvImportStore.reset()
  error.value = null
  successMessage.value = null
  await csvImportStore.sniff(file)
  if (csvImportStore.sniffResult) {
    mapping.dateCol = csvImportStore.sniffResult.suggested_date_col ?? 0
    mapping.descCol = csvImportStore.sniffResult.suggested_desc_col ?? 0
    mapping.amountCol = csvImportStore.sniffResult.suggested_amount_col ?? 0
  }
}

async function loadPreview(): Promise<void> {
  if (!selectedFile.value) return
  error.value = null
  await csvImportStore.preview(selectedFile.value, mapping.dateCol, mapping.descCol, mapping.amountCol)
  // Mükerrer görünen satırlar (mevcut işlemlerle tarih+tutar+tür+açıklama eşleşen)
  // varsayılan olarak hariç tutulur — kullanıcı isterse elle işaretleyip yine de ekleyebilir.
  excluded.value = new Set(
    csvImportStore.drafts.filter((d) => d.is_duplicate).map((d) => d.row_index),
  )
}

function toggleExclude(rowIndex: number): void {
  if (excluded.value.has(rowIndex)) excluded.value.delete(rowIndex)
  else excluded.value.add(rowIndex)
}

function categoryOptionsFor(type: 'income' | 'expense') {
  return type === 'income' ? categoriesStore.incomeCategories : categoriesStore.expenseCategories
}

function categoryFor(rowIndex: number, fallback: number | null): number | null {
  return rowOverrides[rowIndex]?.category_id ?? fallback
}

const importableCount = computed(
  () => csvImportStore.drafts.filter((d) => !d.error && !excluded.value.has(d.row_index)).length,
)

async function runImport(): Promise<void> {
  if (accountId.value === '') {
    error.value = 'Hesap seçmelisin'
    return
  }
  const input: ConfirmDraftInput[] = csvImportStore.drafts
    .filter((d) => !d.error && !excluded.value.has(d.row_index) && d.date && d.amount)
    .map((d) => ({
      date: d.date as string,
      description: d.description,
      amount: Number(d.amount),
      type: d.type,
      category_id: categoryFor(d.row_index, d.category_id),
    }))

  if (input.length === 0) {
    error.value = 'İçe aktarılacak satır yok'
    return
  }

  importing.value = true
  error.value = null
  try {
    const count = await csvImportStore.confirm(accountId.value, input)
    successMessage.value = `${count} işlem içe aktarıldı.`
    csvImportStore.reset()
    selectedFile.value = null
    await accountsStore.fetch()
  } catch (e) {
    error.value = e instanceof ApiError ? e.message : 'İçe aktarılamadı'
  } finally {
    importing.value = false
  }
}

onMounted(async () => {
  await Promise.all([accountsStore.fetch(), categoriesStore.fetch()])
})
</script>

<template>
  <div class="p-6">
    <div class="mb-6">
      <h1 class="text-xl font-semibold text-text-primary">CSV İçe Aktar</h1>
      <p class="mt-1 text-sm text-text-secondary">
        Banka hesap dökümünü (CSV) yükle, önizle, kategorileri kontrol et, sonra içe aktar.
      </p>
    </div>

    <div class="max-w-4xl space-y-6">
      <!-- Dosya + hesap seçimi -->
      <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div>
            <label class="mb-1 block text-sm text-text-secondary">Hesap</label>
            <select
              v-model="accountId"
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            >
              <option value="" disabled>Hesap seç</option>
              <option v-for="a in accountsStore.accounts" :key="a.id" :value="a.id">{{ a.name }}</option>
            </select>
          </div>
          <div>
            <label class="mb-1 block text-sm text-text-secondary">CSV Dosyası</label>
            <input
              type="file"
              accept=".csv"
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-sm text-text-primary outline-none focus:border-accent"
              @change="onFileChange"
            />
          </div>
        </div>
      </div>

      <p v-if="successMessage" class="rounded-md bg-income-bg px-4 py-3 text-sm text-income">{{ successMessage }}</p>
      <p v-if="error" class="rounded-md bg-expense-bg px-4 py-3 text-sm text-expense">{{ error }}</p>

      <!-- Kolon eşleştirme -->
      <div v-if="csvImportStore.sniffResult" class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
        <h2 class="mb-3 text-sm font-medium text-text-secondary">
          Kolon Eşleştirme ({{ csvImportStore.sniffResult.row_count }} satır bulundu)
        </h2>
        <div class="grid grid-cols-1 gap-4 sm:grid-cols-3">
          <div>
            <label class="mb-1 block text-sm text-text-secondary">Tarih Kolonu</label>
            <select
              v-model.number="mapping.dateCol"
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            >
              <option v-for="(h, i) in csvImportStore.sniffResult.headers" :key="i" :value="i">{{ h }}</option>
            </select>
          </div>
          <div>
            <label class="mb-1 block text-sm text-text-secondary">Açıklama Kolonu</label>
            <select
              v-model.number="mapping.descCol"
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            >
              <option v-for="(h, i) in csvImportStore.sniffResult.headers" :key="i" :value="i">{{ h }}</option>
            </select>
          </div>
          <div>
            <label class="mb-1 block text-sm text-text-secondary">Tutar Kolonu</label>
            <select
              v-model.number="mapping.amountCol"
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            >
              <option v-for="(h, i) in csvImportStore.sniffResult.headers" :key="i" :value="i">{{ h }}</option>
            </select>
          </div>
        </div>

        <div class="mt-4 overflow-x-auto">
          <table class="w-full text-xs">
            <thead>
              <tr class="border-b border-border text-left text-text-muted">
                <th v-for="(h, i) in csvImportStore.sniffResult.headers" :key="i" class="py-1.5 pr-3 font-medium">
                  {{ h }}
                </th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(row, ri) in csvImportStore.sniffResult.sample_rows" :key="ri" class="border-b border-border last:border-0">
                <td v-for="(cell, ci) in row" :key="ci" class="py-1.5 pr-3 text-text-secondary">{{ cell }}</td>
              </tr>
            </tbody>
          </table>
        </div>

        <button
          class="mt-4 rounded-md bg-accent px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-accent-hover"
          @click="loadPreview"
        >
          Önizle
        </button>
      </div>

      <!-- Önizleme + confirm -->
      <div v-if="csvImportStore.drafts.length > 0" class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
        <h2 class="mb-3 text-sm font-medium text-text-secondary">
          Önizleme — {{ importableCount }}/{{ csvImportStore.drafts.length }} satır içe aktarılacak
        </h2>
        <div class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead>
              <tr class="border-b border-border text-left text-text-muted">
                <th class="py-2 pr-2"></th>
                <th class="py-2 pr-2 font-medium">Tarih</th>
                <th class="py-2 pr-2 font-medium">Açıklama</th>
                <th class="py-2 pr-2 font-medium">Kategori</th>
                <th class="py-2 pr-2 text-right font-medium">Tutar</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="d in csvImportStore.drafts"
                :key="d.row_index"
                class="border-b border-border last:border-0"
                :class="{ 'opacity-40': excluded.has(d.row_index), 'bg-expense-bg': d.error }"
              >
                <td class="py-2 pr-2">
                  <input
                    type="checkbox"
                    :checked="!excluded.has(d.row_index) && !d.error"
                    :disabled="!!d.error"
                    @change="toggleExclude(d.row_index)"
                  />
                </td>
                <td class="py-2 pr-2 text-text-secondary">{{ d.date ? formatDate(d.date) : '—' }}</td>
                <td class="py-2 pr-2 text-text-primary">
                  {{ d.description || '—' }}
                  <span v-if="d.error" class="ml-1 text-xs text-expense">({{ d.error }})</span>
                  <span
                    v-else-if="d.is_duplicate"
                    class="ml-1.5 rounded-full bg-warning-bg px-2 py-0.5 text-[10px] font-medium text-warning"
                    title="Bu tarih/tutar/açıklamada zaten bir işlem var — yanlışlıkla iki kez içe aktarmayı önlemek için varsayılan olarak işaretin kaldırıldı"
                  >
                    Olası mükerrer
                  </span>
                </td>
                <td class="py-2 pr-2">
                  <select
                    v-if="!d.error"
                    :value="categoryFor(d.row_index, d.category_id)"
                    class="rounded border border-border bg-bg-primary px-2 py-1 text-xs text-text-primary outline-none focus:border-accent"
                    @change="rowOverrides[d.row_index] = { category_id: ($event.target as HTMLSelectElement).value === '' ? null : Number(($event.target as HTMLSelectElement).value) }"
                  >
                    <option value="">—</option>
                    <option v-for="c in categoryOptionsFor(d.type)" :key="c.id" :value="c.id">{{ c.name }}</option>
                  </select>
                  <span v-else class="text-text-muted">—</span>
                </td>
                <td
                  class="py-2 pr-2 text-right font-medium"
                  :class="d.type === 'income' ? 'text-income' : 'text-expense'"
                >
                  {{ d.amount ? formatMoney(d.amount) : '—' }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <button
          :disabled="importing || importableCount === 0"
          class="mt-4 rounded-md bg-accent px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-accent-hover disabled:opacity-50"
          @click="runImport"
        >
          {{ importableCount }} İşlemi İçe Aktar
        </button>
      </div>
    </div>
  </div>
</template>
