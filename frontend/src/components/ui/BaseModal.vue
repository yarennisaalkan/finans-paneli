<script setup lang="ts">
defineProps<{ title: string }>()
const emit = defineEmits<{ close: [] }>()
</script>

<template>
  <div
    class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 px-4"
    @click.self="emit('close')"
  >
    <div class="w-full max-w-md rounded-lg border border-border bg-bg-card p-6 shadow-[var(--shadow)]">
      <div class="mb-4 flex items-center justify-between">
        <h2 class="text-lg font-semibold text-text-primary">{{ title }}</h2>
        <button
          class="text-text-muted transition-colors hover:text-text-primary"
          @click="emit('close')"
        >
          ✕
        </button>
      </div>
      <slot />
    </div>
  </div>
</template>
