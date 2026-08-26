<script setup lang="ts">
import { onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import type { Notification } from '@/lib/types/notification'
import { formatDate } from '@/lib/utils/format'
import { useNotificationsStore } from '@/stores/useNotificationsStore'

const { t } = useI18n()
const notificationsStore = useNotificationsStore()

const typeIcons: Record<Notification['type'], string> = {
  budget_exceeded: '⚠️',
  upcoming_payment: '📅',
  trial_ending: '⏳',
  goal_completed: '🎉',
  subscription_renewal: '🔁',
}

onMounted(notificationsStore.fetch)
</script>

<template>
  <div class="p-6">
    <div class="mb-6 flex items-center justify-between">
      <h1 class="text-xl font-semibold text-text-primary">{{ t('notifications.title') }}</h1>
      <button
        v-if="notificationsStore.unreadCount > 0"
        class="rounded-md border border-border px-3 py-1.5 text-sm text-text-secondary transition-colors hover:bg-bg-hover"
        @click="notificationsStore.markAllRead"
      >
        {{ t('notifications.markAllRead') }}
      </button>
    </div>

    <div
      v-if="notificationsStore.notifications.length === 0 && !notificationsStore.loading"
      class="rounded-lg border border-dashed border-border-strong p-10 text-center text-text-secondary"
    >
      {{ t('notifications.empty') }}
    </div>

    <ul v-else class="space-y-2">
      <li
        v-for="n in notificationsStore.notifications"
        :key="n.id"
        class="flex items-start gap-3 rounded-lg border border-border bg-bg-card p-4 shadow-[var(--shadow)]"
        :class="{ 'opacity-60': n.is_read }"
      >
        <span class="text-lg">{{ typeIcons[n.type] }}</span>
        <div class="flex-1">
          <div class="flex items-center gap-2">
            <p class="font-medium text-text-primary">{{ n.title }}</p>
            <span v-if="!n.is_read" class="h-2 w-2 rounded-full bg-accent" />
          </div>
          <p class="mt-0.5 text-sm text-text-secondary">{{ n.message }}</p>
          <p class="mt-1 text-xs text-text-muted">{{ formatDate(n.date) }}</p>
        </div>
        <button
          v-if="!n.is_read"
          class="text-xs text-accent transition-colors hover:text-accent-hover"
          @click="notificationsStore.markRead(n.id)"
        >
          {{ t('notifications.markRead') }}
        </button>
      </li>
    </ul>
  </div>
</template>
