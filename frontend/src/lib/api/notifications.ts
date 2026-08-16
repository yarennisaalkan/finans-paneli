import { apiFetch } from '@/lib/api/client'
import type { Notification } from '@/lib/types/notification'

export function listNotifications(): Promise<Notification[]> {
  return apiFetch<Notification[]>('/api/notifications')
}

export function markRead(id: number): Promise<void> {
  return apiFetch<void>(`/api/notifications/${id}/read`, { method: 'POST' })
}

export function markAllRead(): Promise<void> {
  return apiFetch<void>('/api/notifications/mark-all-read', { method: 'POST' })
}
