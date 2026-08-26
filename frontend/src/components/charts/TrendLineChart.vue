<script setup lang="ts">
import { computed } from 'vue'
import VChart from 'vue-echarts'
import { useI18n } from 'vue-i18n'
import './echarts'
import { chartTheme } from './theme'
import { formatMoney } from '@/lib/utils/format'

const props = defineProps<{
  categories: string[]
  income: number[]
  expense: number[]
  net: number[]
}>()

const { t: i18nT } = useI18n()
const money = (v: number) => formatMoney(v)

const option = computed(() => {
  const t = chartTheme()
  return {
    grid: { top: 32, right: 12, bottom: 24, left: 56 },
    tooltip: { trigger: 'axis', valueFormatter: (v: number) => money(v) },
    legend: {
      data: [i18nT('charts.income'), i18nT('charts.expense'), i18nT('charts.net')],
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
        formatter: (v: number) => (Math.abs(v) >= 1000 ? `${v / 1000}${i18nT('charts.thousandSuffix')}` : String(v)),
      },
      splitLine: { lineStyle: { color: t.split } },
    },
    series: [
      {
        name: i18nT('charts.income'),
        type: 'line',
        data: props.income,
        smooth: true,
        itemStyle: { color: t.income },
        showSymbol: false,
      },
      {
        name: i18nT('charts.expense'),
        type: 'line',
        data: props.expense,
        smooth: true,
        itemStyle: { color: t.expense },
        showSymbol: false,
      },
      {
        name: i18nT('charts.net'),
        type: 'line',
        data: props.net,
        smooth: true,
        itemStyle: { color: t.accent },
        lineStyle: { type: 'dashed' },
        showSymbol: false,
      },
    ],
  }
})
</script>

<template>
  <VChart :option="option" autoresize class="h-64 w-full" />
</template>
