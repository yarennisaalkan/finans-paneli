<script setup lang="ts">
import AppSidebar from '@/components/layout/AppSidebar.vue'
</script>

<template>
  <div class="flex min-h-screen bg-bg-primary">
    <AppSidebar />
    <main class="min-w-0 flex-1">
      <RouterView />
    </main>
  </div>
</template>
