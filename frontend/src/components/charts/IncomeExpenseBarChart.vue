<script setup lang="ts">
import { computed } from 'vue'
import VChart from 'vue-echarts'
import { useI18n } from 'vue-i18n'
import './echarts'
import { chartTheme } from './theme'
import { formatMoney } from '@/lib/utils/format'

const props = withDefaults(defineProps<{
  categories: string[]
  income: number[]
  expense: number[]
  height?: string
}>(), {
  height: '16rem',
})

const { t: i18nT } = useI18n()
const money = (v: number) => formatMoney(v)

const option = computed(() => {
  const t = chartTheme()
  return {
    grid: { top: 32, right: 12, bottom: 24, left: 56 },
    tooltip: { trigger: 'axis', valueFormatter: (v: number) => money(v) },
    legend: {
      data: [i18nT('charts.income'), i18nT('charts.expense')],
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
        formatter: (v: number) => (v >= 1000 ? `${v / 1000}${i18nT('charts.thousandSuffix')}` : String(v)),
      },
      splitLine: { lineStyle: { color: t.split } },
    },
    series: [
      {
        name: i18nT('charts.income'),
        type: 'bar',
        data: props.income,
        itemStyle: { color: t.income, borderRadius: [4, 4, 0, 0] },
        barMaxWidth: 28,
      },
      {
        name: i18nT('charts.expense'),
        type: 'bar',
        data: props.expense,
        itemStyle: { color: t.expense, borderRadius: [4, 4, 0, 0] },
        barMaxWidth: 28,
      },
    ],
  }
})
</script>

<template>
  <VChart :option="option" autoresize class="w-full" :style="{ height }" />
</template>
