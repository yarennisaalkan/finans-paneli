<script setup lang="ts">
import { computed, reactive } from 'vue'
import ScenarioLineChart from '@/components/charts/ScenarioLineChart.vue'
import {
  DEFAULT_ANNUAL_INFLATION,
  DEFAULT_ANNUAL_RATES,
  SCENARIO_COLORS,
  SCENARIO_LABELS,
  simulateAllScenarios,
  type ScenarioKey,
} from '@/lib/business/simulator'
import { formatMoney } from '@/lib/utils/format'

const form = reactive({
  cashPrice: 20000,
  installmentTotalPrice: 22000,
  installmentCount: 12,
  rates: { ...DEFAULT_ANNUAL_RATES },
  inflation: DEFAULT_ANNUAL_INFLATION,
})

const scenarioOrder: ScenarioKey[] = ['gold', 'fund', 'deposit', 'debtPayoff']

const results = computed(() =>
  simulateAllScenarios({
    cashPrice: form.cashPrice,
    installmentTotalPrice: form.installmentTotalPrice,
    installmentCount: form.installmentCount,
    annualRates: form.rates,
    annualInflation: form.inflation,
  }),
)

const rankedResults = computed(() => [...results.value].sort((a, b) => b.finalReal - a.finalReal))

const chartCategories = computed(() =>
  Array.from({ length: form.installmentCount + 1 }, (_, i) => `${i}. ay`),
)
const chartSeries = computed(() => [
  ...results.value.map((r) => ({
    name: r.label,
    color: SCENARIO_COLORS[r.key],
    data: r.monthly.map((m) => Math.round(m.balanceReal)),
  })),
  {
    name: 'Peşin',
    color: '#94A3B8',
    data: chartCategories.value.map(() => 0),
  },
])

function pct(v: number): string {
  return `%${(v * 100).toFixed(0)}`
}
</script>

<template>
  <div class="p-6">
    <div class="mb-6">
      <h1 class="text-xl font-semibold text-text-primary">"Pahalıya mı Çıkacak?" Simülatörü</h1>
      <p class="mt-1 text-sm text-text-secondary">
        Peşin alıp parayı yatırsan mı, taksitle alıp parayı elinde tutsan mı daha avantajlı —
        enflasyon düzeltmeli (reel) karşılaştırma.
      </p>
    </div>

    <div class="grid grid-cols-1 gap-6 lg:grid-cols-3">
      <!-- Girdiler -->
      <div class="space-y-5 rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)] lg:col-span-1">
        <div>
          <label class="mb-1 block text-sm text-text-secondary">Peşin Fiyat (₺)</label>
          <input
            v-model.number="form.cashPrice"
            type="number"
            min="1"
            step="100"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
        </div>
        <div>
          <label class="mb-1 block text-sm text-text-secondary">Taksitli Toplam Fiyat (₺)</label>
          <input
            v-model.number="form.installmentTotalPrice"
            type="number"
            min="1"
            step="100"
            class="w-full rounded-md border border-border bg-bg-primary px-3 py-2 text-text-primary outline-none focus:border-accent"
          />
          <p class="mt-1 text-xs text-text-muted">Peşinden fazlaysa aradaki fark vade farkıdır.</p>
        </div>
        <div>
          <label class="mb-1 flex justify-between text-sm text-text-secondary">
            <span>Taksit Sayısı</span>
            <span class="text-text-primary">{{ form.installmentCount }} ay</span>
          </label>
          <input v-model.number="form.installmentCount" type="range" min="1" max="36" class="w-full accent-accent" />
        </div>

        <div class="border-t border-border pt-4">
          <p class="mb-3 text-xs font-medium uppercase tracking-wide text-text-muted">Yıllık Getiri Varsayımları</p>
          <div v-for="key in scenarioOrder" :key="key" class="mb-3">
            <label class="mb-1 flex justify-between text-sm text-text-secondary">
              <span>{{ SCENARIO_LABELS[key] }}</span>
              <span class="text-text-primary">{{ pct(form.rates[key]) }}</span>
            </label>
            <input
              v-model.number="form.rates[key]"
              type="range"
              min="0"
              max="1"
              step="0.01"
              class="w-full accent-accent"
            />
          </div>
        </div>

        <div class="border-t border-border pt-4">
          <label class="mb-1 flex justify-between text-sm text-text-secondary">
            <span>TÜFE (Enflasyon) Varsayımı</span>
            <span class="text-text-primary">{{ pct(form.inflation) }}</span>
          </label>
          <input v-model.number="form.inflation" type="range" min="0" max="1" step="0.01" class="w-full accent-accent" />
        </div>
      </div>

      <!-- Sonuçlar -->
      <div class="space-y-6 lg:col-span-2">
        <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <div
            v-for="r in rankedResults"
            :key="r.key"
            class="rounded-lg border border-border bg-bg-card p-4 shadow-[var(--shadow)]"
          >
            <div class="flex items-center gap-2">
              <span class="h-2.5 w-2.5 rounded-full" :style="{ backgroundColor: SCENARIO_COLORS[r.key] }" />
              <p class="text-sm font-medium text-text-primary">{{ r.label }}</p>
            </div>
            <p
              class="mt-2 text-xl font-semibold"
              :class="r.finalReal >= 0 ? 'text-income' : 'text-expense'"
            >
              {{ formatMoney(r.finalReal) }}
            </p>
            <p class="mt-1 text-xs text-text-muted">
              {{ r.finalReal >= 0 ? 'Taksitle almak daha avantajlı (reel)' : 'Peşin almak daha avantajlı (reel)' }}
            </p>
          </div>
        </div>

        <div class="rounded-lg border border-border bg-bg-card p-5 shadow-[var(--shadow)]">
          <h2 class="mb-3 text-sm font-medium text-text-secondary">
            Aylara Göre Reel Bakiye (₺, bugünün değeriyle)
          </h2>
          <ScenarioLineChart :categories="chartCategories" :series="chartSeries" />
        </div>
      </div>
    </div>
  </div>
</template>
