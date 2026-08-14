<script setup lang="ts">
import { computed } from 'vue'
import VChart from 'vue-echarts'
import './echarts'
import { chartTheme } from './theme'

const props = defineProps<{
  categories: string[]
  limits: number[]
  spent: number[]
}>()

const money = (v: number) =>
  new Intl.NumberFormat('tr-TR', { style: 'currency', currency: 'TRY' }).format(v)

const option = computed(() => {
  const t = chartTheme()
  return {
    grid: { top: 32, right: 12, bottom: 24, left: 56 },
    tooltip: { trigger: 'axis', valueFormatter: (v: number) => money(v) },
    legend: {
      data: ['Bütçe', 'Harcanan'],
      top: 0,
      textStyle: { color: t.text },
    },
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
        formatter: (v: number) => (v >= 1000 ? `${v / 1000}b` : String(v)),
      },
      splitLine: { lineStyle: { color: t.split } },
    },
    series: [
      {
        name: 'Bütçe',
        type: 'bar',
        data: props.limits,
        itemStyle: { color: t.accent, borderRadius: [4, 4, 0, 0] },
        barMaxWidth: 28,
      },
      {
        name: 'Harcanan',
        type: 'bar',
        data: props.spent,
        itemStyle: { color: t.expense, borderRadius: [4, 4, 0, 0] },
        barMaxWidth: 28,
      },
    ],
  }
})
</script>

<template>
  <VChart :option="option" autoresize class="h-64 w-full" />
</template>
