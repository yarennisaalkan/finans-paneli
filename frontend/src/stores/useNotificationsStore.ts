import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import * as notificationsApi from '@/lib/api/notifications'
import type { Notification } from '@/lib/types/notification'

export const useNotificationsStore = defineStore('notifications', () => {
  const notifications = ref<Notification[]>([])
  const loading = ref(false)

  const unreadCount = computed(() => notifications.value.filter((n) => !n.is_read).length)

  async function fetch(): Promise<void> {
    loading.value = true
    try {
      notifications.value = await notificationsApi.listNotifications()
    } finally {
      loading.value = false
    }
  }

  async function markRead(id: number): Promise<void> {
    await notificationsApi.markRead(id)
    const n = notifications.value.find((x) => x.id === id)
    if (n) n.is_read = true
  }

  async function markAllRead(): Promise<void> {
    await notificationsApi.markAllRead()
    notifications.value.forEach((n) => (n.is_read = true))
  }

  return { notifications, loading, unreadCount, fetch, markRead, markAllRead }
})
