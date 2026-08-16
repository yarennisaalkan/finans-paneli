<script setup lang="ts">
import { useToastStore } from '@/stores/useToastStore'

const toastStore = useToastStore()

const kindClasses: Record<string, string> = {
  success: 'border-income bg-income-bg text-income',
  error: 'border-expense bg-expense-bg text-expense',
  info: 'border-accent bg-accent-light text-accent',
}
</script>

<template>
  <div class="pointer-events-none fixed bottom-4 right-4 z-[100] flex flex-col gap-2">
    <TransitionGroup name="toast">
      <div
        v-for="t in toastStore.toasts"
        :key="t.id"
        class="pointer-events-auto flex items-center gap-3 rounded-md border px-4 py-3 text-sm shadow-[var(--shadow)]"
        :class="kindClasses[t.kind]"
      >
        <span>{{ t.message }}</span>
        <button class="text-current opacity-70 hover:opacity-100" @click="toastStore.dismiss(t.id)">✕</button>
      </div>
    </TransitionGroup>
  </div>
</template>

<style scoped>
.toast-enter-active,
.toast-leave-active {
  transition: all 0.2s ease;
}
.toast-enter-from,
.toast-leave-to {
  opacity: 0;
  transform: translateY(8px);
}
</style>
