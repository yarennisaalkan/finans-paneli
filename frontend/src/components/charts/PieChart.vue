<script setup lang="ts">
import { computed } from 'vue'
import VChart from 'vue-echarts'
import { useI18n } from 'vue-i18n'
import './echarts'
import { chartTheme } from './theme'
import type { CategorySlice } from '@/lib/business/summary'
import { formatMoney } from '@/lib/utils/format'

const props = defineProps<{ data: CategorySlice[] }>()

const { t } = useI18n()
const money = (v: number) => formatMoney(v)

const option = computed(() => {
  const t = chartTheme()
  return {
    tooltip: {
      trigger: 'item',
      valueFormatter: (v: number) => money(v),
    },
    legend: {
      orient: 'vertical',
      right: 0,
      top: 'center',
      textStyle: { color: t.text },
    },
    series: [
      {
        type: 'pie',
        radius: ['45%', '70%'],
        center: ['35%', '50%'],
        avoidLabelOverlap: true,
        label: { show: false },
        data: props.data.map((d) => ({
          name: d.name,
          value: d.value,
          itemStyle: { color: d.color },
        })),
      },
    ],
  }
})
</script>

<template>
  <VChart v-if="data.length" :option="option" autoresize class="h-64 w-full" />
  <div
    v-else
    class="flex h-64 items-center justify-center text-sm text-text-secondary"
  >
    {{ t('charts.noData') }}
  </div>
</template>
