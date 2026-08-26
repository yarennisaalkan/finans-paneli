<script setup lang="ts">
import { computed } from 'vue'
import VChart from 'vue-echarts'
import { useI18n } from 'vue-i18n'
import './echarts'
import { chartTheme, cssVar } from './theme'
import { formatMoney } from '@/lib/utils/format'

const props = defineProps<{
  categories: string[]
  values: number[]
  color?: string
}>()

const { t: i18nT } = useI18n()
const money = (v: number) => formatMoney(v)

// echarts canvas `var(--x)` string'ini çözemez — CSS variable referansıysa gerçek değeri oku
function resolveColor(color: string | undefined, fallback: string): string {
  if (!color) return fallback
  const match = color.match(/^var\((--[\w-]+)\)$/)
  return match ? cssVar(match[1], fallback) : color
}

const option = computed(() => {
  const t = chartTheme()
  return {
    grid: { top: 16, right: 12, bottom: 24, left: 56 },
    tooltip: { trigger: 'axis', valueFormatter: (v: number) => money(v) },
    xAxis: {
      type: 'category',
      data: props.categories,
      axisLine: { lineStyle: { color: t.axis } },
      axisLabel: { color: t.text },
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        color: t.text,
        formatter: (v: number) => (v >= 1000 ? `${v / 1000}${i18nT('charts.thousandSuffix')}` : String(v)),
      },
      splitLine: { lineStyle: { color: t.split } },
    },
    series: [
      {
        type: 'bar',
        data: props.values,
        itemStyle: { color: resolveColor(props.color, t.accent), borderRadius: [4, 4, 0, 0] },
        barMaxWidth: 40,
      },
    ],
  }
})
</script>

<template>
  <VChart :option="option" autoresize class="h-64 w-full" />
</template>
