<script setup lang="ts">
import { computed } from 'vue'
import VChart from 'vue-echarts'
import './echarts'
import { chartTheme } from './theme'

const props = defineProps<{
  categories: string[]
  series: { name: string; color: string; data: number[] }[]
}>()

const money = (v: number) =>
  new Intl.NumberFormat('tr-TR', { style: 'currency', currency: 'TRY' }).format(v)

const option = computed(() => {
  const t = chartTheme()
  return {
    grid: { top: 32, right: 12, bottom: 24, left: 64 },
    tooltip: { trigger: 'axis', valueFormatter: (v: number) => money(v) },
    legend: {
      data: props.series.map((s) => s.name),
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
        formatter: (v: number) => (Math.abs(v) >= 1000 ? `${v / 1000}b` : String(v)),
      },
      splitLine: { lineStyle: { color: t.split } },
    },
    series: props.series.map((s) => ({
      name: s.name,
      type: 'line',
      data: s.data,
      smooth: true,
      itemStyle: { color: s.color },
      showSymbol: false,
    })),
  }
})
</script>

<template>
  <VChart :option="option" autoresize class="h-72 w-full" />
</template>
