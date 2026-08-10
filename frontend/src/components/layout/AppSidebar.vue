<script setup lang="ts">
import { useUiStore } from '@/stores/useUiStore'

const ui = useUiStore()

const navItems = [
  { label: 'Dashboard', to: '/' },
]
</script>

<template>
  <aside
    class="flex h-screen flex-col bg-bg-sidebar transition-all duration-200"
    :class="ui.sidebarCollapsed ? 'w-16' : 'w-56'"
  >
    <div class="flex items-center justify-between px-4 py-4">
      <span v-if="!ui.sidebarCollapsed" class="font-semibold text-white">Finans Paneli</span>
      <button
        class="text-text-sidebar hover:text-white"
        @click="ui.toggleSidebar()"
      >
        ☰
      </button>
    </div>

    <nav class="mt-2 flex flex-col gap-1 px-2">
      <RouterLink
        v-for="item in navItems"
        :key="item.to"
        :to="item.to"
        class="rounded-md px-3 py-2 text-sm text-text-sidebar hover:bg-bg-hover hover:text-white"
        active-class="bg-accent text-white"
      >
        {{ ui.sidebarCollapsed ? item.label.charAt(0) : item.label }}
      </RouterLink>
    </nav>
  </aside>
</template>
