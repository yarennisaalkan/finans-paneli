<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import BaseModal from '@/components/ui/BaseModal.vue'
import PieChart from '@/components/charts/PieChart.vue'
import { ApiError } from '@/lib/api/client'
import { ASSET_LABELS, type AssetType, type Investment, type InvestmentTxType } from '@/lib/types/investment'
import { formatDate, formatMoney, todayISO } from '@/lib/utils/format'
import { useAccountsStore } from '@/stores/useAccountsStore'
import { useInvestmentsStore } from '@/stores/useInvestmentsStore'

const investmentsStore = useInvestmentsStore()
const accountsStore = useAccountsStore()

const ASSET_COLORS: Record<AssetType, string> = {
  gold: '#F59E0B',
  usd: '#10B981',
  eur: '#3B82F6',
  bitcoin: '#F97316',
}

// Kripto dışında 8 ondalık basamağa gerek yok — tarayıcı ok tuşuyla
// "1e-8" gibi bilimsel gösterime kayabiliyor, adım büyüklüğünü varlığa göre ayarla
const QUANTITY_STEP: Record<AssetType, string> = {
  gold: '0.01',
  usd: '0.01',
  eur: '0.01',
  bitcoin: '0.00000001',
}
// HTML5 step doğrulaması min + n*step değerlerini geçerli sayar — min de
// step'in katı olmalı, yoksa örn. min=0.00000001 + step=0.01 kombinasyonunda
// "2" gibi normal bir değer bile step-mismatch sayılıp submit sessizce engellenir.
const QUANTITY_MIN: Record<AssetType, string> = {
  gold: '0.01',
  usd: '0.01',
  eur: '0.01',
  bitcoin: '0.00000001',
}

const allAssetTypes = Object.keys(ASSET_LABELS) as AssetType[]
const availableAssetTypes = computed(() => {
  const used = new Set(investmentsStore.investments.map((i) => i.asset_type))
  return allAssetTypes.filter((a) => !used.has(a))
})

const distribution = computed(() =>
  investmentsStore.investments
    .filter((i) => Number(i.market_value) > 0)
    .map((i) => ({
      name: i.asset_label,
      value: Number(i.market_value),
      color: ASSET_COLORS[i.asset_type],
    })),
)

// ── Yeni varlık ekle ──
const addAssetOpen = ref(false)
const newAssetType = ref<AssetType>('gold')
async function addAsset(): Promise<void> {
  await investmentsStore.create({ asset_type: newAssetType.value })
  addAssetOpen.value = false
}
function openAddAsset(): void {
  newAssetType.value = availableAssetTypes.value[0] ?? 'gold'
  addAssetOpen.value = true
}

// ── İşlem geçmişi (genişletilebilir) ──
const expandedHistory = ref<number | null>(null)
async function toggleHistory(inv: Investment): Promise<void> {
  if (expandedHistory.value === inv.id) {
    expandedHistory.value = null
    return
  }
  expandedHistory.value = inv.id
  if (!investmentsStore.transactionsByInvestment[inv.id]) {
    await investmentsStore.fetchTransactions(inv.id)
  }
}

async function removeAsset(inv: Investment): Promise<void> {
  if (!confirm(`"${inv.asset_label}" takibi silinecek (tüm alım/satım geçmişi ve ilgili işlemlerle). Emin misin?`)) return
  await investmentsStore.remove(inv.id)
  await accountsStore.fetch()
}

// ── Alım/Satım ──
const txOpen = ref(false)
const txInvestment = ref<Investment | null>(null)
const txError = ref<string | null>(null)
const txForm = reactive({
  type: 'buy' as InvestmentTxType,
  quantity: 0,
  price_per_unit: 0,
  date: todayISO(),
  account_id: 0,
})

function openTransaction(inv: Investment): void {
  txInvestment.value = inv
  txForm.type = 'buy'
  txForm.quantity = 0
  txForm.price_per_unit = Number(inv.current_price)
  txForm.date = todayISO()
  txForm.account_id = accountsStore.accounts[0]?.id ?? 0
  txError.value = null
  txOpen.value = true
}

async function saveTransaction(): Promise<void> {
  if (!txInvestment.value) return
  txError.value = null
  try {
    await investmentsStore.addTransaction(txInvestment.value.id, {
      type: txForm.type,
      quantity: txForm.quantity,
      price_per_unit: txForm.price_per_unit,
      date: txForm.date,
      account_id: txForm.account_id,
    })
    await accountsStore.fetch() // alım/satım hesap bakiyesini değiştirdi
    txOpen.value = false
  } catch (e) {
    txError.value = e instanceof ApiError ? e.message : 'Kaydedilemedi'
  }
}

onMounted(async () => {
  await Promise.all([
    investmentsStore.fetch(),
    investmentsStore.fetchCurrentPrices(),
    accountsStore.fetch(),
  ])
})
</script>

<template>
  <div class="p-6">
    <div class="mb-6 flex items-center justify-between">
      <h1 class="text-xl font-semibold text-text-primary">Yatırımlar</h1>
      <button
        :disabled="availableAssetTypes.length === 0"
        class="rounded-md bg-accent px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-accent-hover disabled:cursor-not-allowed disabled:opacity-50"
        @click="openAddAsset"
      >
        + Varlık Ekle
      </button>
    </div>

    <!-- Güncel Kurlar -->
    <div class="mb-6 rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
      <h2 class="mb-3 text-sm font-medium text-text-secondary">Güncel Kurlar</h2>
      <div class="grid grid-cols-2 gap-4 sm:grid-cols-4">
        <div v-for="p in investmentsStore.currentPrices" :key="p.asset_type" class="flex items-center gap-2">
          <span class="h-2.5 w-2.5 shrink-0 rounded-full" :style="{ backgroundColor: ASSET_COLORS[p.asset_type] }" />
          <div>
            <p class="text-xs text-text-muted">{{ p.asset_label }}</p>
            <p class="font-medium text-text-primary">{{ formatMoney(p.price_try) }}</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Özet -->
    <div class="mb-6 grid grid-cols-1 gap-4 sm:grid-cols-3">
      <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
        <p class="text-sm text-text-secondary">Toplam Piyasa Değeri</p>
        <p class="mt-1 text-2xl font-semibold text-text-primary">{{ formatMoney(investmentsStore.totalMarketValue) }}</p>
      </div>
      <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
        <p class="text-sm text-text-secondary">
          Kağıt Üstü Kâr/Zarar
          <span class="text-text-muted" title="Elindeki varlığı şu an satsaydın ne kazanır/kaybederdin — henüz gerçekleşmedi, fiyat değişince değişir">ⓘ</span>
        </p>
        <p
          class="mt-1 text-2xl font-semibold"
          :class="investmentsStore.totalUnrealizedPnl >= 0 ? 'text-income' : 'text-expense'"
        >
          {{ formatMoney(investmentsStore.totalUnrealizedPnl) }}
        </p>
      </div>
      <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
        <p class="text-sm text-text-secondary">
          Gerçekleşen Kâr/Zarar
          <span class="text-text-muted" title="Satış yaptığında kesinleşen kâr/zarar — artık geri değişmez">ⓘ</span>
        </p>
        <p
          class="mt-1 text-2xl font-semibold"
          :class="investmentsStore.totalRealizedPnl >= 0 ? 'text-income' : 'text-expense'"
        >
          {{ formatMoney(investmentsStore.totalRealizedPnl) }}
        </p>
      </div>
    </div>

    <div
      v-if="investmentsStore.investments.length === 0 && !investmentsStore.loading"
      class="rounded-lg border border-dashed border-border-strong p-10 text-center text-text-secondary"
    >
      Henüz yatırım takibi yok. Altın, döviz veya kripto ekleyerek başla.
    </div>

    <!-- Varlık dağılımı -->
    <div
      v-if="distribution.length > 0"
      class="mb-6 rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]"
    >
      <h2 class="mb-3 text-sm font-medium text-text-secondary">Varlık Dağılımı</h2>
      <PieChart :data="distribution" />
    </div>

    <!-- Varlık kartları -->
    <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
      <div
        v-for="inv in investmentsStore.investments"
        :key="inv.id"
        class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]"
      >
        <div class="flex items-start justify-between">
          <div class="flex items-center gap-2">
            <span class="h-2.5 w-2.5 rounded-full" :style="{ backgroundColor: ASSET_COLORS[inv.asset_type] }" />
            <h3 class="font-semibold text-text-primary">{{ inv.asset_label }}</h3>
          </div>
          <button class="text-text-muted transition-colors hover:text-expense" title="Sil" @click="removeAsset(inv)">🗑</button>
        </div>

        <p class="mt-3 text-2xl font-semibold text-text-primary">{{ formatMoney(inv.market_value) }}</p>
        <p class="text-xs text-text-muted">
          {{ Number(inv.quantity).toLocaleString('tr-TR', { maximumFractionDigits: 8 }) }} adet
          · Güncel fiyat {{ formatMoney(inv.current_price) }}
        </p>

        <div v-if="Number(inv.quantity) > 0" class="mt-3 space-y-1 text-sm">
          <div class="flex justify-between">
            <span class="text-text-secondary">Ortalama Maliyet</span>
            <span class="text-text-primary">{{ formatMoney(inv.avg_cost) }}</span>
          </div>
          <div class="flex justify-between">
            <span class="text-text-secondary">Kağıt Üstü K/Z</span>
            <span :class="Number(inv.unrealized_pnl) >= 0 ? 'text-income' : 'text-expense'">
              {{ formatMoney(inv.unrealized_pnl) }}
            </span>
          </div>
        </div>
        <div v-if="Number(inv.realized_pnl) !== 0" class="mt-1 flex justify-between text-sm">
          <span class="text-text-secondary">Gerçekleşen K/Z</span>
          <span :class="Number(inv.realized_pnl) >= 0 ? 'text-income' : 'text-expense'">
            {{ formatMoney(inv.realized_pnl) }}
          </span>
        </div>

        <div class="mt-4 flex gap-2">
          <button
            class="flex-1 rounded-md border border-border py-2 text-sm font-medium text-text-primary transition-colors hover:bg-bg-hover"
            @click="openTransaction(inv)"
          >
            Alım / Satım
          </button>
          <button
            class="flex-1 rounded-md border border-border py-2 text-sm font-medium text-text-primary transition-colors hover:bg-bg-hover"
            @click="toggleHistory(inv)"
          >
            {{ expandedHistory === inv.id ? 'Geçmişi Gizle' : 'İşlem Geçmişi' }}
          </button>
        </div>

        <div v-if="expandedHistory === inv.id" class="mt-3 overflow-x-auto">
          <table v-if="investmentsStore.transactionsByInvestment[inv.id]?.length" class="w-full text-xs">
            <thead>
              <tr class="border-b border-border text-left text-text-muted">
                <th class="py-1.5 pr-2 font-medium">Tarih</th>
                <th class="py-1.5 pr-2 font-medium">Tür</th>
                <th class="py-1.5 pr-2 text-right font-medium">Miktar</th>
                <th class="py-1.5 pr-2 text-right font-medium">Birim Fiyat</th>
                <th class="py-1.5 text-right font-medium">Toplam</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="htx in investmentsStore.transactionsByInvestment[inv.id]"
                :key="htx.id"
                class="border-b border-border last:border-0"
              >
                <td class="py-1.5 pr-2 text-text-secondary">{{ formatDate(htx.date) }}</td>
                <td class="py-1.5 pr-2" :class="htx.type === 'buy' ? 'text-expense' : 'text-income'">
                  {{ htx.type === 'buy' ? 'Alım' : 'Satım' }}
                </td>
                <td class="py-1.5 pr-2 text-right text-text-primary">
                  {{ Number(htx.quantity).toLocaleString('tr-TR', { maximumFractionDigits: 8 }) }}
                </td>
                <td class="py-1.5 pr-2 text-right text-text-primary">{{ formatMoney(htx.price_per_unit) }}</td>
                <td class="py-1.5 text-right font-medium text-text-primary">
                  {{ formatMoney(Number(htx.quantity) * Number(htx.price_per_unit)) }}
                </td>
              </tr>
            </tbody>
          </table>
          <p v-else class="py-2 text-center text-xs text-text-muted">Henüz işlem yok.</p>
        </div>
      </div>
    </div>

    <!-- Varlık ekle -->
    <BaseModal v-if="addAssetOpen" title="Varlık Ekle" @close="addAssetOpen = false">
      <form class="space-y-4" @submit.prevent="addAsset">
        <div>
          <label class="mb-1 block text-sm text-text-secondary">Varlık</label>
          <select
            v-model="newAssetType"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          >
            <option v-for="a in availableAssetTypes" :key="a" :value="a">{{ ASSET_LABELS[a] }}</option>
          </select>
        </div>
        <div class="flex justify-end gap-2 pt-2">
          <button
            type="button"
            class="rounded-md px-4 py-2 text-sm text-text-secondary transition-colors hover:bg-bg-hover"
            @click="addAssetOpen = false"
          >
            İptal
          </button>
          <button
            type="submit"
            class="rounded-md bg-accent px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-accent-hover"
          >
            Ekle
          </button>
        </div>
      </form>
    </BaseModal>

    <!-- Alım/Satım -->
    <BaseModal v-if="txOpen && txInvestment" :title="`${txInvestment.asset_label} — Alım/Satım`" @close="txOpen = false">
      <form class="space-y-4" @submit.prevent="saveTransaction">
        <div class="flex gap-2">
          <button
            type="button"
            class="flex-1 rounded-md border py-2 text-sm font-medium transition-colors"
            :class="txForm.type === 'buy' ? 'border-income bg-income-bg text-income' : 'border-border text-text-secondary hover:bg-bg-hover'"
            @click="txForm.type = 'buy'"
          >
            Alım
          </button>
          <button
            type="button"
            class="flex-1 rounded-md border py-2 text-sm font-medium transition-colors"
            :class="txForm.type === 'sell' ? 'border-expense bg-expense-bg text-expense' : 'border-border text-text-secondary hover:bg-bg-hover'"
            @click="txForm.type = 'sell'"
          >
            Satım
          </button>
        </div>
        <div>
          <label class="mb-1 block text-sm text-text-secondary">
            {{ txForm.type === 'buy' ? 'Ödeme Yapılacak Hesap' : 'Paranın Yatacağı Hesap' }}
          </label>
          <select
            v-model="txForm.account_id"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          >
            <option v-for="a in accountsStore.accounts" :key="a.id" :value="a.id">
              {{ a.name }} ({{ formatMoney(a.balance) }})
            </option>
          </select>
        </div>
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="mb-1 block text-sm text-text-secondary">Miktar</label>
            <input
              v-model.number="txForm.quantity"
              type="number"
              :step="QUANTITY_STEP[txInvestment.asset_type]"
              :min="QUANTITY_MIN[txInvestment.asset_type]"
              required
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            />
          </div>
          <div>
            <label class="mb-1 block text-sm text-text-secondary">Birim Fiyat (₺)</label>
            <input
              v-model.number="txForm.price_per_unit"
              type="number"
              step="0.01"
              min="0.01"
              required
              class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
            />
          </div>
        </div>
        <p class="text-xs text-text-muted">
          Toplam: {{ formatMoney(txForm.quantity * txForm.price_per_unit) }}
        </p>
        <div>
          <label class="mb-1 block text-sm text-text-secondary">Tarih</label>
          <input
            v-model="txForm.date"
            type="date"
            required
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
        </div>
        <p v-if="txError" class="text-sm text-expense">{{ txError }}</p>
        <div class="flex justify-end gap-2 pt-2">
          <button
            type="button"
            class="rounded-md px-4 py-2 text-sm text-text-secondary transition-colors hover:bg-bg-hover"
            @click="txOpen = false"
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
